"""Append the RC2027 strict env cfg tail to env_cfgs.py (idempotent)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
cfg = ROOT / "src" / "robot" / "config" / "env_cfgs.py"
tail = ROOT / "src" / "robot" / "config" / "env_cfgs_rc2027_tail.txt"
text = cfg.read_text(encoding="utf-8")
if "def rc2027_strict_env_cfg" not in text:
    body = tail.read_text(encoding="utf-8")
    body = body.replace(
        '    cfg.metrics.pop("stone_coverage", None)\n'
        '    cfg.metrics["reward_gate"] = MetricsTermCfg(func=rc2027_strict_reward_gate_metric)\n',
        '    cfg.metrics.pop("stone_coverage", None)\n'
        '    cfg.metrics["reward_gate"] = MetricsTermCfg(func=rc2027_strict_reward_gate_metric, params={})\n',
    )
    cfg.write_text(text.rstrip("\n") + "\n" + body, encoding="utf-8")
    print("[OK] appended rc2027_strict_env_cfg")
else:
    print("[SKIP] already present")

init = ROOT / "src" / "robot" / "__init__.py"
t = init.read_text(encoding="utf-8")
if "rc2027_strict_env_cfg" not in t:
    t = t.replace("    full_obstacle_stepstone_env_cfg,\n)", "    full_obstacle_stepstone_env_cfg,\n    rc2027_strict_env_cfg,\n)", 1)
    t = t.replace("    full_obstacle_stepstone_ppo_runner_cfg,\n)", "    full_obstacle_stepstone_ppo_runner_cfg,\n    rc2027_strict_ppo_runner_cfg,\n)", 1)
    t = t.rstrip() + (
        '\n\n# RC2027 严格五赛道：独木桥/梅花桩(掉落即死,仅板/桩上有奖) + 轮胎(抬腿x2) + 限高架 + 高墙(抬腿x2)\n'
        'register_mjlab_task(\n'
        '    task_id="Robot-RC2027Strict-v0",\n'
        '    env_cfg=rc2027_strict_env_cfg(),\n'
        '    play_env_cfg=rc2027_strict_env_cfg(play=True),\n'
        '    rl_cfg=rc2027_strict_ppo_runner_cfg(),\n'
        ')\n'
    )
    init.write_text(t, encoding="utf-8")
    print("[OK] registered task")

rl = ROOT / "src" / "robot" / "config" / "rl_cfg.py"
r = rl.read_text(encoding="utf-8")
if "rc2027_strict_ppo_runner_cfg" not in r:
    r = r.rstrip() + (
        '\n\n\ndef rc2027_strict_ppo_runner_cfg() -> RslRlOnPolicyRunnerCfg:\n'
        '    """RC2027 严格五赛道任务（actor 观测 347 维）。"""\n'
        '    cfg = stepstone_ppo_runner_cfg()\n'
        '    cfg.experiment_name = "robot_rc2027_strict"\n'
        '    return cfg\n'
    )
    rl.write_text(r, encoding="utf-8")
    print("[OK] rl cfg")
