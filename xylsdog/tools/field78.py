"""CUDA field diagnostics for the 78dog SuperMimic student on the project layout."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
from xml.etree import ElementTree as ET

import mujoco
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agents.dog78 import ContactModel, GUIDED_SPEC, read_checkpoint
from agents.env78 import Dog78Env
from agents.guided78 import GuidedTask, load_actor
from agents.supermimic import SuperMimicConfig, append_history
from mjlab.envs import ManagerBasedRlEnv
from robot.config.env_cfgs import rc2027_strict_env_cfg


def mount_course(spec, xml):
    # Keep the plane and the terrain body that the foot contact sensors target.
    root = ET.parse(xml).getroot()
    terrain = spec.body("terrain")
    plane = spec.geom("terrain")
    plane.friction = [0.8, 0.1, 0.1]
    mesh = root.find("./asset/mesh[@name='ramp_10_mesh']")
    spec.add_mesh(name=mesh.get("name"), uservert=list(map(float, mesh.get("vertex").split())),
                  userface=list(map(int, mesh.get("face").split())))
    count = 0
    for g in root.findall("./worldbody/geom"):
        name = g.get("name", "")
        if g.get("contype") == "0" or name in ("ground", "arena"):
            continue
        tire = g.get("class") == "tire_col"
        if tire:
            name = f"tire_{count}"
        kind = "cylinder" if tire else g.get("type")
        if kind not in ("cylinder", "box", "mesh") or not name:
            raise ValueError(ET.tostring(g))
        args = dict(name=name, type=getattr(mujoco.mjtGeom, "mjGEOM_" + kind.upper()),
                    group=int(name.startswith("limit_frame_beam")))
        for key in ("pos", "euler", "quat", "friction", "rgba", "size"):
            if key in g.attrib:
                args[key] = list(map(float, g.get(key).split()))
        if tire:
            args.update(size=[.055, .0825, 0.], friction=[.8, .1, .1], rgba=[.12, .12, .12, 1.])
        if "size" in args and len(args["size"]) == 2:
            args["size"].append(0.)
        if kind == "mesh":
            args["meshname"] = g.get("mesh")
        terrain.add_geom(**args)
        count += 1
    if count != 1012:
        raise ValueError("Incomplete 2027 course")


class Arena(Dog78Env):
    def __init__(self, xml, count, seed):
        self.device, self.num_envs, self.course = "cuda:0", count, "rc2027"
        self.task = GuidedTask(self.device)
        cfg = rc2027_strict_env_cfg(play=True)
        cfg.auto_reset = False
        cfg.seed = seed
        cfg.episode_length_s = 180.
        cfg.scene.num_envs = cfg.scene.terrain.num_envs = count
        cfg.scene.terrain.terrain_type = "plane"
        cfg.scene.terrain.terrain_generator = None
        cfg.scene.spec_fn = lambda spec: mount_course(spec, xml)
        cfg.observations.pop("actor")
        cfg.events = {k: v for k, v in cfg.events.items() if k in ("reset_base", "reset_scene", "reset_joints")}
        for key in ("pose_range", "velocity_range"):
            base = cfg.events["reset_base"].params
            base[key] = {name: (0., 0.) for name in base[key]}
        if "reset_joints" in cfg.events:
            cfg.events["reset_joints"].params.update(position_range=(0., 0.), velocity_range=(0., 0.))
        for term in cfg.actions.values():
            term.min_delay = term.max_delay = 2
        cfg.rewards = {"self_collision": cfg.rewards["self_collision"]}
        cfg.metrics.clear()
        cfg.terminations = {k: v for k, v in cfg.terminations.items()
                            if k in ("time_out", "bad_orientation", "nan_detection")}
        self.sim = ManagerBasedRlEnv(cfg=cfg, device=self.device)
        self.sim.scene.env_origins.zero_()
        self.terms = [self.sim.action_manager.get_term(k) for k in cfg.actions]
        self.version = torch.zeros(count, dtype=torch.long, device=self.device)
        self.current = None

    def start(self, pose):
        self.sim.reset()
        sim = self.sim.sim
        q = sim.data.qpos
        q[:, :2] = pose[:, :2]
        q[:, 3] = torch.cos(pose[:, 2] / 2)
        q[:, 4:6] = 0.
        q[:, 6] = torch.sin(pose[:, 2] / 2)
        sim.data.qvel.zero_()
        sim.forward()
        sim.sense()
        obs = self.sim.observation_manager.compute(update_history=True)["critic"]
        return self._state(obs, obs.new_zeros(self.num_envs, 64))


def student(path, task, device):
    data = read_checkpoint(path)
    if data["format"] != GUIDED_SPEC.model_id:
        raise ValueError("Use a guided SuperMimic model")
    config = SuperMimicConfig(**data["config"])
    actor = load_actor(data, task, config)
    model = ContactModel(task, config.wm_hidden)
    model.load_state_dict(data["world_model"], strict=True)
    return actor.to(device).eval(), model.to(device).eval(), data["iteration"], bool(data.get("residual"))


ROUTES = {
    "gantry": [(-.10, -1.92), (1.98, -1.92)],
    "slalom": [(2.8, -1.88), (3.2, -1.46), (4.10, -2.3), (5., -1.46),
               (6.2, -2.18), (5.45, -.98), (6.32, -.08), (5.9, .32)],
    "stones": [(6.62, 2.), (5.92, 2.), (3.22, 2.), (2.23, 2.)],
    "wall": [(2.15, 2.), (.38, 2.)],
    "bridge": [(.22, 2.), (-4., 2.)],
    "pit": [(-3.96, 1.88), (-5.88, 1.88), (-5.88, -.08)],
    "ravine": [(-5.98, -.05), (-5.98, -1.97), (-4.82, -1.97), (-3.37, -1.97)],
    "tires": [(-3.37, -1.83), (-.23, -1.83)],
}


def paths(device):
    full = [(0., 0.)]
    for key, path in ROUTES.items():
        if key == "stones":
            full.extend([(6.53, .84), (6.56, 1.96)])
        full.extend(path)
    full.extend([(-.15, -.65), (0., 0.)])
    routes = [full, *ROUTES.values()]
    padded = torch.tensor([r + [r[-1]] * (len(full) - len(r)) for r in routes], device=device)
    lengths = torch.tensor([len(r) for r in routes], device=device)
    heading = padded[:, 1] - padded[:, 0]
    pose = torch.cat((padded[:, 0], torch.atan2(heading[:, 1:], heading[:, :1])), 1)
    return padded, lengths, pose


class Contacts:
    """Record which wheels actually touch each surface, including intermediate substeps."""
    def __init__(self, env):
        import warp as wp
        sim = env.sim.sim
        m = sim.mj_model
        self.surfaces = ["terrain", "platform_04", "platform_02", "platform_03",
                         *[f"stepping_stones_01_{i:02}" for i in range(6)],
                         "stairs_07_00", "stairs_07_01", "platform_08", "platform_09",
                         "ramp_10", "high_wall_00", "tire_", "gravel_", "wood_", "L_pile_"]
        wheels = ["FL", "FR", "RL", "RR"]
        ids, surfaces = [], []
        for i in range(m.ngeom):
            body = m.body(m.geom_bodyid[i]).name
            ids.append(next((j for j, w in enumerate(wheels) if body.endswith(w + "_wheel_link")), -1))
            name = m.geom(i).name or ""
            surfaces.append(next((j for j, s in enumerate(self.surfaces) if name.startswith(s)), -1))
        if set(range(4)) - set(ids) or set(range(len(self.surfaces))) - set(surfaces):
            raise ValueError("Missing wheel or surface geometry")
        self.wheels = torch.tensor(ids, device=env.device)
        self.labels = torch.tensor(surfaces, device=env.device)
        self.hits = torch.zeros((env.num_envs, len(self.surfaces), 4), dtype=torch.int32, device=env.device)
        d = sim.wp_data
        self.count = wp.to_torch(d.nacon)
        self.world = wp.to_torch(d.contact.worldid)
        self.pairs = wp.to_torch(d.contact.geom)
        self.dist = wp.to_torch(d.contact.dist)
        self.normals = wp.to_torch(d.contact.frame)
        self.indices = torch.arange(len(self.world), device=env.device)
        self.original = sim.step
        sim.step = self.step

    def step(self):
        self.original()
        ok = (self.indices < self.count[0]) & (self.dist <= 0.)
        a, b = self.pairs.long().clamp(0, len(self.labels) - 1).unbind(1)
        w = torch.maximum(self.wheels[a], self.wheels[b])
        label = torch.maximum(self.labels[a], self.labels[b])
        top = (label >= 1) & (label <= 13)
        ok &= (w >= 0) & (label >= 0) & (~top | (self.normals[:, 0, 2].abs() > .9))
        slot = ((self.world.long() * len(self.surfaces) + label) * 4 + w).masked_fill(~ok, 0)
        self.hits.view(-1).scatter_add_(0, slot, ok.int())


def rollout(env, args):
    task, device = env.task, env.device
    actor, model, iteration, residual = student(args.student, task, device)
    routes, lengths, pose = paths(device)
    s = env.start(pose)
    contacts = Contacts(env)
    row = torch.arange(len(pose), device=device)
    index = torch.ones_like(row)
    active = torch.ones_like(row, dtype=torch.bool)
    history = None
    frames = [env.sim.sim.data.qpos.clone()]
    traces, hits, errors = [], [], []
    stopped = torch.zeros_like(row)
    position = s.context[:, 2:4]
    if not torch.allclose(position, pose[:, :2], atol=.01):
        raise RuntimeError("Wrong spawn")
    for k in range(1, args.steps + 1):
        target = routes[row, index.clamp_max(routes.shape[1]-1)]
        diff = target - s.context[:, 2:4]
        dist = diff.norm(dim=-1)
        yaw = s.context[:, 4]
        err = torch.atan2(diff[:, 1], diff[:, 0]) - yaw
        err = torch.atan2(err.sin(), err.cos())
        forward = (.42 * err.cos().clamp(0., 1.)).minimum(1.5 * dist)
        cmd = torch.stack((forward, (diff.norm(dim=1).clamp_max(.35) * err.sin()).clamp(-.3, .3),
                           (1.5 * err).clamp(-1., 1.)), -1)
        s.command.copy_(torch.where((active & (index < lengths))[:, None], cmd, 0.))
        obs = task.observe(s)
        history = (obs[:, None].repeat(1, task.spec.history_length, 1) if history is None
                   else append_history(history, obs))
        act = actor(history, task.actor_heightmap(s), task.actor_mask(s))
        if args.wheel_feedback:
            # Slow down before a turn. Stay with learned wheel control on straight obstacle sections.
            remaining = (lengths - index).clamp_min(0)
            following = routes[row, (index+1).clamp_max(routes.shape[1]-1)] - target
            corner = (following * diff).sum(1) < (.8 * following.norm(dim=1) * dist)
            braking = ((remaining == 1) | corner) & (dist < .65)
            steer = (err.abs() > .33) | braking | (remaining == 0)
            v = torch.where(braking, 1.25 * dist, .55).clamp_max(.65)
            v = v * torch.cos(err).clamp(0, 1).pow(4)
            w = (2.3 * err).clamp(-1.6, 1.6)
            wheels = (v[:, None] + .2813 * task.wheel_side * w[:, None]) / (.0704 * 10.)
            wheels.masked_fill_((remaining == 0)[:, None], 0.)
            act[:, 12:] = torch.where(steer[:, None], wheels, act[:, 12:])
        if k % 8 == 1:
            forecast = s
        forecast = model(forecast, act)
        contacts.hits.zero_()
        obs, _, term, trunc, _ = env.sim.step(act)
        nxt = env._state(obs["critic"], torch.cat((act, s.memory[:, :48]), -1), s)
        if k % 8 == 0:
            error = (task.body_linear_velocity(forecast) - task.body_linear_velocity(nxt)).square().mean(-1)
            errors.append(torch.stack((error.masked_fill(~active, 0.), active.float())))
        xy = nxt.context[:, 2:4]
        bad = term | (xy[:, 0].abs() > 7.) | (xy[:, 1].abs() > 3.) | (nxt.physical[:, 37] < .105)
        failed = bad | ~torch.isfinite(nxt.data).all(1)
        reached = (target - xy).norm(dim=1) < .12
        index += (active & ~failed & reached & (index < lengths)).long()
        still = (index == lengths) & (env.sim.sim.data.qvel[:, :6].abs().amax(1) < .06)
        stopped = torch.where(still, stopped + 1, 0)
        frames.append(torch.where(active[:, None], env.sim.sim.data.qpos, frames[-1]))
        traces.append(torch.stack((active, index, failed, stopped), -1))
        hits.append((contacts.hits > 0) & active[:, None, None])
        active &= ~(failed | trunc | (stopped >= 50))
        s = nxt
        if k % 100 == 0:
            print("STEP", k, "waypoints", index.tolist(), "active", active.tolist(), flush=True)
        if not active.any():
            break
        # MjLab requires a reset after termination. Never re-enable a finished trial.
        done = (term | trunc).nonzero().flatten()
        if done.numel():
            reset_obs = env.sim.reset(env_ids=done)[0]["critic"]
            reset = env._state(reset_obs, torch.zeros_like(s.memory))
            s.data[done] = reset.data[done]
            history[done] = task.observe(reset)[done, None]
    trace = torch.stack(traces)
    qs = torch.stack(frames)
    if not torch.isfinite(qs).all():
        raise RuntimeError("Nonfinite trajectory")
    durations = trace[:, :, 0].sum(0)
    ends = trace[durations-1, row]
    records = {}
    for i, key in enumerate(("full", *ROUTES)):
        records[key] = dict(steps=int(durations[i]), reached=int(ends[i, 1])-1,
                            required=int(lengths[i])-1, failed=bool(ends[i, 2]),
                            stable=int(ends[i, 3]) >= 50, final_xy=qs[-1, i, :2].tolist())
    info = dict(iteration=iteration, residual=residual, wheel_feedback=args.wheel_feedback,
                course_sha256=hashlib.sha256(args.xml.read_bytes()).hexdigest(),
                student_sha256=hashlib.sha256(args.student.read_bytes()).hexdigest(),
                seed=args.seed, diagnostics=records, surfaces=contacts.surfaces)
    if errors:
        total, count = torch.stack(errors).sum(0)
        info["velocity_rmse_at_8"] = (total / count.clamp_min(1)).sqrt().tolist()
    torch.save(dict(qs=qs.cpu(), trace=trace.cpu(), contacts=torch.stack(hits).cpu()),
               args.output / "trajectory.pt")
    mujoco.mj_saveModel(env.sim.sim.mj_model, str(args.output / "field.mjb"), None)
    (args.output / "field.json").write_text(json.dumps(info, indent=2, allow_nan=False))
    print(json.dumps(records))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--xml", type=Path, required=True)
    p.add_argument("--student", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--steps", type=int, default=9000)
    p.add_argument("--wheel-feedback", action="store_true", help="Assist braking and turning with wheel feedback")
    p.add_argument("--seed", type=int, default=202712)
    args = p.parse_args()
    if os.environ.get("CUDA_VISIBLE_DEVICES") not in ("1", "3") or not torch.cuda.is_available():
        p.error("Select one authorized CUDA device")
    args.output.mkdir(parents=True, exist_ok=False)
    env = Arena(args.xml, 9, args.seed)
    try:
        with torch.no_grad():
            rollout(env, args)
    finally:
        env.close()
