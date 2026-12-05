"""Train a standalone neural actor for a stationary side-view crouch on level ground."""

import argparse
from pathlib import Path
from types import SimpleNamespace

import mujoco
import numpy as np
import torch
from torch import nn

from agents.supermimic import WorldModel
from check_gantry_fold import FoldCheck
from fit_gantry_world_model import EnvelopeDynamics, state


class CrouchDynamics(EnvelopeDynamics):
    # Chassis state, servo setpoints, axle separation, knee bend, vertical order and top.
    spec = SimpleNamespace(delta_dim=61)
    model_input_dim = 61 + 16


def observation(robot):
    return np.r_[robot.physical(), robot.target, robot.last_speed, *robot.side_view(),
                 robot.envelope(exact=True)[1][2]].astype(np.float32)


def reset(robot, yaw):
    robot.reset_trial(0., yaw, 4.)
    robot.data.qpos[1] = 0.
    mujoco.mj_forward(robot.model, robot.data)


class CrouchActor(nn.Module):
    def __init__(self, stand):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(49, 64), nn.Tanh(), nn.Linear(64, 16))
        self.register_buffer("centre", torch.as_tensor(np.r_[stand, np.zeros(4)], dtype=torch.float32))
        self.register_buffer("scale", torch.tensor([1.5]*12 + [4.]*4))

    def forward(self, physical):
        # Body height, velocities, joint positions and the actual motor setpoints.
        obs = torch.cat((physical[:, 2:3], physical[:, 4:5], physical[:, 10:13],
                         physical[:, 13:41], physical[:, 41:57]), -1)
        action = self.centre + self.scale * self.net(obs).tanh()
        return torch.cat((action[:, :12].clamp(-1.55, 1.55), action[:, 12:]), -1)


def collect(robot, rng):
    records, scores = [], []
    for i, thigh in enumerate(np.linspace(.12, 1.50, 32)):
        reset(robot, 0.)
        hip = 0. if i % 2 == 0 else rng.uniform(-.07, .07)
        knee = rng.uniform(-1.55, -1.48)
        target = np.r_[[hip, thigh, knee, -hip, thigh, knee, -hip, -thigh, -knee,
                        hip, -thigh, -knee], np.zeros(4)]
        start = observation(robot)
        trial = []
        for tick in range(240):
            if tick % 10 == 0:
                noise = rng.normal(0, [.014]*12 + [.04]*4)
            action = target + noise
            action[:12] = np.clip(action[:12], -1.55, 1.55)
            robot.drive_targets(action[:12], action[12:])
            end = observation(robot)
            trial.append((start, action, end, target))
            start = end
        final = np.stack([step[2] for step in trial[-25:]])
        minimum_shape = np.stack([step[2][-4:-1] for step in trial]).min()
        score = final[:, -1].mean() + 30*max(0., .04-minimum_shape)
        score += 2*np.ptp(final[:, -1]) + .025*(4-len(robot.contacts()[0]))
        score += .25 * np.linalg.norm(final[:, 4:10], axis=1).mean()
        scores.append(score)
        records.append(trial)
    return records, np.argsort(scores)


def train(robot, output):
    torch.manual_seed(416)
    records, ranking = collect(robot, np.random.default_rng(416))
    device = "cuda"
    data = torch.tensor(np.stack([[np.r_[p, a, n] for p, a, n, _ in trial] for trial in records]),
                        dtype=torch.float32, device=device)
    p, a, n = data.flatten(0, 1).split([61, 16, 61], dim=1)
    model = WorldModel(CrouchDynamics(), (96, 96)).to(device)
    model.update_stats(state(p), a, state(n))
    inputs = model.input_norm(model.task.model_input(state(p), a))
    labels = model.output_norm(model.task.model_target(state(p), state(n)))
    opt = torch.optim.Adam(model.net.parameters(), lr=.001)
    for _ in range(600):
        ids = torch.randint(len(p), (192,), device=device)
        loss = (model.net(inputs[ids])-labels[ids]).square().mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
    model.requires_grad_(False)
    actor = CrouchActor(robot.stand).to(device)
    opt = torch.optim.Adam(actor.parameters(), lr=.0008)
    # Initialize on the best physically observed whole trajectory, then optimize
    # the actor through the frozen dynamics with the stand-to-crouch shape constraints.
    teacher = torch.tensor(records[ranking[0]][0][3], dtype=torch.float32, device=device)
    for i in range(430):
        ids = torch.randint(len(p), (96,), device=device)
        prediction = actor(p[ids])
        imitation = (prediction-teacher).square().mean()
        loss = imitation
        if i >= 370:
            for group in opt.param_groups:
                group["lr"] = .0001
            s = state(p[ids])
            for _ in range(8):
                s = model(s, actor(s.physical))
                shape = (.04-s.physical[:, -4:-1]).clamp_min(0).sum(-1)
                loss = loss + (s.physical[:, -1] + 8*shape +
                               .4*s.physical[:, 4:10].square().mean(-1)).mean()/8
        opt.zero_grad()
        loss.backward()
        opt.step()
    torch.save(dict(actor=actor.cpu().state_dict(), world_model=model.cpu().state_dict(),
                    transitions=len(p), seed=416, task="level_downward_crouch_v1"), output)


def render_side_view(robot, frames, output, font_path):
    from PIL import Image, ImageDraw, ImageFont

    camera = mujoco.MjvCamera()
    camera.elevation, camera.azimuth, camera.distance = -6, 90, 1.65
    camera.lookat[:] = [4.0, 0., .28]
    width, height = 600, 320
    robot.model.vis.global_.offwidth = width
    robot.model.vis.global_.offheight = height
    font = ImageFont.truetype(font_path, 19)
    images = []
    with mujoco.Renderer(robot.model, height=height, width=width) as renderer:
        for time, pose in frames:
            robot.data.qpos[:] = pose
            mujoco.mj_forward(robot.model, robot.data)
            renderer.update_scene(robot.data, camera=camera)
            image = Image.new("RGB", (width, height+42), "#182227")
            image.paste(Image.fromarray(renderer.render()), (0, 42))
            draw = ImageDraw.Draw(image)
            draw.text((12, 20), "78dog  ·  侧视向下折叠  ·  平地仿真", font=font, fill="white", anchor="lm")
            draw.text((width-12, 20), f"{time:.1f} s", font=font, fill="white", anchor="rm")
            images.append(image)
    images[0].save(output, save_all=True, append_images=images[1:], duration=100, loop=0)


def evaluate(robot, checkpoint, gif=None, font=None):
    actor = CrouchActor(robot.stand)
    actor.load_state_dict(torch.load(checkpoint, weights_only=True, map_location="cpu")["actor"])
    actor.eval()
    with torch.no_grad():
        for yaw in (0., -.035, .035):
            reset(robot, yaw)
            initial = observation(robot)
            lowest = np.full(3, np.inf)
            final_heights = []
            frames = [(0., robot.data.qpos.copy())] if gif and yaw == 0 else []
            initial_knees = robot.data.xanchor[robot.knee_joints].copy()
            initial_wheels = robot.data.geom_xpos[robot.wheel_geoms].copy()
            peak_knee_shift = np.zeros(4)
            peak_wheel_shift = np.zeros(4)

            def measure_positions(sim):
                knees = np.linalg.norm(sim.data.xanchor[sim.knee_joints] - initial_knees, axis=1)
                wheels = np.linalg.norm(sim.data.geom_xpos[sim.wheel_geoms] - initial_wheels, axis=1)
                np.maximum(peak_knee_shift, knees, out=peak_knee_shift)
                np.maximum(peak_wheel_shift, wheels, out=peak_wheel_shift)

            def measure(sim, time, pose, velocity):
                measure_positions(sim)
                np.minimum(lowest, sim.side_view(), out=lowest)
                if time >= 4.:
                    final_heights.append(sim.envelope(exact=True)[1][2])

            for tick in range(250):
                p = torch.from_numpy(observation(robot))[None, :]
                a = actor(p)[0].numpy()
                robot.drive_targets(a[:12], a[12:], measure)
                if frames and (tick+1) % 5 == 0:
                    frames.append((robot.data.time, robot.data.qpos.copy()))
            measure_positions(robot)
            print(f"yaw {yaw:+.3f}, initial top {initial[-1]:.4f} m, last second top "
                  f"{min(final_heights):.4f} to {max(final_heights):.4f} m, minimum axle "
                  f"{lowest[0]:.4f} m, knee bend {lowest[1]:.4f} m, vertical order "
                  f"{lowest[2]:.4f} m, chassis drop {initial[2]-robot.data.qpos[2]:.4f} m, "
                  f"final loaded wheels {len(robot.contacts()[0])}", flush=True)
            print("Peak world displacement from initial pose (mm, LF RF LR RR): "
                  f"knee centres {np.round(1000 * peak_knee_shift, 1)}, "
                  f"wheel centres {np.round(1000 * peak_wheel_shift, 1)}", flush=True)
            # Numerical round-off only. This check gives no physical allowance for slip.
            fixed = max(peak_knee_shift.max(), peak_wheel_shift.max()) <= 1e-9
            print("Eight fixed centres:", "PASS" if fixed else "FAIL", flush=True)
            if frames:
                render_side_view(robot, frames, gif, font)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("train", "evaluate"))
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--gif", type=Path, help="Record the centre trial at 10 fps")
    parser.add_argument("--font", default="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
    args = parser.parse_args()
    r = FoldCheck()
    if args.mode == "train":
        train(r, args.checkpoint)
    evaluate(r, args.checkpoint, args.gif, args.font)
