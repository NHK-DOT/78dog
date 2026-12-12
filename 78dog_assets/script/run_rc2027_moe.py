"""Run the xylsdog 347-input, eight-expert actor on the current CAD 78dog."""

# The inference network follows xylsdog's MIT-licensed implementation.
# Copyright (c) 2026 WUSI321. See ../../xylsdog/LICENSE.

import argparse
from collections import deque
from contextlib import ExitStack
import csv
import hashlib
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET

import mujoco
import numpy as np
import torch
from torch import nn

from motor_limits import limit_h55, limit_im6014
from rc_sensor_model import cached_ramp_robot
from run_rc_policy import CAD_FROM_POLICY, COURSE, ISOLATED, ContactTrace, rear_extent_x, joint_map

POLICY_DT = 0.02
LEG_DEFAULT = {"hip": 0.0, "thigh": 0.75, "calf": -1.50}
WHEEL_SCALE = 10.0
START_Z = 0.47

# All stations use the unmodified official field. The ramp approaches along -Y.
STATIONS = {
    "flat": ((-1.8, 0.0), (0.2, 0.0), 8.0),
    "ramp": ((-5.98, -0.08), (-5.98, -1.97), 10.0),
    **{
        key: (ISOLATED[key][0], ISOLATED[key][1][-1], 15.0)
        for key in ("bridge", "wall", "stones", "tires", "gantry")
    },
}


class ExpertEncoder(nn.Module):
    """Inference form of xylsdog's MIT-licensed MoEEncoder."""

    def __init__(self):
        super().__init__()
        self.experts_backbone = nn.Sequential(nn.Linear(347, 512), nn.ELU(), nn.Linear(512, 256), nn.ELU())
        self.experts_hidden = nn.Sequential(nn.Linear(256, 8 * 256), nn.ELU())
        self.experts_out = nn.Conv1d(8 * 256, 8 * 32, 1, groups=8)
        self.gating_network = nn.Sequential(
            nn.Linear(347, 512), nn.ELU(), nn.Linear(512, 256), nn.ELU(), nn.Linear(256, 8), nn.Softmax(dim=-1)
        )

    def forward(self, obs):
        weights = self.gating_network(obs)
        hidden = self.experts_hidden(self.experts_backbone(obs))
        latents = self.experts_out(hidden.unsqueeze(-1)).reshape(-1, 8, 32)
        return nn.functional.normalize((weights.unsqueeze(-1) * latents).sum(dim=1), dim=-1)


class StrictActor(nn.Module):
    def __init__(self, checkpoint):
        super().__init__()
        self.moe_encoder = ExpertEncoder()
        self.mlp = nn.Sequential(
            nn.Linear(379, 512), nn.ELU(), nn.Linear(512, 256), nn.ELU(),
            nn.Linear(256, 128), nn.ELU(), nn.Linear(128, 16),
        )
        weights = torch.load(checkpoint, map_location="cpu", weights_only=True)["actor_state_dict"]
        # Deterministic Gaussian mean uses the MLP output and no learned standard deviation.
        self.load_state_dict({k: v for k, v in weights.items() if k != "distribution.log_std_param"})
        self.eval()

    def forward(self, obs):
        return self.mlp(torch.cat((self.moe_encoder(obs), obs), dim=-1))


def training_joint_config(dog_xml):
    """Read joint order, axes and zero-pose anchors without compiling training meshes."""
    root = ET.parse(dog_xml).getroot()
    for name in ("asset", "actuator", "sensor"):
        node = root.find(name)
        if node is not None:
            root.remove(node)
    for body in root.findall(".//body"):
        for geom in body.findall("geom"):
            body.remove(geom)
    model = mujoco.MjModel.from_xml_string(ET.tostring(root, encoding="unicode"))
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    body = model.body("base_link").id
    rot_inv = data.xmat[body].reshape(3, 3).T
    ids = np.flatnonzero(model.jnt_type == mujoco.mjtJoint.mjJNT_HINGE)
    names = [model.joint(int(j)).name for j in ids]
    legs = [name for name in names if not name.endswith("_wheel_joint")]
    wheels = [name for name in names if name.endswith("_wheel_joint")]
    if (len(legs), len(wheels)) != (12, 4):
        raise ValueError("Expected 12 leg and four wheel joints in the training robot")
    return {
        "leg_12_order": legs,
        "wheel_4_order": wheels,
        "joint_axes_in_base_frame": dict(zip(names, data.xaxis[ids] @ rot_inv.T)),
        "joint_anchors_in_base_frame": dict(zip(names, (data.xanchor[ids] - data.xpos[body]) @ rot_inv.T)),
    }


class TerrainScan:
    """Yaw-aligned ground and ceiling grids in the training observation order."""

    def __init__(self):
        self.model = mujoco.MjModel.from_xml_path(str(COURSE))
        self.data = mujoco.MjData(self.model)
        mujoco.mj_forward(self.model, self.data)
        collision = (self.model.geom_contype | self.model.geom_conaffinity) != 0
        beams = np.array([
            self.model.geom(i).name.startswith("limit_frame_beam") for i in range(self.model.ngeom)
        ])
        self.model.geom_group[:] = np.where(beams, 1, np.where(collision, 0, 2))
        self.grids = (
            self.grid(np.linspace(-0.80, 0.80, 21), np.linspace(-0.50, 0.46, 13)),
            self.grid(np.linspace(-0.25, 0.95, 7), np.linspace(-0.20, 0.20, 3)),
        )
        self.masks = np.eye(6, dtype=np.uint8)[:2]

    @staticmethod
    def grid(x, y):
        return np.column_stack([coord.ravel() for coord in np.meshgrid(x, y)])

    def sample(self, xyz, yaw):
        c, s = math.cos(yaw), math.sin(yaw)
        rotation = np.array(((c, s), (-s, c)))
        scans = []
        for grid, mask, dz, direction, reach, lower in zip(
            self.grids, self.masks, (0.0, -0.25), (-1.0, 1.0), (5.0, 1.5), (-1.0, -0.35)
        ):
            origins = np.column_stack((grid @ rotation + xyz[:2], np.full(len(grid), xyz[2] + dz)))
            ray = np.array((0.0, 0.0, direction))
            distance = np.fromiter(
                (mujoco.mj_ray(self.model, self.data, origin, ray, mask, True, -1, None)
                 for origin in origins), dtype=float, count=len(grid),
            )
            valid = (distance >= 0) & (distance <= reach)
            scans.append(np.clip(np.where(valid, distance + dz, 1.0), lower, 1.0))
        return scans


def run(robot, scan, args, actor, checkpoint, checkpoint_sha, station, config):
    model, data = robot.model, robot.data
    dt = model.opt.timestep
    substeps = round(POLICY_DT / dt)
    if not np.isclose(POLICY_DT, substeps * dt):
        raise ValueError("The policy period must be an integer number of MuJoCo steps")
    names = config["leg_12_order"] + config["wheel_4_order"]
    pos, dof, signs = joint_map(model, config)
    joint_ids = model.dof_jntid[dof]
    mujoco.mj_resetData(model, data)
    mujoco.mj_forward(model, data)
    cad_anchors = (data.xanchor[joint_ids] - data.xpos[robot.chassis]) @ CAD_FROM_POLICY
    train_anchors = np.array([config["joint_anchors_in_base_frame"][name] for name in names])
    anchor_error = np.linalg.norm(cad_anchors - train_anchors, axis=1)

    default_leg = np.array([LEG_DEFAULT[n.split("_")[1]] for n in names[:12]])
    leg_scale = np.array([0.4 if "_hip_" in name else 0.5 for name in names[:12]])
    start, goal, horizon = STATIONS[station]
    start, goal = np.asarray(start), np.asarray(goal)
    distance = np.linalg.norm(goal - start)
    forward = (goal - start) / distance
    left = np.array((-forward[1], forward[0]))
    heading = math.atan2(forward[1], forward[0])
    half = (heading - math.pi / 2) / 2
    data.qpos[:7] = (*start, START_Z, math.cos(half), 0, 0, math.sin(half))
    data.qpos[pos[:12]] = signs[:12] * default_leg
    mujoco.mj_forward(model, data)
    initial_wheel_clearance = robot.wheel_clearance()
    collision_geoms = np.flatnonzero((model.geom_bodyid != 0) & ((model.geom_contype | model.geom_conaffinity) != 0))
    wheel_bodies = set(robot.wheel_bodies)
    top = model.geom("platform_09").id

    previous_action = np.zeros(16, dtype=np.float32)
    previous_delayed = previous_action.copy()
    delayed_actions = deque(previous_action.copy() for _ in range(args.delay_ticks))
    alpha = 1.0 - np.exp(-2.0 * np.pi * POLICY_DT * np.repeat((5.0, 15.0), (12, 4)))
    pose_columns = ["base_x_m", "base_y_m", "base_z_m", "base_qw", "base_qx", "base_qy", "base_qz"]
    pose_columns += [model.joint(j).name + "_rad" for j in range(model.njnt)
                     if model.jnt_type[j] == mujoco.mjtJoint.mjJNT_HINGE]
    trace_names = [model.joint(int(j)).name for j in joint_ids]
    signals = ("torque_request_Nm", "torque_Nm", "speed_rad_s", "speed_rpm", "power_W")
    result = args.output / f"{checkpoint.stem}_{station}"
    result.mkdir()
    peak_top = 0
    top_samples = 0
    consecutive_top = 0
    longest_top = 0
    status = "timeout"
    deadline = args.seconds or horizon
    with ExitStack() as files:
        def writer(filename):
            return csv.writer(files.enter_context((result / filename).open("x", encoding="utf-8", newline="")))

        pose, shaft, policy = (writer(file) for file in ("trajectory.csv", "shafts.csv", "policy.csv"))
        contact_file = files.enter_context((result / "contacts.csv").open("x", encoding="utf-8", newline=""))
        contacts = ContactTrace(contact_file, robot)
        pose.writerow(["time_s", *pose_columns, "tilt_deg", "roll_deg", "pitch_deg", "progress_m", "cross_track_m", "status"])
        shaft.writerow(["time_s", *(f"{n}.{unit}" for n in trace_names for unit in signals)])
        policy.writerow(["time_s", "cmd_vx_m_s", "cmd_vy_m_s", "cmd_wz_rad_s",
                         *(f"{n}.raw_action" for n in names),
                         *(f"{n}.target_{'rad' if i < 12 else 'rad_s'}" for i, n in enumerate(names))])
        for tick in range(round(deadline / POLICY_DT) + 1):
            mujoco.mj_kinematics(model, data)
            rot = data.xmat[robot.chassis].reshape(3, 3) @ CAD_FROM_POLICY
            yaw = math.atan2(rot[1, 0], rot[0, 0])
            tilt = math.degrees(math.acos(np.clip(rot[2, 2], -1.0, 1.0)))
            roll = math.degrees(math.atan2(rot[2, 1], rot[2, 2]))
            pitch = math.degrees(math.asin(np.clip(-rot[2, 0], -1.0, 1.0)))
            offset = data.qpos[:2] - start
            along, cross = offset @ forward, offset @ left
            if not np.isfinite(data.qpos).all() or not np.isfinite(data.qvel).all() or np.any(data.warning.number):
                status = "numerical_error"
            elif tilt > 65.0:
                status = "tilt_65deg"
            elif abs(cross) > 0.52:
                status = "left_corridor"
            elif abs(data.qpos[0]) > 7 or abs(data.qpos[1]) > 3:
                status = "left_field"
            elif station == "flat" and along >= distance:
                status = "flat_2m"
            elif station == "ramp" and longest_top * dt >= POLICY_DT and along >= distance - 0.10:
                status = "ramp_4wheel_top"
            elif station == "ramp" and along >= distance + 0.40:
                status = "past_ramp_platform"
            elif station in ISOLATED and rear_extent_x(model, data, collision_geoms) > ISOLATED[station][2]:
                status = "exit_plane_crossed"
            elif tick * POLICY_DT >= deadline:
                status = "timeout"
            else:
                status = "running"
            pose.writerow(np.round(np.r_[data.time, data.qpos, tilt, roll, pitch, along, cross], 9).tolist() + [status])
            if status != "running":
                break

            cmd = (args.speed, np.clip(-cross, -0.5, 0.5),
                   np.clip(-1.4 * math.remainder(yaw - heading, 2 * math.pi) - 0.9 * cross, -1.0, 1.0))
            height, ceiling = scan.sample(data.qpos[:3], yaw)
            q = signs[:12] * data.qpos[pos[:12]]
            vel = signs * data.qvel[dof]
            obs = np.concatenate((
                0.25 * (CAD_FROM_POLICY.T @ data.qvel[3:6]), -rot[2], cmd, q - default_leg,
                0.05 * vel, previous_action, height, ceiling,
            )).astype(np.float32)
            with torch.inference_mode():
                raw = actor(torch.from_numpy(obs[None, :])).numpy()[0]
            if not np.isfinite(raw).all():
                raise RuntimeError(f"Non-finite actor output at {data.time:.3f}s")
            previous_action = raw
            delayed_actions.append(raw)
            delayed = delayed_actions.popleft()
            filtered = alpha * delayed + (1.0 - alpha) * previous_delayed
            previous_delayed = delayed
            target_q = default_leg + leg_scale * filtered[:12]
            target_wheel = WHEEL_SCALE * filtered[12:]
            policy.writerow(np.round(np.r_[data.time, cmd, raw, target_q, target_wheel], 9))
            for _ in range(substeps):
                vel = data.qvel[dof]
                requested = np.r_[90.0 * (signs[:12] * target_q - data.qpos[pos[:12]]) - 3.2 * vel[:12],
                                  1.8 * (signs[12:] * target_wheel - vel[12:])]
                applied = np.r_[limit_im6014(requested[:12], vel[:12]), limit_h55(requested[12:], vel[12:])]
                data.qfrc_applied[dof] = applied
                values = np.stack((requested, applied, vel, vel * (30 / np.pi), applied * vel), axis=1)
                shaft.writerow(np.round(np.r_[data.time, values.ravel()], 9))
                mujoco.mj_step(model, data)
                contacts.record(data.time - dt)
                if station == "ramp":
                    loaded_wheels = set()
                    for contact_id, contact in enumerate(data.contact):
                        if top not in contact.geom or contact.efc_address < 0 or abs(contact.frame[2]) < 0.95:
                            continue
                        body = next((int(model.geom_bodyid[g]) for g in contact.geom if g != top), None)
                        if body in wheel_bodies and abs(contact.pos[2] - 0.36) <= 0.006:
                            mujoco.mj_contactForce(model, data, contact_id, contacts.force)
                            if contacts.force[0] > 0:
                                loaded_wheels.add(body)
                    peak_top = max(peak_top, len(loaded_wheels))
                    four_wheels = len(loaded_wheels) == 4
                    top_samples += four_wheels
                    consecutive_top = consecutive_top + 1 if four_wheels else 0
                    longest_top = max(longest_top, consecutive_top)

    outcome = {
        "policy_type": type(actor).__name__,
        "checkpoint": checkpoint.name,
        "checkpoint_sha256": checkpoint_sha,
        "station": station,
        "status": status,
        "time_s": round(data.time, 6),
        "progress_m": float(along),
        "cross_track_m": float(cross),
        "tilt_deg": tilt,
        "forward_command_m_s": args.speed,
        "policy_period_s": POLICY_DT,
        "physics_step_s": dt,
        "action_delay_ticks": args.delay_ticks,
        "training_order": names,
        "cad_names": trace_names,
        "axis_signs": signs.tolist(),
        "zero_anchor_delta_m": anchor_error.tolist(),
        "initial_wheel_clearance_m": initial_wheel_clearance,
        "max_wheels_on_ramp_top": peak_top if station == "ramp" else None,
        "four_wheel_ramp_top_samples": top_samples if station == "ramp" else None,
        "longest_four_wheel_ramp_support_s": longest_top * dt if station == "ramp" else None,
        "mass_kg": float(model.body_mass.sum()),
        "mujoco_version": mujoco.__version__,
        "torch_version": torch.__version__,
    }
    (result / "run.json").write_text(json.dumps(outcome, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{result.name}: {status} at {data.time:.2f}s, {along:.3f}m forward, {tilt:.1f}deg tilt", flush=True)


def main(actor_type=StrictActor):
    parser = argparse.ArgumentParser(description=actor_type.__doc__ or __doc__)
    parser.add_argument("--upstream", type=Path, default=Path(__file__).resolve().parents[2] / "xylsdog")
    parser.add_argument("--checkpoint", type=Path, nargs="+", required=True)
    parser.add_argument("--station", choices=tuple(STATIONS), nargs="+", required=True)
    parser.add_argument("--output", type=Path, required=True, help="New directory for run data")
    parser.add_argument("--speed", type=float, default=0.40, help="Forward reference in m/s")
    parser.add_argument("--delay-ticks", type=int, choices=(0, 1, 2, 3), default=2)
    parser.add_argument("--seconds", type=float, help="Override the station's timeout")
    args = parser.parse_args()
    if not math.isfinite(args.speed) or args.speed <= 0:
        parser.error("--speed must be positive and finite")
    if args.seconds is not None and (not math.isfinite(args.seconds) or args.seconds < POLICY_DT):
        parser.error("--seconds must be finite and at least one policy tick")
    if len({p.stem for p in args.checkpoint}) != len(args.checkpoint):
        parser.error("Checkpoint filenames must be distinct")
    if len(set(args.station)) != len(args.station):
        parser.error("Specify each station only once")
    torch.set_num_threads(1)
    robot = cached_ramp_robot()
    scan = TerrainScan()
    config = training_joint_config(args.upstream / "dog/dog.xml")
    args.output.mkdir(parents=True)
    for path in args.checkpoint:
        checkpoint_sha = hashlib.sha256(path.read_bytes()).hexdigest()
        for station in args.station:
            actor = actor_type(path)
            run(robot, scan, args, actor, path, checkpoint_sha, station, config)


if __name__ == "__main__":
    main()
