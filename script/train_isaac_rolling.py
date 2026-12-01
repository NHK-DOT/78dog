"""Train or replay 78dog flat-ground rolling with Isaac Lab 2.3 and RSL-RL 5."""

import argparse
from datetime import datetime
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import time

from isaaclab.app import AppLauncher

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--num_envs", type=int, help="Default: 1 for interactive replay, 64 otherwise.")
parser.add_argument("--iterations", type=int, default=80)
parser.add_argument("--seed", type=int, default=42)
parser.add_argument("--checkpoint", type=Path, help="Evaluate the saved policy instead of training.")
parser.add_argument("--play", action="store_true", help="Loop the evaluation commands in the viewer.")
parser.add_argument("--run-dir", type=Path)
AppLauncher.add_app_launcher_args(parser)
args = parser.parse_args()
if args.play and not args.checkpoint:
    parser.error("--play requires --checkpoint")
if args.checkpoint and not args.checkpoint.is_file():
    parser.error("Checkpoint file not found")
if args.iterations < 1 or (args.num_envs is not None and args.num_envs < 1):
    parser.error("Iterations and environment count must be positive")
app = AppLauncher(args).app

import torch
from isaaclab import sim
from isaaclab.actuators import ImplicitActuatorCfg
from isaaclab.assets import Articulation, ArticulationCfg
from isaaclab.envs import DirectRLEnv, DirectRLEnvCfg
from isaaclab.scene import InteractiveSceneCfg
from isaaclab.utils import configclass
from isaaclab_rl.rsl_rl import RslRlVecEnvWrapper
from rsl_rl.runners import OnPolicyRunner

import motor_limits as limits
from isaac_rolling_asset import LEGS, PARTS, STANCE, prepare


@configclass
class RollingCfg(DirectRLEnvCfg):
    decimation = 5
    episode_length_s = 16.0
    action_space = 5
    observation_space = 36
    state_space = 0
    sim = sim.SimulationCfg(dt=0.004, render_interval=5)
    scene = InteractiveSceneCfg(num_envs=64, env_spacing=8.0, replicate_physics=True)
    robot_cfg: ArticulationCfg | None = None


class Rolling(DirectRLEnv):
    def _setup_scene(self):
        self.robot = Articulation(self.cfg.robot_cfg)
        sim.spawn_ground_plane("/World/ground", sim.GroundPlaneCfg())
        self.scene.clone_environments(copy_from_source=False)
        self.scene.filter_collisions(global_prim_paths=["/World/ground"])
        self.scene.articulations["robot"] = self.robot
        light = sim.DomeLightCfg(intensity=2200.0)
        light.func("/World/Light", light)

    def __init__(self, cfg):
        super().__init__(cfg)
        self.legs, _ = self.robot.find_joints(
            [f"{leg}_{p}" for leg in LEGS for p in PARTS[:3]], preserve_order=True
        )
        self.wheels, _ = self.robot.find_joints([leg + "_wheel" for leg in LEGS], preserve_order=True)
        mass = self.robot.data.default_mass[0].sum().item()
        print(f"Imported {self.robot.num_bodies} bodies, {self.robot.num_joints} joints, {mass:.3f} kg.")
        assert self.robot.num_bodies == 17 and len(self.legs) == 12 and len(self.wheels) == 4
        assert abs(mass - 38.292) < 0.01
        self.home = self.robot.data.default_joint_pos[:, self.legs]
        self.command = torch.zeros(self.num_envs, device=self.device)
        self.action = torch.zeros((self.num_envs, 5), device=self.device)
        self.evaluating = False
        self.curves = [
            tuple(torch.as_tensor(v, device=self.device, dtype=torch.float32) for v in pair)
            for pair in [(limits._DRIVE_SPEED, limits._DRIVE_TORQUE), (limits._H55_SPEED, limits._H55_TORQUE)]
        ]

    def _sample_command(self, ids):
        targets = torch.rand(len(ids), device=self.device) * 2 - 1
        self.command[ids] = torch.where(targets.abs() < 0.12, 0.0, targets)

    def _reset_idx(self, env_ids):
        super()._reset_idx(env_ids)
        root = self.robot.data.default_root_state[env_ids].clone()
        root[:, :3] += self.scene.env_origins[env_ids]
        self.robot.write_root_pose_to_sim(root[:, :7], env_ids)
        self.robot.write_root_velocity_to_sim(root[:, 7:], env_ids)
        self.robot.write_joint_state_to_sim(
            self.robot.data.default_joint_pos[env_ids],
            self.robot.data.default_joint_vel[env_ids],
            env_ids=env_ids,
        )
        self.action[env_ids] = 0.0
        if not self.evaluating:
            self._sample_command(env_ids)

    def _pre_physics_step(self, actions):
        self.action = actions.clamp(-1.0, 1.0)

    def _limit(self, request, speed, curve, brake):
        x, y = self.curves[curve]
        s = speed.abs().contiguous()
        i = torch.searchsorted(x, s).clamp(1, len(x) - 1)
        t = ((s - x[i - 1]) / (x[i] - x[i - 1])).clamp(0, 1)
        allowed = torch.where(request * speed < 0, brake, torch.lerp(y[i - 1], y[i], t))
        return request.clamp(-allowed, allowed)

    def _apply_action(self):
        d = self.robot.data
        # Each axle shares a thigh/knee pair; positive wheel speed rolls along body +Y.
        a = self.action
        zero = torch.zeros_like(a[:, 0])
        front = torch.stack((zero, a[:, 1], a[:, 2]), dim=1)
        rear = torch.stack((zero, a[:, 3], a[:, 4]), dim=1)
        q = self.home + 0.065 * torch.cat((front, front, rear, rear), dim=1)
        v = d.joint_vel[:, self.legs]
        torque = self._limit(310 * (q - d.joint_pos[:, self.legs]) - 9 * v, v, 0, limits.IM6014_BRAKE_PEAK)
        self.robot.set_joint_effort_target(torque, self.legs)
        v = d.joint_vel[:, self.wheels]
        self.robot.set_joint_effort_target(
            self._limit(0.75 * (19 * a[:, :1] - v), v, 1, limits.H55_PEAK), self.wheels
        )

    def _get_observations(self):
        d = self.robot.data
        obs = torch.cat(
            (
                self.command[:, None],
                d.root_lin_vel_b,
                d.root_ang_vel_b * 0.25,
                d.projected_gravity_b,
                d.joint_pos[:, self.legs] - self.home,
                d.joint_vel[:, self.legs] * 0.05,
                d.joint_vel[:, self.wheels].mean(1, keepdim=True) * 0.06,
                self.action[:, :1],
            ),
            dim=1,
        )
        return {"policy": obs}

    def _get_rewards(self):
        d = self.robot.data
        velocity = d.root_lin_vel_b
        error = self.command - velocity[:, 1]
        reward = torch.exp(-5 * error.square()) - 0.35 * error.abs() - 0.3 * velocity[:, 0].square()
        reward -= 0.2 * d.root_ang_vel_b[:, 2].square() + 1.5 * d.projected_gravity_b[:, :2].square().sum(1)
        reward -= 0.025 * self.action[:, 1:].square().mean(1) + 5 * self.reset_terminated.float()
        return reward

    def _get_dones(self):
        d = self.robot.data
        fallen = (d.root_pos_w[:, 2] < 0.21) | (d.projected_gravity_b[:, 2] > -0.8)
        return fallen, self.episode_length_buf >= self.max_episode_length - 1


def runner_config():
    network = dict(class_name="MLPModel", hidden_dims=[64, 64], activation="elu", obs_normalization=False)
    return dict(
        num_steps_per_env=32,
        save_interval=20,
        logger="tensorboard",
        check_for_nan=True,
        obs_groups={"actor": ["policy"], "critic": ["policy"]},
        actor=dict(**network, distribution_cfg=dict(class_name="GaussianDistribution", init_std=0.45)),
        critic=network,
        algorithm=dict(
            class_name="PPO",
            num_learning_epochs=4,
            num_mini_batches=4,
            learning_rate=0.0007,
            schedule="fixed",
            gamma=0.985,
            lam=0.95,
            entropy_coef=0.001,
            desired_kl=0.012,
            max_grad_norm=1.0,
            value_loss_coef=1.0,
            use_clipped_value_loss=True,
            clip_param=0.2,
        ),
    )


@torch.inference_mode()
def evaluate(env, policy, live=False):
    raw = env.unwrapped
    raw.evaluating = True
    raw.command.zero_()
    env.reset()
    results = []
    while app.is_running():
        for command in (0.8, 0.0, -0.8, 0.0):
            raw.command.fill_(command)
            obs = env.get_observations()
            samples, failures = [], torch.zeros(env.num_envs, device=raw.device, dtype=torch.bool)
            for step in range(150):
                before = time.monotonic()
                obs, _, done, _ = env.step(policy(obs))
                failures |= done.bool()
                if step >= 75:
                    d = raw.robot.data
                    samples.append(
                        torch.stack(
                            (d.root_lin_vel_b[:, 1], d.root_lin_vel_b[:, 0], d.root_ang_vel_b[:, 2]), dim=1
                        )
                    )
                if live:
                    time.sleep(max(0.0, raw.step_dt - (time.monotonic() - before)))
                    if not app.is_running():
                        return results
            speeds = torch.stack(samples)
            row = dict(
                command=command,
                forward=float(speeds[:, :, 0].mean()),
                mae=float((speeds[:, :, 0] - command).abs().mean()),
                lateral_abs=float(speeds[:, :, 1].abs().mean()),
                yaw_abs=float(speeds[:, :, 2].abs().mean()),
                terminated_envs=int(failures.sum()),
            )
            print("EVAL", json.dumps(row), flush=True)
            results.append(row)
        if not live:
            break
        env.reset()
        results.clear()
    return results


def main(replay_cache):
    run = args.run_dir or (
        Path(replay_cache)
        if args.checkpoint
        else Path.home() / "IsaacLab/logs/rsl_rl/78dog_flat" / datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    )
    run = run.resolve()
    if not args.checkpoint and run.exists() and any(run.iterdir()):
        raise ValueError(f"Choose a new training directory: {run}")
    urdf, height = prepare(run / "asset")
    cfg = RollingCfg()
    cfg.scene.num_envs = args.num_envs or (1 if args.play else 64)
    cfg.sim.device = args.device or "cuda:0"
    if args.play and cfg.scene.num_envs <= 8:
        # The default GPU contact pools are sized for thousands of articulations.
        cfg.sim.physx.gpu_max_rigid_contact_count = 2**15
        cfg.sim.physx.gpu_max_rigid_patch_count = 2**13
        cfg.sim.physx.gpu_found_lost_pairs_capacity = 2**15
        cfg.sim.physx.gpu_found_lost_aggregate_pairs_capacity = 2**15
        cfg.sim.physx.gpu_total_aggregate_pairs_capacity = 2**15
    cfg.seed = args.seed
    cfg.viewer.eye = (1.4, 1.4, 0.7)
    cfg.viewer.lookat = (0.0, 0.0, -0.08)
    cfg.viewer.origin_type = "asset_root"
    cfg.viewer.asset_name = "robot"
    cfg.robot_cfg = ArticulationCfg(
        prim_path="/World/envs/env_.*/Robot",
        spawn=sim.UrdfFileCfg(
            asset_path=str(urdf),
            usd_dir=str(run / "asset/usd"),
            fix_base=False,
            joint_drive=sim.UrdfConverterCfg.JointDriveCfg(
                target_type="none",
                gains=sim.UrdfConverterCfg.JointDriveCfg.PDGainsCfg(stiffness=0.0, damping=0.0),
            ),
        ),
        init_state=ArticulationCfg.InitialStateCfg(pos=(0.0, 0.0, height), joint_pos=STANCE),
        actuators={
            "leg": ImplicitActuatorCfg(
                joint_names_expr=[".*_(hip|thigh|knee)"],
                stiffness=0.0,
                damping=0.0,
                effort_limit_sim=34.4,
                velocity_limit_sim=43.36,
            ),
            "hub": ImplicitActuatorCfg(
                joint_names_expr=[".*_wheel"],
                stiffness=0.0,
                damping=0.0,
                effort_limit_sim=9.0,
                velocity_limit_sim=124.09,
            ),
        },
    )
    env = RslRlVecEnvWrapper(Rolling(cfg))
    try:
        runner = OnPolicyRunner(
            env, runner_config(), device=cfg.sim.device, log_dir=None if args.checkpoint else str(run)
        )
        if args.checkpoint:
            runner.load(str(args.checkpoint))
        else:
            runner.learn(args.iterations)
        rows = evaluate(env, runner.get_inference_policy(device=cfg.sim.device), args.play)
        if not args.checkpoint:
            (run / "evaluation.json").write_text(json.dumps(rows, indent=2))
        if not args.checkpoint:
            print("Run directory:", run)
    finally:
        env.close()


if __name__ == "__main__":
    try:
        with TemporaryDirectory(prefix="78dog-replay-") as cache:
            main(cache)
    finally:
        app.close()
