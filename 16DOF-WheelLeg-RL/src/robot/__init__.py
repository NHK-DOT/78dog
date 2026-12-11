from mjlab.tasks.registry import register_mjlab_task
from .config.env_cfgs import (
    flat_env_cfg,
    rough_env_cfg,
    crawl_env_cfg,
    stepstone_env_cfg,
    gapcourse_env_cfg,
    slalom_env_cfg,
    combo_env_cfg,
    rough_stepstone_env_cfg,
    full_obstacle_stepstone_env_cfg,
    rc2027_strict_env_cfg,
    rc2027_cmd_env_cfg,
    rc2027_plan_env_cfg,
    rc2027_plan_cnn_env_cfg,
    rc2027_cmd_cnn_env_cfg,
    rc2027_line_cmd_env_cfg,
    rc2027_line_cmd_cnn_env_cfg,
    rc2027_line_plan_cnn_env_cfg,
)
from .config.rl_cfg import (
    flat_ppo_runner_cfg,
    rough_ppo_runner_cfg,
    crawl_ppo_runner_cfg,
    stepstone_ppo_runner_cfg,
    gapcourse_ppo_runner_cfg,
    slalom_ppo_runner_cfg,
    combo_ppo_runner_cfg,
    rough_stepstone_ppo_runner_cfg,
    full_obstacle_stepstone_ppo_runner_cfg,
    rc2027_strict_ppo_runner_cfg,
    rc2027_cmd_ppo_runner_cfg,
    rc2027_plan_ppo_runner_cfg,
    rc2027_plan_cnn_ppo_runner_cfg,
    rc2027_cmd_cnn_ppo_runner_cfg,
    rc2027_line_cmd_ppo_runner_cfg,
    rc2027_line_cmd_cnn_ppo_runner_cfg,
    rc2027_line_plan_cnn_ppo_runner_cfg,
    rc2027_strict_moe_ppo_runner_cfg,
)

register_mjlab_task(
    task_id="Robot-Flat-v0",
    env_cfg=flat_env_cfg(),
    play_env_cfg=flat_env_cfg(play=True),
    rl_cfg=flat_ppo_runner_cfg(),
)

register_mjlab_task(
    task_id="Robot-Rough-v0",
    env_cfg=rough_env_cfg(),
    play_env_cfg=rough_env_cfg(play=True),
    rl_cfg=rough_ppo_runner_cfg(),
)

register_mjlab_task(
    task_id="Robot-Crawl-v0",
    env_cfg=crawl_env_cfg(),
    play_env_cfg=crawl_env_cfg(play=True),
    rl_cfg=crawl_ppo_runner_cfg(),
)

# 梅花桩（Robocon2027 stepping_stones 段），课程/奖励见 16DOF_RL.md
register_mjlab_task(
    task_id="Robot-StepStone-v0",
    env_cfg=stepstone_env_cfg(),
    play_env_cfg=stepstone_env_cfg(play=True),
    rl_cfg=stepstone_ppo_runner_cfg(),
)

# 沟壑课程：40 cm 平台 + 5..45 cm 沟，奖励跃沟
register_mjlab_task(
    task_id="Robot-GapCourse-v0",
    env_cfg=gapcourse_env_cfg(),
    play_env_cfg=gapcourse_env_cfg(play=True),
    rl_cfg=gapcourse_ppo_runner_cfg(),
)

# 绕桩课程：一排方柱 + 左右交替必经点，必须按顺序经过
register_mjlab_task(
    task_id="Robot-Slalom-v0",
    env_cfg=slalom_env_cfg(),
    play_env_cfg=slalom_env_cfg(play=True),
    rl_cfg=slalom_ppo_runner_cfg(),
)

# 组合赛道：沟壑 + 绕桩并排，一次训练两条赛道
register_mjlab_task(
    task_id="Robot-ObstacleCombo-v0",
    env_cfg=combo_env_cfg(),
    play_env_cfg=combo_env_cfg(play=True),
    rl_cfg=combo_ppo_runner_cfg(),
)

# 串联复合赛道一：同一条地形先过粗糙地形、再过梅花桩
register_mjlab_task(
    task_id="Robot-RoughStepStone-v0",
    env_cfg=rough_stepstone_env_cfg(),
    play_env_cfg=rough_stepstone_env_cfg(play=True),
    rl_cfg=rough_stepstone_ppo_runner_cfg(),
)

# 串联复合赛道二：同一条地形先过全障碍（碎石+限高架+上下坡+上下楼梯+矮墙）、再过梅花桩
register_mjlab_task(
    task_id="Robot-FullObstacleStepStone-v0",
    env_cfg=full_obstacle_stepstone_env_cfg(),
    play_env_cfg=full_obstacle_stepstone_env_cfg(play=True),
    rl_cfg=full_obstacle_stepstone_ppo_runner_cfg(),
)

# RC2027 严格五赛道：独木桥/梅花桩(掉落即死,仅板/桩上有奖) + 轮胎(抬腿x2) + 限高架 + 高墙(抬腿x2)
register_mjlab_task(
    task_id="Robot-RC2027Strict-v0",
    env_cfg=rc2027_strict_env_cfg(),
    play_env_cfg=rc2027_strict_env_cfg(play=True),
    rl_cfg=rc2027_strict_ppo_runner_cfg(),
)

# RC2027 多向/变速底层策略：放开静止/后退/慢速过桩/侧移/偏航跟踪，用于分层决策底层或遥控
register_mjlab_task(
    task_id="Robot-RC2027Cmd-v0",
    env_cfg=rc2027_cmd_env_cfg(),
    play_env_cfg=rc2027_cmd_env_cfg(play=True),
    rl_cfg=rc2027_cmd_ppo_runner_cfg(),
)

# RC2027 分层上层速度规划器：10 Hz 输出 [vx, vy, wz] 驱动冻结 50 Hz 底层策略
register_mjlab_task(
    task_id="Robot-RC2027Plan-v0",
    env_cfg=rc2027_plan_env_cfg(),
    play_env_cfg=rc2027_plan_env_cfg(play=True),
    rl_cfg=rc2027_plan_ppo_runner_cfg(),
)

# RC2027 2D-CNN + SpatialSoftmax 上层速度规划器
register_mjlab_task(
    task_id="Robot-RC2027PlanCNN-v0",
    env_cfg=rc2027_plan_cnn_env_cfg(),
    play_env_cfg=rc2027_plan_cnn_env_cfg(play=True),
    rl_cfg=rc2027_plan_cnn_ppo_runner_cfg(),
)

# RC2027 直线参考速度体系：50 Hz 底层 (MLP / 2D-CNN) + 10 Hz 1D 纵向参考速度上层
register_mjlab_task(
    task_id="Robot-RC2027LineCmd-v0",
    env_cfg=rc2027_line_cmd_env_cfg(),
    play_env_cfg=rc2027_line_cmd_env_cfg(play=True),
    rl_cfg=rc2027_line_cmd_ppo_runner_cfg(),
)

register_mjlab_task(
    task_id="Robot-RC2027LineCmdCNN-v0",
    env_cfg=rc2027_line_cmd_cnn_env_cfg(),
    play_env_cfg=rc2027_line_cmd_cnn_env_cfg(play=True),
    rl_cfg=rc2027_line_cmd_cnn_ppo_runner_cfg(),
)

register_mjlab_task(
    task_id="Robot-RC2027LinePlanCNN-v0",
    env_cfg=rc2027_line_plan_cnn_env_cfg(),
    play_env_cfg=rc2027_line_plan_cnn_env_cfg(play=True),
    rl_cfg=rc2027_line_plan_cnn_ppo_runner_cfg(),
)

# RC2027 不分层 8-专家 MoE 策略（参考 RoboGauge）：固定笔直向前参考速度 + 8 专家门控越障
register_mjlab_task(
    task_id="Robot-RC2027StrictMoE-v0",
    env_cfg=rc2027_strict_env_cfg(),
    play_env_cfg=rc2027_strict_env_cfg(play=True),
    rl_cfg=rc2027_strict_moe_ppo_runner_cfg(),
)

# RC2027 2D-CNN + SpatialSoftmax 底层多向/变速控制策略
register_mjlab_task(
    task_id="Robot-RC2027CmdCNN-v0",
    env_cfg=rc2027_cmd_cnn_env_cfg(),
    play_env_cfg=rc2027_cmd_cnn_env_cfg(play=True),
    rl_cfg=rc2027_cmd_cnn_ppo_runner_cfg(),
)
