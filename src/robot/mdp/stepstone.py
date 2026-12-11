"""梅花桩任务专用的奖励 / 终止 / 课程项（对应 16DOF_RL.md 第 3、5、6 节）。

设计要点：

* **进度奖励用机身实际位移**（世界系速度投影到指令方向），不用轮速，避免
  “轮子空转也算前进”的奖励漏洞。
* **轮滑惩罚**只在轮子确实接触地形时生效，避免悬空时误罚。
* **成功条件**是机身进入终点平台；成功后按“终止”处理（不是 time-out），
  值函数不会对未来做 bootstrap。
* **课程**按“是否通过当前难度”升/降级，而不是只看总回报。
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import torch

from mjlab.entity import Entity
from mjlab.managers.scene_entity_config import SceneEntityCfg

from .. import naming

if TYPE_CHECKING:
    from mjlab.envs import ManagerBasedRlEnv


def _root_x_rel(env: "ManagerBasedRlEnv", asset: Entity) -> torch.Tensor:
    """机身相对本环境出生点（地形 patch 原点）的 x 位移。"""
    return asset.data.root_link_pos_w[:, 0] - env.scene.env_origins[:, 0]


def forward_progress(
    env: "ManagerBasedRlEnv",
    command_name: str,
    target_speed: float = 0.8,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """沿赛道 +x 的**净位移速率**（有符号，归一化到 [-1, 1]）。

    为什么不用瞬时速度（无论是世界系还是机体系）：2026-10-26 那次训练里，策略学会了
    **在 0.8 m 的起点平台上绕圈**——机体系前向速度一直有 0.5 m/s，`track_lin_vel_x`
    和“机体系前向速度”都会被喂满，但 20 s 下来净位移只有 0.12 m，`stone_coverage`
    恒为 0。绕圈是速度类奖励的天然漏洞，只有**位移**没法伪造。

    所以这里按步计算 ``Δx / (dt · target_speed)``（有符号）：
    - 直线前进 → 约 +1；绕圈一圈的净位移 ≈ 0；后退 → 负值（自然形成惩罚）。
    - 首个 step（reset 后）返回 0，并记录参考位置。

    ``command_name`` 保留是为了兼容现有配置签名，不再参与计算：赛道方向就是 +x。
    """
    del command_name  # 赛道方向固定为 +x，不再依赖指令
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    x = asset.data.root_link_pos_w[:, 0]

    state = getattr(env, "_stepstone_progress", None)
    buf = env.episode_length_buf
    if state is None or state["buf"].shape != buf.shape:
        state = {"x": x.clone(), "buf": buf.clone()}
        setattr(env, "_stepstone_progress", state)
        return torch.zeros_like(x)

    reset = (buf <= 1) | (buf < state["buf"])
    prev = torch.where(reset, x, state["x"])
    dx = x - prev
    state["x"] = x.detach().clone()
    state["buf"] = buf.detach().clone()
    # 截断到 [-1, 1]：不允许“跑得越快奖励越多”，否则策略会无视速度指令一路狂冲
    # （2026-10-26 那次 500 迭代：实测速度 ~2.4 m/s、覆盖率只有 0.43）。
    return torch.clamp(dx / (env.step_dt * max(target_speed, 1.0e-6)), -1.0, 1.0)


def body_height_band(
    env: "ManagerBasedRlEnv",
    min_height: float = 0.18,
    max_height: float = 0.88,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """机身高度越界惩罚：过低（掉进桩间）或过高（异常姿态）都罚。"""
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    z = asset.data.root_link_pos_w[:, 2] - env.scene.env_origins[:, 2]
    return torch.clamp(min_height - z, min=0.0) + torch.clamp(z - max_height, min=0.0)


def wheel_slip(
    env: "ManagerBasedRlEnv",
    sensor_name: str,
    wheel_radius: float,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """轮地滑移：|ω·r − v_x|，只统计处于接触状态的轮子。"""
    from mjlab.sensor import ContactSensor

    asset: Entity = env.scene[asset_cfg.name if asset_cfg is not None else "robot"]
    sensor: ContactSensor = env.scene[sensor_name]
    if asset_cfg is not None and not isinstance(asset_cfg.joint_ids, slice):
        wheel_joint_ids = asset_cfg.joint_ids
    else:
        patterns = asset_cfg.joint_names if (asset_cfg is not None and asset_cfg.joint_names is not None) else naming.WHEEL_JOINT_PATTERNS
        wheel_joint_ids = asset.find_joints(patterns)[0]

    found = (sensor.data.found > 0).float()  # [B, P]，P = 轮子数
    wheel_vel = asset.data.joint_vel[:, wheel_joint_ids]
    body_vx = asset.data.root_link_lin_vel_b[:, 0:1]

    n = min(found.shape[1], wheel_vel.shape[1])
    slip = torch.abs(wheel_vel[:, :n] * wheel_radius - body_vx)
    contact = found[:, :n]
    return torch.sum(slip * contact, dim=1) / torch.clamp(contact.sum(dim=1), min=1.0)


def reached_goal(
    env: "ManagerBasedRlEnv",
    distance: float,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """机身沿 +x 走过的距离超过 distance 即视为到达终点（bool 张量）。"""
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    return _root_x_rel(env, asset) > distance


def goal_reached_bonus(
    env: "ManagerBasedRlEnv",
    distance: float,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """到达终点时给一次 1.0 的奖励（配合正权重使用）。"""
    return reached_goal(env, distance, asset_cfg).float()


def base_too_low(
    env: "ManagerBasedRlEnv",
    min_height: float = 0.095,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """机身高度低于阈值：掉进桩间或摔倒。"""
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    z = asset.data.root_link_pos_w[:, 2] - env.scene.env_origins[:, 2]
    return z < min_height


def stepstone_levels(
    env: "ManagerBasedRlEnv",
    env_ids: torch.Tensor,
    goal_distance: float,
    min_progress_frac: float = 0.75,
    demote_after: int = 2,
    promote_prob: float = 0.5,
    steps_per_level: int = 1200,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> dict[str, torch.Tensor]:
    """梅花桩课程：通过整段地形升级，几乎原地不动降级，**并按训练进度封顶**。

    封顶（``steps_per_level``）是为了解决 2026-10-26 长训练里观察到的现象：
    性能在 50–150 迭代爬到峰值，之后每升一级难度就暴跌、再也回不来。原因是
    40960 个环境里只要有一部分通过，整批就会连跳两三级，策略还没适应就进入更难
    的地形。这里用 ``common_step_counter`` 线性放行等级：每 ``steps_per_level``
    个策略步（24 步 ≈ 1 迭代）才允许升一级，10 级 ≈ 500 迭代走完，和总迭代数对齐。

    与 `terrain_levels_vel_strict` 一致，在 reset 之前调用，因此读到的位置
    是本回合结束时的位置。
    """
    asset: Entity = env.scene[asset_cfg.name]
    terrain = env.scene.terrain
    assert terrain is not None
    assert terrain.env_origins is not None

    # 用**沿 +x 的有符号位移**判定，而不是 XY 欧氏距离：成功条件（reached_goal）只看 x，
    # 欧氏距离会把横向漂移算成“前进”，导致走歪但没过的回合也被升级。
    dx = asset.data.root_link_pos_w[env_ids, 0] - terrain.env_origins[env_ids, 0]

    # 首次 reset 时机器人数据还停在世界原点，distance 是假的，会误判升级。
    # 用 episode_length_buf 过滤掉“还没跑过任何 step”的环境。
    valid = env.episode_length_buf[env_ids] > 0

    # ---- 迟滞：连续失败 demote_after 次才降级 ----
    # 不加迟滞时，整批环境会在两级之间同步翻转（上个等级全员通过 → 全升，新等级
    # 全员过不去 → 全降），曲线表现为 upgraded / downgraded 反相尖峰、distance 在
    # 1.0 和 2.8 之间来回跳（2026-10-27_21-25-29 那次就是这样）。要求连续失败才降级，
    # 能把“翻烧饼”压下去，同时保留“长期卡住必须降级”的能力。
    if not hasattr(terrain, "_stepstone_fails"):
        terrain._stepstone_fails = torch.zeros(
            env.num_envs, dtype=torch.long, device=env.device
        )
    fails = terrain._stepstone_fails

    ok = (dx > goal_distance) & valid
    bad = (dx < goal_distance * min_progress_frac) & ~ok & valid
    fails[env_ids] = torch.where(ok, torch.zeros_like(fails[env_ids]), fails[env_ids] + bad.long())

    # ---- 概率升级：成功只以 promote_prob 的概率升一级 ----
    # 全部一次性升级 + 全部一次性降级 = 整批同步翻转（22:10 那次仍然在震荡）。
    # 按概率升级会让同一难度上同时留下“刚上来的”和“还没升的”环境，分布被摊开，
    # upgraded / downgraded 才会变成小比例而不是 0↔1 的方波。
    move_up = ok & (torch.rand(len(env_ids), device=env.device) < float(promote_prob))
    move_down = bad & (fails[env_ids] >= max(1, int(demote_after)))
    fails[env_ids] = torch.where(move_down, torch.zeros_like(fails[env_ids]), fails[env_ids])

    terrain.update_env_origins(env_ids, move_up, move_down)

    # ---- 等级封顶：每 steps_per_level 个策略步放行一级 ----
    max_level = int(getattr(terrain, "max_terrain_level", 0))
    if steps_per_level > 0:
        level_cap = min(int(getattr(env, "common_step_counter", 0)) // int(steps_per_level), max_level)
    else:
        level_cap = max_level

    # 超过封顶的环境**随机撒回 [0, cap]**，而不是一律压到 cap：
    # 压到 cap 会让所有环境堆在同一级，翻烧饼的根源就在这。
    above = terrain.terrain_levels[env_ids] > level_cap
    capped = above
    if bool(above.any()):
        ids = env_ids[above]
        terrain.terrain_levels[ids] = torch.randint(
            0, level_cap + 1, (len(ids),), device=env.device
        )
        terrain.env_origins[ids] = terrain.terrain_origins[
            terrain.terrain_levels[ids], terrain.terrain_types[ids]
        ]

    levels = terrain.terrain_levels.float()
    return {
        "mean": torch.mean(levels),
        "max": torch.max(levels),
        "upgraded": move_up.float().mean(),
        "downgraded": move_down.float().mean(),
        "distance": torch.mean(dx),
        "level_cap": torch.tensor(float(level_cap), device=env.device),
        "capped": capped.float().mean(),
    }

def wheel_contact_any(env: "ManagerBasedRlEnv", sensor_name: str = "feet_ground_contact") -> torch.Tensor:
    """任意一个轮子有接触（bool [B]）。没有传感器时退化为“总是有接触”。"""
    try:
        sensor = env.scene[sensor_name]
    except (KeyError, ValueError):
        return torch.ones(env.num_envs, dtype=torch.bool, device=env.device)
    return (sensor.data.found > 0.5).any(dim=1)


def airborne_over_pit(
    env: "ManagerBasedRlEnv",
    x_min: float,
    x_max: float,
    sensor_name: str = "feet_ground_contact",
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """处在桩区上空且**四个轮子全部离地**时给 1（配合负权重）。

    2026-10-26 的 500 迭代里策略学会了“起速→飞越”：所有难度都是高速冲过去，
    覆盖率只有 0.43，高难度的宽间距也靠滞空跨过。这条惩罚把“没有支撑”显式标出来。
    """
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    x = asset.data.root_link_pos_w[:, 0] - env.scene.env_origins[:, 0]
    over = (x > x_min) & (x < x_max)
    return (over & ~wheel_contact_any(env, sensor_name)).float()


def overspeed(
    env: "ManagerBasedRlEnv",
    command_name: str,
    margin: float = 0.3,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """超出指令速度 + margin 的部分（m/s），配合负权重抑制“无脑狂冲”。"""
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    cmd = env.command_manager.get_command(command_name)[:, 0].abs()
    v = asset.data.root_link_lin_vel_b[:, 0].abs()
    return torch.clamp(v - (cmd + margin), min=0.0)


def goal_with_coverage(
    env: "ManagerBasedRlEnv",
    distance: float,
    floor: float = 0.2,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """到达终点，但奖励按**桩覆盖率**打折：`floor + (1-floor) * coverage`。

    规则要求“每个桩顶面至少与足底接触一次”。原来只要 x 超过终点就给满 +60，
    跳过一半的桩也能拿满分；现在覆盖率 0 只能拿 20%。
    """
    reached = reached_goal(env, distance, asset_cfg).float()
    from .stone_coverage import stone_coverage

    coverage = torch.clamp(stone_coverage(env), 0.0, 1.0)
    return reached * (floor + (1.0 - floor) * coverage)

def time_out_penalty(
    env: "ManagerBasedRlEnv",
    distance: float,
    scale: float = -10.0,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """超时惩罚，按**离终点还差多少**缩放：`scale * (1 - dx/distance)`。

    原来是一个固定的 -5：对“站在终点前 10 cm”和“站在起点”罚得一样多，而摔倒固定
    -20，于是策略在难等级上发现“站着不动耗到超时”比“试着跨过去”更划算——
    2026-10-27 22:54 的 play 里机器人就盯着最后一根桩前的沟发呆。
    现在越靠近终点超时罚越轻，而摔倒（is_terminated）固定 -10：
    只要成功概率不是低到 3% 以下，尝试的期望就高于摆烂。
    """
    from mjlab.envs import mdp as envs_mdp

    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    timed_out = envs_mdp.time_out(env).float()
    dx = asset.data.root_link_pos_w[:, 0] - env.scene.env_origins[:, 0]
    frac = torch.clamp(dx / max(distance, 1e-6), 0.0, 1.0)
    return timed_out * scale * (1.0 - frac)


def lateral_drift_penalty(
    env: "ManagerBasedRlEnv",
    soft_margin: float = 0.25,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """赛道横向居中与偏航对齐惩罚：抑制机器狗往赛道左右边缘跑或歪斜绕道。

    - dy = |y - y_origin|：始终施加平缓的二次居中惩罚 dy^2 + 当超过 soft_margin 时叠加线性高额边界排斥惩罚；
    - vy_w = |v_y_world|：抑制世界系横向逃逸速度；
    - forward_y = 2*(w*z + x*y)：抑制偏航歪斜，使左右轮始终对准左右两列梅花桩中心线。
    """
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    dy = (asset.data.root_link_pos_w[:, 1] - env.scene.env_origins[:, 1]).abs()
    vy_w = asset.data.root_link_lin_vel_w[:, 1].abs()
    q = asset.data.root_link_quat_w
    forward_y = 2.0 * (q[:, 0] * q[:, 3] + q[:, 1] * q[:, 2])
    edge_excess = torch.clamp(dy - soft_margin, min=0.0)
    return dy.square() + 4.0 * edge_excess + 0.25 * vy_w.square() + 0.8 * forward_y.square()


def out_of_track_bounds(
    env: "ManagerBasedRlEnv",
    max_y_offset: float = 0.68,
    min_x_offset: float = -0.55,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """严格出界终止判定：一旦机身横向偏离赛道中心线超过 max_y_offset（默认 0.68m，赛道半宽 0.80m）或后退越过起点即判定出界失败！"""
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    dx = asset.data.root_link_pos_w[:, 0] - env.scene.env_origins[:, 0]
    dy = (asset.data.root_link_pos_w[:, 1] - env.scene.env_origins[:, 1]).abs()
    return (dy > max_y_offset) | (dx < min_x_offset)


def reset_root_state_full_course(
    env: "ManagerBasedRlEnv",
    env_ids: torch.Tensor | None,
    pose_range: dict[str, tuple[float, float]],
    velocity_range: dict[str, tuple[float, float]] | None = None,
    checkpoint_x_offsets: tuple[float, ...] = (0.0, 5.95, 10.45),
    checkpoint_probs: tuple[float, ...] = (0.40, 0.20, 0.40),
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> None:
    """全障碍赛道分段混合出生重置（仅训练时启用）：
    40% 环境从起点 (dx=0.0m) 跑全程，20% 从 5 级楼梯前平台 (dx=5.95m) 起跑，
    40% 从 20cm 间隔梅花桩前衔接平台 (dx=10.45m) 起跑，使策略在每次迭代中同时获得高密度的
    20cm 梅花桩跨越样本与全赛道 6 关串联通行样本。
    """
    from mjlab.envs.mdp.events import _sample_se3_range, resolve_env_ids
    from mjlab.utils.lab_api.math import quat_from_euler_xyz, quat_mul

    env_ids = resolve_env_ids(env, env_ids)
    asset: Entity = env.scene[asset_cfg.name]
    default_root_state = asset.data.default_root_state
    assert default_root_state is not None
    root_states = default_root_state[env_ids].clone()

    pose_samples = _sample_se3_range(pose_range, (len(env_ids), 6), env.device)
    if len(checkpoint_x_offsets) > 1:
        offsets_t = torch.tensor(checkpoint_x_offsets, dtype=torch.float32, device=env.device)
        probs_t = torch.tensor(checkpoint_probs, dtype=torch.float32, device=env.device)
        idx = torch.multinomial(probs_t, num_samples=len(env_ids), replacement=True)
        pose_samples[:, 0] += offsets_t[idx]

    positions = root_states[:, 0:3] + pose_samples[:, 0:3] + env.scene.env_origins[env_ids]
    orientations_delta = quat_from_euler_xyz(
        pose_samples[:, 3], pose_samples[:, 4], pose_samples[:, 5]
    )
    orientations = quat_mul(root_states[:, 3:7], orientations_delta)

    vel_samples = _sample_se3_range(velocity_range, (len(env_ids), 6), env.device)
    velocities = root_states[:, 7:13] + vel_samples

    asset.write_root_link_pose_to_sim(
        torch.cat([positions, orientations], dim=-1), env_ids=env_ids
    )
    asset.write_root_link_velocity_to_sim(velocities, env_ids=env_ids)


def _get_cached_pose_indices(env: "ManagerBasedRlEnv", asset: Entity) -> dict:
    cache = getattr(env, "_balance_pose_cache", None)
    if cache is not None:
        return cache
    b_names = [str(n).split("/")[-1] for n in asset.body_names]
    wheel_ids = [b_names.index(f"{leg}_wheel_link") for leg in naming.LEG_ORDER if f"{leg}_wheel_link" in b_names]

    j_names = [str(n).split("/")[-1] for n in asset.joint_names]
    hip_ids = [j_names.index(f"{leg}_hip_joint") for leg in naming.LEG_ORDER]
    thigh_ids = [j_names.index(f"{leg}_thigh_joint") for leg in naming.LEG_ORDER]
    calf_ids = [j_names.index(f"{leg}_calf_joint") for leg in naming.LEG_ORDER]
    wheel_joint_ids = [j_names.index(f"{leg}_wheel_joint") for leg in naming.LEG_ORDER]
    leg_ids = hip_ids + thigh_ids + calf_ids

    cache = {
        "wheel_ids": wheel_ids,
        "wheel_joint_ids": wheel_joint_ids,
        "hip_ids": hip_ids,
        "thigh_ids": thigh_ids,
        "calf_ids": calf_ids,
        "leg_ids": leg_ids,
    }
    setattr(env, "_balance_pose_cache", cache)
    return cache


def safe_ceiling_scan(
    env: "ManagerBasedRlEnv",
    sensor_name: str = "ceiling_scanner",
    z_offset: float = -0.25,
    miss_value: float = 1.0,
) -> torch.Tensor:
    """顶部限高障碍射线扫描（向上发射，专扫 group=1 真碰撞限高顶板/横梁）：
    射线起点在 ``base_link.z + z_offset``（48V 站高 0.47m 时用 -0.25m -> 起点 0.22m < 0.29m 梁），垂直向上发射。
    返回 ``ceiling_z - base_z = distances + z_offset``，未命中（头顶开阔）返回 ``+1.0``。
    - 站姿接近 0.290m 限高梁时，前方射线读数为负值（如 -0.18m），明确提示必须俯身；
    - 俯身钻入横梁下后，正上方射线读数为正净空（如 +0.135m），持续提示尚未钻出。
    """
    sensor = env.scene[sensor_name]
    distances = sensor.data.distances  # [B, N]
    rel_ceil = distances + z_offset
    miss_mask = distances < 0.0
    out = torch.where(miss_mask, torch.full_like(rel_ceil, miss_value), rel_ceil)
    out = torch.nan_to_num(out, nan=miss_value, posinf=miss_value, neginf=-0.35)
    return torch.clamp(out, -0.35, 1.0)


def noisy_height_scan(
    env: "ManagerBasedRlEnv",
    sensor_name: str = "height_scanner",
    noise_std: float = 0.025,
    dropout_prob: float = 0.08,
    bias_range: float = 0.015,
) -> torch.Tensor:
    """Sim2Real 退化激光/深度高程图（仅 Actor 训练期叠加真实传感器缺陷，Critic 仍看无噪声特权高程图）：
    1. 逐射线随机高斯测距噪声（±2.5cm）；
    2. 每回合整体高度标定漂移偏置（±1.5cm）；
    3. 随机 8% 丢点空洞（模拟强光/黑面/边缘遮挡）。
    """
    from mjlab.envs.mdp.observations import height_scan

    hs = height_scan(env, sensor_name)
    hs = torch.nan_to_num(hs, nan=0.0, posinf=5.0, neginf=-5.0)

    actor_group = env.cfg.observations.get("actor", None)
    if actor_group is None or not getattr(actor_group, "enable_corruption", False):
        return hs

    # 每回合持久性高程偏置（重置时重新采样）
    bias = getattr(env, "_height_scan_bias", None)
    buf = env.episode_length_buf
    if bias is None or bias.shape[0] != env.num_envs:
        bias = (torch.rand((env.num_envs, 1), device=env.device) * 2.0 - 1.0) * bias_range
        setattr(env, "_height_scan_bias", bias)
    else:
        reset = buf <= 1
        if reset.any():
            n_r = int(reset.sum().item())
            bias[reset] = (torch.rand((n_r, 1), device=env.device) * 2.0 - 1.0) * bias_range

    noise = torch.randn_like(hs) * noise_std
    out = hs + bias + noise
    if dropout_prob > 0.0:
        drop_mask = torch.rand_like(hs) < dropout_prob
        # 丢点模拟实车雷达空洞：置为标称站高（看不出高低落差）
        out = torch.where(drop_mask, torch.full_like(out, naming.STAND_BASE_HEIGHT), out)
    return out


def noisy_ceiling_scan(
    env: "ManagerBasedRlEnv",
    sensor_name: str = "ceiling_scanner",
    z_offset: float = -0.25,
    miss_value: float = 1.0,
    noise_std: float = 0.020,
    dropout_prob: float = 0.05,
) -> torch.Tensor:
    """Sim2Real 退化顶部限高雷达扫描：命中射线注入 ±2cm 测距噪声与 5% 随机漏检。"""
    out = safe_ceiling_scan(env, sensor_name=sensor_name, z_offset=z_offset, miss_value=miss_value)
    actor_group = env.cfg.observations.get("actor", None)
    if actor_group is None or not getattr(actor_group, "enable_corruption", False):
        return out

    hit = out < (miss_value - 0.02)
    noisy = out + torch.randn_like(out) * noise_std
    out = torch.where(hit, noisy, out)
    if dropout_prob > 0.0:
        drop = (torch.rand_like(out) < dropout_prob) & hit
        out = torch.where(drop, torch.full_like(out, miss_value), out)
    return torch.clamp(out, -0.35, 1.0)


def _sense_overhead_ceiling_height(
    env: "ManagerBasedRlEnv",
    local_ground_z: torch.Tensor,
    base_z: torch.Tensor,
    sensor_name: str = "ceiling_scanner",
    z_offset: float = -0.25,
) -> tuple[torch.Tensor, torch.Tensor]:
    """根据 ceiling_scanner 实时探测前方/头顶是否有真碰撞限高横梁，返回 (has_bar [B] bool, bar_clear_above_ground [B])."""
    try:
        sensor = env.scene[sensor_name]
    except (KeyError, ValueError):
        no_bar = torch.zeros_like(local_ground_z, dtype=torch.bool)
        return no_bar, torch.full_like(local_ground_z, 1.0)

    distances = sensor.data.distances  # [B, N]
    hit_mask = distances >= 0.0
    rel_ceil = torch.where(hit_mask, distances + z_offset, torch.full_like(distances, 10.0))
    min_rel_ceil = torch.min(rel_ceil, dim=1)[0]  # min(bar_bottom_z - base_z)
    has_bar = hit_mask.any(dim=1)
    bar_bottom_z = base_z + min_rel_ceil
    bar_clear = torch.where(has_bar, bar_bottom_z - local_ground_z, torch.full_like(local_ground_z, 1.0))
    return has_bar, bar_clear


def _sense_terrain_roughness(
    env: "ManagerBasedRlEnv",
    sensor_name: str = "height_scanner",
) -> torch.Tensor:
    """根据 height_scanner 实时估计局部地形起伏幅度 [B]（0=平地，>0.06=碎石/楼梯/高墙/深沟/梅花桩），无需写死赛道坐标！"""
    try:
        from mjlab.envs.mdp.observations import height_scan
        hs = height_scan(env, sensor_name)
    except (KeyError, ValueError):
        return torch.zeros(env.num_envs, device=env.device)
    hs = torch.clamp(torch.nan_to_num(hs, nan=naming.STAND_BASE_HEIGHT, posinf=1.0, neginf=-0.5), -0.5, 1.0)
    # 用局部高度图的标准差衡量前方/脚下地形复杂度（平地 std≈0，高墙/深沟/楼梯/梅花桩 std≥0.06）
    return torch.std(hs, dim=1)


def high_com_balance_reward(
    env: "ManagerBasedRlEnv",
    target_com_height: float = naming.STAND_BASE_HEIGHT,
    height_std: float = 0.045,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """全传感器自适应高重心与水平平衡奖励（完全不写死赛道坐标，适配任意乱序多赛道组合）：
    1. 平时鼓励挺拔高重心站姿（0.365m）+ 水平防倾侧平衡；
    2. 一旦 ceiling_scanner 探测到前方或头顶存在真碰撞限高横梁，目标重心自动平滑下压至 ``bar_clearance - 0.105m``
       （例如 0.285m 超低限高梁 -> 目标重心 0.185m，机身顶面 0.242m，留出 4.3cm 安全余量！），
       钻出后自动恢复 0.365m 高重心；
    3. 坡道/楼梯/高墙等大起伏地形时，自动放宽俯仰容差。
    """
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    idx = _get_cached_pose_indices(env, asset)

    wheel_z = asset.data.body_link_pos_w[:, idx["wheel_ids"], 2]
    local_ground_z = wheel_z.mean(dim=1) - naming.WHEEL_RADIUS
    com_height = asset.data.root_link_pos_w[:, 2] - local_ground_z

    has_bar, bar_clear = _sense_overhead_ceiling_height(env, local_ground_z, asset.data.root_link_pos_w[:, 2])
    crouch_margin = naming.TORSO_TOP_OFFSET + 0.016
    crouch_target = torch.clamp(bar_clear - crouch_margin, min=0.150, max=target_com_height)
    target_h = torch.where(has_bar, crouch_target, torch.full_like(com_height, target_com_height))

    roughness = _sense_terrain_roughness(env)
    on_rough = roughness > 0.045

    g_x = asset.data.projected_gravity_b[:, 0]
    g_y = asset.data.projected_gravity_b[:, 1]
    pitch_err = torch.where(on_rough, torch.clamp(g_x.abs() - 0.22, min=0.0), g_x.abs())
    roll_err = torch.where(on_rough, torch.clamp(g_y.abs() - 0.10, min=0.0), g_y.abs())

    height_rew = torch.exp(-torch.square((com_height - target_h) / max(height_std, 1e-4)))
    balance_rew = torch.exp(-(10.0 * pitch_err.square() + 16.0 * roll_err.square()))
    # 必须保持持续向前推进才发放平衡奖励（堵死“原地停住挂机刷平衡分到超时”的漏洞！）
    move_gate = torch.clamp(asset.data.root_link_lin_vel_w[:, 0] / 0.25, min=0.0, max=1.0)
    return height_rew * balance_rew * move_gate


def posture_tilt_and_low_com_penalty(
    env: "ManagerBasedRlEnv",
    min_com_height: float = naming.STAND_BASE_HEIGHT - 0.03,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """传感器自适应姿态修正惩罚（彻底解决旧版惩罚与跨高墙/钻限高互相打架的问题）：
    1. 探测到真碰撞限高横梁时：自动放低 min_com 阈值并关闭站姿回归惩罚，绝不阻碍 RL 主动深蹲；
    2. 探测到前方高墙/楼梯/深沟/梅花桩等大起伏地形时：自动放宽左右/前后腿对称与默认站姿惩罚，
       解放四腿自由高抬腿跨越高墙与深沟，同时保持机身横滚/髋关节不乱劈叉；
    3. 平地与独木桥段严格惩罚低重心塌腰、机身倾侧和腿部歪斜。
    """
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    idx = _get_cached_pose_indices(env, asset)

    wheel_z = asset.data.body_link_pos_w[:, idx["wheel_ids"], 2]
    local_ground_z = wheel_z.mean(dim=1) - naming.WHEEL_RADIUS
    com_height = asset.data.root_link_pos_w[:, 2] - local_ground_z

    has_bar, bar_clear = _sense_overhead_ceiling_height(env, local_ground_z, asset.data.root_link_pos_w[:, 2])
    roughness = _sense_terrain_roughness(env)
    # 0 = 平地/窄桥，1 = 强起伏障碍（高墙/楼梯/深沟/梅花桩）
    rough_factor = torch.clamp((roughness - 0.025) / 0.065, 0.0, 1.0)

    # 限高梁下方绝不惩罚低重心，反而惩罚高于安全净空的抬头行为（防撞梁！）
    safe_ceil_com = torch.clamp(bar_clear - (naming.TORSO_TOP_OFFSET + 0.012), min=0.150, max=min_com_height)
    eff_min_com = torch.where(has_bar, torch.full_like(com_height, 0.132), torch.full_like(com_height, min_com_height))
    low_com_pen = 16.0 * (1.0 - 0.5 * rough_factor) * torch.clamp(eff_min_com - com_height, min=0.0).square()
    head_bump_pen = torch.where(
        has_bar,
        35.0 * torch.clamp(com_height - safe_ceil_com, min=0.0).square(),
        torch.zeros_like(com_height),
    )

    g_x = asset.data.projected_gravity_b[:, 0]
    g_y = asset.data.projected_gravity_b[:, 1]
    pitch_err = torch.clamp(g_x.abs() - 0.20 * rough_factor, min=0.0)
    roll_err = torch.clamp(g_y.abs() - 0.08 * rough_factor, min=0.0)
    ang_vel_xy = torch.sum(torch.square(asset.data.root_link_ang_vel_b[:, :2]), dim=1)
    tilt_pen = 5.5 * roll_err.square() + 4.0 * pitch_err.square() + 0.03 * ang_vel_xy

    q = asset.data.joint_pos
    q0 = asset.data.default_joint_pos
    q_hip = q[:, idx["hip_ids"]]
    q_thigh = q[:, idx["thigh_ids"]]
    q_calf = q[:, idx["calf_ids"]]

    hip_pen = 2.5 * torch.sum(torch.square(q_hip), dim=1)
    # 始终保留对称与平衡约束（复杂障碍时仅适度放宽至 0.45 倍而非彻底放开，坚决杜绝单腿长期悬空畸形步态！）
    sym_scale = (1.0 - 0.55 * rough_factor) * (~has_bar).float()
    lr_sym_pen = 1.8 * sym_scale * (
        torch.square(q_thigh[:, 0] - q_thigh[:, 1])
        + torch.square(q_thigh[:, 2] - q_thigh[:, 3])
        + torch.square(q_calf[:, 0] - q_calf[:, 1])
        + torch.square(q_calf[:, 2] - q_calf[:, 3])
    )
    front_thigh = 0.5 * (q_thigh[:, 0] + q_thigh[:, 1])
    rear_thigh = 0.5 * (q_thigh[:, 2] + q_thigh[:, 3])
    front_calf = 0.5 * (q_calf[:, 0] + q_calf[:, 1])
    rear_calf = 0.5 * (q_calf[:, 2] + q_calf[:, 3])
    fb_bal_pen = 1.5 * sym_scale * (torch.square(front_thigh - rear_thigh) + torch.square(front_calf - rear_calf))
    stand_dev = 0.8 * (1.0 - 0.70 * rough_factor) * (~has_bar).float() * torch.mean(
        torch.square(q[:, idx["leg_ids"]] - q0[:, idx["leg_ids"]]), dim=1
    )

    return low_com_pen + head_bump_pen + tilt_pen + hip_pen + lr_sym_pen + fb_bal_pen + stand_dev


def active_foot_clearance_reward(
    env: "ManagerBasedRlEnv",
    target_lift: float = 0.12,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """传感器自适应高抬脚越障正向奖励（适配全部 4 套乱序赛道）：
    1. 用 height_scanner 自动识别前方/脚下存在障碍（乱石、高墙、深沟、楼梯、梅花桩）时激活；
    2. 探测到头顶限高横梁时自动关闭，保证低姿稳步钻过；
    3. 激励摆动相车轮主动高抬至 target_lift (12cm)，且限制 1~2 轮交替摆动以防原地乱蹬腿。
    """
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    idx = _get_cached_pose_indices(env, asset)

    wheel_z = asset.data.body_link_pos_w[:, idx["wheel_ids"], 2]
    local_ground_z = wheel_z.mean(dim=1) - naming.WHEEL_RADIUS
    min_wheel_z = torch.min(wheel_z, dim=1, keepdim=True)[0]
    lift_z = torch.clamp(wheel_z - min_wheel_z, min=0.0, max=target_lift * 1.25)

    wheel_vx = asset.data.body_link_vel_w[:, idx["wheel_ids"], 0]
    swing_speed = torch.clamp(wheel_vx - 0.15, min=0.0, max=1.0)
    base_moving = (asset.data.root_link_lin_vel_w[:, 0] > 0.15).float()

    lifted_count = (lift_z > 0.025).sum(dim=1)
    valid_gait = ((lifted_count >= 1) & (lifted_count <= 2)).float()

    has_bar, _ = _sense_overhead_ceiling_height(env, local_ground_z, asset.data.root_link_pos_w[:, 2])
    roughness = _sense_terrain_roughness(env)
    obstacle_gate = torch.clamp((roughness - 0.020) / 0.040, 0.0, 1.0) * (~has_bar).float()

    per_foot = (lift_z / max(target_lift, 1e-4)) * swing_speed
    return torch.sum(per_foot, dim=1) * base_moving * valid_gait * obstacle_gate


def corridor_guidance_command(
    env: "ManagerBasedRlEnv",
    command_name: str = "twist",
    kp_y: float = 1.2,
    kp_yaw: float = 1.6,
    kp_y_yaw: float = 1.0,
    stone_zone_x: float = 11.10,
    stone_zone_vx: float = 0.38,
    slam_dy_noise: float = 0.04,
    slam_yaw_noise: float = 0.06,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """赛道居中闭环导航指令观测 [vx_cmd, vy_corr, wz_corr]（训练期注入 SLAM 定位漂移噪声，贴合 Sim2Real）：
    - 在普通赛道段保持巡航前向指令 vx；
    - 进入梅花桩区 (x_patch >= 11.10m) 后主动将期望速度平滑降至 stone_zone_vx (0.38 m/s)；
    - 训练期对 dy 注入 ±4cm、对 yaw 注入 ±0.06 rad 定位抖动噪声，避免策略过度依赖完美定位。
    """
    cmd = env.command_manager.get_command(command_name)
    asset: Entity = env.scene[asset_cfg.name]
    x_patch = asset.data.root_link_pos_w[:, 0] - env.scene.env_origins[:, 0] + 0.40
    in_stones = x_patch >= stone_zone_x
    vx_cmd = torch.where(in_stones, torch.clamp(cmd[:, 0], max=stone_zone_vx), cmd[:, 0])

    dy = asset.data.root_link_pos_w[:, 1] - env.scene.env_origins[:, 1]
    q = asset.data.root_link_quat_w  # (w, x, y, z)
    yaw = torch.atan2(
        2.0 * (q[:, 0] * q[:, 3] + q[:, 1] * q[:, 2]),
        1.0 - 2.0 * (q[:, 2] * q[:, 2] + q[:, 3] * q[:, 3]),
    )
    actor_group = env.cfg.observations.get("actor", None)
    if actor_group is not None and getattr(actor_group, "enable_corruption", False):
        if slam_dy_noise > 0.0:
            dy = dy + (torch.rand_like(dy) * 2.0 - 1.0) * slam_dy_noise
        if slam_yaw_noise > 0.0:
            yaw = yaw + (torch.rand_like(yaw) * 2.0 - 1.0) * slam_yaw_noise

    vy_corr = torch.clamp(-kp_y * dy, -0.5, 0.5)
    wz_corr = torch.clamp(-kp_yaw * yaw - kp_y_yaw * dy, -1.0, 1.0)
    return torch.stack((vx_cmd, vy_corr, wz_corr), dim=-1)


def touchdown_alternating_gait_reward(
    env: "ManagerBasedRlEnv",
    min_air_time: float = 0.06,
    max_air_time: float = 0.28,
    min_lift: float = 0.045,
    target_lift: float = 0.11,
    sensor_name: str = "feet_ground_contact",
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """Sim2Real “落地一次性结算”对角交替抬腿跨障步态奖励（彻底解决‘一直抬一条腿刷分’的数学根因！）：
    - 车轮悬空期间给 **0 分**（绝不奖励悬空挂腿！悬空超过 0.26s 反而被 anti_leg_dangling 重罚）；
    - 追踪每只脚单次摆动期内的峰值抬升高度 ``peak_lift`` 与摆动时长 ``prev_air_time``；
    - 仅在车轮干脆抬腿（峰值 >= 4.5cm，目标 11cm）并在合理步态周期（0.06~0.28s）内**重新稳健落地（first_contact）**
      的那一瞬间，一次性结算迈步奖励；
    - 强制**交替迈步**：若落地脚与上一次落地的单脚相同（原地反复颠同一条腿），奖励衰减至 0.2 倍；
      若换脚或对角双脚交替迈步，拿满 1.0 倍奖励；
    - 平地/限高下自动减弱（保持四轮低抖动滚动），一进碎石/楼梯/高墙/深沟/梅花桩立刻满额激活清晰抬腿步态！
    """
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    idx = _get_cached_pose_indices(env, asset)
    sensor = env.scene[sensor_name]

    B = env.num_envs
    device = env.device
    buf = env.episode_length_buf.to(torch.long)

    st = getattr(env, "_touchdown_gait_state", None)
    if st is None or st["peak_lift"].shape != (B, 4):
        st = {
            "peak_lift": torch.zeros((B, 4), device=device),
            "prev_air": torch.zeros((B, 4), device=device),
            "last_foot": torch.full((B,), -1, dtype=torch.long, device=device),
            "last_buf": None,
            "last_out": torch.zeros(B, device=device),
        }
        setattr(env, "_touchdown_gait_state", st)

    if st["last_buf"] is not None and torch.equal(buf, st["last_buf"]):
        return st["last_out"]

    reset = buf <= 1
    if reset.any():
        st["peak_lift"][reset] = 0.0
        st["prev_air"][reset] = 0.0
        st["last_foot"][reset] = -1

    found = sensor.data.found > 0.5  # [B, 4]
    first_contact = sensor.compute_first_contact(dt=env.step_dt)  # [B, 4] bool
    air_time = torch.nan_to_num(sensor.data.current_air_time, nan=0.0)  # [B, 4]

    wheel_z = asset.data.body_link_pos_w[:, idx["wheel_ids"], 2]  # [B, 4]
    min_wz = torch.min(wheel_z, dim=1, keepdim=True)[0]
    lift_z = torch.clamp(wheel_z - min_wz, min=0.0, max=0.25)

    # 悬空期间持续记录本步峰值抬腿高度与离地时长
    in_air = ~found
    st["peak_lift"] = torch.where(in_air, torch.maximum(st["peak_lift"], lift_z), st["peak_lift"])
    st["prev_air"] = torch.where(in_air, air_time, st["prev_air"])

    # 仅在落地瞬间结算！
    valid_dur = (st["prev_air"] >= min_air_time) & (st["prev_air"] <= max_air_time)
    lift_score = torch.clamp((st["peak_lift"] - min_lift) / max(target_lift - min_lift, 1e-4), 0.0, 1.0)
    # 交替迈步校验：同一条脚连续颠脚惩罚至 0.2x，换脚或对角迈步 1.0x
    foot_ids = torch.arange(4, device=device).unsqueeze(0).expand(B, 4)
    same_as_last = foot_ids == st["last_foot"].unsqueeze(1)
    alt_mult = torch.where(same_as_last, torch.full_like(lift_score, 0.2), torch.ones_like(lift_score))

    td_mask = first_contact & valid_dur & (st["peak_lift"] >= min_lift)
    step_rew = (td_mask.float() * lift_score * alt_mult).sum(dim=1).clamp(max=2.0)

    # 更新最近一次有效落地的脚编号，并清零已落地脚的摆动峰值
    any_td = td_mask.any(dim=1)
    if any_td.any():
        # 若同时两脚落地（如对角着地），任取索引更新
        td_idx = td_mask.float().argmax(dim=1)
        st["last_foot"] = torch.where(any_td, td_idx, st["last_foot"])
    st["peak_lift"] = torch.where(found, torch.zeros_like(st["peak_lift"]), st["peak_lift"])
    st["prev_air"] = torch.where(found, torch.zeros_like(st["prev_air"]), st["prev_air"])

    # 门控：必须前进 + 非限高钻洞 + 障碍区满额（平地给 0.15 保持平地轮滚高效）
    local_ground_z = wheel_z.mean(dim=1) - naming.WHEEL_RADIUS
    has_bar, _ = _sense_overhead_ceiling_height(env, local_ground_z, asset.data.root_link_pos_w[:, 2])
    roughness = _sense_terrain_roughness(env)
    rough_factor = torch.clamp((roughness - 0.018) / 0.045, 0.0, 1.0)
    terrain_gate = (0.15 + 0.85 * rough_factor) * (~has_bar).float()
    move_gate = torch.clamp((asset.data.root_link_lin_vel_w[:, 0] - 0.12) / 0.28, 0.0, 1.0)
    # 机身必须保持平衡（翻歪着落地不给步态分）
    g_xy_sq = torch.sum(torch.square(asset.data.projected_gravity_b[:, :2]), dim=1)
    bal_gate = torch.exp(-8.0 * g_xy_sq)

    out = step_rew * terrain_gate * move_gate * bal_gate
    st["last_buf"] = buf.clone()
    st["last_out"] = out
    return out


def anti_leg_dangling_penalty(
    env: "ManagerBasedRlEnv",
    max_air_time: float = 0.22,
    sensor_name: str = "feet_ground_contact",
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """严惩“一直抬着一条腿三脚走”的刷分畸形步态：
    1. 任何一只车轮连续离地悬空超过 max_air_time (0.22s)，按超出时长的平方严厉扣分；
    2. 在平地/坡道/独木桥等无深坑断层处，若长期仅 3 轮着地（有轮子悬空 > 3.5cm），额外惩罚，
       逼出稳健四轮着地平衡步态（仅在真正跨越台阶/墙/深沟/桩隙的短暂瞬间抬腿）。
    """
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    sensor = env.scene[sensor_name]
    air_time = sensor.data.current_air_time  # [B, 4]
    if air_time is None:
        air_time = torch.zeros((env.num_envs, 4), device=env.device)
    air_time = torch.nan_to_num(air_time, nan=0.0)

    # 单腿持续悬空超过 max_air_time 严厉惩罚（加 0.8s 上限防止轮子挂在桥边/墙沿超时导致平方项炸掉 Critic Value Loss！）
    long_air_pen = torch.sum(torch.clamp(air_time - max_air_time, min=0.0, max=0.80).square(), dim=1) * 4.0

    # 平缓段（非强起伏）出现长期少于 4 轮着地额外扣分
    found = (sensor.data.found > 0.5).float()  # [B, 4]
    missing_wheels = torch.clamp(4.0 - found.sum(dim=1), min=0.0)
    roughness = _sense_terrain_roughness(env)
    flat_factor = torch.clamp(1.0 - (roughness - 0.020) / 0.050, 0.0, 1.0)
    three_leg_pen = flat_factor * 0.25 * missing_wheels.square()

    # 额外惩罚一只轮子显著高于其余三只轮子中位数（防翘单腿）
    idx = _get_cached_pose_indices(env, asset)
    wheel_z = asset.data.body_link_pos_w[:, idx["wheel_ids"], 2]
    med_z = torch.median(wheel_z, dim=1, keepdim=True)[0]
    excess_single_lift = torch.clamp(wheel_z - med_z - 0.055, min=0.0)
    single_dangle_pen = flat_factor * 3.0 * torch.sum(excess_single_lift.square(), dim=1)

    return long_air_pen + three_leg_pen + single_dangle_pen


def four_wheel_balanced_contact_reward(
    env: "ManagerBasedRlEnv",
    sensor_name: str = "feet_ground_contact",
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """四轮均衡着地与躯干平稳正向奖励：
    仅当四轮稳健接触地面（或复杂障碍时至少 3 轮接触）且机身无明显横滚/俯仰晃动时给分，
    鼓励脚踏实地、四平八稳地通过复杂地形，而非靠悬空单腿博弈。
    """
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    sensor = env.scene[sensor_name]
    contact_frac = (sensor.data.found > 0.5).float().mean(dim=1)  # 0.0, 0.25, 0.5, 0.75, 1.0
    # 平方放大四轮全着地 (1.0) 相比三轮悬空 (0.5625) 的优势
    grounded = contact_frac.square()

    g_xy_sq = torch.sum(torch.square(asset.data.projected_gravity_b[:, :2]), dim=1)
    ang_xy_sq = torch.sum(torch.square(asset.data.root_link_ang_vel_b[:, :2]), dim=1)
    steady = torch.exp(-(10.0 * g_xy_sq + 0.15 * ang_xy_sq))
    # 静止停步不给分，必须边稳步前进边保持四轮均衡着地
    moving = torch.clamp(asset.data.root_link_lin_vel_w[:, 0] / 0.25, min=0.0, max=1.0)
    return grounded * steady * moving


def collision_impact_and_lateral_shock_penalty(
    env: "ManagerBasedRlEnv",
    feet_sensor_name: str = "feet_ground_contact",
    body_sensor_name: str = "body_collision",
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """综合碰撞力、横向冲撞与无用磕碰冲击力惩罚：
    1. 车轮切向/横向搓地磕碰力惩罚（contact frame 切向力 > 18N，消除横移刮蹭与撞边）；
    2. 车轮瞬时着地/撞壁法向重击冲击惩罚（first_contact 落地冲击 > 75N 或持续硬顶墙/台阶 > 110N）；
    3. 腿部连杆/髋膝 (body_collision) 碰撞接触力惩罚（按实际碰撞力幅值罚，不止按是否接触罚）；
    4. 机身横向晃动速度 v_y^2、横向急剧加速度冲击 Δv_y^2 与竖直颠簸速度 v_z^2 惩罚。
    """
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]

    # 1 & 2) 车轮 3D 接触力（contact frame: [:, :, 0] = 法向力, [:, :, 1:3] = 切向/横向力）
    feet_sensor = env.scene[feet_sensor_name]
    f_feet = torch.nan_to_num(feet_sensor.data.force, nan=0.0, posinf=300.0, neginf=-300.0)
    f_normal = f_feet[..., 0].abs()                          # [B, 4]
    f_tangent = torch.norm(f_feet[..., 1:3], dim=-1)         # [B, 4]
    first_contact = feet_sensor.compute_first_contact(dt=env.step_dt).float()

    # 落地/撞击瞬时冲击（按 38.3 kg 整机 94N/轮静载翻倍标定：>150N 起罚）
    landing_shock = torch.sum(
        first_contact * torch.clamp((f_normal - 150.0) / 160.0, min=0.0, max=3.0).square(), dim=1
    )
    # 持续硬撞台阶立面/高墙产生的超大法向力（>220N 起罚）
    excess_normal = torch.sum(
        torch.clamp((f_normal - 220.0) / 180.0, min=0.0, max=3.0).square(), dim=1
    )
    # 无用横向与切向搓地磕碰力（>36N 起罚，保留正常爬陡坡切向驱动力余量）
    tangent_scrub = torch.sum(
        torch.clamp((f_tangent - 36.0) / 90.0, min=0.0, max=3.0).square(), dim=1
    )

    # 3) 机身/大小腿/髋关节碰撞力惩罚
    body_force_pen = torch.zeros(env.num_envs, device=env.device)
    try:
        body_sensor = env.scene[body_sensor_name]
        f_body = torch.nan_to_num(body_sensor.data.force, nan=0.0, posinf=400.0, neginf=-400.0)
        body_mag = torch.norm(f_body, dim=-1)  # [B, P]
        body_force_pen = torch.sum(torch.clamp(body_mag / 70.0, min=0.0, max=4.0).square(), dim=1)
    except (KeyError, ValueError):
        pass

    # 4) 机身横向速度、横向冲击加速度与竖直颠簸冲击
    lin_vel_b = asset.data.root_link_lin_vel_b
    vy = lin_vel_b[:, 1]
    vz = lin_vel_b[:, 2]
    prev_vy = getattr(env, "_prev_body_vy", None)
    buf = env.episode_length_buf
    if prev_vy is None or prev_vy.shape != vy.shape:
        vy_jolt = torch.zeros_like(vy)
    else:
        reset = buf <= 1
        vy_jolt = torch.where(reset, torch.zeros_like(vy), (vy - prev_vy).square())
    setattr(env, "_prev_body_vy", vy.detach().clone())

    lateral_motion_pen = 0.4 * vy.square() + 0.8 * vy_jolt + 0.15 * vz.square()

    return 0.5 * landing_shock + 0.4 * excess_normal + 0.5 * tangent_scrub + 0.6 * body_force_pen + lateral_motion_pen


def stone_zone_speed_cap_penalty(
    env: "ManagerBasedRlEnv",
    x_start: float = 11.15,
    x_end: float = 14.55,
    max_vx: float = 0.42,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """梅花桩区限速惩罚：严禁一瞬间高速冲过梅花桩！超过 max_vx (0.42 m/s) 按超速平方严厉扣分。"""
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    x_patch = asset.data.root_link_pos_w[:, 0] - env.scene.env_origins[:, 0] + 0.40
    in_stones = (x_patch >= x_start) & (x_patch <= x_end)
    vx = asset.data.root_link_lin_vel_w[:, 0]
    overspeed = torch.clamp(vx - max_vx, min=0.0)
    return in_stones.float() * (overspeed.square() * 6.0 + overspeed * 1.5)


def gantry_crouch_pass_reward(
    env: "ManagerBasedRlEnv",
    margin: float = naming.TORSO_TOP_OFFSET + 0.016,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """真碰撞低限高架主动俯身通行高密奖励：
    当 ceiling_scanner 探测到前方或头顶有真碰撞限高顶板/横梁时：
    - 机器狗主动将机身重心压低到 ``bar_clearance - margin``（留出机身顶面 + 安全余量）且向前滚动，
      立即给予密集正向奖励，给出极清晰梯度让纯 RL 快速掌握“提前 0.95m 见梁即深蹲、出梁即起立”。
    """
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    idx = _get_cached_pose_indices(env, asset)

    wheel_z = asset.data.body_link_pos_w[:, idx["wheel_ids"], 2]
    local_ground_z = wheel_z.mean(dim=1) - naming.WHEEL_RADIUS
    com_height = asset.data.root_link_pos_w[:, 2] - local_ground_z

    has_bar, bar_clear = _sense_overhead_ceiling_height(env, local_ground_z, asset.data.root_link_pos_w[:, 2])
    target_crouch = torch.clamp(bar_clear - margin, min=0.150, max=naming.STAND_BASE_HEIGHT - 0.02)
    crouch_err = torch.clamp(com_height - target_crouch, min=0.0)
    crouch_ok = torch.exp(-torch.square(crouch_err / 0.040)) * (com_height > 0.132).float()
    fwd_factor = torch.clamp(asset.data.root_link_lin_vel_w[:, 0] / 0.45, min=0.15, max=1.0)
    return has_bar.float() * crouch_ok * fwd_factor




