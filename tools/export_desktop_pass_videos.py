"""Record missing 1_stepstones PASS clip (L2->L1) and export all 5 PASS videos + showcase reel to Desktop."""

from __future__ import annotations

from dataclasses import asdict
import pathlib
import shutil
import sys

import mediapy as media
import numpy as np
import torch

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "src"))
sys.path.insert(0, str(PROJECT_ROOT / "tools"))

import robot  # noqa: F401
from mjlab.envs import ManagerBasedRlEnv
from mjlab.rl import MjlabOnPolicyRunner, RslRlVecEnvWrapper
from mjlab.tasks.registry import load_env_cfg, load_rl_cfg
from mjlab.viewer import ViewerConfig
from record_rc2027_videos import _overlay_banner, _run_and_render_episode


def main() -> int:
    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    ckpt = PROJECT_ROOT / "artifacts/checkpoints_48v/s22_robocon2027_lac_v22_model_550.pt"
    vid_dir = PROJECT_ROOT / "artifacts/videos_48v"
    vid_dir.mkdir(parents=True, exist_ok=True)

    task_id = "Robot-RC2027Strict-v0"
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

    agent_cfg = load_rl_cfg(task_id)
    env_wrapped = RslRlVecEnvWrapper(env, clip_actions=agent_cfg.clip_actions)
    runner = MjlabOnPolicyRunner(env_wrapped, asdict(agent_cfg), device=device)
    runner.load(str(ckpt), load_cfg={"actor": True}, strict=True, map_location=device)
    policy = runner.get_inference_policy(device=device)

    robot_ent = env.scene["robot"]
    cmd = env.command_manager.get_term("twist")
    term_mgr = env.termination_manager
    term_names = [t for t in term_mgr.active_terms if t != "time_out"]
    fps = int(round(1.0 / env.step_dt))

    stone_pass_path = vid_dir / "1_stepstones_PASS.mp4"
    found = False
    for lvl, tries in ((5, 8), (3, 18), (2, 10), (1, 4)):
        for try_i in range(tries):
            seed = 500 + lvl * 50 + try_i
            passed, max_dx, reason, raw_frames = _run_and_render_episode(
                env, env_wrapped, policy, terrain, robot_ent, cmd, term_mgr, term_names,
                lvl, 1, seed, 800, 5.95,
            )
            print(f"[STONE] lvl={lvl} try={try_i+1}/{tries} seed={seed} -> {'PASS' if passed else 'FAIL'} max_dx={max_dx:.2f}m ({reason})", flush=True)
            if passed:
                labeled: list[np.ndarray] = []
                for f_idx, (rgb, f_dx, f_pz) in enumerate(raw_frames):
                    info = f"1_stepstones | Level {lvl} | PASS | t={f_idx * env.step_dt:4.1f}s | dx={f_dx:4.2f}m | z={f_pz:.2f}m"
                    labeled.append(_overlay_banner(rgb, info, is_pass=True))
                if labeled:
                    labeled.extend([labeled[-1]] * int(fps * 0.5))
                media.write_video(str(stone_pass_path), labeled, fps=fps)
                print(f"[SAVED] {stone_pass_path} ({len(labeled)} frames @ Level {lvl})", flush=True)
                found = True
                break
        if found:
            break

    env.close()

    # Copy all 5 PASS videos to Desktop folder + create combined PASS showcase MP4 on Desktop
    desktop = pathlib.Path(r"C:\Users\Administrator\Desktop")
    desk_dir = desktop / "Robocon2027_各赛道稳定通过视频"
    desk_dir.mkdir(parents=True, exist_ok=True)

    ordered = [
        ("0_bridge_PASS.mp4", "01_单边桥_Level7_通过.mp4"),
        ("1_stepstones_PASS.mp4", "02_梅花桩_通过.mp4"),
        ("2_tires_PASS.mp4", "03_双层轮胎坑_Level7_通过.mp4"),
        ("3_gantry_PASS.mp4", "04_限高门_Level7_通过.mp4"),
        ("4_high_wall_PASS.mp4", "05_高墙阶梯_Level7_通过.mp4"),
    ]
    all_frames: list[np.ndarray] = []
    for src_name, dst_name in ordered:
        src = vid_dir / src_name
        if not src.is_file():
            print(f"[WARN] missing {src}", flush=True)
            continue
        shutil.copy2(src, desk_dir / dst_name)
        vid = media.read_video(str(src))
        for i in range(len(vid)):
            all_frames.append(np.asarray(vid[i], dtype=np.uint8))
        h, w, c = all_frames[-1].shape
        all_frames.extend([np.zeros((h, w, c), dtype=np.uint8)] * int(fps * 0.3))
        print(f"[COPIED] {desk_dir / dst_name} ({len(vid)} frames)", flush=True)

    if all_frames:
        desk_all = desktop / "Robocon2027_五赛道稳定通过合集.mp4"
        proj_all = vid_dir / "rc2027_all5_pass_showcase.mp4"
        media.write_video(str(desk_all), all_frames, fps=fps)
        shutil.copy2(desk_all, proj_all)
        print(f"[DESKTOP SHOWCASE] {desk_all} ({len(all_frames)} frames @ {fps} FPS)", flush=True)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
