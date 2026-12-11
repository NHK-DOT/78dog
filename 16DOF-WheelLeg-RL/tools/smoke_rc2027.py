"""Smoke test the RC2027 strict 5-track task: build, step, and report per-track gate/death."""
import sys
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

import robot  # noqa: F401
from mjlab.envs import ManagerBasedRlEnv
from mjlab.tasks.registry import load_env_cfg

DEVICE = "cuda:0" if torch.cuda.is_available() else "cpu"
cfg = load_env_cfg("Robot-RC2027Strict-v0")
cfg.scene.num_envs = 10
cfg.scene.terrain.num_envs = 10
cfg.scene.terrain.terrain_generator.num_rows = 2
env = ManagerBasedRlEnv(cfg, device=DEVICE)
print("action dim:", env.action_manager.total_action_dim)
for g, d in env.observation_manager.group_obs_dim.items():
    print(" obs", g, d)
obs, _ = env.reset()
terr = env.scene.terrain
types = terr.terrain_types.tolist()
print("terrain_types:", types, "levels:", terr.terrain_levels.tolist())
actions = torch.zeros((env.num_envs, env.action_manager.total_action_dim), device=DEVICE)
term_total = torch.zeros(env.num_envs)
for i in range(120):
    obs, rew, term, trunc, _ = env.step(actions)
    term_total += term.float().cpu()
robot_ = env.scene["robot"]
z = (robot_.data.root_link_pos_w[:, 2] - env.scene.env_origins[:, 2]).tolist()
print("finite actor:", bool(torch.isfinite(obs["actor"]).all()))
print("per-env (col, base_z, terminations):")
for c, zz, t in zip(types, z, term_total.tolist()):
    print(f"  col={c} z={zz:.3f} term={int(t)}")

# Stress-test LAC curriculum resets including NaN position safety and track reallocation
all_ids = torch.arange(env.num_envs, device=DEVICE, dtype=torch.long)
for step_idx in range(30):
    env.episode_length_buf[:] = 250
    pos_w = robot_.data.root_link_pos_w.clone()
    is_easy = (terr.terrain_types == 0) | (terr.terrain_types == 4)
    pos_w[is_easy, 0] = terr.env_origins[is_easy, 0] + 5.0
    if step_idx == 10:
        pos_w[0, 0] = float("nan")
    robot_.write_root_link_pose_to_sim(torch.cat([pos_w, robot_.data.root_link_quat_w], dim=-1))
    env.sim.forward()
    env._reset_idx(all_ids)
lac_st = getattr(terr, "_rc2027_lac_state")
probs = [float(x) for x in lac_st["alloc_probs"].tolist()]
assert all(torch.isfinite(torch.tensor(probs))), f"non-finite LAC probs: {probs}"
assert abs(sum(probs) - 1.0) < 1e-4, f"LAC probs sum != 1: {probs}"
assert probs[1] > probs[0] and probs[3] > probs[4], f"expected struggling cols > mastered cols: {probs}"
print("LAC stress test alloc_probs:", [round(p, 4) for p in probs])

env.close()
print("RC2027 smoke done")
