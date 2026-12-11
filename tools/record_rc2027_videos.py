"""Record Level 7 (1:1 Robocon2027.xml scale) PASS & FAIL videos per track for Stage 8 checkpoint."""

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

import robot  # noqa: F401
from mjlab.envs import ManagerBasedRlEnv
from mjlab.rl import MjlabOnPolicyRunner, RslRlVecEnvWrapper
from mjlab.tasks.registry import load_env_cfg, load_rl_cfg
from mjlab.viewer import ViewerConfig

COLS = ("0_bridge", "1_stepstones", "2_tires", "3_gantry", "4_high_wall")
COL_MAX_TRIES = {
    "0_bridge": 8,
    "1_stepstones": 3,
    "2_tires": 8,
    "3_gantry": 3,
    "4_high_wall": 8,
}


def _overlay_banner(rgb: np.ndarray, text: str, is_pass: bool | None = None) -> np.ndarray:
    """Stamp a crisp top status bar onto an RGB frame (uses Pillow if installed, else returns frame)."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except Exception:
        return rgb
    out = rgb.copy()
    bar_h = 34
    out[:bar_h, :, :] = (out[:bar_h, :, :].astype(np.uint16) // 3).astype(np.uint8)
    img = Image.fromarray(out)
    draw = ImageDraw.Draw(img)
    color = (110, 245, 140) if is_pass is True else ((255, 110, 110) if is_pass is False else (240, 240, 240))
    try:
        font = ImageFont.truetype("consola.ttf", 18)
    except Exception:
        font = ImageFont.load_default()
    draw.text((12, 7), text, fill=color, font=font)
    return np.asarray(img)


def _run_and_render_episode(
    env: ManagerBasedRlEnv,
    env_wrapped: RslRlVecEnvWrapper,
    policy,
    terrain,
    robot_ent,
    cmd,
    term_mgr,
    term_names: list[str],
    lvl: int,
    col_idx: int,
    seed: int,
    max_steps: int,
    goal_dx: float,
) -> tuple[bool, float, str, list[tuple[np.ndarray, float, float]]]:
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    terrain.terrain_levels[:] = lvl
    terrain.terrain_types[:] = col_idx
    terrain.env_origins[:] = terrain.terrain_origins[terrain.terrain_levels, terrain.terrain_types]
    obs_td, _ = env_wrapped.reset()

    raw_frames: list[tuple[np.ndarray, float, float]] = []
    max_dx = 0.0
    passed = False
    fail_reason = ""
    hold_after_goal = 0

    for _ in range(max_steps):
        if hasattr(cmd, "vel_command_b"):
            cmd.vel_command_b[:, 0] = 0.60
            cmd.vel_command_b[:, 1] = 0.0
            cmd.vel_command_b[:, 2] = 0.0
        with torch.inference_mode():
            act = policy(obs_td)
        obs_td, _, dones, _ = env_wrapped.step(act)

        if bool(dones[0]):
            reasons = [t for t in term_names if bool(term_mgr.get_term(t)[0].item())]
            fail_reason = ",".join(reasons) if reasons else "terminated"
            break

        dx = float((robot_ent.data.root_link_pos_w[0, 0] - terrain.env_origins[0, 0]).item())
        pz = float(robot_ent.data.root_link_pos_w[0, 2].item())
        max_dx = max(max_dx, dx)
        frame = env.render()
        if frame is not None:
            rgb = frame[0] if (isinstance(frame, np.ndarray) and frame.ndim == 4) else frame
            if rgb.dtype != np.uint8:
                rgb = (np.clip(rgb, 0, 1) * 255).astype(np.uint8)
            raw_frames.append((rgb, dx, pz))

        if dx >= goal_dx:
            passed = True
            hold_after_goal += 1
            if hold_after_goal >= 25:
                break

    if not passed and not fail_reason:
        fail_reason = "timeout_stall"
    return passed, max_dx, fail_reason, raw_frames


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--ckpt",
        default=str(PROJECT_ROOT / "artifacts/checkpoints_48v/s8_robocon2027_lac_v4_model_699.pt"),
    )
    p.add_argument("--task", default="Robot-RC2027Strict-v0")
    p.add_argument("--level", type=int, default=7)
    p.add_argument("--max-steps", type=int, default=650)
    p.add_argument("--goal-dx", type=float, default=4.45)
    p.add_argument("--out-dir", default=str(PROJECT_ROOT / "artifacts/videos_48v"))
    args = p.parse_args()

    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    task_id = args.task
    env_cfg = load_env_cfg(task_id, play=True)
    env_cfg.scene.num_envs = 1
    if env_cfg.scene.terrain is not None:
        env_cfg.scene.terrain.num_envs = 1
        tg = env_cfg.scene.terrain.terrain_generator
        assert tg is not None
        tg.curriculum = True
        tg.num_rows = 8
        tg.num_cols = 5
    env_cfg.viewer = ViewerConfig(
        origin_type=ViewerConfig.OriginType.ASSET_BODY,
        entity_name="robot",
        body_name="base_link",
        lookat=(0.35, 0.0, -0.04),
        distance=2.55,
        elevation=-22.0,
        azimuth=138.0,
        height=540,
        width=960,
        max_extra_envs=0,
    )
    env_cfg.terminations.pop("goal_reached", None)

    env = ManagerBasedRlEnv(cfg=env_cfg, device=device, render_mode="rgb_array")
    terrain = env.scene.terrain
    assert terrain is not None and terrain.terrain_origins is not None
    lvl = max(0, min(args.level, int(terrain.terrain_origins.shape[0]) - 1))

    agent_cfg = load_rl_cfg(task_id)
    env_wrapped = RslRlVecEnvWrapper(env, clip_actions=agent_cfg.clip_actions)
    runner = MjlabOnPolicyRunner(env_wrapped, asdict(agent_cfg), device=device)
    runner.load(str(args.ckpt), load_cfg={"actor": True}, strict=True, map_location=device)
    policy = runner.get_inference_policy(device=device)

    robot_ent = env.scene["robot"]
    cmd = env.command_manager.get_term("twist")
    term_mgr = env.termination_manager
    term_names = [t for t in term_mgr.active_terms if t != "time_out"]
    fps = int(round(1.0 / env.step_dt))

    out_dir = pathlib.Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for old_mp4 in out_dir.glob("*.mp4"):
        old_mp4.unlink()

    showcase_frames: list[np.ndarray] = []

    for col_idx, cname in enumerate(COLS):
        got_pass = False
        got_fail = False
        tries = COL_MAX_TRIES.get(cname, 6)

        for try_i in range(tries):
            if got_pass and got_fail:
                break
            seed = 200 + col_idx * 41 + try_i
            col_goal_dx = max(args.goal_dx, 5.95) if col_idx == 1 else args.goal_dx
            passed, max_dx, fail_reason, raw_frames = _run_and_render_episode(
                env, env_wrapped, policy, terrain, robot_ent, cmd, term_mgr, term_names,
                lvl, col_idx, seed, args.max_steps, col_goal_dx,
            )
            outcome = "PASS" if passed else "FAIL"
            want_this = (passed and not got_pass) or ((not passed) and not got_fail)
            print(
                f"[TRY ] {cname:12s} try={try_i+1}/{tries} seed={seed} -> {outcome} "
                f"max_dx={max_dx:.2f}m ({'keep' if want_this else 'dup'})",
                flush=True,
            )
            if not want_this:
                continue

            if passed:
                got_pass = True
            else:
                got_fail = True

            labeled: list[np.ndarray] = []
            for f_idx, (rgb, f_dx, f_pz) in enumerate(raw_frames):
                tag = f"{cname} | Level {lvl} | {outcome}"
                if not passed:
                    tag += f" ({fail_reason})"
                info = f"{tag} | t={f_idx * env.step_dt:4.1f}s | dx={f_dx:4.2f}m | z={f_pz:.2f}m"
                labeled.append(_overlay_banner(rgb, info, is_pass=passed))

            if labeled:
                labeled.extend([labeled[-1]] * int(fps * 0.5))

            clip_path = out_dir / f"{cname}_{outcome}.mp4"
            media.write_video(str(clip_path), labeled, fps=fps)
            print(
                f"[CLIP] {clip_path.name:24s} | frames={len(labeled)} | "
                f"reason={'goal_reached' if passed else fail_reason}",
                flush=True,
            )
            showcase_frames.extend(labeled)
            if labeled:
                h, w, c = labeled[0].shape
                showcase_frames.extend([np.zeros((h, w, c), dtype=np.uint8)] * int(fps * 0.3))

    if showcase_frames:
        all_path = out_dir / f"rc2027_level{lvl}_pass_and_fail_all.mp4"
        media.write_video(str(all_path), showcase_frames, fps=fps)
        print(f"[SAVED COMBINED] {all_path} ({len(showcase_frames)} frames @ {fps} FPS)", flush=True)

    env.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
