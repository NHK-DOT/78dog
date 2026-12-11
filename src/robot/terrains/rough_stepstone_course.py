"""两条高难度串联复合赛道地形生成器（强化版：加大粗糙落差、更低限高架、更陡上下坡、更多更高上下楼梯、更高越障墙、以及 20cm 净间距梅花桩）：

1. BoxRoughAndStepStoneTerrainCfg（赛道一：高难度粗糙起伏地形 + 20cm 间隔梅花桩）
   - 0.0 ~ 0.8 m：起点平台
   - 0.8 ~ 4.4 m：前半段 3.6m 高难度粗糙起伏方块阵列（最高 ±10cm 随机落差 + 连续台阶坎）
   - 4.4 ~ 5.0 m：中间过渡平台
   - 5.0 ~ 9.0 m：后半段 4.0m 深坑 + 20x20cm 交错梅花桩（同列桩边到边净间隔 20cm -> 中心距 40cm！）
   - 9.0 ~ 10.0 m：终点平台

2. BoxFullObstacleAndStepStoneTerrainCfg（赛道二：高难度全障碍大满贯 [大落差碎石 -> 低矮双限高门框 -> 大坡度上下坡 -> 5级高台阶上下楼梯 -> 双道越障高墙 -> 20cm间隔梅花桩]）
   - 0.0 ~ 0.8 m：起点平台
   - 0.8 ~ 2.6 m：第 1 关 — 高难度粗糙碎石起伏区 (最高 ±9cm 随机起伏网格)
   - 2.6 ~ 4.0 m：第 2 关 — 压低限高龙门架 (双横梁限高门框，净高最低压至 0.29m，逼迫机器狗屈膝压低机身钻过)
   - 4.0 ~ 7.0 m：第 3 关 — 大坡度上下斜坡 (1.1m 陡上坡 [最高坡顶 +0.30m，约 15.5°] -> 坡顶平台 -> 1.1m 陡下坡)
   - 7.0 ~ 10.9 m：第 4 关 — 5级上楼梯 + 梯顶平台 + 5级下楼梯 (共 10 级台阶！单级高最高 9~10cm，梯顶总高 +0.45m)
   - 10.9 ~ 12.2 m：第 5 关 — 横向越障高墙 (最高 14cm 垂直拦路墙) + 梅花桩前准备平台
   - 12.2 ~ 16.5 m：第 6 关（压轴）— 深坑 + 20x20cm 交错梅花桩阵列（桩与桩净空 20cm，中心距 40cm）
   - 16.5 ~ 17.5 m：终点平台（含橙色终点线）
"""

from __future__ import annotations

from dataclasses import dataclass, field
import math

import mujoco
import numpy as np

from mjlab.terrains.terrain_generator import SubTerrainCfg, TerrainGeometry, TerrainOutput
from mjlab.utils.color import brand_ramp

# 课程控制点：所有难度等级下梅花桩同列净间隔均为 20cm (pitch = 0.20m 桩宽 + 0.20m 净间隔 = 0.40m)，且从 Level 1 起即具备显著的高难度台阶/陡坡/低限高/大落差粗糙块
_STAGE_DIFFICULTY = np.array([0.00, 0.20, 0.40, 0.60, 0.80, 1.00])
_ROUGH_AMP = np.array([0.055, 0.068, 0.080, 0.090, 0.100, 0.110])
_STONE_HEIGHT_LOW = np.array([0.15, 0.17, 0.18, 0.19, 0.19, 0.19])
_STONE_HEIGHT_HIGH = np.array([0.17, 0.19, 0.20, 0.20, 0.20, 0.21])
# 梅花桩尺寸 20x20cm，净间隔固定 20cm -> 同列中心距 pitch = 0.40m
_PITCH = np.array([0.40, 0.40, 0.40, 0.40, 0.41, 0.42])
_NOISE = np.array([0.00, 0.004, 0.008, 0.012, 0.015, 0.020])
# 平台到首/末排梅花桩的边到边净间隔：首尾跨度合理衔接（10~14cm），桩与桩之间严格保持 20cm 净间隔！
_GAP = np.array([0.08, 0.10, 0.11, 0.12, 0.13, 0.14])

_ROUGH_COLOR_A = (0.42, 0.36, 0.30)
_ROUGH_COLOR_B = (0.52, 0.44, 0.35)
_STONE_COLOR = (0.13, 0.55, 0.24)
_PLATFORM_COLOR = (0.22, 0.48, 0.32, 1.0)
_GOAL_COLOR = (0.95, 0.55, 0.10, 1.0)
_STAIR_COLOR = (0.20, 0.48, 0.88)
_SLOPE_COLOR = (0.28, 0.62, 0.52, 1.0)
_WALL_COLOR = (0.92, 0.45, 0.12, 1.0)
_FRAME_COLOR = (1.0, 0.68, 0.05, 1.0)


@dataclass(kw_only=True)
class BoxRoughAndStepStoneTerrainCfg(SubTerrainCfg):
    """赛道一（高难度版）：前半段大落差粗糙地形 + 后半段 20cm 净间隔梅花桩（10.0m x 1.6m）。"""

    size: tuple[float, float] = (10.0, 1.6)
    start_length: float = 0.8
    rough_length: float = 3.6
    mid_platform_length: float = 0.6
    end_length: float = 1.0
    rough_grid_x: float = 0.25
    rough_grid_y: float = 0.32
    stone_size: tuple[float, float] = (0.20, 0.20)
    lane_spacing: float = 0.48
    max_step: float = 0.54
    pit_depth: float = 0.6

    _stone_counter: int = field(default=0, init=False, repr=False)

    def _params(self, difficulty: float) -> dict[str, float]:
        d = float(np.clip(difficulty, 0.0, 1.0))
        return {
            "rough_amp": float(np.interp(d, _STAGE_DIFFICULTY, _ROUGH_AMP)),
            "height_low": float(np.interp(d, _STAGE_DIFFICULTY, _STONE_HEIGHT_LOW)),
            "height_high": float(np.interp(d, _STAGE_DIFFICULTY, _STONE_HEIGHT_HIGH)),
            "pitch": float(np.interp(d, _STAGE_DIFFICULTY, _PITCH)),
            "noise": float(np.interp(d, _STAGE_DIFFICULTY, _NOISE)),
            "gap": float(np.interp(d, _STAGE_DIFFICULTY, _GAP)),
        }

    def function(
        self,
        difficulty: float,
        spec: mujoco.MjSpec,
        rng: np.random.Generator,
    ) -> TerrainOutput:
        body = spec.body("terrain")
        geometries: list[TerrainGeometry] = []

        sx, sy = self.size
        cy = sy / 2.0
        p = self._params(difficulty)
        h_nom = 0.5 * (p["height_low"] + p["height_high"])
        bottom = -self.pit_depth

        floor = body.add_geom(
            type=mujoco.mjtGeom.mjGEOM_BOX,
            size=(sx / 2.0, sy / 2.0, 0.05),
            pos=(sx / 2.0, cy, bottom - 0.05),
        )
        geometries.append(TerrainGeometry(geom=floor, color=(0.16, 0.16, 0.18, 1.0)))

        def _add_platform(x0: float, length: float, top_z: float, color: tuple) -> None:
            half_h = (top_z - bottom) / 2.0
            g = body.add_geom(
                type=mujoco.mjtGeom.mjGEOM_BOX,
                size=(length / 2.0, sy / 2.0, half_h),
                pos=(x0 + length / 2.0, cy, bottom + half_h),
            )
            geometries.append(TerrainGeometry(geom=g, color=color))

        _add_platform(0.0, self.start_length, h_nom, _PLATFORM_COLOR)

        rough_x0 = self.start_length
        rough_x1 = rough_x0 + self.rough_length
        nx = max(1, int(np.round(self.rough_length / self.rough_grid_x)))
        ny = max(1, int(np.round(sy / self.rough_grid_y)))
        cell_dx = self.rough_length / nx
        cell_dy = sy / ny
        amp = p["rough_amp"]

        for ix in range(nx):
            for iy in range(ny):
                cx = rough_x0 + (ix + 0.5) * cell_dx
                cell_cy = (iy + 0.5) * cell_dy
                edge_scale = 0.45 if (ix == 0 or ix == nx - 1) else 1.0
                dh = float(rng.uniform(-amp * edge_scale, amp * edge_scale))
                cell_top = max(bottom + 0.10, h_nom + dh)
                half_h = (cell_top - bottom) / 2.0
                base_col = _ROUGH_COLOR_A if (ix + iy) % 2 == 0 else _ROUGH_COLOR_B
                col = brand_ramp(base_col, 0.3 + 0.55 * float(np.clip((dh + amp) / max(2 * amp, 1e-4), 0.0, 1.0)))
                cell_geom = body.add_geom(
                    type=mujoco.mjtGeom.mjGEOM_BOX,
                    size=(cell_dx / 2.0, cell_dy / 2.0, half_h),
                    pos=(cx, cell_cy, bottom + half_h),
                )
                geometries.append(TerrainGeometry(geom=cell_geom, color=col))

        mid_x0 = rough_x1
        mid_x1 = mid_x0 + self.mid_platform_length
        _add_platform(mid_x0, self.mid_platform_length, h_nom, _PLATFORM_COLOR)

        end_x0 = sx - self.end_length
        _add_platform(end_x0, self.end_length, h_nom, _PLATFORM_COLOR)

        goal_marker = body.add_geom(
            type=mujoco.mjtGeom.mjGEOM_BOX,
            size=(0.06, sy / 2.0 - 0.05, 0.003),
            pos=(end_x0 + 0.08, cy, h_nom + 0.003),
        )
        goal_marker.contype = 0
        goal_marker.conaffinity = 0
        geometries.append(TerrainGeometry(geom=goal_marker, color=_GOAL_COLOR))

        half_x, half_y = self.stone_size[0] / 2.0, self.stone_size[1] / 2.0
        gap = p["gap"]
        pitch = p["pitch"]
        noise = p["noise"]
        lane_offset = self.lane_spacing / 2.0

        x_first = mid_x1 + half_x + gap
        x_last = end_x0 - half_x - gap
        x_lo = mid_x1 + half_x + 0.02
        x_hi = end_x0 - half_x - 0.02
        y_margin = half_y + 0.02

        stone_color = brand_ramp(_STONE_COLOR, 0.30 + 0.55 * float(np.clip(difficulty, 0.0, 1.0)))

        num_rows = max(2, int(np.floor(max(x_last - x_first, 0.0) / pitch)) + 1)
        row_xs = np.linspace(x_first, x_last, num_rows)
        # 左右桩列交错偏移量：当同列中心距 pitch=0.40m (净空 20cm) 时，左右交错半步距 0.16~0.20m
        stagger = min(0.18, pitch * 0.42)

        for r_idx, rx in enumerate(row_xs):
            for lane in (0, 1):
                if 0 < r_idx < len(row_xs) - 1:
                    x = float(rx + (stagger * 0.5 if lane == 1 else -stagger * 0.5))
                else:
                    x = float(rx)
                y = cy + (lane_offset if lane == 1 else -lane_offset)
                if noise > 0.0 and 0 < r_idx < len(row_xs) - 1:
                    x += float(rng.uniform(-noise, noise))
                    y += float(rng.uniform(-noise * 0.5, noise * 0.5))
                x = float(np.clip(x, x_lo, x_hi))
                if y - y_margin < 0.0 or y + y_margin > sy:
                    continue

                height = float(rng.uniform(p["height_low"], p["height_high"]))
                half_h = (height - bottom) / 2.0
                stone = body.add_geom(
                    type=mujoco.mjtGeom.mjGEOM_BOX,
                    size=(half_x, half_y, half_h),
                    pos=(x, y, bottom + half_h),
                )
                stone.name = f"stepstone_{getattr(self, 'variant', 'rough')}_{self._stone_counter}"
                self._stone_counter += 1
                geometries.append(TerrainGeometry(geom=stone, color=stone_color))

        origin = np.array([self.start_length / 2.0, cy, h_nom])
        return TerrainOutput(origin=origin, geometries=geometries)


@dataclass(kw_only=True)
class BoxFullObstacleAndStepStoneTerrainCfg(SubTerrainCfg):
    """赛道二（真高难多赛道组合版）：4 套差异化高难全障碍赛道（无任何隐形垫板、限高架开启真实物理碰撞）。

    总尺寸 16.0m x 1.6m，支持 4 种截然不同的障碍组合 variant：
    1. ``classic_extreme``   : 大落差乱石 -> 真碰撞超低限高 -> 19°陡坡凸台 -> 5级不规则高楼梯(50cm) -> 双道高墙(10/14cm) -> 真深坑梅花桩
    2. ``gap_wall_stairs``   : 3道连续真深坑跳台沟(最高30cm) -> 3连递增高墙(最高13.5cm) -> 真碰撞低限高 -> 6上4下不对称楼梯 -> 真深坑梅花桩
    3. ``bridge_tilt_gantry``: 高空独木窄桥(最窄62cm) -> 左右交替侧倾斜坡(最高14°) -> 深坑乱石阵 -> 真碰撞低限高 -> 深沟+高墙 -> 真深坑梅花桩
    4. ``chaos_shuffled``    : 每次生成随机洗牌排列多种高难障碍模块 + 真深坑变距高低差梅花桩

    所有变体均保留：
    - [0.00 ~ 0.80m]   起点平台（出生点 x = 0.40m）
    - [10.65 ~ 11.40m] 梅花桩前平地整备区（兼容分段出生）
    - [11.40 ~ 14.56m] 真 0.6m 深坑交错梅花桩（无任何隐形槽底！边到边净空随难度 10cm -> 24cm，随机高低差 ±2.5cm）
    - [14.56 ~ 16.00m] 终点平台（含橙色终点线）
    """

    size: tuple[float, float] = (16.0, 1.6)
    start_length: float = 0.8
    end_length: float = 1.44
    stone_size: tuple[float, float] = (0.24, 0.32)
    stone_edge_gap_range: tuple[float, float] = (0.08, 0.22)
    lane_spacing: float = 0.48
    pit_depth: float = 0.6
    variant: str = "classic_extreme"
    friction_range: tuple[float, float] = (1.20, 2.00)

    def function(
        self,
        difficulty: float,
        spec: mujoco.MjSpec,
        rng: np.random.Generator,
    ) -> TerrainOutput:
        body = spec.body("terrain")
        geometries: list[TerrainGeometry] = []

        d = float(np.clip(difficulty, 0.0, 1.0))
        sx, sy = self.size
        cy = sy / 2.0
        bottom = -self.pit_depth
        patch_mu = float(rng.uniform(self.friction_range[0], self.friction_range[1]))

        h_low = float(np.interp(d, _STAGE_DIFFICULTY, _STONE_HEIGHT_LOW))
        h_high = float(np.interp(d, _STAGE_DIFFICULTY, _STONE_HEIGHT_HIGH))
        h_nom = 0.5 * (h_low + h_high)

        # 全场深坑底板（真实 0.6m 深坑，无任何隐形垫板）
        floor = body.add_geom(
            type=mujoco.mjtGeom.mjGEOM_BOX,
            size=(sx / 2.0, sy / 2.0, 0.05),
            pos=(sx / 2.0, cy, bottom - 0.05),
        )
        floor.friction = np.array([patch_mu, 0.02, 0.01])
        geometries.append(TerrainGeometry(geom=floor, color=(0.14, 0.14, 0.16, 1.0)))

        def _rand_mu() -> np.ndarray:
            return np.array([float(rng.uniform(self.friction_range[0], self.friction_range[1])), 0.02, 0.01])

        def _add_box_from_bottom(
            x0: float,
            length: float,
            top_z: float,
            color: tuple,
            y0: float = 0.0,
            width: float | None = None,
            group: int = 0,
        ) -> None:
            if length <= 1e-4:
                return
            w = sy if width is None else width
            yc = cy if width is None else (y0 + w / 2.0)
            half_h = max(0.02, (top_z - bottom) / 2.0)
            g = body.add_geom(
                type=mujoco.mjtGeom.mjGEOM_BOX,
                size=(length / 2.0, w / 2.0, half_h),
                pos=(x0 + length / 2.0, yc, bottom + half_h),
            )
            g.group = group
            g.friction = _rand_mu()
            geometries.append(TerrainGeometry(geom=g, color=color))

        def _add_wall(x_center: float, wall_h: float, thick: float = 0.05, color: tuple = _WALL_COLOR) -> None:
            g = body.add_geom(
                type=mujoco.mjtGeom.mjGEOM_BOX,
                size=(thick / 2.0, (sy - 0.14) / 2.0, wall_h / 2.0),
                pos=(x_center, cy, h_nom + wall_h / 2.0),
            )
            g.group = 0
            g.friction = _rand_mu()
            geometries.append(TerrainGeometry(geom=g, color=color))

        def _add_rough_block(x0: float, length: float, nx: int = 7, ny: int = 5, pit_holes: bool = False) -> None:
            cdx, cdy = length / nx, sy / ny
            amp = (0.048 + 0.055 * d) * float(rng.uniform(0.95, 1.05))
            max_step = 0.055 + 0.032 * d
            prev_dh = np.zeros(ny, dtype=np.float64)
            wave_phase = float(rng.uniform(0.0, math.pi))
            for ix in range(nx):
                for iy in range(ny):
                    edge = 0.45 if (ix == 0 or ix == nx - 1) else 1.0
                    wave = 0.25 * amp * math.sin(wave_phase + ix * 1.1)
                    dh = float(wave + rng.uniform(-amp * edge, amp * edge))
                    if pit_holes and 0 < ix < nx - 1 and (ix + iy) % 3 == 0 and rng.random() < 0.35:
                        dh = -abs(amp) * float(rng.uniform(0.75, 1.10))
                    dh = min(dh, float(prev_dh[iy]) + max_step)
                    prev_dh[iy] = dh
                    base_col = _ROUGH_COLOR_A if (ix + iy) % 2 == 0 else _ROUGH_COLOR_B
                    col = brand_ramp(base_col, 0.28 + 0.58 * float(np.clip((dh + amp) / max(2 * amp, 1e-4), 0.0, 1.0)))
                    _add_box_from_bottom(x0 + ix * cdx, cdx, h_nom + dh, col, y0=iy * cdy, width=cdy)

        def _add_real_low_gantry(x0: float, length: float = 1.25, num_beams: int = 3) -> None:
            """真物理碰撞低矮限高龙门架：
            - 横梁置于 group=1 且保持 contype=1, conaffinity=1（真实刚体碰撞！撞到必挡住并触发终止）；
            - 顶部 upward ceiling_scanner 专扫 group=1，提前 0.8m 感知净空并全程感知头顶横梁；
            - 地面 height_scanner 专扫 group=0，不受横梁遮挡。
            """
            _add_box_from_bottom(x0, length, h_nom, (0.36, 0.38, 0.42, 1.0))
            # 净空随难度从 0.520m (L0 低于标称站姿顶高 0.59m，必须主动微蹲) 降至 0.378m (L7 必须深度俯身至 ~0.22m，留 ~3.8cm 顶隙)
            clearance = (0.520 - 0.142 * d) + float(rng.uniform(-0.004, 0.004))
            pillar_w = 0.045
            beam_half_h = 0.032
            pillar_top = h_nom + clearance + 2.0 * beam_half_h
            pillar_half_h = (pillar_top - h_nom) / 2.0

            if num_beams <= 1:
                beam_xs = [x0 + length * 0.5]
            else:
                beam_xs = list(np.linspace(x0 + 0.32, x0 + length - 0.28, num_beams))

            for bx in beam_xs:
                for y_side in (0.07, sy - 0.07):
                    p_geom = body.add_geom(
                        type=mujoco.mjtGeom.mjGEOM_BOX,
                        size=(pillar_w, pillar_w, pillar_half_h),
                        pos=(float(bx), y_side, h_nom + pillar_half_h),
                    )
                    p_geom.group = 0  # 立柱真实碰撞
                    p_geom.friction = _rand_mu()
                    geometries.append(TerrainGeometry(geom=p_geom, color=_FRAME_COLOR))

                # 真物理碰撞横梁（group=1 供 ceiling_scanner 精准感知，且保留默认 contype=1/conaffinity=1 真实刚体碰撞！）
                beam_geom = body.add_geom(
                    type=mujoco.mjtGeom.mjGEOM_BOX,
                    size=(0.06, (sy - 0.10) / 2.0, beam_half_h),
                    pos=(float(bx), cy, h_nom + clearance + beam_half_h),
                )
                beam_geom.group = 1
                beam_geom.friction = np.array([0.4, 0.02, 0.01])
                geometries.append(TerrainGeometry(geom=beam_geom, color=_FRAME_COLOR))

            # 顶部连续限高顶板（连接首尾横梁，group=1 真实碰撞，消除横梁间雷达盲区且防止机器狗在两梁中间抬头卡死）
            if len(beam_xs) >= 2:
                span = (beam_xs[-1] - beam_xs[0]) / 2.0 + 0.06
                mid_x = 0.5 * (beam_xs[0] + beam_xs[-1])
                roof_geom = body.add_geom(
                    type=mujoco.mjtGeom.mjGEOM_BOX,
                    size=(span, (sy - 0.14) / 2.0, beam_half_h * 0.75),
                    pos=(float(mid_x), cy, h_nom + clearance + beam_half_h * 1.25),
                )
                roof_geom.group = 1
                roof_geom.friction = np.array([0.4, 0.02, 0.01])
                geometries.append(TerrainGeometry(geom=roof_geom, color=(0.95, 0.62, 0.04, 0.92)))

        def _add_steep_slope(x0: float, length: float = 2.50) -> None:
            _add_box_from_bottom(x0, length, h_nom, (0.34, 0.36, 0.38, 1.0))
            slope_h = (0.19 + 0.15 * d) * float(rng.uniform(0.95, 1.05))  # 最高 +0.34m (~19°)
            top_len = 0.40
            ramp_run = max(0.75, (length - top_len - 0.10) / 2.0)
            ramp_len = math.hypot(ramp_run, slope_h)
            pitch_angle = math.atan2(slope_h, ramp_run)
            ramp_thick = 0.08

            up_x0 = x0 + 0.05
            up_cx = up_x0 + ramp_run / 2.0
            up_cz = h_nom + slope_h / 2.0 - (ramp_thick / 2.0) * math.cos(pitch_angle)
            up_ramp = body.add_geom(
                type=mujoco.mjtGeom.mjGEOM_BOX,
                size=(ramp_len / 2.0, (sy - 0.08) / 2.0, ramp_thick / 2.0),
                pos=(up_cx, cy, up_cz),
            )
            up_ramp.quat = np.array([math.cos(-pitch_angle / 2.0), 0.0, math.sin(-pitch_angle / 2.0), 0.0])
            up_ramp.friction = _rand_mu()
            geometries.append(TerrainGeometry(geom=up_ramp, color=_SLOPE_COLOR))

            top_extra = float(rng.uniform(0.018, 0.035)) * (0.4 + 0.6 * d)
            top_x0 = up_x0 + ramp_run
            _add_box_from_bottom(top_x0, top_len, h_nom + slope_h + top_extra, _SLOPE_COLOR, y0=0.04, width=sy - 0.08)

            dn_x0 = top_x0 + top_len
            dn_cx = dn_x0 + ramp_run / 2.0
            dn_ramp = body.add_geom(
                type=mujoco.mjtGeom.mjGEOM_BOX,
                size=(ramp_len / 2.0, (sy - 0.08) / 2.0, ramp_thick / 2.0),
                pos=(dn_cx, cy, up_cz),
            )
            dn_ramp.quat = np.array([math.cos(pitch_angle / 2.0), 0.0, math.sin(pitch_angle / 2.0), 0.0])
            dn_ramp.friction = _rand_mu()
            geometries.append(TerrainGeometry(geom=dn_ramp, color=_SLOPE_COLOR))

        def _add_stairs(x0: float, length: float = 3.55, up_steps: int = 5, dn_steps: int = 5) -> None:
            lead = 0.20
            top_len = 0.45
            _add_box_from_bottom(x0, lead, h_nom, (0.34, 0.36, 0.38, 1.0))
            step_h_base = 0.055 + 0.045 * d  # 单级 5.5cm -> 10.0cm（5级总高最高 50cm！）
            avail = max(1.0, length - lead - top_len)
            up_run = avail * (up_steps / (up_steps + dn_steps)) / up_steps
            dn_run = avail * (dn_steps / (up_steps + dn_steps)) / dn_steps

            cur_z = h_nom
            for k in range(up_steps):
                dh_step = step_h_base * float(rng.uniform(0.88, 1.12))
                cur_z += dh_step
                col = brand_ramp(_STAIR_COLOR, 0.18 + 0.72 * (k / max(1, up_steps - 1)))
                _add_box_from_bottom(x0 + lead + k * up_run, up_run, cur_z, col)

            top_x0 = x0 + lead + up_steps * up_run
            _add_box_from_bottom(top_x0, top_len, cur_z, brand_ramp(_STAIR_COLOR, 0.94))

            dn_x0 = top_x0 + top_len
            total_rise = cur_z - h_nom
            for k in range(dn_steps):
                frac = 1.0 - (k + 1) / dn_steps
                dn_z = h_nom + total_rise * frac
                col = brand_ramp(_STAIR_COLOR, 0.85 - 0.65 * (k / max(1, dn_steps - 1)))
                _add_box_from_bottom(dn_x0 + k * dn_run, dn_run, dn_z, col)

        def _add_gap_jumps(x0: float, length: float = 2.60, num_gaps: int = 3) -> None:
            """连续真深坑跳台沟：沟宽随难度 8cm -> 28cm，沟底为 0.6m 真深坑，首段留足助跑踏板！"""
            gap_w = (0.08 + 0.20 * d) * float(rng.uniform(0.94, 1.06))
            lead_slab = min(0.55, length * 0.25)
            _add_box_from_bottom(x0, lead_slab, h_nom, (0.20, 0.56, 0.44, 1.0))
            rem = max(0.4, length - lead_slab - num_gaps * gap_w)
            slab_w = max(0.36, rem / max(1, num_gaps))
            cur_x = x0 + lead_slab + gap_w
            for i in range(num_gaps):
                w = min(slab_w, x0 + length - cur_x)
                if w > 0.05:
                    z_off = float(rng.uniform(-0.018 * d, 0.022 * d))
                    col = (0.16, 0.48, 0.38, 1.0) if i % 2 == 0 else (0.20, 0.56, 0.44, 1.0)
                    _add_box_from_bottom(cur_x, w, h_nom + z_off, col)
                cur_x += slab_w + gap_w

        def _add_narrow_bridge(x0: float, length: float = 2.40) -> None:
            """高空独木窄桥：宽度随难度从 0.94m 收缩至 0.68m（适配 0.488m 轮距，两侧均为 0.6m 真深坑！），桥面叠加轻微起伏。"""
            bridge_w = max(0.68, 0.94 - 0.26 * d)
            y_shift = float(rng.uniform(-0.08 * d, 0.08 * d))
            y0 = cy - bridge_w / 2.0 + y_shift
            # 首尾衔接喇叭口 0.25m + 中间 6 段起伏窄桥面
            _add_box_from_bottom(x0, 0.22, h_nom, (0.62, 0.46, 0.24, 1.0), y0=cy - (bridge_w + 0.20) / 2.0, width=bridge_w + 0.20)
            n_seg = 6
            seg_len = (length - 0.44) / n_seg
            for i in range(n_seg):
                dh = float(rng.uniform(-0.022 * d, 0.022 * d))
                col = (0.72, 0.52, 0.24, 1.0) if i % 2 == 0 else (0.64, 0.44, 0.20, 1.0)
                _add_box_from_bottom(x0 + 0.22 + i * seg_len, seg_len, h_nom + dh, col, y0=y0, width=bridge_w)
            _add_box_from_bottom(x0 + length - 0.22, 0.22, h_nom, (0.62, 0.46, 0.24, 1.0), y0=cy - (bridge_w + 0.20) / 2.0, width=bridge_w + 0.20)

        def _add_side_tilt_slopes(x0: float, length: float = 2.60) -> None:
            """左右交替侧倾斜坡（Camber Roll Slopes）：倾角 4° -> 11°，两坡之间留平滑过渡台，严酷考验抗横滚平衡且无垂直剪切悬崖！"""
            _add_box_from_bottom(x0, length, h_nom - 0.12, (0.28, 0.30, 0.34, 1.0))
            roll_deg = (4.0 + 7.0 * d) * float(rng.uniform(0.92, 1.08))
            roll_rad = math.radians(roll_deg)
            mid_pad = 0.34
            panel_len = (length - 0.16 - mid_pad) / 2.0
            thick = 0.08
            # 首尾衔接与中间平过渡台
            _add_box_from_bottom(x0, 0.08, h_nom, (0.34, 0.36, 0.38, 1.0))
            _add_box_from_bottom(x0 + 0.08 + panel_len, mid_pad, h_nom, (0.34, 0.36, 0.38, 1.0))
            _add_box_from_bottom(x0 + length - 0.08, 0.08, h_nom, (0.34, 0.36, 0.38, 1.0))

            panel_starts = (x0 + 0.08, x0 + 0.08 + panel_len + mid_pad)
            for i, px0 in enumerate(panel_starts):
                sign = 1.0 if (i % 2 == 0) else -1.0
                ang = sign * roll_rad
                px = px0 + panel_len / 2.0
                panel = body.add_geom(
                    type=mujoco.mjtGeom.mjGEOM_BOX,
                    size=(panel_len / 2.0, (sy - 0.12) / 2.0, thick / 2.0),
                    pos=(px, cy, h_nom - thick / 2.0 + 0.015),
                )
                panel.quat = np.array([math.cos(ang / 2.0), math.sin(ang / 2.0), 0.0, 0.0])
                panel.friction = _rand_mu()
                col = (0.58, 0.34, 0.68, 1.0) if i % 2 == 0 else (0.46, 0.28, 0.62, 1.0)
                geometries.append(TerrainGeometry(geom=panel, color=col))

        def _add_multi_walls(x0: float, length: float = 1.75, num_walls: int = 2) -> None:
            _add_box_from_bottom(x0, length, h_nom, _PLATFORM_COLOR)
            if num_walls == 2:
                w1_h = (0.045 + 0.050 * d) * float(rng.uniform(0.94, 1.06))  # 4.5cm -> 9.5cm
                w2_h = (0.055 + 0.075 * d) * float(rng.uniform(0.94, 1.06))  # 5.5cm -> 13.0cm!
                _add_wall(x0 + 0.35 + float(rng.uniform(-0.02, 0.02)), w1_h, thick=0.045)
                _add_wall(x0 + 0.90 + float(rng.uniform(-0.02, 0.02)), w2_h, thick=0.050)
            else:
                xs = np.linspace(x0 + 0.30, x0 + length - 0.35, num_walls)
                for idx_w, wx in enumerate(xs):
                    frac = 0.65 + 0.35 * (idx_w / max(1, num_walls - 1))
                    wh = (0.055 + 0.075 * d) * frac * float(rng.uniform(0.94, 1.06))
                    _add_wall(float(wx), wh, thick=0.045)

        # ---------------------------------------------------------------
        # 0) 起点平台 [0.00 ~ 0.80m]
        # ---------------------------------------------------------------
        _add_box_from_bottom(0.0, 0.80, h_nom, _PLATFORM_COLOR)

        # ---------------------------------------------------------------
        # 1..5) 按 4 套赛道组合构建 [0.80 ~ 10.65m] 高难主障碍段
        # ---------------------------------------------------------------
        variant = getattr(self, "variant", "classic_extreme")
        if variant == "classic_extreme":
            # 组合 0：极限全障碍大满贯（大落差乱石 -> 真碰撞超低限高 -> 19°陡坡凸台 -> 5级50cm高楼梯 -> 10/14cm双高墙）
            _add_rough_block(0.80, 1.60, nx=8, ny=5, pit_holes=False)
            _add_real_low_gantry(2.40, 1.20, num_beams=3)
            _add_steep_slope(3.60, 2.50)
            _add_stairs(6.10, 3.45, up_steps=5, dn_steps=5)
            _add_multi_walls(9.55, 1.15, num_walls=2)
        elif variant == "gap_wall_stairs":
            # 组合 1：3道深沟跳台 -> 3连递增高墙 -> 真碰撞低限高 -> 6上4下不对称高楼梯
            _add_gap_jumps(0.80, 2.60, num_gaps=3)
            _add_multi_walls(3.40, 1.85, num_walls=3)
            _add_real_low_gantry(5.25, 1.35, num_beams=2)
            _add_stairs(6.60, 4.05, up_steps=6, dn_steps=4)
        elif variant == "bridge_tilt_gantry":
            # 组合 2：高空独木窄桥 -> 左右侧倾斜坡 -> 深坑乱石阵 -> 真碰撞低限高 -> 深沟+高墙组合
            _add_narrow_bridge(0.80, 2.40)
            _add_side_tilt_slopes(3.20, 2.50)
            _add_rough_block(5.70, 1.60, nx=7, ny=5, pit_holes=True)
            _add_real_low_gantry(7.30, 1.30, num_beams=3)
            _add_gap_jumps(8.60, 1.15, num_gaps=1)
            _add_multi_walls(9.75, 0.90, num_walls=1)
        else:
            # 组合 3 (chaos_shuffled)：随机洗牌高难模块拼接（每行顺序完全随机，杜绝背图！）
            modules = [
                ("rough", 1.55),
                ("gantry", 1.30),
                ("slope", 2.30),
                ("walls", 1.50),
                ("gaps", 1.80),
                ("bridge", 1.40),
            ]
            order = list(rng.permutation(len(modules)))
            cur_x = 0.80
            for m_idx in order:
                m_name, m_len = modules[int(m_idx)]
                if cur_x + m_len > 10.68:
                    m_len = max(0.0, 10.68 - cur_x)
                if m_len < 0.80:
                    continue
                if m_name == "rough":
                    _add_rough_block(cur_x, m_len, nx=7, ny=5, pit_holes=True)
                elif m_name == "gantry":
                    _add_real_low_gantry(cur_x, m_len, num_beams=2)
                elif m_name == "slope":
                    _add_steep_slope(cur_x, m_len)
                elif m_name == "walls":
                    _add_multi_walls(cur_x, m_len, num_walls=2)
                elif m_name == "gaps":
                    _add_gap_jumps(cur_x, m_len, num_gaps=2)
                elif m_name == "bridge":
                    _add_narrow_bridge(cur_x, m_len)
                cur_x += m_len
            if cur_x < 10.65:
                _add_box_from_bottom(cur_x, 10.65 - cur_x, h_nom, _PLATFORM_COLOR)

        # ---------------------------------------------------------------
        # 5.5) 梅花桩前平地整备区 [10.65 ~ 11.40m]（4 条赛道对齐）
        # ---------------------------------------------------------------
        _add_box_from_bottom(10.65, 0.75, h_nom, _PLATFORM_COLOR)

        # ---------------------------------------------------------------
        # 6) 终点平台 [14.56 ~ 16.00m]
        # ---------------------------------------------------------------
        end_x0 = sx - self.end_length
        _add_box_from_bottom(end_x0, self.end_length, h_nom, _PLATFORM_COLOR)
        goal_marker = body.add_geom(
            type=mujoco.mjtGeom.mjGEOM_BOX,
            size=(0.06, sy / 2.0 - 0.05, 0.003),
            pos=(end_x0 + 0.08, cy, h_nom + 0.003),
        )
        goal_marker.contype = 0
        goal_marker.conaffinity = 0
        geometries.append(TerrainGeometry(geom=goal_marker, color=_GOAL_COLOR))

        # ---------------------------------------------------------------
        # 7) 压轴：真 0.6m 深坑交错梅花桩 [11.40 ~ 14.56m]（完全删除隐形槽底！）
        #    边到边净间隔随难度从 10cm (L0) -> 24cm (L7)，每根桩带随机高低差与横向扰动
        # ---------------------------------------------------------------
        stone_x0 = 11.40
        half_x, half_y = self.stone_size[0] / 2.0, self.stone_size[1] / 2.0
        lane_offset = self.lane_spacing / 2.0
        edge_gap = float(
            self.stone_edge_gap_range[0]
            + d * (self.stone_edge_gap_range[1] - self.stone_edge_gap_range[0])
        )
        pitch = self.stone_size[0] + edge_gap
        usable_len = end_x0 - stone_x0 - 0.16 - self.stone_size[0]
        num_rows = max(5, int(math.floor(usable_len / pitch)) + 1)
        first_x = stone_x0 + 0.08 + half_x + 0.04 * d
        last_x = end_x0 - 0.08 - half_x - 0.04 * d
        row_xs = np.linspace(first_x, last_x, num_rows)
        stagger = min(0.16, 0.08 + 0.08 * d)
        stone_color = brand_ramp(_STONE_COLOR, 0.25 + 0.65 * d)

        for r_idx, rx in enumerate(row_xs):
            for lane in (0, 1):
                if 0 < r_idx < len(row_xs) - 1:
                    x = float(rx + (stagger * 0.5 if lane == 1 else -stagger * 0.5))
                else:
                    x = float(rx)
                y = cy + (lane_offset if lane == 1 else -lane_offset) + float(rng.uniform(-0.015 * d, 0.015 * d))
                height = float(h_nom + rng.uniform(-0.025 * d, 0.025 * d))
                half_h = (height - bottom) / 2.0
                stone = body.add_geom(
                    type=mujoco.mjtGeom.mjGEOM_BOX,
                    size=(half_x, half_y, half_h),
                    pos=(x, y, bottom + half_h),
                )
                stone.friction = _rand_mu()
                # 不手设重复 geom.name，由 TerrainGenerator 统一分配唯一名称 terrain_*
                geometries.append(TerrainGeometry(geom=stone, color=stone_color))

        origin = np.array([self.start_length / 2.0, cy, h_nom])
        return TerrainOutput(origin=origin, geometries=geometries)
