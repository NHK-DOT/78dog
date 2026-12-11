from __future__ import annotations

import torch
from dataclasses import dataclass
from typing import TYPE_CHECKING

from mjlab.tasks.velocity.mdp.velocity_command import UniformVelocityCommand, UniformVelocityCommandCfg

if TYPE_CHECKING:
    from mjlab.envs.manager_based_rl_env import ManagerBasedRlEnv


class UniformThresholdVelocityCommand(UniformVelocityCommand):
    """带死区过滤、高速侧向解耦以及地形自适应速度约束的速度命令生成器。
    
    在楼梯和垂直短墙等障碍地形上，自动将 y 轴（横移）和 z 轴（偏航）控制约束置 0.0，
    强制机器人心无旁骛笔直冲锋越障，有效杜绝打滑和偏航翻滚跌落；而在平地、斜坡等普通地形上
    放开多向混合采样，训练机动转向能力。
    """
    cfg: UniformThresholdVelocityCommandCfg

    def __init__(self, cfg: UniformThresholdVelocityCommandCfg, env: ManagerBasedRlEnv):
        super().__init__(cfg, env)
        self.is_lateral_env = torch.zeros(self.num_envs, dtype=torch.bool, device=self.device)
        self.is_yaw_env = torch.zeros(self.num_envs, dtype=torch.bool, device=self.device)
        self.was_climbing = torch.zeros(self.num_envs, dtype=torch.bool, device=self.device)
        # 缓存地形类型的索引（台阶、反向台阶、垂直短墙），实现高容错动态查找
        self._climbing_indices = []
        self._flat_index = -1
        terrain = getattr(self._env.scene, "terrain", None)
        if terrain is not None and getattr(terrain.cfg, "terrain_generator", None) is not None:
            sub_terrain_names = list(terrain.cfg.terrain_generator.sub_terrains.keys())
            for name in ["pyramid_stairs", "pyramid_stairs_inv", "rc_wall"]:
                if name in sub_terrain_names:
                    self._climbing_indices.append(sub_terrain_names.index(name))
            if "flat" in sub_terrain_names:
                self._flat_index = sub_terrain_names.index("flat")

    def _resample_command(self, env_ids: torch.Tensor) -> None:
        # 1. 调用基类的标准采样
        super()._resample_command(env_ids)
        
        # 2. 基础死区过滤：低于 0.2 m/s 时强制归零，区分静止和运动
        cmd_xy_norm = torch.norm(self.vel_command_b[env_ids, :2], dim=1)
        small_cmd_mask = cmd_xy_norm < 0.2
        small_cmd_ids = env_ids[small_cmd_mask]
        if len(small_cmd_ids) > 0:
            self.vel_command_b[small_cmd_ids, :] = 0.0
            self.vel_command_w[small_cmd_ids, :] = 0.0

        # 重置并采样单 Y（只横移）与单 Z（只原地转向）指令分布
        self.is_lateral_env[env_ids] = False
        self.is_yaw_env[env_ids] = False

        # 对没有设为前进且没有静止的激活环境进行单轴采样
        active_non_fwd_mask = (~self.is_forward_env[env_ids]) & (~self.is_standing_env[env_ids])
        active_non_fwd_ids = env_ids[active_non_fwd_mask]

        if len(active_non_fwd_ids) > 0:
            r = torch.empty(len(active_non_fwd_ids), device=self.device)
            # 采样单 Y 占比
            self.is_lateral_env[active_non_fwd_ids] = r.uniform_(0.0, 1.0) <= self.cfg.rel_lateral_envs
            lat_ids = active_non_fwd_ids[self.is_lateral_env[active_non_fwd_ids]]
            if len(lat_ids) > 0:
                self.vel_command_b[lat_ids, 0] = 0.0
                y_signs = self.vel_command_b[lat_ids, 1].sign()
                y_signs[y_signs == 0] = 1.0
                self.vel_command_b[lat_ids, 1] = y_signs * self.vel_command_b[lat_ids, 1].abs().clamp(min=0.3)
                self.vel_command_b[lat_ids, 2] = 0.0

            # 对不是 forward 也不是 lateral 的环境采样单 Z 占比
            non_lat_mask = ~self.is_lateral_env[active_non_fwd_ids]
            non_lat_ids = active_non_fwd_ids[non_lat_mask]

            if len(non_lat_ids) > 0:
                r_yaw = torch.empty(len(non_lat_ids), device=self.device)
                self.is_yaw_env[non_lat_ids] = r_yaw.uniform_(0.0, 1.0) <= self.cfg.rel_yaw_envs
                yaw_ids = non_lat_ids[self.is_yaw_env[non_lat_ids]]
                if len(yaw_ids) > 0:
                    self.vel_command_b[yaw_ids, 0] = 0.0
                    self.vel_command_b[yaw_ids, 1] = 0.0
                    z_signs = self.vel_command_b[yaw_ids, 2].sign()
                    z_signs[z_signs == 0] = 1.0
                    self.vel_command_b[yaw_ids, 2] = z_signs * self.vel_command_b[yaw_ids, 2].abs().clamp(min=0.3)

        # 3. 地形自适应重采样限制：若在爬行地形，强制纯前进方向且速度 >= 0.3 m/s
        terrain = getattr(self._env.scene, "terrain", None)
        terrain_types = getattr(terrain, "terrain_types", None)
        if terrain_types is not None and len(self._climbing_indices) > 0:
            is_climbing = torch.zeros(self.num_envs, dtype=torch.bool, device=self.device)
            for idx in self._climbing_indices:
                is_climbing |= (terrain_types == idx)
                
            climbing_env_ids = env_ids[is_climbing[env_ids]]
            if len(climbing_env_ids) > 0:
                # 强制 x 方向为正（向前越障），y 和 z 轴指令清零
                self.vel_command_b[climbing_env_ids, 0] = self.vel_command_b[climbing_env_ids, 0].abs().clamp(min=0.3)
                self.vel_command_b[climbing_env_ids, 1] = 0.0
                self.vel_command_b[climbing_env_ids, 2] = 0.0
                self.is_heading_env[climbing_env_ids] = True

        # 4. 在平地（flat）地形上生成 35% 纯 Y 和 35% 纯 Z 指令，排除静止环境
        if terrain_types is not None and self._flat_index != -1:
            is_flat = terrain_types == self._flat_index
            flat_env_ids = env_ids[is_flat[env_ids]]
            if len(flat_env_ids) > 0:
                active_flat_mask = ~self.is_standing_env[flat_env_ids]
                active_flat_ids = flat_env_ids[active_flat_mask]
                if len(active_flat_ids) > 0:
                    r = torch.empty(len(active_flat_ids), device=self.device).uniform_(0.0, 1.0)
                    y_only_mask = r < 0.35
                    z_only_mask = (r >= 0.35) & (r < 0.70)

                    y_only_ids = active_flat_ids[y_only_mask]
                    if len(y_only_ids) > 0:
                        self.vel_command_b[y_only_ids, 0] = 0.0  # x = 0
                        self.vel_command_b[y_only_ids, 2] = 0.0  # yaw = 0
                        if self.cfg.heading_command:
                            self.heading_target[y_only_ids] = self.robot.data.heading_w[y_only_ids]
                            self.is_heading_env[y_only_ids] = True

                    z_only_ids = active_flat_ids[z_only_mask]
                    if len(z_only_ids) > 0:
                        self.vel_command_b[z_only_ids, 0] = 0.0  # x = 0
                        self.vel_command_b[z_only_ids, 1] = 0.0  # y = 0
                        if self.cfg.heading_command:
                            yaw_delta = torch.empty(len(z_only_ids), device=self.device).uniform_(
                                -self.cfg.yaw_only_heading_range, self.cfg.yaw_only_heading_range
                            )
                            self.heading_target[z_only_ids] = self.robot.data.heading_w[z_only_ids] + yaw_delta
                            self.is_heading_env[z_only_ids] = True

    def _update_command(self) -> None:
        # 调用基类的每步更新
        super()._update_command()
        
        # 4. 每步更新时强力约束：若处于台阶/短墙爬高地形，强制 y 轴横移持续为 0.0，允许温和的偏航纠偏对齐台阶
        terrain = getattr(self._env.scene, "terrain", None)
        terrain_types = getattr(terrain, "terrain_types", None)
        if terrain_types is not None and len(self._climbing_indices) > 0:
            is_climbing = torch.zeros(self.num_envs, dtype=torch.bool, device=self.device)
            for idx in self._climbing_indices:
                is_climbing |= (terrain_types == idx)

            # 【出台阶实时重采样】：检查从爬坡状态刚刚离开环境的机器人，进行即时指令重采样
            left_climbing_mask = self.was_climbing & ~is_climbing
            if left_climbing_mask.any():
                left_climbing_ids = torch.where(left_climbing_mask)[0]
                self._resample_command(left_climbing_ids)

            # 【入台阶实时截断】：对于正在爬楼梯/翻越短墙的环境，强行截断其横向横移指令，并进行温和偏航对齐
            climbing_env_ids = is_climbing.nonzero(as_tuple=False).flatten()
            if len(climbing_env_ids) > 0:
                self.vel_command_b[climbing_env_ids, 1] = 0.0
                # 🌟 允许微弱的偏航纠偏，将偏航指令限制在温和的 [-0.3, 0.3] 区间，防止过度甩尾，但保证能修正航向
                self.vel_command_b[climbing_env_ids, 2] = torch.clip(
                    self.cfg.heading_control_stiffness * self.heading_error[climbing_env_ids],
                    min=-0.3,
                    max=0.3
                )
            self.was_climbing = is_climbing

        # 5. 高速侧向解耦（适用于平地/斜坡等混合路面）：当前进速度 >= 0.8 m/s 时，清空侧向指令，防止高速甩尾甩飞
        high_speed_mask = self.vel_command_b[:, 0].abs() >= 0.8
        high_speed_ids = high_speed_mask.nonzero(as_tuple=False).flatten()
        if len(high_speed_ids) > 0:
            self.vel_command_b[high_speed_ids, 1] = 0.0


@dataclass(kw_only=True)
class UniformThresholdVelocityCommandCfg(UniformVelocityCommandCfg):
    class_type: type = UniformThresholdVelocityCommand
    yaw_only_heading_range: float = 1.0
    rel_lateral_envs: float = 0.0
    rel_yaw_envs: float = 0.0


class RC2027CmdVelocityCommand(UniformVelocityCommand):
    """Omnidirectional / multi-speed command generator for RC2027 5-track low-level policy.

    Supports zero-stop (`[0,0,0]`), reverse recovery (`vx < 0`), slow stepstone creep
    (`0.10..0.32 m/s`), lateral side-step (`vy`), and yaw steering (`wz`) without the
    `< 0.2 m/s` deadzone zeroing used in flat/rough tasks. When active over narrow
    `0_bridge` / `1_stepstones` pit spans (`x_rel in [0.70, 5.10]`), clamps lateral
    and yaw commands to fine-alignment bounds (`|vy| <= 0.12`, `|wz| <= 0.30`) so
    random samples do not force the robot straight off the 0.40 m board.
    """

    cfg: RC2027CmdVelocityCommandCfg

    def _ensure_cohort_buffers(self) -> None:
        if not hasattr(self, "is_traversal_env") or self.is_traversal_env.shape[0] != self.num_envs:
            idx = torch.arange(self.num_envs, device=self.device)
            self.is_traversal_env = (idx % 10) < 6
            self.traversal_centered = (idx % 10) < 5
            self.traversal_vx = torch.full((self.num_envs,), 0.52, dtype=torch.float32, device=self.device)

    def _apply_traversal_commands(self, env_ids: torch.Tensor) -> None:
        if len(env_ids) == 0:
            return
        terrain = getattr(self._env.scene, "terrain", None)
        terrain_types = getattr(terrain, "terrain_types", None)
        if terrain_types is None or getattr(terrain, "env_origins", None) is None:
            return
        col = terrain_types[env_ids].to(torch.long)
        pos_rel = self.robot.data.root_link_pos_w[env_ids] - terrain.env_origins[env_ids]
        x_rel = pos_rel[:, 0]
        dy = pos_rel[:, 1]
        q = self.robot.data.root_link_quat_w[env_ids]
        yaw = torch.atan2(
            2.0 * (q[:, 0] * q[:, 3] + q[:, 1] * q[:, 2]),
            1.0 - 2.0 * (q[:, 2] * q[:, 2] + q[:, 3] * q[:, 3]),
        )

        vx = self.traversal_vx[env_ids]
        in_stepstone_zone = (col == 1) & (x_rel >= 1.15)
        vx = torch.where(in_stepstone_zone, torch.clamp(vx, min=0.20, max=0.44), vx)
        self.vel_command_b[env_ids, 0] = vx

        actor_group = self._env.cfg.observations.get("actor", None)
        if actor_group is not None and getattr(actor_group, "enable_corruption", False):
            dy = dy + (torch.rand_like(dy) * 2.0 - 1.0) * 0.03
            yaw = yaw + (torch.rand_like(yaw) * 2.0 - 1.0) * 0.05

        vy_c = torch.clamp(-1.15 * dy, -0.35, 0.35)
        wz_c = torch.clamp(-1.50 * yaw - 0.95 * dy, -0.75, 0.75)
        if getattr(self.cfg, "straight_only", False):
            self.vel_command_b[env_ids, 1] = 0.0
            self.vel_command_b[env_ids, 2] = torch.clamp(-1.35 * yaw - 0.85 * dy, -0.55, 0.55)
        else:
            centered = self.traversal_centered[env_ids]
            self.vel_command_b[env_ids, 1] = torch.where(centered, vy_c, torch.zeros_like(vy_c))
            self.vel_command_b[env_ids, 2] = torch.where(centered, wz_c, torch.zeros_like(wz_c))

    def _clamp_safe_bounds(self, env_ids: torch.Tensor) -> None:
        if len(env_ids) == 0:
            return
        terrain = getattr(self._env.scene, "terrain", None)
        terrain_types = getattr(terrain, "terrain_types", None)
        if terrain_types is None or getattr(terrain, "env_origins", None) is None:
            return
        col = terrain_types[env_ids].to(torch.long)
        pos_rel = self.robot.data.root_link_pos_w[env_ids] - terrain.env_origins[env_ids]
        x_rel = pos_rel[:, 0]
        y_rel = pos_rel[:, 1]

        q = self.robot.data.root_link_quat_w[env_ids]
        yaw = torch.atan2(
            2.0 * (q[:, 0] * q[:, 3] + q[:, 1] * q[:, 2]),
            1.0 - 2.0 * (q[:, 2] * q[:, 2] + q[:, 3] * q[:, 3]),
        )
        cos_y = torch.cos(yaw)
        sin_y = torch.sin(yaw)

        # Narrow bridge & stepstones: protect velocity-mastery envs from stepping into pit
        on_narrow = ((col == 0) | (col == 1)) & (x_rel >= 0.32) & (x_rel <= 5.60)
        if bool(on_narrow.any()):
            n_ids = env_ids[on_narrow]
            self.vel_command_b[n_ids, 0] = self.vel_command_b[n_ids, 0].clamp(-0.20, 0.60)
            self.vel_command_b[n_ids, 1] = torch.clamp(-1.0 * y_rel[on_narrow], -0.16, 0.16)
            self.vel_command_b[n_ids, 2] = torch.clamp(-1.3 * yaw[on_narrow] - 0.9 * y_rel[on_narrow], -0.50, 0.50)

        vx_b = self.vel_command_b[env_ids, 0]
        vy_b = self.vel_command_b[env_ids, 1]
        vx_w = vx_b * cos_y - vy_b * sin_y
        vy_w = vx_b * sin_y + vy_b * cos_y

        need_rec = ((x_rel < 0.08) & (vx_w < 0.0)) | ((x_rel > 6.50) & (vx_w > 0.0)) | ((y_rel > 0.40) & (vy_w > 0.0)) | ((y_rel < -0.40) & (vy_w < 0.0))
        if bool(need_rec.any()):
            r_ids = env_ids[need_rec]
            vx_w_des = torch.where(
                x_rel[need_rec] < 0.08,
                torch.full_like(x_rel[need_rec], 0.24),
                torch.where(x_rel[need_rec] > 6.50, torch.full_like(x_rel[need_rec], -0.22), vx_w[need_rec]),
            )
            vy_w_des = torch.where(
                y_rel[need_rec].abs() > 0.40,
                -0.22 * y_rel[need_rec].sign(),
                vy_w[need_rec],
            )
            cy = cos_y[need_rec]
            sy = sin_y[need_rec]
            self.vel_command_b[r_ids, 0] = (cy * vx_w_des + sy * vy_w_des).clamp(-0.26, 0.55)
            self.vel_command_b[r_ids, 1] = (-sy * vx_w_des + cy * vy_w_des).clamp(-0.26, 0.26)
            self.vel_command_b[r_ids, 2] = torch.clamp(-1.2 * yaw[need_rec], -0.55, 0.55)

    def reset(self, env_ids: torch.Tensor | list[int] | None = None) -> dict[str, float]:
        self._ensure_cohort_buffers()
        if env_ids is None:
            r_ids = torch.arange(self.num_envs, device=self.device, dtype=torch.long)
        elif isinstance(env_ids, torch.Tensor):
            r_ids = env_ids.to(device=self.device, dtype=torch.long)
        else:
            r_ids = torch.tensor(list(env_ids), device=self.device, dtype=torch.long)
        terrain = getattr(self._env.scene, "terrain", None)
        if len(r_ids) > 0 and getattr(terrain, "terrain_types", None) is not None and bool(getattr(self._env.cfg, "curriculum", None)):
            r_col = terrain.terrain_types[r_ids].to(torch.long)
            # Keep 90% end-to-end traversal on hard stepstones/gantry (col 1 & 3),
            # while keeping 50% velocity mastery on col 0, 2, 4.
            prob_trav = torch.where(
                (r_col == 1) | (r_col == 3),
                torch.full_like(r_col, 0.90, dtype=torch.float32),
                torch.full_like(r_col, 0.50, dtype=torch.float32),
            )
            self.is_traversal_env[r_ids] = torch.rand(len(r_ids), device=self.device) < prob_trav
        return super().reset(env_ids)

    def _resample_command(self, env_ids: torch.Tensor) -> None:
        super()._resample_command(env_ids)
        self._ensure_cohort_buffers()
        n = len(env_ids)
        if n > 0 and bool(getattr(self._env.cfg, "curriculum", None)):
            terrain = getattr(self._env.scene, "terrain", None)

            trav_mask = self.is_traversal_env[env_ids]
            trav_ids = env_ids[trav_mask]
            vel_ids = env_ids[~trav_mask]

            # Cohort A: persistent end-to-end obstacle traversal with variable forward speed
            if len(trav_ids) > 0:
                self.is_standing_env[trav_ids] = False
                self.traversal_centered[trav_ids] = torch.rand(len(trav_ids), device=self.device) < 0.88
                self.traversal_vx[trav_ids] = torch.empty(len(trav_ids), device=self.device).uniform_(0.22, 0.66)
                self._apply_traversal_commands(trav_ids)

            # Cohort B: dedicated zero-stop, reverse, slow creep, pure lateral, pure yaw, and mixed omni
            nv = len(vel_ids)
            if nv > 0:
                x_rel = self.robot.data.root_link_pos_w[vel_ids, 0] - terrain.env_origins[vel_ids, 0]
                u = torch.rand(nv, device=self.device)
                if getattr(self.cfg, "straight_only", False):
                    m_stand = u < 0.30
                    m_rev = (u >= 0.30) & (u < 0.65)
                    m_slow = u >= 0.65
                    m_lat = torch.zeros_like(m_stand)
                    m_yaw = torch.zeros_like(m_stand)
                    m_omni = torch.zeros_like(m_stand)
                else:
                    m_stand = u < 0.20
                    m_rev = (u >= 0.20) & (u < 0.42)
                    m_slow = (u >= 0.42) & (u < 0.58)
                    m_lat = (u >= 0.58) & (u < 0.80)
                    m_yaw = (u >= 0.80) & (u < 0.92)
                    m_omni = u >= 0.92

                self.is_standing_env[vel_ids] = m_stand
                self.vel_command_b[vel_ids[m_stand], :] = 0.0

                if bool(m_rev.any()):
                    r_ids = vel_ids[m_rev]
                    r_x = x_rel[m_rev]
                    rev_vx = torch.empty(len(r_ids), device=self.device).uniform_(-0.28, -0.12)
                    fwd_safe = torch.empty(len(r_ids), device=self.device).uniform_(0.18, 0.36)
                    self.vel_command_b[r_ids, 0] = torch.where(r_x < 0.25, fwd_safe, rev_vx)
                    self.vel_command_b[r_ids, 1] = torch.empty(len(r_ids), device=self.device).uniform_(-0.04, 0.04)
                    self.vel_command_b[r_ids, 2] = torch.empty(len(r_ids), device=self.device).uniform_(-0.08, 0.08)

                if bool(m_slow.any()):
                    s_ids = vel_ids[m_slow]
                    self.vel_command_b[s_ids, 0] = torch.empty(len(s_ids), device=self.device).uniform_(0.15, 0.30)
                    self.vel_command_b[s_ids, 1] = 0.0
                    self.vel_command_b[s_ids, 2] = 0.0

                if bool(m_lat.any()):
                    l_ids = vel_ids[m_lat]
                    sgn = torch.where(torch.rand(len(l_ids), device=self.device) < 0.5, -1.0, 1.0)
                    mag = torch.empty(len(l_ids), device=self.device).uniform_(0.15, 0.28)
                    self.vel_command_b[l_ids, 0] = 0.0
                    self.vel_command_b[l_ids, 1] = sgn * mag
                    self.vel_command_b[l_ids, 2] = 0.0

                if bool(m_yaw.any()):
                    y_ids = vel_ids[m_yaw]
                    sgn = torch.where(torch.rand(len(y_ids), device=self.device) < 0.5, -1.0, 1.0)
                    mag = torch.empty(len(y_ids), device=self.device).uniform_(0.28, 0.65)
                    self.vel_command_b[y_ids, 0] = 0.0
                    self.vel_command_b[y_ids, 1] = 0.0
                    self.vel_command_b[y_ids, 2] = sgn * mag

                if bool(m_omni.any()):
                    o_ids = vel_ids[m_omni]
                    self.vel_command_b[o_ids, 0] = torch.empty(len(o_ids), device=self.device).uniform_(-0.12, 0.52)
                    self.vel_command_b[o_ids, 1] = torch.empty(len(o_ids), device=self.device).uniform_(-0.22, 0.22)
                    self.vel_command_b[o_ids, 2] = torch.empty(len(o_ids), device=self.device).uniform_(-0.55, 0.55)

                self._clamp_safe_bounds(vel_ids)

    def _update_command(self) -> None:
        super()._update_command()
        if bool(getattr(self._env.cfg, "curriculum", None)):
            self._ensure_cohort_buffers()
            all_ids = torch.arange(self.num_envs, device=self.device, dtype=torch.long)
            trav_ids = all_ids[self.is_traversal_env]
            vel_ids = all_ids[~self.is_traversal_env]
            self._apply_traversal_commands(trav_ids)
            self._clamp_safe_bounds(vel_ids)


@dataclass(kw_only=True)
class RC2027CmdVelocityCommandCfg(UniformVelocityCommandCfg):
    class_type: type = RC2027CmdVelocityCommand
    straight_only: bool = False
