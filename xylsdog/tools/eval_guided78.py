"""Independent CUDA rollouts. This checks training lanes, not the full RC2027 course."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agents.dog78 import ContactModel, GUIDED_SPEC, read_checkpoint
from agents.env78 import Dog78Env
from agents.guided78 import GuidedTask
from agents.moe78 import StrictActor
from agents.supermimic import SuperMimicConfig, append_history, make_actor
from mjlab.envs import ManagerBasedRlEnv
from robot.config.env_cfgs import flat_env_cfg, rc2027_strict_env_cfg
from robot.mdp.rc2027_strict import _per_env_goal_distance
from robot.terrains.rc2027_strict_course import RC2027_STRICT_VARIANTS


class Trial(Dog78Env):
    def __init__(self, course, level, speed, seed):
        self.course, self.level, self.device = course, level, "cuda:0"
        self.task = GuidedTask(self.device)
        self.num_envs = 5 if course == "rc2027" else 1
        cfg = rc2027_strict_env_cfg(play=True)
        if course == "flat":
            flat = flat_env_cfg(play=True)
            flat.scene.sensors += tuple(s for s in cfg.scene.sensors if s.name == "self_collision")
            flat.rewards["self_collision"] = cfg.rewards["self_collision"]
            cfg = flat
        self.strict_rewards = False
        cfg.auto_reset = False
        cfg.episode_length_s = 26.
        cfg.scene.num_envs = cfg.scene.terrain.num_envs = self.num_envs
        cfg.observations.pop("actor")
        cfg.seed = seed
        cfg.events = {k: v for k, v in cfg.events.items() if k in ("reset_base", "reset_scene", "reset_joints")}
        for key in ("pose_range", "velocity_range"):
            base = cfg.events["reset_base"].params
            base[key] = {name: (0., 0.) for name in base[key]}
        if "reset_joints" in cfg.events:
            cfg.events["reset_joints"].params.update(position_range=(0., 0.), velocity_range=(0., 0.))
        for term in cfg.actions.values():
            term.min_delay = term.max_delay = 2
        twist = cfg.commands["twist"]
        twist.ranges.lin_vel_x = (speed, speed)
        twist.ranges.lin_vel_y = twist.ranges.ang_vel_z = (0., 0.)
        twist.resampling_time_range = (30., 30.)
        if course == "flat":
            twist.rel_standing_envs = twist.rel_heading_envs = 0.
            twist.heading_command = False
        else:
            cfg.scene.terrain.terrain_generator.seed = 42
        self.sim = ManagerBasedRlEnv(cfg=cfg, device=self.device)
        self.terms = [self.sim.action_manager.get_term(k) for k in cfg.actions]
        self.version = torch.zeros(self.num_envs, dtype=torch.long, device=self.device)
        self.current = None
        if course == "rc2027":
            t = self.sim.scene.terrain
            t.terrain_levels.fill_(level)
            t.terrain_types.copy_(torch.arange(self.num_envs, device=self.device))
            t.env_origins.copy_(t.terrain_origins[level, :self.num_envs])
        self.sim.seed(seed)


@torch.no_grad()
def evaluate(env, args):
    device, task = env.device, env.task
    checkpoint = args.student or args.teacher
    model = None
    if args.student:
        data = read_checkpoint(checkpoint)
        if data["format"] != GUIDED_SPEC.model_id:
            raise ValueError("Expected a guided SuperMimic checkpoint")
        config = SuperMimicConfig(**data["config"])
        actor = make_actor(task.spec, config, task.observation_term_dims)
        actor.load_state_dict(data["actor"], strict=True)
        model = ContactModel(task, config.wm_hidden).to(device).eval()
        model.load_state_dict(data["world_model"], strict=True)
    else:
        actor = StrictActor(checkpoint)
    actor.to(device).eval()
    s = env.reset()
    assert torch.allclose(s.command[:, 0], torch.full_like(s.command[:, 0], args.speed), atol=.001)
    assert (s.context[:, :2] == 2).all() and s.context[:, 2].abs().max() < .04
    if env.course == "rc2027":
        assert (s.context[:, -1] == args.level).all()
        goals = _per_env_goal_distance(env.sim)
        tracks = RC2027_STRICT_VARIANTS
    else:
        goals = s.command.new_tensor([2.])
        tracks = ("flat",)
    history = task.observe(s)[:, None].repeat(1, task.spec.history_length, 1)
    active = torch.ones(env.num_envs, dtype=torch.bool, device=device)
    frames = [env.sim.sim.data.qpos.clone()]
    origin = env.sim.scene.env_origins.clone()
    results = [None] * env.num_envs
    peak = s.context[:, 2].clone()
    errors = []
    for k in range(1, 1301):
        if args.student:
            act = actor(history, task.actor_heightmap(s), task.actor_mask(s))
        else:
            act = actor(torch.cat((task.observe(s), task.actor_heightmap(s)), -1))
        if not torch.isfinite(act).all():
            raise ValueError("Nonfinite policy output")
        if model is not None:
            if k % 8 == 1:
                forecast = s
            forecast = model(forecast, act)
        obs, _, term, trunc, _ = env.sim.step(act)
        done = (term | trunc).clone()
        memory = torch.cat((act, s.memory[:, :48]), -1)
        nxt = env._state(obs["critic"], memory, s)
        x = nxt.context[:, 2]
        if env.course == "flat":
            done |= x >= goals
        if model is not None and k % 8 == 0:
            valid = active & ~done
            error = (task.body_linear_velocity(forecast) - task.body_linear_velocity(nxt)).square().mean(-1)
            errors.append(torch.stack((error.masked_fill(~valid, 0.).sum(), valid.sum())))
        frame = torch.where(active[:, None], env.sim.sim.data.qpos, frames[-1])
        frames.append(frame)
        peak = torch.where(active, torch.maximum(peak, x), peak)
        tm = env.sim.termination_manager
        for i in (active & (done | (k == 1300))).nonzero().flatten().tolist():
            flags = [name for name in tm.active_terms if bool(tm.get_term(name)[i])]
            bad = [name for name in flags if name not in ("goal_reached", "time_out")]
            passed = not bad and ("goal_reached" in flags or (env.course == "flat" and bool(x[i] >= goals[i])))
            reason = bad[0] if bad else ("goal_reached" if passed else "time_out")
            results[i] = dict(track=tracks[i], steps=k, seconds=k / 50., best=float(peak[i]),
                              end=float(x[i]), target=float(goals[i]), reason=reason, passed=passed)
        active &= ~done
        if not active.any() or k == 1300:
            break
        if done.any():
            ids = done.nonzero().flatten()
            reset = env.sim.reset(env_ids=ids)[0]["critic"]
            fresh = env._state(reset, torch.zeros_like(memory))
            nxt.data[ids] = fresh.data[ids]
        s = nxt
        history = append_history(history, task.observe(s))
    info = dict(kind="student" if args.student else "teacher",
                iteration=data["iteration"] if args.student else None,
                checkpoint_sha256=hashlib.sha256(checkpoint.read_bytes()).hexdigest(),
                level=env.level, speed=args.speed, seed=args.seed, delay=2, tracks=results,
                passed=sum(t["passed"] for t in results))
    if errors:
        total, count = torch.stack(errors).sum(0)
        if count > 0:
            info["velocity_rmse_at_8"] = float((total / count).sqrt())
    states = torch.stack(frames)
    assert torch.isfinite(states).all()
    torch.save(dict(qs=states.cpu(), origin=origin.cpu()), args.output.with_suffix(".pt"))
    import mujoco
    mujoco.mj_saveModel(env.sim.sim.mj_model, str(args.output.with_suffix(".mjb")), None)
    args.output.with_suffix(".json").write_text(json.dumps(info, indent=2, allow_nan=False))
    print(json.dumps(info), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--student", type=Path)
    group.add_argument("--teacher", type=Path)
    parser.add_argument("--course", choices=("flat", "rc2027"), default="rc2027")
    parser.add_argument("--level", type=int, default=0)
    parser.add_argument("--speed", type=float, default=.4)
    parser.add_argument("--seed", type=int, default=202712)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if any(args.output.with_suffix(ext).exists() for ext in (".pt", ".json", ".mjb")):
        parser.error("Use a new output prefix")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    env = Trial(args.course, args.level, args.speed, args.seed)
    try:
        evaluate(env, args)
    finally:
        env.close()
