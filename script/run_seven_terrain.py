"""Collect, train and evaluate the 78dog SuperMimic policy on the seven RC obstacles."""

import argparse
import csv
from pathlib import Path

import numpy as np
import torch

from agents.supermimic import Critic, TaskState, append_history
from run_wheel_mimic import RollingActor, fit, tensor
from seven_terrain_task import FieldRobot, LEG_RANGE, NAMES, ROUTES, TERRAIN_TERMS, TOPS, TerrainTask
from wheel_mimic_task import LEG_SCALE, WheelTask


def policy_state(robot, task, previous, cmd, name, history):
    physical, act, command = (tensor(v)[None] for v in (robot.physical(), previous, cmd))
    context = torch.zeros(1, task.spec.context_dim)
    if task.spec.context_dim:
        context[0, NAMES.index(name)] = 1
    state = TaskState(physical, act, command, context)
    frame = task.observe(state)
    history = frame[:, None].repeat(1, 10, 1) if history is None else append_history(history, frame)
    return state, history


def exploration_target(robot, name, cmd, phase, lift):
    action = robot.guide(cmd)
    # Explore a diagonal lift and forward sweep as well as rolling. For the
    # low gantry, retract all legs to lower the body before the entrance.
    active = min(1., robot.data.time / 0.4)
    if name == "gantry":
        height = np.full(4, 0.115 * active)
        travel = np.zeros(4)
    else:
        angle = 2*np.pi*(robot.data.time / 0.60 + phase + np.array([0.,0.5,0.5,0.]))
        height = active * lift * np.maximum(0., np.sin(angle))
        travel = -active * lift * 0.55 * np.cos(angle)
    offset = np.column_stack((np.zeros(4), travel, height))
    action[robot.leg_index] = np.einsum("ijk,ik->ij", robot.inverse_jac, offset) / LEG_RANGE
    return np.clip(action, -1, 1)


def collect(robot, path, seed, episodes):
    random = np.random.default_rng(seed)
    task = TerrainTask(robot.ground_grid("limit_frame_beam"), robot.beams)
    states, targets, histories, actions, labels, counts = [], [], [], [], [], {}
    for name in NAMES:
        start = len(actions)
        for episode in range(episodes):
            robot.begin(name, random.uniform(-0.07, 0.07), random.uniform(-0.10, 0.10))
            speed = random.uniform(0.3, 0.8)
            lift = 0. if episode % 4 == 0 else random.uniform(0.025, 0.095)
            phase = random.uniform()
            history, previous = None, np.zeros(16)
            for step in range(400):
                p = robot.physical()
                cmd, _, cross = robot.navigation(p, speed)
                state, history = policy_state(robot, task, previous, cmd, name, history)
                label = exploration_target(robot, name, cmd, phase, lift)
                if step % 5 == 0:
                    noise = random.normal(0, 0.06, 16)
                action = np.clip(label + noise, -1, 1)
                robot.motor_step(action, leg_scale=LEG_RANGE)
                after = robot.physical()
                if not np.isfinite(after).all() or np.any(robot.data.warning.number):
                    raise RuntimeError(f"Simulation instability collecting {name}")
                states.append(state.data[0]); histories.append(history[0])
                targets.append(after); actions.append(action); labels.append(label)
                previous = action
                if after[12] > -0.65 or cross > 0.68 or robot.exit_crossed():
                    break
        counts[name] = len(actions)-start
        print(f"{name}: {episodes} episodes, {counts[name]} transitions", flush=True)
    save_atomic(dict(current=torch.stack(states), widths=state.widths, next=tensor(targets),
                     history=torch.stack(histories), action=tensor(actions), label=tensor(labels),
                     counts=counts, grid=task.grid, beams=task.beams, episodes=episodes, seed=seed), path)


def save_atomic(payload, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".partial.pt")
    torch.save(payload, tmp)
    tmp.replace(path)


class PenaltyCritic(Critic):
    """All instantaneous rewards are nonpositive. Bound extrapolated bootstraps."""

    def forward(self, features):
        return -torch.nn.functional.softplus(super().forward(features)).clamp_max(100.)


def train(dataset, output, device, seed, fit_steps, imagined_steps):
    data = torch.load(dataset, map_location=device, weights_only=True)
    task = TerrainTask(data["grid"], data["beams"])
    state = TaskState.from_flat(data["current"], data["widths"])
    target = TaskState(data["next"], data["action"], state.command, state.context)
    actor = RollingActor(task.spec, TERRAIN_TERMS).to(device)
    actor.residual_scale[:12] = 1.
    actor.residual_scale[12:] = 0.24
    counts = [data["counts"][name] for name in NAMES]
    lengths = torch.tensor(counts, device=device)
    starts = lengths.cumsum(0) - lengths
    assert torch.equal(state.context.sum(0).long(), lengths) and sum(counts) == len(data["action"])

    def sample(n):
        group = torch.randint(len(counts), (n,), device=device)
        return starts[group] + (torch.rand(n, device=device) * lengths[group]).long()

    print("training on", device, torch.cuda.get_device_name() if device == "cuda" else "", flush=True)
    temp = output.with_suffix(".partial.pt")
    fit(task, actor, temp, seed, (state, target, data["history"], data["action"], data["label"]),
        sampler=sample, fit_steps=fit_steps, imagined_steps=imagined_steps, critic_type=PenaltyCritic,
        metadata=dict(terrain_counts=data["counts"], terrain_order=NAMES, fit_steps=fit_steps,
                      imagined_steps=imagined_steps, episodes_per_terrain=data["episodes"],
                      device=device, collection_seed=data["seed"], leg_scale=LEG_RANGE))
    temp.replace(output)


class Evidence:
    def __init__(self, robot, name):
        self.robot, self.name = robot, name
        self.supports, self.top_faces = set(), set()
        self.max_bad = 0
        self.crossings = set()
        self.last_centers = robot.data.geom_xpos[robot.wheel_geoms].copy()

    def record(self):
        r, name = self.robot, self.name
        centers = r.data.geom_xpos[r.wheel_geoms]
        bounds = {"stones": (2.825,6.325), "bridge": (-3.5,-0.5), "tires": (-2.95,-0.75)}
        lo, hi = bounds.get(name, (-np.inf, np.inf))
        interior = bool(np.all((centers[:,0] > lo) & (centers[:,0] < hi)))
        if name == "pit":
            interior = bool(np.all((centers[:,0] < -4.38) & (centers[:,1] > 0.38)))
        bad = set()
        for wheel, field, pos, nz in r.wheel_contacts():
            x, y, z = pos
            if field in ("ground", "arena"):
                outside = (name in ("stones", "bridge") or
                           name == "ravine" and -5.58 < x < -5.22 and -2.37 < y < -1.57 or
                           name == "tires" and not (-2.95 <= x <= -0.75 and -2.38 <= y <= -1.28) or
                           name == "pit" and not ((-6.38 <= x <= -4.38 and 1.38 <= y <= 2.38)
                                                  or (-6.38 <= x <= -5.38 and 0.38 <= y <= 1.38)))
                if interior and outside:
                    bad.add(wheel)
                continue
            family = field.split("_")[0] if field.startswith(("wood_", "gravel_")) else field
            if not field and -2.95 <= x <= -0.75 and -2.38 <= y <= -1.28:
                family = "tires"
            if family and nz > 0.5:
                self.supports.add(family)
            top = 0.1 if field.startswith("stepping_stones_") else TOPS.get(field)
            if top is not None and nz > 0.95 and abs(z-top) <= 0.005:
                self.top_faces.add(field)
        self.max_bad = max(self.max_bad, len(bad))
        for plane in {"gantry": (0.58,1.0,1.42), "wall": (1.2,)}.get(name, ()):
            for wheel, (x,y,z) in enumerate(centers):
                if self.last_centers[wheel,0] < plane <= x:
                    inside = (abs(y+1.92)<0.4 and z<0.29 if name == "gantry"
                              else abs(y-2)<0.4 and z >= 0.3)
                    if inside:
                        self.crossings.add((wheel,plane))
        self.last_centers = centers.copy()

    def passed(self, exited):
        sufficient = {
            "stones": len([s for s in self.top_faces if s.startswith("stepping_stones_")]) == 6
                      and {"platform_02","platform_03"} <= self.top_faces,
            "bridge": "platform_04" in self.top_faces,
            "ravine": {"platform_08","platform_09","stairs_07_00","stairs_07_01"} <= self.top_faces
                      and "ramp_10" in self.supports,
            "tires": "tires" in self.supports,
            "pit": {"wood","gravel"} <= self.supports,
            "wall": len(self.crossings) == 4,
            "gantry": len(self.crossings) == 12,
        }
        return int(exited and self.max_bad < 2 and sufficient[self.name])


@torch.no_grad()
def trial(robot, task, actor, name, offset, angle, seconds, baseline):
    robot.begin(name, offset, angle)
    evidence = Evidence(robot, name)
    history, previous = None, np.zeros(16)
    maximum, lateral = 0., 0.
    reason = "timeout"
    for _ in range(round(seconds / 0.02)):
        p = robot.physical()
        cmd, _, _ = robot.navigation(p, 0.38 if name == "stones" else 0.55)
        state, history = policy_state(robot, task, previous, cmd, name, history)
        action = actor(history, task.actor_heightmap(state), task.actor_mask(state))[0].numpy()
        robot.motor_step(action, leg_scale=LEG_SCALE if baseline else LEG_RANGE, contact_callback=evidence.record)
        after = robot.physical()
        if not np.isfinite(after).all() or np.any(robot.data.warning.number):
            raise RuntimeError(f"Simulation instability evaluating {name}")
        previous = np.clip(action, -1, 1)
        _, progress, cross = robot.navigation(after, 0.55)
        maximum, lateral = max(maximum, progress), max(lateral, cross)
        if after[12] > -0.65:
            reason = "tilted"
        elif cross > 0.68 or abs(after[0]) > 7 or abs(after[1]) > 3:
            reason = "off_route"
        elif robot.exit_crossed():
            reason = "exit"
        else:
            continue
        break
    return dict(terrain=name, policy="rolling" if baseline else "seven_terrain",
                offset_m=offset, yaw_rad=angle, stop=reason, seconds=round(robot.data.time,3),
                progress_m=round(maximum,4), max_lateral_m=round(lateral,4),
                passed_contact_check=evidence.passed(reason == "exit"),
                max_forbidden_floor_wheels=evidence.max_bad, wheel_plane_crossings=len(evidence.crossings),
                supports="|".join(sorted(evidence.supports)), top_faces="|".join(sorted(evidence.top_faces)))


def evaluate(robot, checkpoint, baseline_path, csv_path, seconds):
    new_task = TerrainTask(robot.ground_grid("limit_frame_beam"), robot.beams)
    old_task = WheelTask(robot.ground_grid())
    policies = []
    for task, path, baseline in ((new_task, checkpoint, False), (old_task, baseline_path, True)):
        data = torch.load(path, map_location="cpu", weights_only=True)
        if data["task"] != task.spec.semantic_id:
            raise ValueError(f"Wrong checkpoint for {task.spec.semantic_id}")
        actor = RollingActor(task.spec) if baseline else RollingActor(task.spec, TERRAIN_TERMS)
        actor.load_state_dict(data["actor"])
        policies.append((task, actor.eval(), baseline))
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", newline="") as stream:
        writer = None
        for name in NAMES:
            for offset, angle in ((0.,0.), (-0.045,0.07), (0.045,-0.07)):
                for task, actor, baseline in policies:
                    row = trial(robot, task, actor, name, offset, angle, seconds, baseline)
                    if writer is None:
                        writer = csv.DictWriter(stream, fieldnames=row, lineterminator="\n"); writer.writeheader()
                    writer.writerow(row); stream.flush()
                    print(name, offset, row["policy"], row["stop"], row["progress_m"], row["passed_contact_check"], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("collect","train","evaluate"))
    parser.add_argument("--dataset", type=Path, default=Path("/tmp/78dog_seven_terrain_data.pt"))
    parser.add_argument("--checkpoint", type=Path, default=Path("model/policies/78dog_seven_terrain_supermimic.pt"))
    parser.add_argument("--baseline", type=Path, default=Path("model/policies/78dog_rolling_supermimic.pt"))
    parser.add_argument("--csv", type=Path)
    parser.add_argument("--seed", type=int, default=73)
    parser.add_argument("--episodes", type=int, default=16)
    parser.add_argument("--fit-steps", type=int, default=2200)
    parser.add_argument("--imagined-steps", type=int, default=650)
    parser.add_argument("--seconds", type=float, default=15.)
    parser.add_argument("--device", choices=("cpu","cuda"), default="cuda")
    args = parser.parse_args()
    torch.manual_seed(args.seed); torch.set_num_threads(2)
    if args.operation == "collect":
        collect(FieldRobot(), args.dataset, args.seed, args.episodes)
    elif args.operation == "train":
        train(args.dataset, args.checkpoint, args.device, args.seed, args.fit_steps, args.imagined_steps)
    elif args.csv:
        evaluate(FieldRobot(), args.checkpoint, args.baseline, args.csv, args.seconds)
    else:
        parser.error("evaluate requires --csv")


if __name__ == "__main__":
    main()
