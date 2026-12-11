"""Unified progressive RL training launcher for the 38.3 kg ``dog`` wheel-leg robot.

Features:
- Writes TensorBoard tfevents + ``run.json`` metadata under ``logs/rsl_rl/<exp_name>/``
  so ``train-kline.pyz`` automatically discovers and labels each run live.
- Supports exact checkpoint ``--resume`` (same obs/action dims + optimizer state)
  as well as function-preserving ``--warmstart`` across stages where observation
  vectors grow by appending new sensor channels (e.g. 53 -> 326 -> 347 for Actor,
  333 -> 354 for Critic).
"""

from __future__ import annotations

import argparse
from dataclasses import asdict
from datetime import datetime
import json
import pathlib
import sys

import torch

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import robot  # noqa: F401 - registers Robot-* tasks
from mjlab.envs import ManagerBasedRlEnv
from mjlab.rl import MjlabOnPolicyRunner, RslRlVecEnvWrapper
from mjlab.tasks.registry import load_env_cfg, load_rl_cfg


def _transfer_state_dict_prefix(target_module: torch.nn.Module, src_sd: dict[str, torch.Tensor]) -> list[str]:
    """Copy matching tensors and prefix-pad expanded first-layer input Linear weights."""
    dst_sd = target_module.state_dict()
    notes: list[str] = []
    with torch.no_grad():
        for k, dst_t in dst_sd.items():
            if k not in src_sd:
                notes.append(f"skip missing {k}")
                continue
            src_t = src_sd[k].to(device=dst_t.device, dtype=dst_t.dtype)
            if src_t.shape == dst_t.shape:
                dst_t.copy_(src_t)
            elif src_t.ndim == 2 and dst_t.ndim == 2 and src_t.shape[0] == dst_t.shape[0] and src_t.shape[1] < dst_t.shape[1]:
                # Expanded observation input dimension: preserve existing feature columns, tiny init for new sensor columns
                dst_t.normal_(mean=0.0, std=1e-3)
                dst_t[:, : src_t.shape[1]].copy_(src_t)
                notes.append(f"expanded {k}: {tuple(src_t.shape)} -> {tuple(dst_t.shape)}")
            else:
                notes.append(f"shape mismatch skipped {k}: {tuple(src_t.shape)} vs {tuple(dst_t.shape)}")
    target_module.load_state_dict(dst_sd, strict=True)
    return notes


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", required=True, help="Registered task ID, e.g. Robot-Flat-v0")
    parser.add_argument("--exp-name", default="", help="Log group under logs/rsl_rl/ (default: dog_<task>)")
    parser.add_argument("--run-tag", default="v1", help="Short suffix for the run folder")
    parser.add_argument("--notes", default="", help="Run notes shown in train-kline UI")
    parser.add_argument("--num-envs", type=int, default=2048)
    parser.add_argument("--max-iterations", type=int, default=400)
    parser.add_argument("--save-interval", type=int, default=50)
    parser.add_argument("--lr", type=float, default=0.0, help="Override learning rate if > 0")
    parser.add_argument("--entropy-coef", type=float, default=-1.0, help="Override entropy_coef if >= 0")
    parser.add_argument("--desired-kl", type=float, default=0.0, help="Override desired_kl if > 0")
    parser.add_argument("--ccd-iterations", type=int, default=0, help="Override Mujoco ccd_iterations if > 0")
    parser.add_argument("--resume", default="", help="Full resume checkpoint (actor+critic+optimizer)")
    parser.add_argument("--warmstart", default="", help="Warm-start actor/critic weights (supports obs expansion)")
    parser.add_argument("--min-log-std", type=float, default=-0.65, help="Floor on log_std after warmstart")
    parser.add_argument("--max-log-std", type=float, default=0.25, help="Ceiling on log_std after warmstart")
    parser.add_argument("--device", default="cuda:0")
    args = parser.parse_args()

    env_cfg = load_env_cfg(args.task, play=False)
    env_cfg.scene.num_envs = args.num_envs
    if env_cfg.scene.terrain is not None:
        env_cfg.scene.terrain.num_envs = args.num_envs
    if args.ccd_iterations > 0:
        env_cfg.sim.mujoco.ccd_iterations = args.ccd_iterations

    agent_cfg = load_rl_cfg(args.task)
    exp_name = args.exp_name or ("dog_" + agent_cfg.experiment_name.removeprefix("robot_"))
    agent_cfg.experiment_name = exp_name
    agent_cfg.max_iterations = args.max_iterations
    agent_cfg.save_interval = args.save_interval
    if args.lr > 0.0:
        agent_cfg.algorithm.learning_rate = args.lr
    if args.entropy_coef >= 0.0:
        agent_cfg.algorithm.entropy_coef = args.entropy_coef
    if args.desired_kl > 0.0:
        agent_cfg.algorithm.desired_kl = args.desired_kl

    ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    log_dir = PROJECT_ROOT / "logs" / "rsl_rl" / exp_name / f"{ts}_{args.run_tag}"
    log_dir.mkdir(parents=True, exist_ok=True)

    run_meta = {
        "name": f"{exp_name}/{args.run_tag}",
        "task": args.task,
        "num_envs": args.num_envs,
        "max_iterations": args.max_iterations,
        "save_interval": args.save_interval,
        "seed": env_cfg.seed,
        "notes": args.notes or f"{args.task} ({args.num_envs} envs)",
    }
    (log_dir / "run.json").write_text(json.dumps(run_meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[INFO] Task={args.task} | envs={args.num_envs} | iters={args.max_iterations} | log_dir={log_dir}")

    env = ManagerBasedRlEnv(cfg=env_cfg, device=args.device)
    env_wrapped = RslRlVecEnvWrapper(env, clip_actions=agent_cfg.clip_actions)
    runner = MjlabOnPolicyRunner(env_wrapped, asdict(agent_cfg), log_dir=str(log_dir), device=args.device)

    if args.resume:
        ckpt_path = pathlib.Path(args.resume)
        assert ckpt_path.is_file(), f"Resume checkpoint not found: {ckpt_path}"
        print(f"[INFO] Resuming full training state from {ckpt_path}")
        runner.load(str(ckpt_path), map_location=args.device)
        if args.lr > 0.0:
            runner.alg.learning_rate = args.lr
            for pg in runner.alg.optimizer.param_groups:
                pg["lr"] = args.lr
        if args.max_log_std < 0.24:
            with torch.no_grad():
                for name, param in runner.alg.actor.named_parameters():
                    if "std" in name:
                        param.clamp_(max=args.max_log_std)
                        print(f"  [resume] clamped {name} max={args.max_log_std:.2f} -> mean={param.mean().item():.3f}")
        env.common_step_counter = int(runner.current_learning_iteration) * int(agent_cfg.num_steps_per_env)
    elif args.warmstart:
        ckpt_path = pathlib.Path(args.warmstart)
        assert ckpt_path.is_file(), f"Warmstart checkpoint not found: {ckpt_path}"
        print(f"[INFO] Warm-starting actor & critic from {ckpt_path}")
        raw_ckpt = torch.load(str(ckpt_path), map_location=args.device, weights_only=False)
        if "actor_state_dict" in raw_ckpt:
            a_notes = _transfer_state_dict_prefix(runner.alg.actor, raw_ckpt["actor_state_dict"])
            c_notes = _transfer_state_dict_prefix(runner.alg.critic, raw_ckpt["critic_state_dict"])
            for n in a_notes + c_notes:
                print(f"  [warmstart] {n}")
        else:
            runner.load(str(ckpt_path), load_cfg={"actor": True, "critic": True}, strict=False, map_location=args.device)
        env.common_step_counter = 0
        runner.current_learning_iteration = 0
        with torch.no_grad():
            for name, param in runner.alg.actor.named_parameters():
                if "std" in name:
                    param.clamp_(min=args.min_log_std, max=args.max_log_std)
                    print(f"  [warmstart] clamped {name} -> mean={param.mean().item():.3f}")

    runner.learn(num_learning_iterations=args.max_iterations, init_at_random_ep_len=True)
    env.close()
    print(f"[DONE] Finished training: {log_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
