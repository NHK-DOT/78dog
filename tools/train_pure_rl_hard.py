"""纯 RL 真高难 4 赛道组合长训启动脚本（支持函数等价维度扩展热启：326->347 Actor, 333->354 Critic）。"""

from __future__ import annotations

import argparse
from dataclasses import asdict
from datetime import datetime
import pathlib
import sys

import torch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from mjlab.envs import ManagerBasedRlEnv
from mjlab.rl import MjlabOnPolicyRunner, RslRlVecEnvWrapper
from mjlab.tasks.registry import load_env_cfg, load_rl_cfg


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", default="Robot-FullObstacleStepStone-v0")
    parser.add_argument("--num-envs", type=int, default=2048)
    parser.add_argument("--max-iterations", type=int, default=350)
    parser.add_argument("--save-interval", type=int, default=50)
    parser.add_argument(
        "--warmstart",
        default=r"E:\lunzu-rl\16DOF-WheelLeg-RL\logs\rsl_rl\robot_full_obstacle_stepstone\warmstart_v2\model_0.pt",
        help="Optional warm-start checkpoint (loads actor & critic weights only, fresh optimizer & curriculum)",
    )
    parser.add_argument("--min-log-std", type=float, default=-0.55, help="Floor on log_std to ensure exploration")
    parser.add_argument("--lr", type=float, default=0.0, help="Optional override learning rate (>0)")
    parser.add_argument("--device", default="cuda:0")
    args = parser.parse_args()

    env_cfg = load_env_cfg(args.task, play=False)
    env_cfg.scene.num_envs = args.num_envs
    if env_cfg.scene.terrain is not None:
        env_cfg.scene.terrain.num_envs = args.num_envs

    agent_cfg = load_rl_cfg(args.task)
    agent_cfg.max_iterations = args.max_iterations
    agent_cfg.save_interval = args.save_interval
    if args.lr > 0.0:
        agent_cfg.algorithm.learning_rate = args.lr

    ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    log_dir = pathlib.Path("logs/rsl_rl/robot_full_obstacle_stepstone") / f"{ts}_hard4tracks"
    log_dir.mkdir(parents=True, exist_ok=True)
    print(f"[INFO] Log dir: {log_dir.resolve()}")

    env = ManagerBasedRlEnv(cfg=env_cfg, device=args.device)
    env_wrapped = RslRlVecEnvWrapper(env, clip_actions=agent_cfg.clip_actions)
    runner = MjlabOnPolicyRunner(env_wrapped, asdict(agent_cfg), log_dir=str(log_dir), device=args.device)

    if args.warmstart and pathlib.Path(args.warmstart).exists():
        print(f"[INFO] Loading warm-start actor/critic weights from {args.warmstart}")
        runner.load(
            args.warmstart,
            load_cfg={"actor": True, "critic": True},
            strict=True,
            map_location=args.device,
        )
        # 重置课程步数与迭代计数，并给 log_std 设下限，保证策略对新障碍（真碰撞限高/独木桥/30cm深沟/14cm高墙）有充足探索
        env.common_step_counter = 0
        runner.current_learning_iteration = 0
        with torch.no_grad():
            for name, param in runner.alg.actor.named_parameters():
                if "log_std" in name:
                    param.clamp_(min=args.min_log_std)
                    print(f"[INFO] Clamped {name} min={args.min_log_std:.2f} -> mean={param.mean().item():.3f}")

    runner.learn(num_learning_iterations=args.max_iterations, init_at_random_ep_len=True)
    env.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
