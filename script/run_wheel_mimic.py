"""Train or evaluate the small CPU SuperMimic rolling experiment."""

import argparse
import csv
from pathlib import Path
import threading
import time
from types import SimpleNamespace

import mujoco
import numpy as np
import torch
from torch.nn import functional as F

from agents.supermimic import Critic, ProofTeacherActor, TaskState, WorldModel, append_history
from agents.supermimic.imagine import Imagination
from run_rc_course import Route
from wheel_mimic_task import CONTROL_DT, TERMS, RollingRobot, WheelTask


CONFIG = SimpleNamespace(prop_latent_dim=32, height_latent_dim=32, prop_encoder_hidden=(128, 64),
                         height_encoder_hidden=(64, 32), actor_hidden=(128, 64),
                         horizon=8, gamma=0.99, lam=0.95, compile_imagination=False)


class RollingActor(ProofTeacherActor):
    """Command feedforward fitted from data with bounded learned corrections."""

    def __init__(self, spec, terms=TERMS):
        super().__init__(spec, CONFIG, terms)
        self.register_buffer("command_gain", torch.zeros(3, 16))
        self.register_buffer("residual_scale", torch.tensor([0.12] * 12 + [0.075] * 4))

    def forward(self, history, heightmap, mask):
        command = history[:, -1, 6:9]
        correction = super().forward(history, heightmap, mask).tanh() * self.residual_scale
        return (command @ self.command_gain + correction).clamp(-1, 1)


def tensor(array):
    return torch.as_tensor(np.asarray(array), dtype=torch.float32)


def state_of(physical, previous, command):
    return TaskState(physical, previous, command, command[:, :0])


def observe(robot, task, previous, command, history):
    state = state_of(tensor(robot.physical())[None], tensor(previous)[None], tensor(command)[None])
    frame = task.observe(state)
    history = (frame[:, None].repeat(1, 10, 1) if history is None
               else append_history(history, frame))
    return state, history


def collect(robot, task, seed, episodes):
    random = np.random.default_rng(seed)
    states, histories, actions, labels, next_states = [], [], [], [], []
    for episode in range(episodes):
        course = ("flat", "rough", "ramp")[episode % 3]
        robot.restart(course, random.uniform(-0.06, 0.06), random.uniform(-0.12, 0.12))
        history, previous = None, np.zeros(16)
        route = Route("ramp")
        for i in range(310):
            if course == "ramp":
                p = robot.physical()
                command = route.target(p[:2], p[3], robot.data.time)[:3]
            elif i % 65 == 0:
                command = np.array([random.uniform(0.22, 0.82), 0.,
                                    random.uniform(-0.42, 0.42)])
                if i == 0 or i == 260:
                    command *= 0
            state, history = observe(robot, task, previous, command, history)
            label = robot.guide(command)
            if i % 5 == 0:
                noise = random.normal(0.0, np.r_[np.full(12, 0.09), np.full(4, 0.07)])
            action = np.clip(label + noise, -1, 1)
            robot.motor_step(action)
            after = robot.physical()
            if not np.isfinite(after).all():
                raise RuntimeError("Non-finite MuJoCo trajectory")
            states.append(state.data[0])
            histories.append(history[0])
            actions.append(action)
            labels.append(label)
            next_states.append(after)
            previous = action
            if after[12] > -0.8 or route.complete(robot.data.time):
                break
        print(f"collection {episode+1}/{episodes}, {len(actions)} transitions", flush=True)
    initial = TaskState.from_flat(torch.stack(states), state.widths)
    target = state_of(tensor(next_states), tensor(actions), initial.command)
    return initial, target, torch.stack(histories), tensor(actions), tensor(labels)


def train(robot, task, actor, path, seed, episodes):
    batch = collect(robot, task, seed, episodes)
    fit(task, actor, path, seed, batch)


def fit(task, actor, path, seed, batch, *, sampler=None, fit_steps=850, imagined_steps=180,
        metadata=None, critic_type=Critic):
    state, target, history, action, label = batch
    device = action.device
    if sampler is None:
        def sampler(size):
            return torch.randint(len(action), (size,), device=device)
    heights = task.actor_heightmap(state)
    actor.command_gain.copy_(torch.linalg.pinv(state.command) @ label)
    model = WorldModel(task, (128, 128)).to(device)
    critic = critic_type(task.spec.privileged_dim, (96, 64)).to(device)
    model.update_stats(state, action, target)
    actor.update_statistics(history)
    critic.normalizer.update(task.privileged_from_heightmap(state, heights))
    # Near-constant channels in a small rolling dataset otherwise amplify tiny perturbations.
    for normalizer in (actor.normalizer, critic.normalizer, model.input_norm):
        normalizer.var.clamp_(min=0.015**2)
    inputs = model.input_norm(task.model_input_from_heightmap(state, action, heights))
    outputs = model.output_norm(task.model_target(state, target))
    model_opt = torch.optim.Adam(model.parameters(), lr=0.001)
    actor_opt = torch.optim.Adam(actor.parameters(), lr=0.001)
    critic_opt = torch.optim.Adam(critic.parameters(), lr=0.0005)
    for _ in range(fit_steps):
        ids = sampler(128)
        model_loss = F.mse_loss(model.net(inputs[ids]), outputs[ids])
        model_opt.zero_grad()
        model_loss.backward()
        model_opt.step()
        prediction = actor(history[ids], heights[ids], action.new_ones((len(ids), 1)))
        _, estimate = actor.encode(history[ids])
        prior_loss = F.mse_loss(prediction, label[ids])
        actor_loss = prior_loss + 0.05 * F.mse_loss(estimate, state.physical[ids, 4:7])
        actor_opt.zero_grad()
        actor_loss.backward()
        actor_opt.step()
    print(f"warm start action MSE {prior_loss.item():.5f}, model normalized MSE {model_loss.item():.5f}",
          flush=True)
    model.requires_grad_(False)
    imagination = Imagination(task, actor, model, critic, CONFIG)
    actor_opt.param_groups[0]["lr"] = 0.00015
    for iteration in range(imagined_steps):
        ids = sampler(48)
        critic.requires_grad_(False)
        imagined = imagination.rollout(SimpleNamespace(state=state.index(ids), history=history[ids]))
        prior = actor(history[ids], heights[ids], action.new_ones((len(ids), 1)))
        # Stay near observed targets while the small world model is extrapolating.
        loss = -imagined.objective.mean() / CONFIG.horizon + 2 * F.mse_loss(prior, label[ids])
        actor_opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(actor.parameters(), 1.0)
        actor_opt.step()
        with torch.no_grad():
            returns = imagination.lambda_returns(imagined)
        critic.requires_grad_(True)
        value_loss = F.mse_loss(critic(imagined.features[:, :-1]), returns)
        critic_opt.zero_grad()
        value_loss.backward()
        critic_opt.step()
        if (iteration + 1) % 100 == 0:
            print(f"imagined updates {iteration+1}/{imagined_steps}, objective {loss.item():.4f}", flush=True)
    if not all(torch.isfinite(p).all() for net in (actor, model, critic) for p in net.parameters()):
        raise FloatingPointError("Training produced nonfinite weights")
    path.parent.mkdir(parents=True, exist_ok=True)
    torch.save(dict(actor=actor.state_dict(), world_model=model.state_dict(), critic=critic.state_dict(),
                    seed=seed, transitions=len(action), horizon=CONFIG.horizon,
                    task=task.spec.semantic_id, **(metadata or {})), path)
    print(f"saved {path} after {len(action)} transitions and {imagined_steps} imagined updates", flush=True)


def on_platform(robot):
    platform = robot.model.geom("platform_09").id
    support = set()
    force = np.empty(6)
    for i, contact in enumerate(robot.data.contact):
        if contact.efc_address < 0 or platform not in contact.geom:
            continue
        geom = int(contact.geom[1] if contact.geom[0] == platform else contact.geom[0])
        if (geom in robot.wheel_geoms and abs(contact.pos[2] - 0.36) <= 0.005
                and abs(contact.frame[2]) > 0.95):
            mujoco.mj_contactForce(robot.model, robot.data, i, force)
            if force[0] > 0:
                support.add(geom)
    return len(support)


@torch.no_grad()
def evaluate(robot, task, actor, course, offset, angle, mode, viewer=None, final_radius=0.16,
             on_step=None):
    robot.restart(course, offset, angle)
    history, previous = None, np.zeros(16)
    route = Route("ramp", final_radius=final_radius)
    errors, lateral, limits, platform = [], [], [], []
    track_contacts = set()
    rough_geoms = {geom for geom in range(robot.model.ngeom)
                   if (robot.model.geom(geom).name or "").startswith("rough_1_")} if course == "rough_test" else set()
    on_track = True
    fell = False
    start = robot.data.qpos[:2].copy()
    for i in range(750 if course == "ramp" else 370):
        t = robot.data.time
        p = robot.physical()
        if course == "ramp":
            command = route.target(p[:2], p[3], t)[:3]
        else:
            forward = 0.55 if 0.5 <= t < 6.6 else 0.0
            turn = (0.28 if 1 <= t < 3 else -0.28 if 3 <= t < 5 else 0.) if course == "flat" else 0.
            command = np.array([forward, 0., turn])
        state, history = observe(robot, task, previous, command, history)
        if mode == "remote":
            for _ in range(round(CONTROL_DT / robot.model.opt.timestep)):
                robot.drive(np.r_[command, 0.])
            mujoco.mj_forward(robot.model, robot.data)
        else:
            if mode == "guide":
                a = robot.guide(command)
            else:
                mask = torch.full((1, 1), float(mode == "actor"))
                a = actor(history, task.actor_heightmap(state), mask)[0].numpy().clip(-1, 1)
            limits.append(robot.motor_step(a))
            previous = a
        after = robot.physical()
        if on_step is not None and i % 2 == 1:
            on_step(robot, command, after)
        if not np.isfinite(after).all() or after[12] > -0.8:
            fell = True
            break
        errors.append((after[[4, 9]] - command[[0, 2]])**2)
        lateral.append(abs(after[0] + 5.98) if course == "ramp" else abs(after[1] - start[1]))
        platform.append(on_platform(robot))
        if rough_geoms:
            wheel_xy = robot.data.xpos[robot.wheel_bodies, :2]
            over_track = (wheel_xy[:, 0] >= -2.74) & (wheel_xy[:, 0] <= -0.58)
            on_track &= np.all(np.abs(wheel_xy[over_track, 1] - 0.8) <= 0.5)
            for contact in robot.data.contact:
                if contact.efc_address >= 0 and rough_geoms.intersection(contact.geom):
                    track_contacts.update(set(contact.geom).intersection(robot.wheel_geoms))
        if viewer is not None:
            if not viewer.is_running():
                break
            viewer.cam.lookat[:] = robot.data.xpos[robot.chassis]
            viewer.sync()
            time.sleep(CONTROL_DT)
        if course == "ramp" and route.complete(robot.data.time):
            break
    linear, angular = np.sqrt(np.mean(errors, axis=0)) if errors else (np.nan, np.nan)
    stop = np.linalg.norm(robot.data.qvel[:3])
    # Allow brief contact chatter, require all four wheels at the endpoint too.
    parked = (route.complete(robot.data.time) and not fell and stop < 0.05 and platform[-1] == 4
              and len(platform) >= 10 and np.mean(np.array(platform[-10:]) == 4) >= 0.8)
    rough_exit = (course == "rough_test" and np.min(robot.data.xpos[robot.wheel_bodies, 0]) > -0.58
                  and on_track and len(track_contacts) == 4 and not fell)
    return dict(mode=mode, course=course, final_radius_m=final_radius if course == "ramp" else "",
                start_offset_m=offset, start_yaw_rad=angle,
                duration_s=round(robot.data.time, 3), forward_rmse_m_s=round(linear, 5),
                yaw_rmse_rad_s=round(angular, 5), max_centerline_distance_m=round(max(lateral, default=0), 5),
                end_x_m=round(float(robot.data.qpos[0]), 5), end_y_m=round(float(robot.data.qpos[1]), 5),
                end_speed_m_s=round(float(stop), 5), final_platform_wheels=platform[-1] if platform else 0,
                waypoint_arrival_s=round(route.arrival, 3) if route.arrival is not None else "",
                parked=int(parked), rough_exit=int(rough_exit), fell=int(fell),
                wheel_clipped_fraction=round(float(np.mean(limits)), 6) if limits else "")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("train", "evaluate", "view"))
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--csv", type=Path)
    parser.add_argument("--course", choices=("flat", "rough_test", "ramp"), default="ramp")
    parser.add_argument("--final-radius", type=float, default=0.04, help="final waypoint radius for view")
    parser.add_argument("--seed", type=int, default=37)
    parser.add_argument("--episodes", type=int, default=24)
    args = parser.parse_args()
    if args.operation == "evaluate" and not args.csv:
        parser.error("evaluate requires --csv")
    torch.manual_seed(args.seed)
    torch.set_num_threads(2)
    robot = RollingRobot("ramp", parallel_meshes=False)
    task = WheelTask(robot.ground_grid())
    actor = RollingActor(task.spec)
    if args.operation == "train":
        train(robot, task, actor, args.checkpoint, args.seed, args.episodes)
        return
    checkpoint = torch.load(args.checkpoint, weights_only=True, map_location="cpu")
    if checkpoint["task"] != task.spec.semantic_id:
        raise ValueError("Checkpoint task does not match the wheel-leg policy")
    actor.load_state_dict(checkpoint["actor"])
    actor.eval()
    if args.operation == "view":
        existing_threads = set(threading.enumerate())
        with mujoco.viewer.launch_passive(robot.model, robot.data) as viewer:
            # On Linux the passive viewer owns a daemon thread and close only
            # signals it. Let GL teardown finish before Python unloads GLFW.
            viewer_threads = set(threading.enumerate()) - existing_threads
            viewer.cam.distance = 2.8
            print(evaluate(robot, task, actor, args.course, 0., 0., "actor", viewer, args.final_radius))
        for thread in viewer_threads:
            thread.join()
        return
    args.csv.parent.mkdir(parents=True, exist_ok=True)
    with args.csv.open("w", newline="") as stream:
        writer = None
        for course, radius in (("flat", 0.16), ("rough_test", 0.16), ("ramp", 0.16), ("ramp", 0.04)):
            for offset, angle in ((0., 0.), (-0.04, 0.06), (0.04, -0.06)):
                for mode in ("remote", "guide", "actor", "masked"):
                    row = evaluate(robot, task, actor, course, offset, angle, mode, final_radius=radius)
                    if writer is None:
                        writer = csv.DictWriter(stream, fieldnames=row, lineterminator="\n")
                        writer.writeheader()
                    writer.writerow(row)
                    stream.flush()
                    print(course, offset, mode, row["forward_rmse_m_s"], row["parked"], flush=True)


if __name__ == "__main__":
    main()
