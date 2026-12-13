"""Train SuperMimic with one learner and one or two 78dog collectors."""
import argparse
from dataclasses import asdict
import json
import math
from pathlib import Path
import sys

import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from agents.dog78 import Dog78Runner, GUIDED_SPEC, read_checkpoint
from agents.supermimic import ExecutionConfig, SuperMimicConfig


def recipe(smoke, guided=False):
    cfg = _recipe(smoke)
    if guided:
        cfg.action_noise = 0.
        cfg.warmup_iterations = 0 if smoke else 20
        cfg.critic_warmup_iterations = 0
        cfg.actor_ramp_iterations = 1 if smoke else 20
        cfg.actor_lr_scale = 3.
    return cfg


def _recipe(smoke):
    common = dict(driver_frac=0., expert_frac=0., compile_imagination=False)
    if smoke:
        return SuperMimicConfig(**common, wm_hidden=(96, 96), wm_batch=32, wm_window=4,
                                wm_updates=2, imag_batch=32, horizon=6, critic_epochs=1,
                                critic_minibatches=2, critic_warmup_iterations=0,
                                actor_ramp_iterations=1, replay_capacity=64, archive_size=128)
    return SuperMimicConfig(**common, wm_hidden=(512, 512, 512), wm_batch=512,
                            wm_updates=4, imag_batch=1024, horizon=24, critic_epochs=3,
                            warmup_iterations=100, critic_warmup_iterations=50,
                            replay_capacity=512, archive_size=8192, actor_ramp_iterations=150)


def train(args):
    from agents.env78 import Dog78Env
    from agents.joint78 import JointRC

    guided = args.teacher is not None
    cfg = recipe(args.smoke, guided)
    execution = ExecutionConfig(wm_compile=False, cuda_graph=False, fused_adam=True,
                                imag_microbatch=1024, critic_microbatch=8192)
    env = (JointRC if args.joint else Dog78Env)(args.course, args.num_envs, args.seed,
                                                strict_rewards=args.strict_rewards, guided=guided,
                                                level=args.level)
    runner = None
    try:
        args.output.mkdir(parents=True, exist_ok=False)
        if guided:
            from agents.guided78 import GuidedRunner
            runner = GuidedRunner(env, cfg, execution=execution, log_dir=args.output,
                                  teacher=args.teacher, level=args.level, residual=args.residual)
            if args.init_dynamics:
                runner.initialize_dynamics(args.init_dynamics)
        else:
            runner = Dog78Runner(env, cfg, execution=execution, log_dir=args.output)
        if args.joint and args.smoke:
            runner.replay.audit_shards = True
        if args.resume or args.init_actor:
            runner.load(args.resume or args.init_actor, continue_run=args.resume is not None)
        settings = dict(args=vars(args), spec=asdict(runner.spec), config=asdict(cfg), execution=asdict(execution),
                        torch=torch.__version__, gpu=torch.cuda.get_device_name(), start=runner.iteration)
        if args.joint:
            settings["joint"] = env.assignment
        if guided:
            settings["teacher_sha256"] = runner.guide.digest
        (args.output / "settings.json").write_text(json.dumps(settings, default=str, indent=2))
        stop = runner.iteration + args.iterations
        runner.configure_logging(target_iteration=stop, log_interval=1 if args.smoke else 10)
        with (args.output / "metrics.jsonl").open("x", buffering=1) as log:
            while runner.iteration < stop:
                # Read audit counters before the next update mutates replay state.
                window = 1 if args.joint and args.smoke else 10
                size = min(window, args.save_interval - runner.iteration % args.save_interval,
                           stop - runner.iteration)
                for row in runner.learn(size):
                    if args.joint and args.smoke:
                        for i, gpu in enumerate(env.assignment["gpus"]):
                            row[f"joint/gpu{gpu}_draws"] = int(runner.replay.shard_draws[i])
                            row[f"joint/gpu{gpu}_transitions"] = runner.replay.clock * env.half
                    invalid = {k: v for k, v in row.items() if not math.isfinite(v)}
                    if invalid:
                        raise FloatingPointError(f"Invalid training metrics at {row['iteration']}: {invalid}")
                    print(json.dumps(row, allow_nan=False), file=log)
                if runner.iteration == stop or runner.iteration % args.save_interval == 0:
                    path = args.output / f"sm78_{runner.iteration:06d}.pt"
                    partial = path.with_suffix(".tmp")
                    runner.save(partial)
                    partial.replace(path)
                    print(f"Saved {path}", flush=True)
    finally:
        if runner is not None:
            runner.close()
        env.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--course", choices=("flat", "rc2027"), required=True)
    p.add_argument("--num-envs", type=int, default=100)
    p.add_argument("--joint", action="store_true", help="Split total RC2027 environments over two GPUs")
    p.add_argument("--teacher", type=Path, help="Frozen 347-input MoE for SuperMimic distillation")
    p.add_argument("--residual", action="store_true", help="Embed MoE as a frozen action prior without takeover")
    p.add_argument("--level", type=int, help="Fix RC2027 training to one terrain level")
    p.add_argument("--strict-rewards", action="store_true",
                   help="Learn the RC2027Strict reward and episode end from real transitions")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--iterations", type=int, required=True, help="Additional iterations")
    p.add_argument("--save-interval", type=int, default=250)
    p.add_argument("--output", type=Path, required=True, help="New run directory")
    p.add_argument("--smoke", action="store_true", help="Tiny model and no warmup, for diagnostics only")
    source = p.add_mutually_exclusive_group()
    source.add_argument("--resume", type=Path)
    source.add_argument("--init-actor", type=Path)
    source.add_argument("--init-dynamics", type=Path, help="Transfer a guided world model and critic")
    args = p.parse_args()
    if (args.residual or args.init_dynamics) and not args.teacher:
        p.error("Residual training and guided dynamics transfer require --teacher")
    if args.teacher and (args.strict_rewards or not args.teacher.is_file()):
        p.error("Provide an existing teacher checkpoint without --strict-rewards")
    if args.level is not None and (args.course != "rc2027" or args.level < 0):
        p.error("--level requires an RC2027 level >= 0")
    if args.strict_rewards and args.course != "rc2027":
        p.error("--strict-rewards requires --course rc2027")
    if min(args.num_envs, args.iterations, args.save_interval) < 1 or args.output.exists():
        p.error("Use positive counts and a new output directory")
    if args.resume or args.init_actor:
        data = read_checkpoint(args.resume or args.init_actor)
        if bool(data.get("residual")) != args.residual:
            p.error("Match --residual to the saved policy architecture")
        if args.resume and args.strict_rewards != data.get("strict_rewards", False):
            p.error("Reward mode changed. Use --init-actor instead of --resume.")
        if args.resume and (args.course != data["course"] or data["config"] != asdict(recipe(args.smoke, bool(args.teacher)))
                            or bool(args.teacher) != (data["format"] == GUIDED_SPEC.model_id)):
            p.error("Resume requires identical course and recipe. Use --init-actor for transfer.")
        del data
    train(args)


if __name__ == "__main__":
    main()
