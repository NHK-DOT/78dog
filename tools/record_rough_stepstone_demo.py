"""100% 纯 RL 策略评测与多赛道高难度全障碍高清 MP4 录制工具（零旧模型混血、零硬编码蹲姿脚本）。

功能：
1. 在 128 个并行环境（8 难度等级 × 4 套不同障碍赛道组合 × 每格子 4 遍）上评测纯 RL 策略的真实通关率；
2. 在指定高难度等级（默认 Level 6 / Level 7）上连续录制 4 套完全不同障碍组合的纯 RL 全程通关视频，
   自动拼接输出高清 1280x720 @ 50 FPS 演示视频到桌面与项目目录。
"""

from __future__ import annotations

import argparse
from dataclasses import asdict
import pathlib
import sys

import mediapy as media
import numpy as np
import torch

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import robot  # noqa: F401 - registers Robot-* tasks
from mjlab.envs import ManagerBasedRlEnv
from mjlab.rl import MjlabOnPolicyRunner, RslRlVecEnvWrapper
from mjlab.tasks.registry import load_env_cfg, load_rl_cfg
from mjlab.viewer import ViewerConfig


TRACK_NAMES = (
    "combo0_classic_extreme",
    "combo1_gap_wall_stairs",
    "combo2_bridge_tilt_gantry",
    "combo3_chaos_shuffled",
)


def find_latest_checkpoint(log_root: pathlib.Path) -> pathlib.Path:
    runs = sorted([d for d in log_root.iterdir() if d.is_dir()], key=lambda p: p.stat().st_mtime)
    if not runs:
        raise FileNotFoundError(f"No runs found in {log_root}")
    for run_dir in reversed(runs):
        ckpts = sorted(
            run_dir.glob("model_*.pt"),
            key=lambda p: int(p.stem.split("_")[1]) if p.stem.split("_")[1].isdigit() else -1,
        )
        if ckpts:
            return ckpts[-1]
    raise FileNotFoundError(f"No checkpoints found under {log_root}")


def run_pure_rl_benchmark(
    task_id: str,
    ckpt: pathlib.Path,
    goal_dx: float,
    num_envs: int = 128,
    cmd_vx: float = 0.62,
    max_steps: int = 1650,
    device: str = "cuda:0",
) -> dict:
    """100% 纯 RL 并行评测：覆盖全部 8 难度等级 × 4 套不同赛道组合。"""
    env_cfg = load_env_cfg(task_id, play=True)
    env_cfg.scene.num_envs = num_envs
    if env_cfg.scene.terrain is not None:
        env_cfg.scene.terrain.num_envs = num_envs
        if env_cfg.scene.terrain.terrain_generator is not None:
            env_cfg.scene.terrain.terrain_generator.curriculum = True
            env_cfg.scene.terrain.terrain_generator.num_rows = 8
            env_cfg.scene.terrain.terrain_generator.num_cols = 4
    env_cfg.terminations.pop("goal_reached", None)

    env = ManagerBasedRlEnv(cfg=env_cfg, device=device)
    terrain = env.scene.terrain
    assert terrain is not None and terrain.terrain_origins is not None

    n_rows = int(terrain.terrain_origins.shape[0])
    n_cols = int(terrain.terrain_origins.shape[1])
    grid_idx = torch.arange(num_envs, device=device)
    levels = (grid_idx // n_cols) % n_rows
    cols = grid_idx % n_cols
    terrain.terrain_levels[:] = levels
    terrain.terrain_types[:] = cols
    terrain.env_origins[:] = terrain.terrain_origins[terrain.terrain_levels, terrain.terrain_types]

    agent_cfg = load_rl_cfg(task_id)
    env_wrapped = RslRlVecEnvWrapper(env, clip_actions=agent_cfg.clip_actions)
    runner = MjlabOnPolicyRunner(env_wrapped, asdict(agent_cfg), device=device)
    runner.load(str(ckpt), load_cfg={"actor": True}, strict=True, map_location=device)
    policy = runner.get_inference_policy(device=device)

    robot = env.scene["robot"]
    obs, _ = env_wrapped.reset()
    cmd_term = env.command_manager.get_term("twist")

    max_dx = torch.zeros(num_envs, device=device)
    finished = torch.zeros(num_envs, dtype=torch.bool, device=device)
    reached_goal = torch.zeros(num_envs, dtype=torch.bool, device=device)

    for _ in range(max_steps):
        if hasattr(cmd_term, "vel_command_b"):
            cmd_term.vel_command_b[:, 0] = float(cmd_vx)
            cmd_term.vel_command_b[:, 1] = 0.0
            cmd_term.vel_command_b[:, 2] = 0.0
        with torch.inference_mode():
            actions = policy(obs)
        obs, _, dones, _ = env_wrapped.step(actions)
        dx = robot.data.root_link_pos_w[:, 0] - env.scene.env_origins[:, 0]
        dy = torch.abs(robot.data.root_link_pos_w[:, 1] - env.scene.env_origins[:, 1])
        active = ~finished
        max_dx = torch.where(active, torch.maximum(max_dx, dx), max_dx)
        hit = active & (dx >= goal_dx) & (dy <= 0.65)
        reached_goal |= hit
        finished |= dones.bool() | hit | (dy > 0.65)
        if finished.all():
            break

    overall = reached_goal.float().mean().item() * 100.0
    print("=" * 72)
    print(f"[PURE RL BENCHMARK] {ckpt.name} | {num_envs} envs ({n_rows} levels x {n_cols} tracks) | vx={cmd_vx:.2f} m/s")
    print(f"  Overall Completion Rate : {overall:.1f}% ({int(reached_goal.sum().item())}/{num_envs})")
    print(f"  Mean max_dx             : {max_dx.mean().item():.2f} m / {goal_dx:.2f} m (median {max_dx.median().item():.2f} m)")
    print("  --- By Difficulty Level ---")
    for lv in range(n_rows):
        m = levels == lv
        r = reached_goal[m].float().mean().item() * 100.0
        print(f"    Level {lv}: {r:5.1f}% ({int(reached_goal[m].sum().item()):2d}/{int(m.sum().item())}) | avg_dx={max_dx[m].mean().item():5.2f}m")
    print("  --- By Track Combination ---")
    for c in range(n_cols):
        m = cols == c
        r = reached_goal[m].float().mean().item() * 100.0
        cname = TRACK_NAMES[c] if c < len(TRACK_NAMES) else f"col_{c}"
        print(f"    Col {c} ({cname:26s}): {r:5.1f}% ({int(reached_goal[m].sum().item()):2d}/{int(m.sum().item())}) | avg_dx={max_dx[m].mean().item():5.2f}m")
    print("=" * 72)
    env.close()
    return {"overall": overall, "mean_dx": max_dx.mean().item()}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--task",
        default="Robot-FullObstacleStepStone-v0",
        choices=("Robot-RoughStepStone-v0", "Robot-FullObstacleStepStone-v0"),
    )
    parser.add_argument("--checkpoint-file", default="", help="Path to model_*.pt (defaults to latest)")
    parser.add_argument("--out", default="", help="Output MP4 path on Desktop")
    parser.add_argument("--level", type=int, default=6, help="Difficulty row index (0..7)")
    parser.add_argument("--cols", default="0,1,2,3", help="Comma-separated track combo columns to record (e.g. 0,1,2,3)")
    parser.add_argument("--max-steps", type=int, default=1650, help="Max policy steps per track (50Hz)")
    parser.add_argument("--cmd-vx", type=float, default=0.62, help="Commanded forward velocity (m/s)")
    parser.add_argument("--skip-benchmark", action="store_true", help="Skip 128-env pure RL benchmark")
    parser.add_argument("--stress", action="store_true", help="Enable full Sim2Real stress disturbances & sensor noise during recording")
    parser.add_argument("--device", default="cuda:0")
    args = parser.parse_args()

    task_id = args.task
    if task_id == "Robot-RoughStepStone-v0":
        default_log = PROJECT_ROOT / "logs/rsl_rl/dog_stepstone"
        default_out = r"C:\Users\Administrator\Desktop\新狗dog_纯RL_高难度粗糙与梅花桩_全程.mp4"
        local_name = str(PROJECT_ROOT / "assets/videos/dog_track1_pure_rl_hard.mp4")
        goal_dx = 8.60
        num_cols = 1
    else:
        default_log = PROJECT_ROOT / "logs/rsl_rl/dog_full_obstacle"
        default_out = r"C:\Users\Administrator\Desktop\新狗dog_纯RL真碰撞_4套高难全障碍与梅花桩_全程.mp4"
        local_name = str(PROJECT_ROOT / "assets/videos/dog_pure_rl_4combos_hard.mp4")
        goal_dx = 14.16
        num_cols = 4

    ckpt = pathlib.Path(args.checkpoint_file) if args.checkpoint_file else find_latest_checkpoint(default_log)
    out_path = pathlib.Path(args.out if args.out else default_out)
    print(f"[INFO] Task: {task_id} | Pure-RL Checkpoint: {ckpt}")

    if not args.skip_benchmark and task_id == "Robot-FullObstacleStepStone-v0":
        run_pure_rl_benchmark(task_id, ckpt, goal_dx, num_envs=128, cmd_vx=args.cmd_vx, max_steps=args.max_steps, device=args.device)

    env_cfg = load_env_cfg(task_id, play=not args.stress)
    env_cfg.scene.num_envs = 1
    if args.stress:
        env_cfg.episode_length_s = int(1e9)
        env_cfg.curriculum = {}
        env_cfg.events["reset_base"] = load_env_cfg(task_id, play=True).events["reset_base"]
    if env_cfg.scene.terrain is not None:
        env_cfg.scene.terrain.num_envs = 1
        if env_cfg.scene.terrain.terrain_generator is not None:
            env_cfg.scene.terrain.terrain_generator.curriculum = True
            env_cfg.scene.terrain.terrain_generator.num_rows = 8
            env_cfg.scene.terrain.terrain_generator.num_cols = num_cols

    env_cfg.viewer = ViewerConfig(
        origin_type=ViewerConfig.OriginType.ASSET_BODY,
        entity_name="robot",
        body_name="base_link",
        lookat=(0.45, 0.0, -0.04),
        distance=2.8,
        elevation=-23.0,
        azimuth=138.0,
        height=720,
        width=1280,
        max_extra_envs=0,
    )
    env_cfg.terminations.pop("goal_reached", None)

    env = ManagerBasedRlEnv(cfg=env_cfg, device=args.device, render_mode="rgb_array")
    terrain = env.scene.terrain
    assert terrain is not None and terrain.terrain_origins is not None

    max_row = int(terrain.terrain_origins.shape[0]) - 1
    max_col = int(terrain.terrain_origins.shape[1]) - 1
    lvl = max(0, min(int(args.level), max_row))
    col_list = [max(0, min(int(c.strip()), max_col)) for c in args.cols.split(",") if c.strip() != ""]

    agent_cfg = load_rl_cfg(task_id)
    env_wrapped = RslRlVecEnvWrapper(env, clip_actions=agent_cfg.clip_actions)
    runner = MjlabOnPolicyRunner(env_wrapped, asdict(agent_cfg), device=args.device)
    runner.load(str(ckpt), load_cfg={"actor": True}, strict=True, map_location=args.device)
    policy = runner.get_inference_policy(device=args.device)
    robot = env.scene["robot"]

    all_frames: list[np.ndarray] = []
    fps = int(round(1.0 / env.step_dt))

    for col_idx in col_list:
        cname = TRACK_NAMES[col_idx] if col_idx < len(TRACK_NAMES) else f"col_{col_idx}"
        terrain.terrain_levels[:] = lvl
        terrain.terrain_types[:] = col_idx
        terrain.env_origins[:] = terrain.terrain_origins[terrain.terrain_levels, terrain.terrain_types]

        # 100% 纯 RL：无任何混血策略、无任何脚本动作覆盖，固定使用 cmd_vx 评测与录制
        torch.manual_seed(42 + col_idx * 13)
        obs, _ = env_wrapped.reset()
        cmd_term = env.command_manager.get_term("twist")

        track_frames: list[np.ndarray] = []
        max_dx = 0.0
        anchor_dx = 0.0
        stall_steps = 0
        hold_after_goal = 0

        for _ in range(args.max_steps):
            if hasattr(cmd_term, "vel_command_b"):
                cmd_term.vel_command_b[:, 0] = float(args.cmd_vx)
                cmd_term.vel_command_b[:, 1] = 0.0
                cmd_term.vel_command_b[:, 2] = 0.0

            with torch.inference_mode():
                actions = policy(obs)
            obs, _, dones, _ = env_wrapped.step(actions)

            frame = env.render()
            if frame is not None:
                rgb = frame[0] if (isinstance(frame, np.ndarray) and frame.ndim == 4) else frame
                if rgb.dtype != np.uint8:
                    rgb = (np.clip(rgb, 0, 1) * 255).astype(np.uint8)
                track_frames.append(rgb)

            dx = float((robot.data.root_link_pos_w[0, 0] - env.scene.env_origins[0, 0]).item())
            dy = float(abs((robot.data.root_link_pos_w[0, 1] - env.scene.env_origins[0, 1]).item()))
            if dx > max_dx:
                max_dx = dx
            if dy > 0.65:
                break
            if dx > anchor_dx + 0.05:
                anchor_dx = dx
                stall_steps = 0
            else:
                stall_steps += 1
                if stall_steps >= 180:
                    break
            if dx >= goal_dx and dy <= 0.55:
                hold_after_goal += 1
                if hold_after_goal >= 35:
                    break
            if bool(dones[0]):
                break

        status = "PASSED" if max_dx >= goal_dx else "STOPPED"
        print(f"[PURE RL RECORD] Level {lvl} | Col {col_idx} ({cname}) -> {status} max_dx={max_dx:.2f}/{goal_dx:.2f}m ({len(track_frames)} frames)")
        all_frames.extend(track_frames)
        # 赛道之间插入 0.4s 暗屏过渡
        if track_frames and col_idx != col_list[-1]:
            h, w, c = track_frames[0].shape
            all_frames.extend([np.zeros((h, w, c), dtype=np.uint8)] * int(fps * 0.4))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    media.write_video(str(out_path), all_frames, fps=fps)

    local_copy = pathlib.Path(local_name)
    local_copy.parent.mkdir(parents=True, exist_ok=True)
    media.write_video(str(local_copy), all_frames, fps=fps)

    print(f"[SUCCESS] Saved 100% Pure-RL Multi-Track MP4 ({len(all_frames)} frames @ {fps} FPS) to:")
    print(f"  Desktop: {out_path}")
    print(f"  Project: {local_copy.resolve()}")
    env.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
