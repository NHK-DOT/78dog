"""Evaluate a trained checkpoint per column (0..4) in Robot-RC2027Strict-v0."""
import argparse
from dataclasses import asdict
import pathlib
import sys
import torch

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

import robot  # noqa: F401
from mjlab.envs import ManagerBasedRlEnv
from mjlab.rl import MjlabOnPolicyRunner, RslRlVecEnvWrapper
from mjlab.tasks.registry import load_env_cfg, load_rl_cfg

COLS = ("0_bridge", "1_stepstones", "2_tires", "3_gantry", "4_high_wall")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--task", default="Robot-RC2027Strict-v0")
    p.add_argument("--ckpt", required=True)
    p.add_argument("--level", type=int, default=7)
    p.add_argument("--envs-per-col", type=int, default=8)
    p.add_argument("--steps", type=int, default=650)
    args = p.parse_args()

    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    env_cfg = load_env_cfg(args.task, play=True)
    num_envs = args.envs_per_col * 5
    env_cfg.scene.num_envs = num_envs
    env_cfg.scene.terrain.num_envs = num_envs
    tg = env_cfg.scene.terrain.terrain_generator
    lvl = max(0, min(args.level, tg.num_rows - 1))

    env = ManagerBasedRlEnv(cfg=env_cfg, device=device)
    agent_cfg = load_rl_cfg(args.task)
    env_wrapped = RslRlVecEnvWrapper(env, clip_actions=agent_cfg.clip_actions)
    runner = MjlabOnPolicyRunner(env_wrapped, asdict(agent_cfg), device=device)
    runner.load(str(args.ckpt), load_cfg={"actor": True}, strict=True, map_location=device)
    policy = runner.get_inference_policy(device=device)

    terrain = env.scene.terrain
    for i in range(num_envs):
        terrain.terrain_levels[i] = lvl
        terrain.terrain_types[i] = i // args.envs_per_col
    terrain.env_origins[:] = terrain.terrain_origins[terrain.terrain_levels, terrain.terrain_types]

    obs_td, _ = env_wrapped.reset()
    robot_ent = env.scene["robot"]
    cmd = env.command_manager.get_term("twist")

    max_dx = torch.zeros(num_envs, device=device)
    done_ever = torch.zeros(num_envs, dtype=torch.bool, device=device)
    goal_ever = torch.zeros(num_envs, dtype=torch.bool, device=device)
    fail_ever = torch.zeros(num_envs, dtype=torch.bool, device=device)

    term_mgr = env.termination_manager
    term_names = list(term_mgr.active_terms)
    term_counts = {c: {n: 0 for n in term_names} for c in range(5)}
    min_z = torch.full((num_envs,), 99.0, device=device)
    max_abs_dy = torch.zeros(num_envs, device=device)

    for _ in range(args.steps):
        if hasattr(cmd, "vel_command_b"):
            cmd.vel_command_b[:, 0] = 0.60
            cmd.vel_command_b[:, 1] = 0.0
            cmd.vel_command_b[:, 2] = 0.0
        with torch.inference_mode():
            act = policy(obs_td)
        obs_td, _, dones, extras = env_wrapped.step(act)
        dx = robot_ent.data.root_link_pos_w[:, 0] - terrain.env_origins[:, 0]
        dy = torch.abs(robot_ent.data.root_link_pos_w[:, 1] - terrain.env_origins[:, 1])
        pz = robot_ent.data.root_link_pos_w[:, 2]
        active = ~done_ever
        max_dx = torch.where(active, torch.maximum(max_dx, dx), max_dx)
        min_z = torch.where(active, torch.minimum(min_z, pz), min_z)
        max_abs_dy = torch.where(active, torch.maximum(max_abs_dy, dy), max_abs_dy)
        goal_now = term_mgr.get_term("goal_reached").bool()
        goal_ever |= active & goal_now
        fail_ever |= active & (dones.bool() & (~goal_now))
        newly_done = active & dones.bool()
        if bool(newly_done.any()):
            for t_name in term_names:
                t_mask = newly_done & term_mgr.get_term(t_name).bool()
                if bool(t_mask.any()):
                    for idx_e in torch.nonzero(t_mask, as_tuple=False).flatten().tolist():
                        term_counts[idx_e // args.envs_per_col][t_name] += 1
        done_ever |= dones.bool()
        if bool(done_ever.all()):
            break

    print(f"\n=== Eval {args.task} @ Level {lvl} ({pathlib.Path(args.ckpt).name}) ===")
    for c_idx, cname in enumerate(COLS):
        s = c_idx * args.envs_per_col
        e = (c_idx + 1) * args.envs_per_col
        g_rate = float(goal_ever[s:e].float().mean().item())
        f_rate = float(fail_ever[s:e].float().mean().item())
        m_dx = float(max_dx[s:e].mean().item())
        mz = float(min_z[s:e].mean().item())
        mdy = float(max_abs_dy[s:e].mean().item())
        reasons = {k: v for k, v in term_counts[c_idx].items() if v > 0}
        print(
            f"  col {c_idx} ({cname:12s}): goal={g_rate*100:5.1f}% | fail={f_rate*100:5.1f}% | "
            f"mean_max_dx={m_dx:5.2f} m | min_z={mz:.3f} | max_dy={mdy:.3f} | terms={reasons}"
        )
    env.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
