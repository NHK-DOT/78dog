"""Strict GPU-analytical rewards and terminations for the RC2027 5-Track Course.

Implements the 5 explicit competition training rules in pure vectorized PyTorch
on ``env.device`` (zero CPU sync loops during ``env.step()``):

1. ``col == 0`` (独木桥段 ``bridge``)    : Zero progress/tracking/stance reward the
   instant any wheel or torso drifts off the plank; immediate termination on fall.
2. ``col == 1`` (梅花桩段 ``stepstones``): Zero progress/tracking/stance reward if off
   stones or dipping into pit; immediate termination on pit drop.
3. ``col == 2`` (轮胎段 ``tires``)       : Explicit ``2.0x`` leg-lift height reward
   (`target_clearance = 0.20 m`) and ``2.0x`` stepping cadence reward.
4. ``col == 3`` (高架段 ``gantry``)      : 48V-calibrated 29 cm low-crouch traversal
   (`TORSO_TOP_OFFSET = 0.1204 m`, target `base_z ~ 0.150..0.162 m`, `min_crouch = 0.132 m`,
   `base_too_low` threshold `0.095 m`).
5. ``col == 4`` (越高段 ``high_wall``)   : Explicit ``2.0x`` adaptive leg-lift height
   reward scaling up to `0.36 m` (`0.30 m` wall) + front-wheel climb crest reward,
   and ``1.2x`` stepping cadence reward.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

import mujoco
import torch

from mjlab.entity import Entity
from mjlab.managers.scene_entity_config import SceneEntityCfg

from .. import naming
from ..terrains.rc2027_strict_course import (
    COL_BRIDGE,
    COL_GANTRY,
    COL_HIGH_WALL,
    COL_STEPSTONES,
    COL_TIRES,
    RC2027_STRICT_SUBTERRAIN_KEYS,
    bridge_spec_for_difficulty,
    difficulty_for_row,
    gantry_clearance_for_difficulty,
    gantry_frames_for_difficulty,
    high_wall_obstacles_for_difficulty,
    stepstone_boxes_for_difficulty,
    tire_height_for_difficulty,
    wall_height_for_difficulty,
)
from .stepstone import _get_cached_pose_indices, _sense_overhead_ceiling_height, _sense_terrain_roughness

if TYPE_CHECKING:
    from mjlab.envs import ManagerBasedRlEnv

_CACHE_ATTR = "_rc2027_strict_cache"
_SUPPORT_STEP_ATTR = "_rc2027_strict_support_step"
_PROGRESS_STATE_ATTR = "_rc2027_strict_progress_state"
_CADENCE_STATE_ATTR = "_rc2027_strict_cadence_state"
_STONE_TOUCH_STATE_ATTR = "_rc2027_strict_stone_touch_state"

# Exact local +Y rubber tread offsets inside FL, FR, RL, RR wheel_link frames from dog/dog.xml
_DEFAULT_WHEEL_TREAD_Y_OFFSET = (0.0570, -0.0400, 0.0400, -0.0570)


@dataclass
class _RC2027StrictCache:
    num_rows: int
    num_cols: int
    track_length: float
    track_width: float
    spawn_length: float
    goal_length: float
    x_pit_start: float
    x_pit_end: float
    col_bridge: int
    col_stepstones: int
    col_tires: int
    col_gantry: int
    col_high_wall: int
    wheel_ids: list[int]
    wheel_tread_y_off: torch.Tensor       # [4]
    row_difficulty: torch.Tensor          # [R]
    row_plank_half_w: torch.Tensor        # [R]
    row_bridge_h: torch.Tensor            # [R]
    row_stone_h: torch.Tensor             # [R]
    row_tire_h: torch.Tensor              # [R]
    row_gantry_clear: torch.Tensor        # [R]
    row_wall_h: torch.Tensor              # [R]
    row_stones: torch.Tensor              # [R, S, 4] -> (x_c, y_c, hx, hy)
    row_stones_valid: torch.Tensor        # [R, S] bool
    row_stone_spans: torch.Tensor         # [R, 4] -> (p3_min_x, p3_max_x, p2_min_x, p2_max_x)
    row_stepstone_goal_x: torch.Tensor    # [R] finish line X for stepstones column
    row_gantries: torch.Tensor            # [R, G, 3] -> (x_start, x_end, z_clear)
    row_walls: torch.Tensor               # [R, W, 3] -> (x_c, half_lx, height)


def _extract_wheel_tread_y_offsets(env: "ManagerBasedRlEnv", robot: Entity, wheel_ids: list[int]) -> list[float]:
    """Read exact local Y offset of the rubber tire cylinder geom on each wheel_link body."""
    try:
        model = env.sim._mj_model
        offsets: list[float] = []
        for idx_leg, b_idx in enumerate(wheel_ids):
            b_name = str(robot.body_names[b_idx])
            mj_bid = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, b_name)
            if mj_bid < 0:
                mj_bid = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, b_name.split("/")[-1])
            found_y: float | None = None
            if mj_bid >= 0:
                for g in range(model.ngeom):
                    if int(model.geom_bodyid[g]) == mj_bid and int(model.geom_type[g]) == int(
                        mujoco.mjtGeom.mjGEOM_CYLINDER
                    ):
                        found_y = float(model.geom_pos[g, 1])
                        break
            offsets.append(
                found_y if found_y is not None else _DEFAULT_WHEEL_TREAD_Y_OFFSET[min(idx_leg, 3)]
            )
        if len(offsets) == 4:
            return offsets
    except Exception:
        pass
    return list(_DEFAULT_WHEEL_TREAD_Y_OFFSET)


def _get_wheel_contact_sensor(env: "ManagerBasedRlEnv", sensor_name: str):
    """Resolve wheel-ground contact sensor (`wheel_ground_contact` or `feet_ground_contact`)."""
    for candidate in (sensor_name, "feet_ground_contact", "wheel_ground_contact"):
        try:
            return env.scene[candidate]
        except (KeyError, ValueError):
            continue
    return None


def _extract_stepstone_boxes_from_sim(
    env: "ManagerBasedRlEnv",
    num_rows: int,
    col_stepstones: int,
    track_length: float,
    track_width: float,
) -> list[list[tuple[float, float, float, float]]] | None:
    """Read exact per-row placed ``platform_03 / stepstone / platform_02`` boxes from compiled MjModel."""
    try:
        model = env.sim._mj_model
        terrain = env.scene.terrain
        origins = terrain.terrain_origins[:num_rows, col_stepstones, :].detach().cpu().numpy()  # [R, 3]
        per_row: list[list[tuple[float, float, float, float, int]]] = [[] for _ in range(num_rows)]
        half_w = 0.5 * float(track_width)

        for g in range(int(model.ngeom)):
            gname = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_GEOM, g)
            if not gname:
                continue
            if gname.startswith("platform_03_"):
                kind = 0
            elif gname.startswith("stepstone_"):
                kind = 1
            elif gname.startswith("platform_02_"):
                kind = 2
            else:
                continue
            px, py = float(model.geom_pos[g, 0]), float(model.geom_pos[g, 1])
            hx, hy = float(model.geom_size[g, 0]), float(model.geom_size[g, 1])
            for r in range(num_rows):
                ox_w, oy_w = float(origins[r, 0]), float(origins[r, 1])
                dx = px - ox_w
                dy = py - oy_w
                if abs(dy) < half_w and -0.60 <= dx <= (float(track_length) - 0.60):
                    per_row[r].append((dx, dy, hx, hy, kind))
                    break

        if not all(len(row_list) >= 3 for row_list in per_row):
            return None
        out: list[list[tuple[float, float, float, float]]] = []
        for row_list in per_row:
            row_list.sort(key=lambda item: (item[4], item[0]))
            out.append([(x, y, hx, hy) for (x, y, hx, hy, _) in row_list])
        return out
    except Exception:
        return None


def _get_strict_cache(env: "ManagerBasedRlEnv") -> _RC2027StrictCache:
    """Build and cache O(1) GPU lookup tables per `(row, col)` on `env` lazily on first call."""
    device = env.device
    terrain = getattr(env.scene, "terrain", None)
    t_origins = getattr(terrain, "terrain_origins", None)
    if t_origins is not None:
        num_rows = int(t_origins.shape[0])
        num_cols = int(t_origins.shape[1])
    else:
        num_rows = 8
        num_cols = 5

    cached: _RC2027StrictCache | None = getattr(env, _CACHE_ATTR, None)
    if (
        cached is not None
        and cached.num_rows == num_rows
        and cached.num_cols == num_cols
        and cached.row_difficulty.device == torch.device(device)
    ):
        return cached

    # Inspect generator config if present
    gen_cfg = getattr(getattr(env.cfg.scene, "terrain", None), "terrain_generator", None)
    track_length = 12.0
    track_width = 2.0
    spawn_length = 2.2
    goal_length = 2.0
    diff_range: tuple[float, float] = (0.0, 1.0)

    col_bridge = COL_BRIDGE
    col_stepstones = COL_STEPSTONES
    col_tires = COL_TIRES
    col_gantry = COL_GANTRY
    col_high_wall = COL_HIGH_WALL

    if gen_cfg is not None:
        if getattr(gen_cfg, "size", None) is not None:
            track_length = float(gen_cfg.size[0])
            track_width = float(gen_cfg.size[1])
        if getattr(gen_cfg, "difficulty_range", None) is not None:
            diff_range = (float(gen_cfg.difficulty_range[0]), float(gen_cfg.difficulty_range[1]))
        sub_dict = getattr(gen_cfg, "sub_terrains", None) or {}
        for c_idx, (key, sub_cfg) in enumerate(sub_dict.items()):
            if hasattr(sub_cfg, "spawn_length"):
                spawn_length = float(sub_cfg.spawn_length)
            if hasattr(sub_cfg, "goal_length"):
                goal_length = float(sub_cfg.goal_length)
            variant = str(getattr(sub_cfg, "variant", key)).lower()
            k_low = str(key).lower()
            if "bridge" in variant or "bridge" in k_low:
                col_bridge = c_idx
            elif "stepstone" in variant or "stepstone" in k_low:
                col_stepstones = c_idx
            elif "tire" in variant or "tire" in k_low:
                col_tires = c_idx
            elif "gantry" in variant or "gantry" in k_low:
                col_gantry = c_idx
            elif "wall" in variant or "wall" in k_low:
                col_high_wall = c_idx

    x_pit_start, x_pit_end, _, _ = bridge_spec_for_difficulty(0.0)

    diffs: list[float] = []
    plank_hws: list[float] = []
    bridge_hs: list[float] = []
    stone_hs: list[float] = []
    tire_hs: list[float] = []
    gantry_cs: list[float] = []
    wall_hs: list[float] = []
    stones_per_row: list[list[tuple[float, float, float, float]]] = []
    gantries_per_row: list[list[tuple[float, float, float]]] = []
    walls_per_row: list[list[tuple[float, float, float]]] = []

    sim_stones_per_row = _extract_stepstone_boxes_from_sim(
        env, num_rows, col_stepstones, track_length, track_width
    )
    row_stone_spans = torch.zeros((num_rows, 4), dtype=torch.float32, device=device)
    row_stepstone_goal_x = torch.zeros((num_rows,), dtype=torch.float32, device=device)

    for r in range(num_rows):
        d = difficulty_for_row(r, num_rows, diff_range)
        diffs.append(d)
        _, _, b_hw, b_h = bridge_spec_for_difficulty(d)
        plank_hws.append(b_hw)
        bridge_hs.append(b_h)
        if sim_stones_per_row is not None:
            s_boxes = sim_stones_per_row[r]
            s_h = stepstone_boxes_for_difficulty(d)[1]
        else:
            s_boxes, s_h = stepstone_boxes_for_difficulty(d)
        stone_hs.append(s_h)
        stones_per_row.append(s_boxes)
        p3 = s_boxes[0]
        p2 = s_boxes[-1]
        p3_min_x, p3_max_x = float(p3[0] - p3[2]), float(p3[0] + p3[2])
        p2_min_x, p2_max_x = float(p2[0] - p2[2]), float(p2[0] + p2[2])
        row_stone_spans[r] = torch.tensor([p3_min_x, p3_max_x, p2_min_x, p2_max_x], dtype=torch.float32, device=device)
        row_stepstone_goal_x[r] = float(p2_max_x + 0.30)
        tire_hs.append(tire_height_for_difficulty(d))
        gantry_cs.append(gantry_clearance_for_difficulty(d))
        wall_hs.append(wall_height_for_difficulty(d))
        gantries_per_row.append(
            [(xs, xe, zc) for xs, xe, zc, _ in gantry_frames_for_difficulty(d)]
        )
        walls_per_row.append(high_wall_obstacles_for_difficulty(d))

    max_stones = max(1, max(len(s) for s in stones_per_row))
    row_stones = torch.zeros((num_rows, max_stones, 4), dtype=torch.float32, device=device)
    row_stones_valid = torch.zeros((num_rows, max_stones), dtype=torch.bool, device=device)
    for r, s_list in enumerate(stones_per_row):
        if s_list:
            t_s = torch.tensor(s_list, dtype=torch.float32, device=device)
            row_stones[r, : len(s_list)] = t_s
            row_stones_valid[r, : len(s_list)] = True

    max_gantries = max(1, max(len(g) for g in gantries_per_row))
    row_gantries = torch.zeros((num_rows, max_gantries, 3), dtype=torch.float32, device=device)
    for r, g_list in enumerate(gantries_per_row):
        if g_list:
            row_gantries[r, : len(g_list)] = torch.tensor(g_list, dtype=torch.float32, device=device)

    max_walls = max(1, max(len(w) for w in walls_per_row))
    row_walls = torch.zeros((num_rows, max_walls, 3), dtype=torch.float32, device=device)
    for r, w_list in enumerate(walls_per_row):
        if w_list:
            row_walls[r, : len(w_list)] = torch.tensor(w_list, dtype=torch.float32, device=device)

    robot: Entity = env.scene["robot"]
    pose_idx = _get_cached_pose_indices(env, robot)
    wheel_ids = pose_idx["wheel_ids"]
    y_offs = _extract_wheel_tread_y_offsets(env, robot, wheel_ids)

    cache = _RC2027StrictCache(
        num_rows=num_rows,
        num_cols=num_cols,
        track_length=track_length,
        track_width=track_width,
        spawn_length=spawn_length,
        goal_length=goal_length,
        x_pit_start=x_pit_start,
        x_pit_end=x_pit_end,
        col_bridge=col_bridge,
        col_stepstones=col_stepstones,
        col_tires=col_tires,
        col_gantry=col_gantry,
        col_high_wall=col_high_wall,
        wheel_ids=wheel_ids,
        wheel_tread_y_off=torch.tensor(y_offs, dtype=torch.float32, device=device),
        row_difficulty=torch.tensor(diffs, dtype=torch.float32, device=device),
        row_plank_half_w=torch.tensor(plank_hws, dtype=torch.float32, device=device),
        row_bridge_h=torch.tensor(bridge_hs, dtype=torch.float32, device=device),
        row_stone_h=torch.tensor(stone_hs, dtype=torch.float32, device=device),
        row_tire_h=torch.tensor(tire_hs, dtype=torch.float32, device=device),
        row_gantry_clear=torch.tensor(gantry_cs, dtype=torch.float32, device=device),
        row_wall_h=torch.tensor(wall_hs, dtype=torch.float32, device=device),
        row_stones=row_stones,
        row_stones_valid=row_stones_valid,
        row_stone_spans=row_stone_spans,
        row_stepstone_goal_x=row_stepstone_goal_x,
        row_gantries=row_gantries,
        row_walls=row_walls,
    )
    setattr(env, _CACHE_ATTR, cache)
    return cache


def reset_strict_cache(env: "ManagerBasedRlEnv") -> None:
    """Clear cached GPU geometry tables (e.g. if terrain is rebuilt dynamically)."""
    for attr in (
        _CACHE_ATTR,
        _SUPPORT_STEP_ATTR,
        _PROGRESS_STATE_ATTR,
        _CADENCE_STATE_ATTR,
        _STONE_TOUCH_STATE_ATTR,
    ):
        if hasattr(env, attr):
            delattr(env, attr)


def _env_patch_coords(env: "ManagerBasedRlEnv") -> dict[str, torch.Tensor | _RC2027StrictCache]:
    """Compute patch-relative root & rubber-tire 3D coordinates on GPU in O(1)."""
    cache = _get_strict_cache(env)
    robot: Entity = env.scene["robot"]
    terrain = getattr(env.scene, "terrain", None)
    t_origins = getattr(terrain, "terrain_origins", None)
    levels = getattr(terrain, "terrain_levels", None)
    types = getattr(terrain, "terrain_types", None)

    if t_origins is not None and levels is not None and types is not None:
        row = levels.to(torch.long).clamp(0, cache.num_rows - 1)
        col = types.to(torch.long).clamp(0, cache.num_cols - 1)
        origin = t_origins[row, col]
    else:
        row = torch.zeros(env.num_envs, dtype=torch.long, device=env.device)
        col = torch.zeros(env.num_envs, dtype=torch.long, device=env.device)
        origin = env.scene.env_origins

    root_pos_w = torch.nan_to_num(robot.data.root_link_pos_w, nan=0.0)
    rel_pos = root_pos_w - origin

    link_pos_w = torch.nan_to_num(robot.data.body_link_pos_w[:, cache.wheel_ids], nan=0.0)
    link_quat_w = torch.nan_to_num(robot.data.body_link_quat_w[:, cache.wheel_ids], nan=0.0)
    # Rotate local +Y unit axis (0, 1, 0) of each wheel_link by link_quat_w (w, x, y, z)
    qw, qx, qy, qz = (
        link_quat_w[..., 0],
        link_quat_w[..., 1],
        link_quat_w[..., 2],
        link_quat_w[..., 3],
    )
    y_axis_w = torch.stack(
        (
            2.0 * (qx * qy - qw * qz),
            1.0 - 2.0 * (qx * qx + qz * qz),
            2.0 * (qy * qz + qw * qx),
        ),
        dim=-1,
    )
    wheel_pos_w = link_pos_w + cache.wheel_tread_y_off.view(1, 4, 1) * y_axis_w
    wheel_vel_w = torch.nan_to_num(robot.data.body_link_vel_w[:, cache.wheel_ids, :3], nan=0.0)
    wheel_rel = wheel_pos_w - origin.unsqueeze(1)
    wheel_bottom_z = wheel_rel[..., 2] - naming.WHEEL_RADIUS
    difficulty = cache.row_difficulty[row]

    return {
        "cache": cache,
        "origin": origin,
        "rel_pos": rel_pos,
        "wheel_pos_w": wheel_pos_w,
        "wheel_vel_w": wheel_vel_w,
        "wheel_rel": wheel_rel,
        "wheel_bottom_z": wheel_bottom_z,
        "row": row,
        "col": col,
        "difficulty": difficulty,
    }


# ---------------------------------------------------------------------------
# Rules 1 & 2: Strict Support Gate + Immediate Fall Death (Bridge & Stepstones)
# ---------------------------------------------------------------------------


def compute_strict_support_mask(env: "ManagerBasedRlEnv") -> tuple[torch.Tensor, torch.Tensor]:
    """Return ``(reward_gate: float [N] in [0, 1], fall_dead: bool [N])``.

    - ``col == 0`` (``bridge``):
      - Over pit span ``[x_pit_start + 0.08, x_pit_end - 0.08]``:
        ``on_plank_y = |wheel_y| <= plank_half_w + 0.025``, ``on_plank_z = wheel_bottom_z >= -0.040``.
        ``reward_gate = 1.0`` ONLY IF all wheels over pit satisfy ``on_plank_y & on_plank_z``
        AND ``|rel_pos_y| <= plank_half_w``; else ``0.0``.
        ``fall_dead = True`` immediately if any wheel over pit has ``wheel_bottom_z < -0.065``
        OR (``|wheel_y| > plank_half_w + 0.055`` and ``wheel_bottom_z < -0.030``)
        OR ``rel_pos_z < 0.18``.
    - ``col == 1`` (``stepstones``):
      - Over pit span ``[x_pit_start + 0.08, x_pit_end - 0.08]``:
        ``reward_gate = 1.0`` ONLY IF no wheel drops below ``-0.045``, at least 2 wheels are
        validly on stone/deck tops (``z >= -0.035`` & inside stone/deck XY bounds), and
        ``rel_pos_z >= 0.28``; else ``0.0``.
        ``fall_dead = True`` immediately if any wheel drops into pit (``wheel_bottom_z < -0.075``),
        OR ``>= 2`` wheels are off all stone/deck XY bounds while ``wheel_bottom_z < -0.035``,
        OR ``rel_pos_z < 0.20``.
    - ``col in {2, 3, 4}``: ``reward_gate = 1.0``, ``fall_dead = False``.
    """
    robot: Entity = env.scene["robot"]
    cur_x = robot.data.root_link_pos_w[:, 0]
    buf = env.episode_length_buf

    step_memo = getattr(env, _SUPPORT_STEP_ATTR, None)
    if (
        step_memo is not None
        and step_memo["buf"].shape == buf.shape
        and torch.equal(step_memo["buf"], buf)
        and torch.equal(step_memo["root_x"], cur_x)
    ):
        return step_memo["reward_gate"], step_memo["fall_dead"]

    coords = _env_patch_coords(env)
    cache: _RC2027StrictCache = coords["cache"]  # type: ignore[assignment]
    rel_pos: torch.Tensor = coords["rel_pos"]  # type: ignore[assignment]
    wheel_rel: torch.Tensor = coords["wheel_rel"]  # type: ignore[assignment]
    wheel_bottom_z: torch.Tensor = coords["wheel_bottom_z"]  # type: ignore[assignment]
    row: torch.Tensor = coords["row"]  # type: ignore[assignment]
    col: torch.Tensor = coords["col"]  # type: ignore[assignment]

    x_lo = cache.x_pit_start + 0.08
    x_hi = cache.x_pit_end - 0.08
    wheel_in_pit_x = (wheel_rel[..., 0] >= x_lo) & (wheel_rel[..., 0] <= x_hi)  # [N, 4]
    root_in_pit_x = (rel_pos[:, 0] >= x_lo) & (rel_pos[:, 0] <= x_hi)          # [N]
    any_in_pit = root_in_pit_x | wheel_in_pit_x.any(dim=1)                      # [N]

    # --- Column 0: Robocon2027.xml platform_04 (z_top = bridge_h = 0.06 -> 0.10 m over z=0 floor) ---
    bridge_h = cache.row_bridge_h[row].unsqueeze(1)   # [N, 1]
    plank_hw = cache.row_plank_half_w[row]            # [N]
    # Wait until robot/wheels climb onto the board [x_pit_start + 0.25, x_pit_end - 0.10]
    wheel_on_bspan = (wheel_rel[..., 0] >= cache.x_pit_start + 0.16) & (wheel_rel[..., 0] <= cache.x_pit_end - 0.08)
    root_on_bspan = (rel_pos[:, 0] >= cache.x_pit_start + 0.35) & (rel_pos[:, 0] <= cache.x_pit_end - 0.10)

    on_plank_y = wheel_rel[..., 1].abs() <= (plank_hw.unsqueeze(1) + 0.030)
    on_plank_z = wheel_bottom_z >= (bridge_h - 0.042)
    wheel_ok_bridge = (~wheel_on_bspan) | (on_plank_y & on_plank_z)
    root_ok_bridge = (~root_on_bspan) | (rel_pos[:, 1].abs() <= plank_hw + 0.020)

    bridge_gate_ok = torch.where(
        root_on_bspan,
        wheel_ok_bridge.all(dim=1) & root_ok_bridge & (rel_pos[:, 2] >= (cache.row_bridge_h[row] + 0.18)),
        rel_pos[:, 2] >= 0.18,
    )
    bridge_floor_step = (
        wheel_on_bspan & (wheel_bottom_z < (bridge_h - 0.050)) & (wheel_rel[..., 1].abs() > plank_hw.unsqueeze(1) + 0.030)
    )
    bridge_off_cnt = (wheel_on_bspan & ((~on_plank_y) | (wheel_bottom_z < bridge_h - 0.045))).sum(dim=1)
    bridge_fall = (
        (root_on_bspan & (bridge_floor_step.any(dim=1) | (bridge_off_cnt >= 2) | (rel_pos[:, 1].abs() > plank_hw + 0.065)))
        | (rel_pos[:, 2] < 0.18)
    )

    # --- Column 1: Robocon2027.xml platform_03 + stepping_stones_01 + platform_02 (z_top = stone_h = 0.06 -> 0.10 m) ---
    stone_h = cache.row_stone_h[row].unsqueeze(1)     # [N, 1]
    stones = cache.row_stones[row]                    # [N, S, 4] (0=plat03, 1..6=stones, 7=plat02)
    stones_valid = cache.row_stones_valid[row]        # [N, S]

    dx = (wheel_rel[:, :, None, 0] - stones[:, None, :, 0]).abs()  # [N, 4, S]
    dy = (wheel_rel[:, :, None, 1] - stones[:, None, :, 1]).abs()  # [N, 4, S]
    on_stone_xy = (
        (dx <= (stones[:, None, :, 2] + 0.038))
        & (dy <= (stones[:, None, :, 3] + 0.038))
        & stones_valid[:, None, :]
    ).any(dim=2)  # [N, 4]

    # Active zone: dynamically aligned with actual per-row platform_03 .. platform_02 span
    spans = cache.row_stone_spans[row]  # [N, 4] -> (p3_min_x, p3_max_x, p2_min_x, p2_max_x)
    p3_min = spans[:, 0]
    p3_max = spans[:, 1]
    p2_min = spans[:, 2]
    p2_max = spans[:, 3]
    root_on_sspan = (rel_pos[:, 0] >= (p3_min + 0.25)) & (rel_pos[:, 0] <= (p2_max - 0.10))
    wheel_in_stone_gaps = (wheel_rel[..., 0] >= (p3_max - 0.06).unsqueeze(1)) & (
        wheel_rel[..., 0] <= (p2_min + 0.06).unsqueeze(1)
    )
    wheel_in_s_zone = (wheel_rel[..., 0] >= (p3_min + 0.12).unsqueeze(1)) & (
        wheel_rel[..., 0] <= (p2_max - 0.08).unsqueeze(1)
    )

    floor_step_stone = wheel_in_s_zone & (~on_stone_xy) & (wheel_bottom_z < (stone_h - 0.045))
    valid_supported_wheels = (wheel_in_s_zone & on_stone_xy & (wheel_bottom_z >= (stone_h - 0.040))).sum(dim=1)
    stone_gate_ok = torch.where(
        root_on_sspan,
        (~floor_step_stone.any(dim=1)) & (valid_supported_wheels >= 2) & (rel_pos[:, 2] >= (cache.row_stone_h[row] + 0.22)),
        rel_pos[:, 2] >= 0.22,
    )

    hard_floor_drop = wheel_in_stone_gaps & (~on_stone_xy) & (wheel_bottom_z < (stone_h - 0.068))
    off_xy_low_cnt = (wheel_in_s_zone & (~on_stone_xy) & (wheel_bottom_z < (stone_h - 0.045))).sum(dim=1)
    stone_fall = (
        (root_on_sspan & (hard_floor_drop.any(dim=1) | (off_xy_low_cnt >= 2)))
        | (rel_pos[:, 2] < 0.20)
    )

    is_bridge = col == cache.col_bridge
    is_stones = col == cache.col_stepstones

    reward_gate = torch.ones(env.num_envs, dtype=torch.float32, device=env.device)
    reward_gate = torch.where(is_bridge, bridge_gate_ok.float(), reward_gate)
    reward_gate = torch.where(is_stones, stone_gate_ok.float(), reward_gate)

    fall_dead = torch.zeros(env.num_envs, dtype=torch.bool, device=env.device)
    fall_dead = torch.where(is_bridge, bridge_fall, fall_dead)
    fall_dead = torch.where(is_stones, stone_fall, fall_dead)

    setattr(
        env,
        _SUPPORT_STEP_ATTR,
        {
            "buf": buf.detach().clone(),
            "root_x": cur_x.detach().clone(),
            "reward_gate": reward_gate,
            "fall_dead": fall_dead,
        },
    )
    return reward_gate, fall_dead


def strict_off_board_or_stone_death(env: "ManagerBasedRlEnv") -> torch.Tensor:
    """Termination term: immediate episode termination when falling off bridge or stepstones."""
    _, fall_dead = compute_strict_support_mask(env)
    return fall_dead


def strict_gated_forward_progress(
    env: "ManagerBasedRlEnv",
    command_name: str = "twist",
    track_length: float = 12.0,
    target_speed: float = 0.75,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """Best-X forward progress delta multiplied by ``reward_gate`` (0 reward off-board/off-stone).

    Uses monotonic best-X tracking per episode so backing up or stepping off the
    plank/stone can never farm repeated forward progress reward.
    """
    del command_name, track_length
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    coords = _env_patch_coords(env)
    origin: torch.Tensor = coords["origin"]  # type: ignore[assignment]
    x_rel = torch.nan_to_num(asset.data.root_link_pos_w[:, 0] - origin[:, 0], nan=0.0)
    buf = env.episode_length_buf

    state = getattr(env, _PROGRESS_STATE_ATTR, None)
    if state is None or state["buf"].shape != buf.shape:
        state = {
            "best_x": x_rel.detach().clone(),
            "prev_x": x_rel.detach().clone(),
            "buf": buf.detach().clone(),
            "last_out": torch.zeros_like(x_rel),
        }
        setattr(env, _PROGRESS_STATE_ATTR, state)
        return state["last_out"]

    if torch.equal(buf, state["buf"]) and torch.equal(x_rel, state["prev_x"]):
        return state["last_out"]

    reset = (buf <= 1) | (buf < state["buf"])
    best_prev = torch.where(reset, x_rel, state["best_x"])
    prev_x = torch.where(reset, x_rel, state["prev_x"])

    new_gain = torch.clamp(x_rel - best_prev, min=0.0)
    back_dx = torch.clamp(x_rel - prev_x, max=0.0)

    # Always advance best_x even if reward_gate == 0 so cheated X-gain can never be cashed in later
    state["best_x"] = torch.maximum(best_prev, x_rel).detach().clone()
    state["prev_x"] = x_rel.detach().clone()
    state["buf"] = buf.detach().clone()

    reward_gate, _ = compute_strict_support_mask(env)
    cache: _RC2027StrictCache = coords["cache"]  # type: ignore[assignment]
    col: torch.Tensor = coords["col"]  # type: ignore[assignment]
    prog_mult = torch.ones_like(reward_gate)
    prog_mult = torch.where(col == cache.col_bridge, torch.full_like(prog_mult, 1.15), prog_mult)
    prog_mult = torch.where(col == cache.col_stepstones, torch.full_like(prog_mult, 2.15), prog_mult)
    prog_mult = torch.where(col == cache.col_tires, torch.full_like(prog_mult, 1.65), prog_mult)
    denom = max(float(env.step_dt) * max(float(target_speed), 1e-4), 1e-5)
    pos_rate = torch.clamp(new_gain / denom, 0.0, 1.25) * reward_gate * prog_mult
    neg_rate = torch.clamp(back_dx / denom, -1.0, 0.0) * 0.35
    out = torch.nan_to_num(pos_rate + neg_rate, nan=0.0, posinf=0.0, neginf=0.0)
    state["last_out"] = out
    return out


def strict_gated_velocity_tracking(
    env: "ManagerBasedRlEnv",
    std: float = 0.35,
    command_name: str = "twist",
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """Forward linear velocity tracking multiplied by ``reward_gate``."""
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    cmd_vx = env.command_manager.get_command(command_name)[:, 0]
    vel_x = torch.nan_to_num(asset.data.root_link_lin_vel_b[:, 0], nan=0.0)
    err_sq = torch.square(cmd_vx - vel_x)
    upright = torch.clamp(-asset.data.projected_gravity_b[:, 2], 0.0, 0.85) / 0.85
    reward_gate, _ = compute_strict_support_mask(env)
    coords = _env_patch_coords(env)
    cache: _RC2027StrictCache = coords["cache"]  # type: ignore[assignment]
    col: torch.Tensor = coords["col"]  # type: ignore[assignment]
    vel_mult = torch.ones_like(reward_gate)
    vel_mult = torch.where(col == cache.col_stepstones, torch.full_like(vel_mult, 1.85), vel_mult)
    vel_mult = torch.where(col == cache.col_tires, torch.full_like(vel_mult, 1.45), vel_mult)
    rew = torch.exp(-err_sq / max(std * std, 1e-4)) * upright * reward_gate * vel_mult
    return torch.nan_to_num(rew, nan=0.0, posinf=0.0, neginf=0.0)


def rc2027_track_corridor_guidance_reward(
    env: "ManagerBasedRlEnv",
    kp_y: float = 1.0,
    kp_yaw: float = 1.4,
    kp_y_yaw: float = 0.9,
    vy_std: float = 0.22,
    wz_std: float = 0.30,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """Reward following closed-loop lane-centering [vy_corr, wz_corr] and suppress crab-walking."""
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    dy = asset.data.root_link_pos_w[:, 1] - env.scene.env_origins[:, 1]
    q = asset.data.root_link_quat_w
    yaw = torch.atan2(
        2.0 * (q[:, 0] * q[:, 3] + q[:, 1] * q[:, 2]),
        1.0 - 2.0 * (q[:, 2] * q[:, 2] + q[:, 3] * q[:, 3]),
    )
    vy_corr = torch.clamp(-float(kp_y) * dy, -0.5, 0.5)
    wz_corr = torch.clamp(-float(kp_yaw) * yaw - float(kp_y_yaw) * dy, -1.0, 1.0)
    vel_y = torch.nan_to_num(asset.data.root_link_lin_vel_b[:, 1], nan=0.0)
    ang_z = torch.nan_to_num(asset.data.root_link_ang_vel_b[:, 2], nan=0.0)
    vy_rew = torch.exp(-torch.square((vel_y - vy_corr) / max(vy_std, 1e-4)))
    wz_rew = torch.exp(-torch.square((ang_z - wz_corr) / max(wz_std, 1e-4)))
    center_rew = torch.exp(-torch.square(dy / 0.14))
    upright = torch.clamp(-asset.data.projected_gravity_b[:, 2], 0.0, 0.85) / 0.85
    reward_gate, _ = compute_strict_support_mask(env)
    coords = _env_patch_coords(env)
    cache: _RC2027StrictCache = coords["cache"]  # type: ignore[assignment]
    col: torch.Tensor = coords["col"]  # type: ignore[assignment]
    guide_mult = torch.ones_like(reward_gate)
    guide_mult = torch.where(col == cache.col_bridge, torch.full_like(guide_mult, 1.55), guide_mult)
    guide_mult = torch.where(col == cache.col_tires, torch.full_like(guide_mult, 1.25), guide_mult)
    guide_mult = torch.where(col == cache.col_high_wall, torch.full_like(guide_mult, 1.35), guide_mult)
    rew = 0.5 * (vy_rew + wz_rew) * (0.5 + 0.5 * center_rew) * upright * reward_gate * guide_mult
    return torch.nan_to_num(rew, nan=0.0, posinf=0.0, neginf=0.0)


def strict_bridge_and_stone_precision_reward(
    env: "ManagerBasedRlEnv",
    allow_omnidirectional: bool = False,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """Precision foothold & narrow-track reward on ``col == 0`` (bridge) and ``col == 1`` (stepstones).

    - ``col == 0`` (``bridge``): Rewards keeping all 4 rubber tire centers tightly inside
      ``plank_half_w - 0.04`` (naturally driving inward hip adduction ``FL/RL hip < 0, FR/RR hip > 0``
      to narrow the 0.5626 m wheel track onto the 0.40 m plank) while advancing with ``reward_gate > 0``.
    - ``col == 1`` (``stepstones``): Rewards supported wheel proximity to stone centers when
      ``reward_gate > 0`` and advancing.
    """
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    coords = _env_patch_coords(env)
    cache: _RC2027StrictCache = coords["cache"]  # type: ignore[assignment]
    rel_pos: torch.Tensor = coords["rel_pos"]  # type: ignore[assignment]
    wheel_rel: torch.Tensor = coords["wheel_rel"]  # type: ignore[assignment]
    wheel_bottom_z: torch.Tensor = coords["wheel_bottom_z"]  # type: ignore[assignment]
    row: torch.Tensor = coords["row"]  # type: ignore[assignment]
    col: torch.Tensor = coords["col"]  # type: ignore[assignment]
    reward_gate, _ = compute_strict_support_mask(env)

    vx_w = torch.nan_to_num(asset.data.root_link_lin_vel_w[:, 0], nan=0.0)
    if allow_omnidirectional:
        vel_mag = torch.norm(torch.nan_to_num(asset.data.root_link_lin_vel_b[:, :2], nan=0.0), dim=1)
        move_gate = torch.clamp(0.55 + 0.45 * (vel_mag / 0.25), 0.55, 1.0)
    else:
        move_gate = torch.clamp(vx_w / 0.25, 0.15, 1.0)
    upright = torch.clamp(-asset.data.projected_gravity_b[:, 2], 0.0, 1.0)

    # --- Bridge precision (col == 0) ---
    plank_hw = cache.row_plank_half_w[row]  # [N], 0.29 m -> 0.20 m
    # Smooth gradient from default 0.28 m track inward to safe_hw = 0.155 m (fits 0.40 m plank cleanly)
    safe_hw = torch.full_like(plank_hw, 0.155).unsqueeze(1)
    abs_wy = wheel_rel[..., 1].abs()  # [N, 4]
    margin_err = torch.clamp(abs_wy - safe_hw, min=0.0)
    inward_score = (
        0.55 * torch.exp(-torch.square(margin_err / 0.120))
        + 0.45 * torch.exp(-torch.square(margin_err / 0.040))
    ) * (0.60 + 0.40 * torch.exp(-torch.square(abs_wy / 0.180)))
    left_wy = 0.5 * (abs_wy[:, 0] + abs_wy[:, 2])
    right_wy = 0.5 * (abs_wy[:, 1] + abs_wy[:, 3])
    sym_score = torch.exp(-torch.square((left_wy - right_wy) / 0.06))
    root_center_score = torch.exp(-torch.square(rel_pos[:, 1] / 0.065))
    in_bridge_zone = (
        (rel_pos[:, 0] >= 0.05) & (rel_pos[:, 0] <= cache.x_pit_end + 0.20)
    ).float()
    bridge_rew = inward_score.mean(dim=1) * (0.75 + 0.25 * sym_score) * root_center_score * in_bridge_zone

    # --- Stepstone center precision (col == 1) + swing clearance over gaps ---
    stone_h = cache.row_stone_h[row].unsqueeze(1)
    stones = cache.row_stones[row]              # [N, S, 4]
    stones_valid = cache.row_stones_valid[row]  # [N, S]
    dx = (wheel_rel[:, :, None, 0] - stones[:, None, :, 0]).abs()
    dy = (wheel_rel[:, :, None, 1] - stones[:, None, :, 1]).abs()
    on_this_stone = (
        (dx <= stones[:, None, :, 2] + 0.025)
        & (dy <= stones[:, None, :, 3] + 0.025)
        & ((wheel_bottom_z - stone_h).abs().unsqueeze(2) <= 0.038)
        & stones_valid[:, None, :]
    )
    center_prox = torch.exp(-torch.square(dx / 0.090) - torch.square(dy / 0.090))
    wheel_stone_score = torch.where(on_this_stone, center_prox, torch.zeros_like(center_prox)).max(dim=2)[0]
    spans = cache.row_stone_spans[row]  # (p3_min, p3_max, p2_min, p2_max)
    wheel_in_gaps = (wheel_rel[..., 0] >= (spans[:, 1] - 0.07).unsqueeze(1)) & (
        wheel_rel[..., 0] <= (spans[:, 2] + 0.07).unsqueeze(1)
    )
    any_stone_hit = on_this_stone.any(dim=2)
    swing_clear = wheel_in_gaps & (~any_stone_hit) & (wheel_bottom_z >= (stone_h - 0.012))
    in_stone_zone = (rel_pos[:, 0] >= (spans[:, 0] - 0.25)) & (rel_pos[:, 0] <= (spans[:, 3] + 0.15))
    stone_center_align = torch.exp(-torch.square(rel_pos[:, 1] / 0.085))
    stone_rew = (
        2.15
        * ((wheel_stone_score.sum(dim=1) + 0.90 * swing_clear.float().sum(dim=1)).clamp(max=4.2) / 2.6)
        * stone_center_align
        * in_stone_zone.float()
    )

    out = torch.zeros(env.num_envs, dtype=torch.float32, device=env.device)
    out = torch.where(col == cache.col_bridge, bridge_rew, out)
    out = torch.where(col == cache.col_stepstones, stone_rew, out)
    out = out * reward_gate * move_gate * upright
    return torch.nan_to_num(out, nan=0.0, posinf=0.0, neginf=0.0)


# ---------------------------------------------------------------------------
# Rules 3 & 5: 2x Adaptive Leg-Lift Height & 2x Stepping Cadence Rewards
# ---------------------------------------------------------------------------


def rc2027_adaptive_leg_lift_reward(
    env: "ManagerBasedRlEnv",
    command_name: str = "twist",
    base_target_clearance: float = 0.16,
    allow_omnidirectional: bool = False,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """Track-adaptive swing-wheel clearance & high-wall climb crest reward.

    Multipliers by column:
      - ``col == 2`` (``tires``)     : **2.0x** (`target_clearance = 0.20 m` over 0.165 m tires).
      - ``col == 4`` (``high_wall``) : **2.0x** (`target_clearance = clamp(wall_h + 0.06, max=0.36 m)`
                                       + front-wheel climb crest reward within 0.85 m of wall).
      - ``col == 1`` (``stepstones``): **1.0x** * ``reward_gate`` (`base_target_clearance`).
      - ``col == 0`` (``bridge``)    : **0.35x** * ``reward_gate`` (gentle so plank roll stays steady).
      - ``col == 3`` (``gantry``)    : **0.2x** (and **0.0** directly under low beam so roof stays low).
    """
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    coords = _env_patch_coords(env)
    cache: _RC2027StrictCache = coords["cache"]  # type: ignore[assignment]
    rel_pos: torch.Tensor = coords["rel_pos"]  # type: ignore[assignment]
    wheel_vel_w: torch.Tensor = coords["wheel_vel_w"]  # type: ignore[assignment]
    wheel_bottom_z: torch.Tensor = coords["wheel_bottom_z"]  # type: ignore[assignment]
    row: torch.Tensor = coords["row"]  # type: ignore[assignment]
    col: torch.Tensor = coords["col"]  # type: ignore[assignment]
    reward_gate, _ = compute_strict_support_mask(env)

    cmd = env.command_manager.get_command(command_name)
    cmd_vx = cmd[:, 0]
    if allow_omnidirectional:
        cmd_speed = torch.norm(cmd[:, :2], dim=1) + 0.35 * cmd[:, 2].abs()
        cmd_active = (cmd_speed > 0.06).float()
    else:
        cmd_active = (cmd_vx > 0.08).float()

    # Relative lift above lowest supporting wheel AND height above z=0 datum
    min_wbz = torch.min(wheel_bottom_z, dim=1, keepdim=True)[0]
    rel_lift = torch.clamp(wheel_bottom_z - min_wbz, min=0.0)
    abs_lift = torch.clamp(wheel_bottom_z, min=0.0)
    foot_lift = torch.maximum(rel_lift, abs_lift)  # [N, 4]

    # Per-column target clearance
    wall_h = cache.row_wall_h[row]  # [N], 0.07 -> 0.30 m
    target_clear = torch.full((env.num_envs,), float(base_target_clearance), device=env.device)
    target_clear = torch.where(col == cache.col_stepstones, torch.full_like(target_clear, 0.20), target_clear)
    target_clear = torch.where(col == cache.col_tires, torch.full_like(target_clear, 0.20), target_clear)
    target_clear = torch.where(
        col == cache.col_high_wall,
        torch.clamp(wall_h + 0.06, min=0.14, max=0.36),
        target_clear,
    )

    # Require swing foot forward/upward motion & 1..2 lifted wheels (anti-all-4-jump & anti-static-dangle)
    foot_swing_speed = torch.clamp(
        torch.maximum(wheel_vel_w[..., 0] - 0.08, wheel_vel_w[..., 2].abs() - 0.08),
        min=0.0,
        max=1.2,
    )
    lifted_mask = rel_lift > 0.030
    lifted_cnt = lifted_mask.sum(dim=1)
    valid_swing_count = ((lifted_cnt >= 1) & (lifted_cnt <= 2)).float()

    norm_lift = torch.clamp(foot_lift / target_clear.unsqueeze(1).clamp(min=0.08), 0.0, 1.20)
    swing_lift_score = (norm_lift * foot_swing_speed).sum(dim=1).clamp(max=1.8) * valid_swing_count

    # High-wall front-wheel & rear-wheel climb crest guidance on col == 4
    walls = cache.row_walls[row]  # [N, W, 3] -> (x_c, half_lx, h_w)
    wall_front_x = walls[..., 0] - walls[..., 1]
    dx_to_wall = wall_front_x - rel_pos[:, 0:1]  # [N, W], positive when approaching front face
    in_front_window = (dx_to_wall >= -0.25) & (dx_to_wall <= 0.85)
    in_rear_window = (dx_to_wall >= -0.70) & (dx_to_wall <= 0.20)

    max_front_wbz = torch.maximum(wheel_bottom_z[:, 0], wheel_bottom_z[:, 1]).clamp(min=0.0)  # FL, FR
    max_rear_wbz = torch.maximum(wheel_bottom_z[:, 2], wheel_bottom_z[:, 3]).clamp(min=0.0)   # RL, RR
    wall_heights = walls[..., 2].clamp(min=0.06)

    front_crest = torch.where(
        in_front_window,
        torch.clamp(max_front_wbz.unsqueeze(1) / wall_heights, 0.0, 1.15),
        torch.zeros_like(wall_heights),
    ).max(dim=1)[0]
    rear_crest = torch.where(
        in_rear_window,
        torch.clamp(max_rear_wbz.unsqueeze(1) / wall_heights, 0.0, 1.15),
        torch.zeros_like(wall_heights),
    ).max(dim=1)[0]

    near_any_wall = in_front_window.any(dim=1) | in_rear_window.any(dim=1)
    vx_w = torch.nan_to_num(asset.data.root_link_lin_vel_w[:, 0], nan=0.0)
    if allow_omnidirectional:
        vel_b = torch.nan_to_num(asset.data.root_link_lin_vel_b[:, :2], nan=0.0)
        wz_b = torch.nan_to_num(asset.data.root_link_ang_vel_b[:, 2], nan=0.0).abs()
        speed_any = torch.norm(vel_b, dim=1) + 0.30 * wz_b
        move_or_approach = torch.where(
            (col == cache.col_high_wall) & near_any_wall,
            torch.clamp((speed_any + 0.10) / 0.25, 0.30, 1.0),
            torch.clamp((speed_any - 0.03) / 0.20, 0.0, 1.0),
        )
    else:
        move_or_approach = torch.where(
            (col == cache.col_high_wall) & near_any_wall,
            torch.clamp((vx_w + 0.15) / 0.30, 0.25, 1.0),
            torch.clamp((vx_w - 0.06) / 0.28, 0.0, 1.0),
        )

    crest_bonus = torch.where(
        col == cache.col_high_wall,
        0.60 * front_crest + 0.45 * rear_crest,
        torch.zeros_like(front_crest),
    )

    # Overhead beam check so gantry crouch never lifts chassis into the 0.288 m beam
    local_ground_z = coords["wheel_pos_w"][..., 2].mean(dim=1) - naming.WHEEL_RADIUS  # type: ignore[index]
    has_bar, _ = _sense_overhead_ceiling_height(env, local_ground_z, asset.data.root_link_pos_w[:, 2])

    # Explicit column multipliers per user rules
    mult = torch.ones(env.num_envs, dtype=torch.float32, device=env.device)
    mult = torch.where(col == cache.col_bridge, 0.35 * reward_gate, mult)
    mult = torch.where(col == cache.col_stepstones, 3.20 * reward_gate, mult)
    mult = torch.where(col == cache.col_tires, torch.full_like(mult, 2.35), mult)
    mult = torch.where(
        col == cache.col_gantry,
        torch.where(has_bar, torch.zeros_like(mult), torch.full_like(mult, 0.20)),
        mult,
    )
    mult = torch.where(col == cache.col_high_wall, torch.full_like(mult, 2.00), mult)

    g_xy_sq = torch.sum(torch.square(asset.data.projected_gravity_b[:, :2]), dim=1)
    upright_gate = torch.exp(-5.0 * g_xy_sq)

    raw = (0.65 * swing_lift_score + crest_bonus) * cmd_active * move_or_approach * upright_gate * mult
    return torch.nan_to_num(raw, nan=0.0, posinf=0.0, neginf=0.0)


def rc2027_adaptive_cadence_reward(
    env: "ManagerBasedRlEnv",
    sensor_name: str = "wheel_ground_contact",
    command_name: str = "twist",
    allow_omnidirectional: bool = False,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """Active alternating stepping frequency reward (`2.0x` on tires, `1.2x` on high_wall).

    Combines:
      1. Touchdown-settled alternating step transitions (`first_contact` after valid air swing);
      2. Rhythmic vertical foot swing alternation (`|vz_FL - vz_FR|`, diagonal pair difference)
         so wheels actively step out of hollow tire centers instead of stalling.

    Multipliers by column:
      - ``col == 2`` (``tires``)               : **2.0x**
      - ``col == 4`` (``high_wall``)           : **1.2x**
      - ``col in {0, 1}`` (`bridge`/`stones`)  : **0.5x** * ``reward_gate``
      - ``col == 3`` (``gantry``)              : **0.0** when crouched under beam (`0.15x` outside)
    """
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    coords = _env_patch_coords(env)
    cache: _RC2027StrictCache = coords["cache"]  # type: ignore[assignment]
    rel_pos: torch.Tensor = coords["rel_pos"]  # type: ignore[assignment]
    wheel_pos_w: torch.Tensor = coords["wheel_pos_w"]  # type: ignore[assignment]
    wheel_vel_w: torch.Tensor = coords["wheel_vel_w"]  # type: ignore[assignment]
    row: torch.Tensor = coords["row"]  # type: ignore[assignment]
    col: torch.Tensor = coords["col"]  # type: ignore[assignment]
    reward_gate, _ = compute_strict_support_mask(env)

    B = env.num_envs
    device = env.device
    buf = env.episode_length_buf.to(torch.long)
    cur_x = asset.data.root_link_pos_w[:, 0]

    st = getattr(env, _CADENCE_STATE_ATTR, None)
    if st is None or st["peak_lift"].shape != (B, 4):
        st = {
            "peak_lift": torch.zeros((B, 4), device=device),
            "prev_air": torch.zeros((B, 4), device=device),
            "last_foot": torch.full((B,), -1, dtype=torch.long, device=device),
            "last_buf": None,
            "last_x": None,
            "last_out": torch.zeros(B, device=device),
        }
        setattr(env, _CADENCE_STATE_ATTR, st)

    if (
        st["last_buf"] is not None
        and torch.equal(buf, st["last_buf"])
        and st["last_x"] is not None
        and torch.equal(cur_x, st["last_x"])
    ):
        return st["last_out"]

    reset = buf <= 1
    if reset.any():
        st["peak_lift"][reset] = 0.0
        st["prev_air"][reset] = 0.0
        st["last_foot"][reset] = -1

    wheel_z = wheel_pos_w[..., 2]
    min_wz = torch.min(wheel_z, dim=1, keepdim=True)[0]
    lift_z = torch.clamp(wheel_z - min_wz, min=0.0, max=0.36)

    sensor = _get_wheel_contact_sensor(env, sensor_name)
    td_step_rew = torch.zeros(B, device=device)
    if sensor is not None:
        found = sensor.data.found > 0.5
        first_contact = sensor.compute_first_contact(dt=env.step_dt)
        air_time = torch.nan_to_num(sensor.data.current_air_time, nan=0.0)

        in_air = ~found
        st["peak_lift"] = torch.where(in_air, torch.maximum(st["peak_lift"], lift_z), st["peak_lift"])
        st["prev_air"] = torch.where(in_air, air_time, st["prev_air"])

        valid_dur = (st["prev_air"] >= 0.05) & (st["prev_air"] <= 0.36)
        lift_score = torch.clamp((st["peak_lift"] - 0.035) / 0.095, 0.0, 1.2)
        foot_ids = torch.arange(4, device=device).unsqueeze(0).expand(B, 4)
        same_as_last = foot_ids == st["last_foot"].unsqueeze(1)
        alt_mult = torch.where(same_as_last, torch.full_like(lift_score, 0.20), torch.ones_like(lift_score))

        td_mask = first_contact & valid_dur & (st["peak_lift"] >= 0.035)
        td_step_rew = (td_mask.float() * lift_score * alt_mult).sum(dim=1).clamp(max=2.0)

        any_td = td_mask.any(dim=1)
        if any_td.any():
            td_idx = td_mask.float().argmax(dim=1)
            st["last_foot"] = torch.where(any_td, td_idx, st["last_foot"])
        st["peak_lift"] = torch.where(found, torch.zeros_like(st["peak_lift"]), st["peak_lift"])
        st["prev_air"] = torch.where(found, torch.zeros_like(st["prev_air"]), st["prev_air"])

    # Rhythmic vertical foot swing alternation (FL=0, FR=1, RL=2, RR=3; zero on pure chassis bounce)
    vz = wheel_vel_w[..., 2]
    diag_diff = (0.5 * (vz[:, 0] + vz[:, 3]) - 0.5 * (vz[:, 1] + vz[:, 2])).abs()
    lr_diff = 0.5 * (vz[:, 0] - vz[:, 1]).abs() + 0.5 * (vz[:, 2] - vz[:, 3]).abs()
    swing_alt_rew = torch.clamp(0.5 * diag_diff + 0.5 * lr_diff - 0.06, min=0.0, max=1.2)

    cmd = env.command_manager.get_command(command_name)
    cmd_vx = cmd[:, 0]
    vx_w = torch.nan_to_num(asset.data.root_link_lin_vel_w[:, 0], nan=0.0)
    if allow_omnidirectional:
        cmd_speed = torch.norm(cmd[:, :2], dim=1) + 0.35 * cmd[:, 2].abs()
        cmd_gate = (cmd_speed > 0.06).float()
        vel_b = torch.nan_to_num(asset.data.root_link_lin_vel_b[:, :2], nan=0.0)
        wz_b = torch.nan_to_num(asset.data.root_link_ang_vel_b[:, 2], nan=0.0).abs()
        speed_any = torch.norm(vel_b, dim=1) + 0.30 * wz_b
        move_gate = torch.clamp((speed_any - 0.03) / 0.20, 0.0, 1.0)
    else:
        cmd_gate = (cmd_vx > 0.08).float()
        move_gate = torch.clamp((vx_w - 0.06) / 0.26, 0.0, 1.0)
    g_xy_sq = torch.sum(torch.square(asset.data.projected_gravity_b[:, :2]), dim=1)
    bal_gate = torch.exp(-6.5 * g_xy_sq)

    # Check overhead gantry crouch window (sensor + analytical frame bounds)
    local_ground_z = wheel_z.mean(dim=1) - naming.WHEEL_RADIUS
    has_bar, _ = _sense_overhead_ceiling_height(env, local_ground_z, asset.data.root_link_pos_w[:, 2])
    gantries = cache.row_gantries[row]  # [N, G, 3]
    in_gantry_span = (
        (rel_pos[:, 0:1] >= (gantries[..., 0] - 0.65))
        & (rel_pos[:, 0:1] <= (gantries[..., 1] + 0.25))
    ).any(dim=1)
    crouched_gantry = has_bar | ((col == cache.col_gantry) & in_gantry_span)

    mult = torch.ones(B, dtype=torch.float32, device=device)
    mult = torch.where(col == cache.col_bridge, 0.50 * reward_gate, mult)
    mult = torch.where(col == cache.col_stepstones, 2.60 * reward_gate, mult)
    mult = torch.where(col == cache.col_tires, torch.full_like(mult, 2.30), mult)
    mult = torch.where(col == cache.col_high_wall, torch.full_like(mult, 2.00), mult)
    mult = torch.where(
        col == cache.col_gantry,
        torch.where(crouched_gantry, torch.zeros_like(mult), torch.full_like(mult, 0.15)),
        mult,
    )

    out = (0.65 * td_step_rew + 0.35 * swing_alt_rew) * cmd_gate * move_gate * bal_gate * mult
    out = torch.nan_to_num(out, nan=0.0, posinf=0.0, neginf=0.0)
    st["last_buf"] = buf.clone()
    st["last_x"] = cur_x.detach().clone()
    st["last_out"] = out
    return out


# ---------------------------------------------------------------------------
# Rule 4: 48V 29cm Low-Crouch Gantry Traversal & Calibrated Posture/Termination
# ---------------------------------------------------------------------------


def _detect_gantry_clearance_48v(
    env: "ManagerBasedRlEnv",
    coords: dict[str, torch.Tensor | _RC2027StrictCache],
    local_ground_z: torch.Tensor,
    root_z_w: torch.Tensor,
) -> tuple[torch.Tensor, torch.Tensor]:
    """Fuse `ceiling_scanner` rays with analytical gantry frame span on `col == 3`."""
    cache: _RC2027StrictCache = coords["cache"]  # type: ignore[assignment]
    rel_pos: torch.Tensor = coords["rel_pos"]  # type: ignore[assignment]
    row: torch.Tensor = coords["row"]  # type: ignore[assignment]
    col: torch.Tensor = coords["col"]  # type: ignore[assignment]

    has_bar_ray, bar_clear_ray = _sense_overhead_ceiling_height(env, local_ground_z, root_z_w)

    gantries = cache.row_gantries[row]  # [N, G, 3] -> (x_start, x_end, z_clear)
    in_gantry_window = (
        (rel_pos[:, 0:1] >= (gantries[..., 0] - 0.85))
        & (rel_pos[:, 0:1] <= (gantries[..., 1] + 0.22))
    )
    on_gantry_col = col == cache.col_gantry
    analyt_active = on_gantry_col & in_gantry_window.any(dim=1)
    analyt_clear = cache.row_gantry_clear[row]

    has_bar = has_bar_ray | analyt_active
    bar_clear = torch.where(
        analyt_active & has_bar_ray,
        torch.minimum(bar_clear_ray, analyt_clear),
        torch.where(analyt_active, analyt_clear, bar_clear_ray),
    )
    return has_bar, bar_clear


def _compute_gantry_crouch_gate(
    env: "ManagerBasedRlEnv",
    coords: dict[str, torch.Tensor | _RC2027StrictCache],
    asset: Entity,
    margin: float,
    min_crouch: float,
) -> tuple[torch.Tensor, torch.Tensor]:
    """Return ``(has_bar, crouch_ok)`` verifying chassis is crouched cleanly under gantry ceiling."""
    wheel_pos_w: torch.Tensor = coords["wheel_pos_w"]  # type: ignore[assignment]
    wheel_rel: torch.Tensor = coords["wheel_rel"]      # type: ignore[assignment]

    local_ground_z = wheel_pos_w[..., 2].mean(dim=1) - naming.WHEEL_RADIUS
    root_z_w = torch.nan_to_num(asset.data.root_link_pos_w[:, 2], nan=0.0)
    com_height = root_z_w - local_ground_z

    has_bar, bar_clear = _detect_gantry_clearance_48v(env, coords, local_ground_z, root_z_w)
    target_crouch = torch.clamp(bar_clear - float(margin), min=0.150, max=naming.STAND_BASE_HEIGHT - 0.02)

    above_err = torch.clamp(com_height - target_crouch, min=0.0)
    below_err = torch.clamp(float(min_crouch) + 0.008 - com_height, min=0.0)
    coarse = torch.exp(-torch.square((com_height - target_crouch) / 0.14))
    fine = torch.exp(-torch.square(above_err / 0.030) - torch.square(below_err / 0.025))
    headroom_ok = torch.clamp(
        1.0 - torch.clamp((com_height + naming.TORSO_TOP_OFFSET) - (bar_clear - 0.006), min=0.0) / 0.040,
        min=0.0,
        max=1.0,
    )
    narrow_fit = torch.exp(-18.0 * torch.sum(torch.clamp(wheel_rel[..., 1].abs() - 0.275, min=0.0).square(), dim=1))
    crouch_ok = (0.25 * coarse + 0.75 * fine * headroom_ok) * (com_height >= float(min_crouch)).float() * narrow_fit
    return has_bar, crouch_ok


def rc2027_gantry_crouch_reward(
    env: "ManagerBasedRlEnv",
    margin: float = naming.TORSO_TOP_OFFSET + 0.015,
    min_crouch: float = 0.120,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """48V-calibrated 29 cm gantry low-crouch traversal reward (`col == 3`), gated cleanly toward inward folding."""
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    idx = _get_cached_pose_indices(env, asset)
    coords = _env_patch_coords(env)
    has_bar, crouch_ok = _compute_gantry_crouch_gate(env, coords, asset, margin, min_crouch)

    q = asset.data.joint_pos
    q_hip = q[:, idx["hip_ids"]]
    q_thigh = q[:, idx["thigh_ids"]]
    inward_hip = torch.stack((-q_hip[:, 0], q_hip[:, 1], -q_hip[:, 2], q_hip[:, 3]), dim=1)
    inward_dir = 1.0 - torch.clamp(-inward_hip, min=0.0, max=0.45).mean(dim=1) / 0.45
    thigh_in_ok = torch.clamp((q_thigh.mean(dim=1) + 0.30) / 1.30, min=0.15, max=1.0)
    inward_gate = 0.12 + 0.88 * inward_dir * thigh_in_ok

    vx_w = torch.nan_to_num(asset.data.root_link_lin_vel_w[:, 0], nan=0.0)
    vz_w = torch.nan_to_num(asset.data.root_link_lin_vel_w[:, 2], nan=0.0)
    fwd_factor = torch.clamp((vx_w - 0.09) / 0.42, min=0.0, max=1.0)
    upright = torch.exp(-6.0 * torch.sum(torch.square(asset.data.projected_gravity_b[:, :2]), dim=1))
    # Require controlled slow crouch descent (penalize slamming down or touching floor)
    soft_sink_gate = torch.exp(-10.0 * torch.square(torch.clamp(-vz_w - 0.14, min=0.0)))
    no_ground_hit = torch.ones_like(vx_w)
    try:
        bg_sensor = env.scene["base_ground_contact"]
        no_ground_hit = torch.where((bg_sensor.data.found > 0).any(dim=-1), torch.full_like(vx_w, 0.20), no_ground_hit)
    except (KeyError, ValueError):
        pass
    out = has_bar.float() * crouch_ok * inward_gate * fwd_factor * upright * soft_sink_gate * no_ground_hit
    return torch.nan_to_num(out, nan=0.0, posinf=0.0, neginf=0.0)


def rc2027_gantry_inward_fold_reward(
    env: "ManagerBasedRlEnv",
    margin: float = naming.TORSO_TOP_OFFSET + 0.015,
    min_crouch: float = 0.120,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """Reward inward-folded crouch (`hip_in~0.18, th~1.50, ca~-0.40`) ONLY while crouched & moving down-center."""
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    idx = _get_cached_pose_indices(env, asset)
    coords = _env_patch_coords(env)
    rel_pos: torch.Tensor = coords["rel_pos"]      # type: ignore[assignment]
    wheel_rel: torch.Tensor = coords["wheel_rel"]  # type: ignore[assignment]

    has_bar, crouch_ok = _compute_gantry_crouch_gate(env, coords, asset, margin, min_crouch)

    q = asset.data.joint_pos
    q_hip = q[:, idx["hip_ids"]]      # FL, FR, RL, RR
    q_thigh = q[:, idx["thigh_ids"]]
    q_calf = q[:, idx["calf_ids"]]

    # Inward hip adduction in dog/dog.xml: FL/RL < 0, FR/RR > 0 moves wheels & knees INWARD toward torso midline
    inward_hip = torch.stack((-q_hip[:, 0], q_hip[:, 1], -q_hip[:, 2], q_hip[:, 3]), dim=1)
    hip_inward_score = (
        0.50 * torch.exp(-torch.square((inward_hip - 0.18) / 0.35))
        + 0.50 * torch.exp(-torch.square((inward_hip - 0.18) / 0.12))
    ).mean(dim=1)
    inward_dir_score = 1.0 - torch.clamp(-inward_hip, min=0.0, max=0.50).mean(dim=1) / 0.50

    # MuJoCo + BC-verified dynamic rolling inward-fold equilibrium: thigh ~ +1.50, calf ~ -0.40 (base_h ~ 0.135..0.155 m)
    sag_fold_score = (
        0.55 * torch.exp(-torch.square((q_thigh - 1.50) / 0.45))
        + 0.45 * torch.exp(-torch.square((q_calf + 0.40) / 0.45))
    ).mean(dim=1)

    lr_sym = torch.exp(
        -2.5
        * (
            torch.square(inward_hip[:, 0] - inward_hip[:, 1])
            + torch.square(inward_hip[:, 2] - inward_hip[:, 3])
            + torch.square(q_thigh[:, 0] - q_thigh[:, 1])
            + torch.square(q_thigh[:, 2] - q_thigh[:, 3])
            + 0.5 * torch.square(q_calf[:, 0] - q_calf[:, 1])
            + 0.5 * torch.square(q_calf[:, 2] - q_calf[:, 3])
        )
    )
    excess_xy = (
        torch.clamp(wheel_rel[..., 1].abs() - 0.270, min=0.0).square().sum(dim=1)
        + 0.5 * torch.clamp(wheel_rel[..., 0].abs() - 0.32, min=0.0).square().sum(dim=1)
    )
    compact_xy = 0.45 + 0.55 * torch.exp(-6.0 * excess_xy)

    vx_w = torch.nan_to_num(asset.data.root_link_lin_vel_w[:, 0], nan=0.0)
    vz_w = torch.nan_to_num(asset.data.root_link_lin_vel_w[:, 2], nan=0.0)
    fwd_factor = torch.clamp((vx_w - 0.08) / 0.38, min=0.0, max=1.0)
    center_lane = torch.exp(-torch.square(rel_pos[:, 1] / 0.16))
    upright = torch.exp(-5.0 * torch.sum(torch.square(asset.data.projected_gravity_b[:, :2]), dim=1))
    soft_sink_gate = torch.exp(-10.0 * torch.square(torch.clamp(-vz_w - 0.14, min=0.0)))
    no_ground_hit = torch.ones_like(vx_w)
    try:
        bg_sensor = env.scene["base_ground_contact"]
        no_ground_hit = torch.where((bg_sensor.data.found > 0).any(dim=-1), torch.full_like(vx_w, 0.20), no_ground_hit)
    except (KeyError, ValueError):
        pass
    fold_score = (
        0.38 * hip_inward_score + 0.22 * inward_dir_score + 0.25 * sag_fold_score + 0.15 * lr_sym
    ) * compact_xy
    out = has_bar.float() * crouch_ok * fold_score * fwd_factor * center_lane * upright * soft_sink_gate * no_ground_hit
    return torch.nan_to_num(out, nan=0.0, posinf=0.0, neginf=0.0)


def rc2027_all_body_collision_penalty(
    env: "ManagerBasedRlEnv",
    sensor_name: str = "body_collision",
    base_sensor_name: str = "base_ground_contact",
    threshold: float = 0.8,
) -> torch.Tensor:
    """Penalize ANY non-wheel link (`base_link`, hips, thighs, calves) touching terrain or obstacles."""
    sensor = env.scene[sensor_name]
    data = sensor.data
    if data.force_history is not None:
        force_mag = torch.norm(data.force_history, dim=-1).max(dim=2)[0]
    else:
        force_mag = torch.norm(data.force, dim=-1)
    hit_cnt = (force_mag > float(threshold)).float().sum(dim=1).clamp(max=8.0)
    force_pen = 0.035 * torch.clamp(force_mag - float(threshold), min=0.0, max=80.0).sum(dim=1)

    # Also include chassis (`base_link`) contacts with any obstacle / wall / gantry / terrain
    try:
        b_sensor = env.scene[base_sensor_name]
        b_data = b_sensor.data
        if b_data.force_history is not None:
            b_mag = torch.norm(b_data.force_history, dim=-1).max(dim=2)[0]
            b_hit = (b_mag > float(threshold)).float().sum(dim=1).clamp(max=2.0)
            b_pen = 0.045 * torch.clamp(b_mag - float(threshold), min=0.0, max=100.0).sum(dim=1)
        elif b_data.force is not None:
            b_mag = torch.norm(b_data.force, dim=-1)
            b_hit = (b_mag > float(threshold)).float().sum(dim=1).clamp(max=2.0)
            b_pen = 0.045 * torch.clamp(b_mag - float(threshold), min=0.0, max=100.0).sum(dim=1)
        elif b_data.found is not None:
            b_hit = (b_data.found > 0).float().reshape(env.num_envs, -1).sum(dim=1).clamp(max=2.0)
            b_pen = torch.zeros_like(b_hit)
        else:
            b_hit = torch.zeros_like(hit_cnt)
            b_pen = torch.zeros_like(force_pen)
        hit_cnt = hit_cnt + 1.5 * b_hit
        force_pen = force_pen + b_pen
    except (KeyError, ValueError):
        pass

    out = hit_cnt + force_pen
    return torch.nan_to_num(out, nan=0.0, posinf=16.0, neginf=0.0)


def rc2027_high_com_balance_reward(
    env: "ManagerBasedRlEnv",
    target_com_height: float = naming.STAND_BASE_HEIGHT - 0.01,
    height_std: float = 0.055,
    min_crouch_target: float = 0.152,
    allow_omnidirectional: bool = False,
    command_name: str = "twist",
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """48V-calibrated adaptive COM height & upright balance reward across all 5 tracks."""
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    coords = _env_patch_coords(env)
    cache: _RC2027StrictCache = coords["cache"]  # type: ignore[assignment]
    wheel_pos_w: torch.Tensor = coords["wheel_pos_w"]  # type: ignore[assignment]
    col: torch.Tensor = coords["col"]  # type: ignore[assignment]
    reward_gate, _ = compute_strict_support_mask(env)

    local_ground_z = wheel_pos_w[..., 2].mean(dim=1) - naming.WHEEL_RADIUS
    root_z_w = torch.nan_to_num(asset.data.root_link_pos_w[:, 2], nan=0.0)
    com_height = root_z_w - local_ground_z

    has_bar, bar_clear = _detect_gantry_clearance_48v(env, coords, local_ground_z, root_z_w)
    crouch_margin = naming.TORSO_TOP_OFFSET + 0.015
    crouch_target = torch.clamp(bar_clear - crouch_margin, min=float(min_crouch_target), max=target_com_height)
    target_h = torch.where(has_bar, crouch_target, torch.full_like(com_height, target_com_height))

    roughness = _sense_terrain_roughness(env)
    on_complex = (roughness > 0.040) | (col == cache.col_tires) | (col == cache.col_high_wall)

    g_x = asset.data.projected_gravity_b[:, 0]
    g_y = asset.data.projected_gravity_b[:, 1]
    pitch_err = torch.where(on_complex, torch.clamp(g_x.abs() - 0.28, min=0.0), g_x.abs())
    roll_err = torch.where(on_complex, torch.clamp(g_y.abs() - 0.12, min=0.0), g_y.abs())

    eff_std = torch.where(on_complex, torch.full_like(com_height, max(height_std, 0.085)), torch.full_like(com_height, height_std))
    height_rew = torch.exp(-torch.square((com_height - target_h) / eff_std.clamp(min=1e-4)))
    balance_rew = torch.exp(-(9.0 * pitch_err.square() + 14.0 * roll_err.square()))

    vx_w = torch.nan_to_num(asset.data.root_link_lin_vel_w[:, 0], nan=0.0)
    if allow_omnidirectional:
        cmd = env.command_manager.get_command(command_name)
        vel_b = torch.nan_to_num(asset.data.root_link_lin_vel_b[:, :2], nan=0.0)
        move_gate = _cmd_axial_motion_gate(cmd, vel_b)
    else:
        move_gate = torch.clamp(vx_w / 0.25, min=0.0, max=1.0)
    out = height_rew * balance_rew * move_gate * reward_gate
    return torch.nan_to_num(out, nan=0.0, posinf=0.0, neginf=0.0)


def rc2027_posture_tilt_and_low_com_penalty(
    env: "ManagerBasedRlEnv",
    min_com_height: float = naming.STAND_BASE_HEIGHT - 0.05,
    min_crouch: float = 0.146,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """48V-calibrated posture & roof-clearance penalty without fighting bridge adduction or gantry crouch."""
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    idx = _get_cached_pose_indices(env, asset)
    coords = _env_patch_coords(env)
    cache: _RC2027StrictCache = coords["cache"]  # type: ignore[assignment]
    wheel_pos_w: torch.Tensor = coords["wheel_pos_w"]  # type: ignore[assignment]
    col: torch.Tensor = coords["col"]  # type: ignore[assignment]

    local_ground_z = wheel_pos_w[..., 2].mean(dim=1) - naming.WHEEL_RADIUS
    root_z_w = torch.nan_to_num(asset.data.root_link_pos_w[:, 2], nan=0.0)
    com_height = root_z_w - local_ground_z

    has_bar, bar_clear = _detect_gantry_clearance_48v(env, coords, local_ground_z, root_z_w)
    roughness = _sense_terrain_roughness(env)
    is_climb_track = (col == cache.col_tires) | (col == cache.col_high_wall)
    rough_factor = torch.where(
        is_climb_track,
        torch.ones_like(roughness),
        torch.clamp((roughness - 0.025) / 0.065, 0.0, 1.0),
    )

    # Under 0.288 m gantry: allow crouching down to min_crouch (0.132 m) and penalize roof exceeding beam - 1.0cm
    safe_ceil_com = torch.clamp(bar_clear - (naming.TORSO_TOP_OFFSET + 0.010), min=0.150, max=min_com_height)
    eff_min_com = torch.where(
        has_bar,
        torch.full_like(com_height, float(min_crouch)),
        torch.where(col == cache.col_bridge, torch.full_like(com_height, min_com_height - 0.03), torch.full_like(com_height, min_com_height)),
    )
    low_com_pen = 14.0 * (1.0 - 0.55 * rough_factor) * torch.clamp(eff_min_com - com_height, min=0.0).square()
    head_excess = torch.clamp(com_height - safe_ceil_com, min=0.0)
    head_bump_pen = torch.where(
        has_bar,
        80.0 * head_excess.square() + 3.0 * head_excess,
        torch.zeros_like(com_height),
    )
    rel_pos: torch.Tensor = coords["rel_pos"]  # type: ignore[assignment]
    lane_drift_pen = torch.where(
        col >= cache.col_tires,
        1.5 * torch.clamp(rel_pos[:, 1].abs() - 0.22, min=0.0).square(),
        torch.zeros_like(com_height),
    )

    g_x = asset.data.projected_gravity_b[:, 0]
    g_y = asset.data.projected_gravity_b[:, 1]
    pitch_err = torch.clamp(g_x.abs() - 0.26 * rough_factor, min=0.0)
    roll_err = torch.clamp(g_y.abs() - 0.10 * rough_factor, min=0.0)
    ang_vel_xy = torch.sum(torch.square(asset.data.root_link_ang_vel_b[:, :2]), dim=1)
    tilt_pen = 5.0 * roll_err.square() + 3.5 * pitch_err.square() + 0.025 * ang_vel_xy

    q = asset.data.joint_pos
    q0 = asset.data.default_joint_pos
    q_hip = q[:, idx["hip_ids"]]      # FL, FR, RL, RR
    q_thigh = q[:, idx["thigh_ids"]]
    q_calf = q[:, idx["calf_ids"]]

    # Require inward hip adduction (FL/RL < 0, FR/RR > 0) on narrow bridge & under gantry (NO outward splay)
    inward_hip = torch.stack((-q_hip[:, 0], q_hip[:, 1], -q_hip[:, 2], q_hip[:, 3]), dim=1)
    outward_hip_pen = torch.sum(torch.clamp(-inward_hip, min=0.0).square(), dim=1)
    over_inward_pen = torch.sum(torch.clamp(inward_hip - 0.36, min=0.0).square(), dim=1)
    on_bridge = col == cache.col_bridge
    bridge_hip_excess = (
        outward_hip_pen
        + 0.5 * torch.square(q_hip[:, 0] + q_hip[:, 1])
        + 0.5 * torch.square(q_hip[:, 2] + q_hip[:, 3])
    )
    wheel_rel: torch.Tensor = coords["wheel_rel"]  # type: ignore[assignment]
    gantry_width_excess = torch.sum(torch.clamp(wheel_rel[..., 1].abs() - 0.275, min=0.0).square(), dim=1)
    gantry_thigh_outward = torch.sum(torch.clamp(0.65 - q_thigh, min=0.0).square(), dim=1)
    in_crouch = com_height < 0.28
    hip_pen = torch.where(
        has_bar,
        torch.where(
            in_crouch,
            1.4 * outward_hip_pen + 0.8 * over_inward_pen + 0.8 * gantry_width_excess + 0.5 * gantry_thigh_outward,
            torch.zeros_like(outward_hip_pen),
        ),
        torch.where(on_bridge, 1.5 * bridge_hip_excess, 2.0 * torch.sum(q_hip.square(), dim=1)),
    )

    sym_scale = torch.where(has_bar, torch.full_like(rough_factor, 0.75), 1.0 - 0.70 * rough_factor)
    lr_sym_pen = 1.4 * sym_scale * (
        torch.square(q_thigh[:, 0] - q_thigh[:, 1])
        + torch.square(q_thigh[:, 2] - q_thigh[:, 3])
        + torch.square(q_calf[:, 0] - q_calf[:, 1])
        + torch.square(q_calf[:, 2] - q_calf[:, 3])
    )
    stand_dev = 0.6 * (1.0 - 0.80 * rough_factor) * (~has_bar).float() * (~on_bridge).float() * torch.mean(
        torch.square(q[:, idx["leg_ids"]] - q0[:, idx["leg_ids"]]), dim=1
    )

    total = low_com_pen + head_bump_pen + lane_drift_pen + tilt_pen + hip_pen + lr_sym_pen + stand_dev
    return torch.nan_to_num(total, nan=0.0, posinf=10.0, neginf=0.0)


def rc2027_base_too_low(
    env: "ManagerBasedRlEnv",
    min_height: float = 0.095,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """48V-calibrated low-base termination (`min_height = 0.095 m` never kills a `0.145 m` crouch)."""
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    coords = _env_patch_coords(env)
    origin: torch.Tensor = coords["origin"]  # type: ignore[assignment]
    z_rel = torch.nan_to_num(asset.data.root_link_pos_w[:, 2] - origin[:, 2], nan=0.0)
    return z_rel < float(min_height)


def rc2027_base_ground_contact_filtered(
    env: "ManagerBasedRlEnv",
    sensor_name: str = "base_ground_contact",
) -> torch.Tensor:
    """Base contact termination strict on bridge/stepstones (`col in {0, 1}`), allowing climb/crouch on `col >= 2`."""
    sensor = env.scene[sensor_name]
    contact = sensor.data.found > 0
    while contact.ndim > 1:
        contact = torch.any(contact, dim=-1)
    coords = _env_patch_coords(env)
    cache: _RC2027StrictCache = coords["cache"]  # type: ignore[assignment]
    col: torch.Tensor = coords["col"]  # type: ignore[assignment]
    return contact.bool() & ((col == cache.col_bridge) | (col == cache.col_stepstones))


# ---------------------------------------------------------------------------
# Analytical Stone Touch & Diagnostic Metrics (GPU O(1), works with z_top = 0)
# ---------------------------------------------------------------------------


def rc2027_analytical_stone_touch_reward(
    env: "ManagerBasedRlEnv",
    scale: float = 1.0,
    sensor_name: str = "feet_ground_contact",
) -> torch.Tensor:
    """First-time stone touch reward on ``col == 1`` using exact cached stone coordinates."""
    coords = _env_patch_coords(env)
    cache: _RC2027StrictCache = coords["cache"]  # type: ignore[assignment]
    wheel_rel: torch.Tensor = coords["wheel_rel"]  # type: ignore[assignment]
    wheel_bottom_z: torch.Tensor = coords["wheel_bottom_z"]  # type: ignore[assignment]
    row: torch.Tensor = coords["row"]  # type: ignore[assignment]
    col: torch.Tensor = coords["col"]  # type: ignore[assignment]
    reward_gate, _ = compute_strict_support_mask(env)

    B = env.num_envs
    S = cache.row_stones.shape[1]
    buf = env.episode_length_buf.to(torch.long)

    st = getattr(env, _STONE_TOUCH_STATE_ATTR, None)
    if st is None or st["visited"].shape != (B, S):
        st = {
            "visited": torch.zeros((B, S), dtype=torch.bool, device=env.device),
            "last_buf": None,
            "last_out": torch.zeros(B, device=env.device),
        }
        setattr(env, _STONE_TOUCH_STATE_ATTR, st)

    if st["last_buf"] is not None and torch.equal(buf, st["last_buf"]):
        return st["last_out"] * float(scale)

    reset = (buf <= 1) | (buf < st["last_buf"] if st["last_buf"] is not None else buf <= 1)
    if reset.any():
        st["visited"][reset] = False

    stone_h = cache.row_stone_h[row]            # [B]
    stones = cache.row_stones[row]              # [B, S, 4]
    stones_valid = cache.row_stones_valid[row]  # [B, S]
    dx = (wheel_rel[:, :, None, 0] - stones[:, None, :, 0]).abs()
    dy = (wheel_rel[:, :, None, 1] - stones[:, None, :, 1]).abs()
    hit = (
        (dx <= stones[:, None, :, 2] - 0.010)
        & (dy <= stones[:, None, :, 3] - 0.010)
        & ((wheel_bottom_z - stone_h.unsqueeze(1)).abs().unsqueeze(2) <= 0.032)
        & stones_valid[:, None, :]
    )
    sensor = _get_wheel_contact_sensor(env, sensor_name)
    if sensor is not None and sensor.data.found.shape[1] == 4:
        hit = hit & (sensor.data.found > 0.5)[:, :, None]

    touched_now = hit.any(dim=1) & (col == cache.col_stepstones).unsqueeze(1)
    newly = touched_now & (~st["visited"])
    st["visited"] = st["visited"] | touched_now
    out = newly.float().sum(dim=1) * reward_gate
    st["last_buf"] = buf.clone()
    st["last_out"] = out
    return out * float(scale)


def rc2027_strict_reward_gate_metric(env: "ManagerBasedRlEnv") -> torch.Tensor:
    """Diagnostic metric `[N]` reporting current `reward_gate` in `[0, 1]`."""
    gate, _ = compute_strict_support_mask(env)
    return gate


_LAC_STATE_ATTR = "_rc2027_lac_state"


def _project_simplex_bounded(probs: torch.Tensor, lo: float, hi: float) -> torch.Tensor:
    """Project positive weights onto simplex with element bounds ``[lo, hi]``."""
    k = max(int(probs.numel()), 1)
    p = torch.nan_to_num(probs, nan=1.0 / float(k), posinf=1.0, neginf=1e-8)
    p = torch.clamp(p, min=1e-8)
    psum = p.sum()
    if not bool(torch.isfinite(psum)) or float(psum.item()) <= 1e-8:
        return torch.full_like(p, 1.0 / float(k))
    p = p / psum
    for _ in range(4):
        p = torch.clamp(p, min=lo, max=hi)
        excess = 1.0 - p.sum()
        if abs(float(excess.item())) < 1e-6:
            break
        if excess > 0:
            room = torch.clamp(hi - p, min=0.0)
        else:
            room = torch.clamp(p - lo, min=0.0)
        rsum = room.sum()
        if float(rsum.item()) <= 1e-8:
            break
        p = p + excess * (room / rsum)
    p = torch.nan_to_num(p, nan=1.0 / float(k), posinf=hi, neginf=lo).clamp(min=1e-8)
    return p / p.sum()


def rc2027_lac_terrain_levels(
    env: "ManagerBasedRlEnv",
    env_ids: torch.Tensor | slice,
    goal_distance: float = 4.45,
    min_progress_frac: float = 0.40,
    demote_after: int = 8,
    promote_prob: float = 0.90,
    official_level: float = 5.0,
    min_prob: float = 0.06,
    max_prob: float = 0.42,
    deficit_gamma: float = 1.6,
    stat_alpha: float = 0.06,
    alloc_eta: float = 0.04,
    init_col_levels: tuple[int, ...] | None = None,
    low_tier_replay_prob: float = 0.0,
    low_tier_min_level: int = 2,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> dict[str, torch.Tensor]:
    """LAC-style dynamic multi-terrain curriculum allocation across the 5 RC2027 tracks.

    - Maintains per-env per-column learned mastery levels ``col_levels[N, K]`` so
      switching an environment's track never loses progress or overshoots into wrong difficulty.
    - When ``low_tier_replay_prob > 0``, continuously replays a fraction of reset episodes at
      lower/mid tiers ``[low_tier_min_level, master_level - 1]`` to prevent catastrophic forgetting,
      without falsely promoting ``col_levels`` on easy-tier wins.
    - Tracks EMA competence ``lvl_factor * (0.65 * pass_ema + 0.35 * prog_ema)`` per column:
      tracks mastered up to 1:1 ``Robocon2027.xml`` scale slowly decrease toward ``min_prob`` replay,
      while lagging/failing tracks slowly grow toward ``max_prob`` until all tracks converge.
    """
    asset: Entity = env.scene[asset_cfg.name]
    terrain = env.scene.terrain
    assert terrain is not None
    assert terrain.terrain_origins is not None

    if not isinstance(env_ids, torch.Tensor):
        env_ids = torch.arange(env.num_envs, device=env.device, dtype=torch.long)

    num_rows, num_cols = terrain.terrain_origins.shape[:2]
    max_level = max(int(getattr(terrain, "max_terrain_level", num_rows)), 1)

    st = getattr(terrain, _LAC_STATE_ATTR, None)
    if st is None or st["col_levels"].shape != (env.num_envs, num_cols):
        init_lvl = terrain.terrain_levels.to(torch.long).clamp(0, max_level - 1)
        col_levels = init_lvl.unsqueeze(1).repeat(1, num_cols).clone()
        if init_col_levels is not None:
            for k in range(min(num_cols, len(init_col_levels))):
                col_levels[:, k] = max(0, min(int(init_col_levels[k]), num_rows - 1))
            cur_types = terrain.terrain_types.to(torch.long).clamp(0, num_cols - 1)
            row_sel = col_levels[torch.arange(env.num_envs, device=env.device), cur_types]
            terrain.terrain_levels[:] = row_sel
            terrain.env_origins[:] = terrain.terrain_origins[row_sel, cur_types]
        st = {
            "col_levels": col_levels,
            "col_fails": torch.zeros((env.num_envs, num_cols), dtype=torch.long, device=env.device),
            "is_replay": torch.zeros(env.num_envs, dtype=torch.bool, device=env.device),
            "alloc_probs": torch.full((num_cols,), 1.0 / float(num_cols), dtype=torch.float32, device=env.device),
            "pass_ema": torch.zeros(num_cols, dtype=torch.float32, device=env.device),
            "prog_ema": torch.zeros(num_cols, dtype=torch.float32, device=env.device),
        }
        setattr(terrain, _LAC_STATE_ATTR, st)

    col_names = list(RC2027_STRICT_SUBTERRAIN_KEYS[:num_cols])
    if len(col_names) < num_cols:
        col_names = [f"col_{i}" for i in range(num_cols)]

    if len(env_ids) == 0:
        levels = terrain.terrain_levels.float()
        out: dict[str, torch.Tensor] = {
            "mean": levels.mean(),
            "max": levels.max(),
            "upgraded": torch.tensor(0.0, device=env.device),
            "downgraded": torch.tensor(0.0, device=env.device),
            "distance": torch.tensor(0.0, device=env.device),
        }
        for k, cname in enumerate(col_names):
            out[cname] = st["col_levels"][:, k].float().mean()
            out[f"alloc_{cname}"] = st["alloc_probs"][k]
        return out

    valid = env.episode_length_buf[env_ids] > 0
    old_types = terrain.terrain_types[env_ids].to(torch.long).clamp(0, num_cols - 1)
    raw_dx = asset.data.root_link_pos_w[env_ids, 0] - terrain.env_origins[env_ids, 0]
    finite_dx = torch.isfinite(raw_dx)
    dx = torch.nan_to_num(raw_dx, nan=0.0, posinf=0.0, neginf=0.0)

    cache_cur = _get_strict_cache(env)
    old_rows = terrain.terrain_levels[env_ids].to(torch.long).clamp(0, num_rows - 1)
    stepstone_goal = cache_cur.row_stepstone_goal_x[old_rows] - 0.35
    eff_goal_dist = torch.where(
        old_types == cache_cur.col_stepstones,
        stepstone_goal,
        torch.full_like(dx, float(goal_distance)),
    )

    ok = (dx >= eff_goal_dist) & valid & finite_dx
    bad = ((dx < eff_goal_dist * float(min_progress_frac)) | (~finite_dx)) & (~ok) & valid

    cur_lvl = st["col_levels"][env_ids, old_types]
    cur_fail = st["col_fails"][env_ids, old_types]
    was_replay = st["is_replay"][env_ids]
    cur_fail = torch.where(ok, torch.zeros_like(cur_fail), cur_fail + bad.long())

    move_up = ok & (~was_replay) & (torch.rand(len(env_ids), device=env.device) < float(promote_prob))
    move_down = bad & (cur_fail >= max(1, int(demote_after)))
    cur_fail = torch.where(move_down, torch.zeros_like(cur_fail), cur_fail)

    row_cap = max(1, min(max_level, num_rows))
    upd_lvl = torch.clamp(cur_lvl + move_up.long() - move_down.long(), min=0)
    # Keep graduates cycling across higher/mid-high tiers [max(0, row_cap - 4), row_cap - 1] (= Level 4..7)
    grad_lo = max(0, row_cap - 4)
    grad_hi = max(grad_lo + 1, row_cap)
    grad_sample = torch.randint(grad_lo, grad_hi, (len(env_ids),), device=env.device)
    upd_lvl = torch.where(upd_lvl >= row_cap, grad_sample, upd_lvl).clamp(0, num_rows - 1)

    st["col_levels"][env_ids, old_types] = upd_lvl
    st["col_fails"][env_ids, old_types] = cur_fail

    # Update per-column pass/progress EMA and LAC dynamic allocation weights
    if bool(valid.any()):
        for k in range(num_cols):
            kmask = valid & (old_types == k)
            if bool(kmask.any()):
                b_pass = torch.nan_to_num(ok[kmask].float().mean(), nan=0.0, posinf=1.0, neginf=0.0)
                b_prog = torch.nan_to_num(
                    torch.clamp(dx[kmask] / eff_goal_dist[kmask].clamp(min=1e-4), 0.0, 1.0).mean(),
                    nan=0.0,
                    posinf=1.0,
                    neginf=0.0,
                )
                st["pass_ema"][k] = torch.nan_to_num(
                    (1.0 - float(stat_alpha)) * st["pass_ema"][k] + float(stat_alpha) * b_pass,
                    nan=0.0,
                )
                st["prog_ema"][k] = torch.nan_to_num(
                    (1.0 - float(stat_alpha)) * st["prog_ema"][k] + float(stat_alpha) * b_prog,
                    nan=0.0,
                )

        col_mean_lvl = st["col_levels"].float().mean(dim=0)
        lvl_factor = torch.clamp(col_mean_lvl / max(float(official_level), 1.0), min=0.20, max=1.0)
        comp = torch.nan_to_num(lvl_factor * (0.65 * st["pass_ema"] + 0.35 * st["prog_ema"]), nan=0.0)
        deficit = torch.clamp(1.0 - comp, min=0.04)
        weights = torch.pow(deficit, float(deficit_gamma))
        target_p = _project_simplex_bounded(weights, float(min_prob), float(max_prob))
        alloc = torch.nan_to_num(
            (1.0 - float(alloc_eta)) * st["alloc_probs"] + float(alloc_eta) * target_p,
            nan=1.0 / float(num_cols),
            posinf=1.0 / float(num_cols),
            neginf=1e-6,
        ).clamp(min=1e-6)
        alloc = alloc / alloc.sum()
        st["alloc_probs"] = alloc

        # Reassign completed/terminated envs onto tracks weighted by alloc_probs
        v_ids = env_ids[valid]
        sampled_cols = torch.multinomial(alloc, len(v_ids), replacement=True)
        terrain.terrain_types[v_ids] = sampled_cols

    new_types = terrain.terrain_types[env_ids].to(torch.long).clamp(0, num_cols - 1)
    master_lvls = st["col_levels"][env_ids, new_types].to(torch.long).clamp(0, num_rows - 1)
    if float(low_tier_replay_prob) > 0.0 and num_rows > 1:
        min_low = max(0, min(int(low_tier_min_level), num_rows - 1))
        can_replay = master_lvls > min_low
        do_replay = can_replay & (torch.rand(len(env_ids), device=env.device) < float(low_tier_replay_prob))
        span = torch.clamp(master_lvls - min_low, min=1).float()
        replay_lvls = (min_low + torch.floor(torch.rand(len(env_ids), device=env.device) * span)).to(torch.long)
        replay_lvls = torch.clamp(replay_lvls, min=min_low, max=num_rows - 1)
        new_lvls = torch.where(do_replay, replay_lvls, master_lvls)
        st["is_replay"][env_ids] = do_replay
    else:
        new_lvls = master_lvls
        st["is_replay"][env_ids] = False
    terrain.terrain_levels[env_ids] = new_lvls
    terrain.env_origins[env_ids] = terrain.terrain_origins[new_lvls, new_types]

    levels = terrain.terrain_levels.float()
    col_mean_lvl_all = st["col_levels"].float().mean(dim=0)
    lvl_factor_all = torch.clamp(col_mean_lvl_all / max(float(official_level), 1.0), min=0.20, max=1.0)
    comp_all = lvl_factor_all * (0.65 * st["pass_ema"] + 0.35 * st["prog_ema"])

    result: dict[str, torch.Tensor] = {
        "mean": levels.mean(),
        "max": levels.max(),
        "upgraded": move_up.float().mean(),
        "downgraded": move_down.float().mean(),
        "distance": dx.mean(),
    }
    for k, cname in enumerate(col_names):
        result[cname] = col_mean_lvl_all[k]
        result[f"alloc_{cname}"] = st["alloc_probs"][k]
        result[f"comp_{cname}"] = comp_all[k]
    return result


def rc2027_gantry_inward_crouch_reset_assist(
    env: "ManagerBasedRlEnv",
    env_ids: torch.Tensor | None,
    prob: float = 0.45,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> None:
    """Spawn a fraction of training `3_gantry` resets in inward X-fold so PPO discovers the clean fold basin."""
    if env_ids is None or len(env_ids) == 0:
        return
    terrain = getattr(env.scene, "terrain", None)
    if terrain is None or getattr(terrain, "terrain_types", None) is None:
        return
    cache = _get_strict_cache(env)
    col = terrain.terrain_types[env_ids].to(torch.long)
    mask = (col == cache.col_gantry) & (torch.rand(len(env_ids), device=env.device) < float(prob))
    if not bool(mask.any()):
        return

    sel_ids = env_ids[mask]
    asset: Entity = env.scene[asset_cfg.name]
    idx = _get_cached_pose_indices(env, asset)

    q_tgt = asset.data.default_joint_pos[sel_ids].clone()
    q_tgt[:, idx["hip_ids"][0]] = -0.18
    q_tgt[:, idx["hip_ids"][1]] = 0.18
    q_tgt[:, idx["hip_ids"][2]] = -0.18
    q_tgt[:, idx["hip_ids"][3]] = 0.18
    for tid in idx["thigh_ids"]:
        q_tgt[:, tid] = 1.30
    for cid in idx["calf_ids"]:
        q_tgt[:, cid] = -0.55
    asset.write_joint_state_to_sim(q_tgt, torch.zeros_like(q_tgt), env_ids=sel_ids)

    pos = asset.data.root_link_pos_w[sel_ids].clone()
    pos[:, 0] = terrain.env_origins[sel_ids, 0] + 0.55
    pos[:, 2] = terrain.env_origins[sel_ids, 2] + 0.338
    quat = asset.data.root_link_quat_w[sel_ids].clone()
    asset.write_root_link_pose_to_sim(torch.cat([pos, quat], dim=-1), env_ids=sel_ids)


_PREV_TAU_ATTR = "_rc2027_prev_actuator_force"
_PREV_WV_ATTR = "_rc2027_prev_wheel_joint_vel"


def rc2027_torque_smoothness_penalty(
    env: "ManagerBasedRlEnv",
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """Penalize abrupt torque spikes ``mean((tau_t - tau_{t-1})^2)`` across all actuators."""
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    tau = torch.nan_to_num(asset.data.actuator_force, nan=0.0, posinf=40.0, neginf=-40.0)
    buf = env.episode_length_buf.to(torch.long)

    prev_tau = getattr(env, _PREV_TAU_ATTR, None)
    if prev_tau is None or prev_tau.shape != tau.shape:
        setattr(env, _PREV_TAU_ATTR, tau.detach().clone())
        return torch.zeros(env.num_envs, dtype=torch.float32, device=env.device)

    valid = buf > 1
    diff_sq = torch.mean(torch.square(tau - prev_tau), dim=1)
    setattr(env, _PREV_TAU_ATTR, tau.detach().clone())
    out = torch.where(valid, diff_sq, torch.zeros_like(diff_sq))
    return torch.nan_to_num(out, nan=0.0, posinf=500.0, neginf=0.0)


def rc2027_action_smoothness_penalty(
    env: "ManagerBasedRlEnv",
    jump_threshold: float = 0.32,
) -> torch.Tensor:
    """Penalize second-order action acceleration AND large single-step action jumps (``|Δa| > threshold``)."""
    act = torch.nan_to_num(env.action_manager.action, nan=0.0, posinf=5.0, neginf=-5.0)
    prev_a = torch.nan_to_num(env.action_manager.prev_action, nan=0.0, posinf=5.0, neginf=-5.0)
    prev2_a = torch.nan_to_num(env.action_manager.prev_prev_action, nan=0.0, posinf=5.0, neginf=-5.0)
    buf = env.episode_length_buf.to(torch.long)

    delta = act - prev_a
    acc = act - 2.0 * prev_a + prev2_a

    # Explicit quadratic hinge on large sudden action swings + smooth 2nd-order jerk
    large_jump = torch.sum(torch.square(torch.clamp(delta.abs() - float(jump_threshold), min=0.0)), dim=1)
    acc_cost = torch.sum(torch.square(acc), dim=1)

    valid_rate = (buf > 1).float()
    valid_acc = (buf > 2).float()
    coords = _env_patch_coords(env)
    cache: _RC2027StrictCache = coords["cache"]  # type: ignore[assignment]
    col: torch.Tensor = coords["col"]  # type: ignore[assignment]
    stone_scale = torch.where(col == cache.col_stepstones, torch.full_like(valid_rate, 0.15), torch.ones_like(valid_rate))
    out = stone_scale * (1.8 * large_jump * valid_rate + 0.55 * acc_cost * valid_acc)
    return torch.nan_to_num(out, nan=0.0, posinf=20.0, neginf=0.0)


def rc2027_high_speed_impact_penalty(
    env: "ManagerBasedRlEnv",
    feet_sensor_name: str = "feet_ground_contact",
    body_sensor_name: str = "body_collision",
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """Penalize high-speed foot touchdown slams, hard horizontal obstacle collisions, and fast body impacts."""
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    coords = _env_patch_coords(env)
    wheel_vel_w: torch.Tensor = coords["wheel_vel_w"]  # [N, 4, 3]

    base_vel_w = torch.nan_to_num(asset.data.root_link_lin_vel_w, nan=0.0, posinf=5.0, neginf=-5.0)
    base_speed = torch.norm(base_vel_w[:, :2], dim=1)

    # 1) High-speed foot touchdown & wall/tire/curb horizontal slam
    feet_sensor = env.scene[feet_sensor_name]
    f_feet = torch.nan_to_num(feet_sensor.data.force, nan=0.0, posinf=350.0, neginf=-350.0)
    f_n = f_feet[..., 0].abs()
    f_t = torch.norm(f_feet[..., 1:3], dim=-1)
    first_contact = feet_sensor.compute_first_contact(dt=env.step_dt).float()

    v_down = torch.clamp(-wheel_vel_w[..., 2], min=0.0)
    touchdown_vel_slam = torch.sum(
        first_contact * torch.square(torch.clamp(v_down - 0.30, min=0.0, max=2.5)), dim=1
    )
    touchdown_force_slam = torch.sum(
        first_contact * torch.square(torch.clamp((f_n - 135.0) / 130.0, min=0.0, max=3.5)), dim=1
    )
    high_speed_gate = torch.clamp((base_speed - 0.30) / 0.50, min=0.0, max=2.5)
    horiz_collision_slam = high_speed_gate * torch.sum(
        torch.square(torch.clamp((f_t - 32.0) / 70.0, min=0.0, max=3.0))
        + 0.45 * torch.square(torch.clamp((f_n - 200.0) / 150.0, min=0.0, max=3.0)),
        dim=1,
    )

    # 2) Non-wheel body/limb high-speed impact amplification
    body_impact = torch.zeros(env.num_envs, dtype=torch.float32, device=env.device)
    try:
        body_sensor = env.scene[body_sensor_name]
        f_body = torch.nan_to_num(body_sensor.data.force, nan=0.0, posinf=400.0, neginf=-400.0)
        b_mag = torch.norm(f_body, dim=-1)
        speed_boost = 1.0 + 1.4 * base_speed
        body_impact = speed_boost * torch.sum(
            torch.square(torch.clamp((b_mag - 5.0) / 75.0, min=0.0, max=3.5)), dim=1
        )
    except (KeyError, ValueError):
        pass

    cache: _RC2027StrictCache = coords["cache"]  # type: ignore[assignment]
    col: torch.Tensor = coords["col"]  # type: ignore[assignment]
    td_scale = torch.where(col == cache.col_stepstones, torch.zeros_like(base_speed), torch.ones_like(base_speed))
    total = (
        td_scale * (1.10 * touchdown_vel_slam + 0.65 * touchdown_force_slam)
        + 0.60 * horiz_collision_slam
        + 0.80 * body_impact
    )
    return torch.nan_to_num(total, nan=0.0, posinf=15.0, neginf=0.0)


def rc2027_excessive_foot_motion_penalty(
    env: "ManagerBasedRlEnv",
    sensor_name: str = "feet_ground_contact",
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """Penalize unnecessary foot tapping/flailing/wheel spin jitter, relaxed on rough obstacle climbing."""
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    idx = _get_cached_pose_indices(env, asset)
    coords = _env_patch_coords(env)
    cache: _RC2027StrictCache = coords["cache"]  # type: ignore[assignment]
    col: torch.Tensor = coords["col"]  # type: ignore[assignment]
    wheel_vel_w: torch.Tensor = coords["wheel_vel_w"]  # type: ignore[assignment]

    qdot = torch.nan_to_num(asset.data.joint_vel, nan=0.0, posinf=25.0, neginf=-25.0)
    leg_qdot = qdot[:, idx["leg_ids"]]
    wheel_qdot = qdot[:, idx["wheel_joint_ids"]]
    buf = env.episode_length_buf.to(torch.long)

    prev_wv = getattr(env, _PREV_WV_ATTR, None)
    if prev_wv is None or prev_wv.shape != wheel_qdot.shape:
        wheel_acc_cost = torch.zeros(env.num_envs, dtype=torch.float32, device=env.device)
    else:
        valid = buf > 1
        wheel_acc_cost = torch.where(
            valid,
            torch.mean(torch.square(wheel_qdot - prev_wv), dim=1),
            torch.zeros(env.num_envs, dtype=torch.float32, device=env.device),
        )
    setattr(env, _PREV_WV_ATTR, wheel_qdot.detach().clone())

    leg_vel_cost = torch.mean(torch.square(leg_qdot), dim=1)
    foot_vert_cost = torch.mean(torch.square(wheel_vel_w[..., 2]), dim=1)

    sensor = env.scene[sensor_name]
    first_contact = sensor.compute_first_contact(dt=env.step_dt).float()
    tapping_cost = first_contact.mean(dim=1)  # penalize idle/nervous re-tapping on flat/bridge/gantry

    # Context-aware relaxation: strict on smooth/bridge/gantry, relaxed (still damping shaking) on rough climb tracks
    roughness = _sense_terrain_roughness(env)
    on_climb_surface = (
        (roughness > 0.035)
        | (col == cache.col_stepstones)
        | (col == cache.col_tires)
        | (col == cache.col_high_wall)
    )
    active_scale = torch.where(
        col == cache.col_stepstones,
        torch.full_like(leg_vel_cost, 0.04),
        torch.where(
            on_climb_surface,
            torch.full_like(leg_vel_cost, 0.24),
            torch.full_like(leg_vel_cost, 1.00),
        ),
    )
    eff_tapping = torch.where(col == cache.col_stepstones, torch.zeros_like(tapping_cost), tapping_cost)

    wheel_acc_scale = torch.where(
        col == cache.col_stepstones,
        torch.full_like(leg_vel_cost, 0.15),
        torch.ones_like(leg_vel_cost),
    )
    raw = (
        active_scale * (0.45 * leg_vel_cost + 1.20 * foot_vert_cost + 0.85 * eff_tapping)
        + 0.04 * wheel_acc_scale * wheel_acc_cost
    )
    return torch.nan_to_num(raw, nan=0.0, posinf=15.0, neginf=0.0)


_PREV_VZ_ATTR = "_rc2027_prev_base_vz"
_CMD_ACCUM_ATTR = "_rc2027_cmd_accum_state"


def rc2027_peak_torque_penalty(
    env: "ManagerBasedRlEnv",
    leg_soft_limit: float = 22.0,
    wheel_soft_limit: float = 5.5,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """Explicitly penalize large peak torques beyond loaded continuous thresholds (22 Nm leg, 5.5 Nm wheel)."""
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    idx = _get_cached_pose_indices(env, asset)
    tau = torch.nan_to_num(asset.data.actuator_force, nan=0.0, posinf=40.0, neginf=-40.0)

    tau_leg = tau[:, idx["leg_ids"]].abs()
    tau_wheel = tau[:, idx["wheel_joint_ids"]].abs()

    leg_excess = torch.clamp((tau_leg - float(leg_soft_limit)) / 10.0, min=0.0, max=3.0)
    wheel_excess = torch.clamp((tau_wheel - float(wheel_soft_limit)) / 3.0, min=0.0, max=3.0)
    coords = _env_patch_coords(env)
    cache: _RC2027StrictCache = coords["cache"]  # type: ignore[assignment]
    col: torch.Tensor = coords["col"]  # type: ignore[assignment]
    stone_scale = torch.where(col == cache.col_stepstones, torch.full_like(tau[:, 0], 0.15), torch.ones_like(tau[:, 0]))
    out = stone_scale * (torch.sum(torch.square(leg_excess), dim=1) + torch.sum(torch.square(wheel_excess), dim=1))
    return torch.nan_to_num(out, nan=0.0, posinf=20.0, neginf=0.0)


def rc2027_soft_gantry_and_body_ground_penalty(
    env: "ManagerBasedRlEnv",
    base_ground_sensor: str = "base_ground_contact",
    body_collision_sensor: str = "body_collision",
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """Enforce slow, un-bounced gantry crouching AND penalize ANY body-with-velocity ground contact."""
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    idx = _get_cached_pose_indices(env, asset)
    coords = _env_patch_coords(env)
    cache: _RC2027StrictCache = coords["cache"]  # type: ignore[assignment]
    rel_pos: torch.Tensor = coords["rel_pos"]      # type: ignore[assignment]
    wheel_pos_w: torch.Tensor = coords["wheel_pos_w"]  # type: ignore[assignment]
    col: torch.Tensor = coords["col"]              # type: ignore[assignment]

    local_ground_z = wheel_pos_w[..., 2].mean(dim=1) - naming.WHEEL_RADIUS
    root_z_w = torch.nan_to_num(asset.data.root_link_pos_w[:, 2], nan=0.0)
    has_bar, _ = _detect_gantry_clearance_48v(env, coords, local_ground_z, root_z_w)

    vel_w = torch.nan_to_num(asset.data.root_link_lin_vel_w, nan=0.0, posinf=5.0, neginf=-5.0)
    vz = vel_w[:, 2]
    speed_3d = torch.norm(vel_w, dim=1)
    buf = env.episode_length_buf.to(torch.long)

    prev_vz = getattr(env, _PREV_VZ_ATTR, None)
    if prev_vz is None or prev_vz.shape != vz.shape:
        dvz_sq = torch.zeros_like(vz)
    else:
        dvz_sq = torch.where(buf > 1, torch.square(vz - prev_vz), torch.zeros_like(vz))
    setattr(env, _PREV_VZ_ATTR, vz.detach().clone())

    # 1) Slow, bounce-free gantry descent ("慢慢收，不要一下子收起来弹到地面")
    in_gantry_zone = has_bar | ((col == cache.col_gantry) & (rel_pos[:, 0] >= 0.45) & (rel_pos[:, 0] <= 4.35))
    fast_drop = torch.square(torch.clamp((-vz) - 0.13, min=0.0, max=2.0) / 0.18)
    vert_bounce = torch.square(torch.clamp(vz.abs() - 0.14, min=0.0, max=2.0) / 0.20) + 1.5 * dvz_sq

    leg_qdot = torch.nan_to_num(asset.data.joint_vel[:, idx["leg_ids"]], nan=0.0, posinf=20.0, neginf=-20.0)
    fast_leg_fold = torch.mean(torch.square(torch.clamp(leg_qdot.abs() - 2.0, min=0.0, max=8.0)), dim=1)

    gantry_slam_pen = in_gantry_zone.float() * (1.20 * fast_drop + 0.85 * vert_bounce + 0.12 * fast_leg_fold)

    # 2) Body-with-velocity ground/floor contact penalty ("身体带速度接触地面有惩罚")
    vel_factor = 0.35 + 2.2 * speed_3d + 3.0 * vz.abs()
    base_hit = torch.zeros_like(vz)
    try:
        bg_sensor = env.scene[base_ground_sensor]
        base_hit = (bg_sensor.data.found > 0).any(dim=-1).float()
    except (KeyError, ValueError):
        pass

    body_hit_force = torch.zeros_like(vz)
    try:
        bc_sensor = env.scene[body_collision_sensor]
        data_bc = bc_sensor.data
        if data_bc.force_history is not None:
            f_mag = torch.norm(data_bc.force_history, dim=-1).max(dim=2)[0]
        else:
            f_mag = torch.norm(data_bc.force, dim=-1)
        body_hit_force = torch.clamp((f_mag - 1.0) / 30.0, min=0.0, max=3.0).sum(dim=1)
    except (KeyError, ValueError):
        pass

    body_ground_vel_pen = vel_factor * (1.50 * base_hit + 0.65 * body_hit_force)
    return torch.nan_to_num(gantry_slam_pen + body_ground_vel_pen, nan=0.0, posinf=20.0, neginf=0.0)


def _step_motor_command_counter(env: "ManagerBasedRlEnv", cmd_deadband: float = 0.045) -> tuple[torch.Tensor, torch.Tensor]:
    """Memoized per-step `(step_cmd_switches [N], ep_cum_cmd_switches [N])` tracker."""
    act = torch.nan_to_num(env.action_manager.action, nan=0.0, posinf=5.0, neginf=-5.0)
    prev_a = torch.nan_to_num(env.action_manager.prev_action, nan=0.0, posinf=5.0, neginf=-5.0)
    buf = env.episode_length_buf.to(torch.long)

    st = getattr(env, _CMD_ACCUM_ATTR, None)
    if st is None or st["ep_count"].shape[0] != env.num_envs:
        st = {
            "ep_count": torch.zeros(env.num_envs, dtype=torch.float32, device=env.device),
            "last_buf": torch.full((env.num_envs,), -1, dtype=torch.long, device=env.device),
            "last_step_switches": torch.zeros(env.num_envs, dtype=torch.float32, device=env.device),
        }
        setattr(env, _CMD_ACCUM_ATTR, st)

    if torch.equal(buf, st["last_buf"]):
        return st["last_step_switches"], st["ep_count"]

    reset = (buf <= 1) | (buf < st["last_buf"])
    if bool(reset.any()):
        st["ep_count"][reset] = 0.0

    # Smooth differentiable count of motors issuing a new command change (|Δa| > deadband)
    delta_abs = (act - prev_a).abs()
    soft_switches = torch.sigmoid((delta_abs - float(cmd_deadband)) / 0.015).sum(dim=1)
    step_switches = torch.where(buf > 1, soft_switches, torch.zeros_like(soft_switches))

    st["ep_count"] = st["ep_count"] + step_switches
    st["last_buf"] = buf.detach().clone()
    st["last_step_switches"] = step_switches
    return st["last_step_switches"], st["ep_count"]


def rc2027_motor_command_count_penalty(
    env: "ManagerBasedRlEnv",
    cmd_deadband: float = 0.045,
) -> torch.Tensor:
    """Mild per-step penalty on number of motors issuing changed commands this step (relaxed on discrete stepstones)."""
    step_switches, _ = _step_motor_command_counter(env, cmd_deadband=cmd_deadband)
    coords = _env_patch_coords(env)
    cache: _RC2027StrictCache = coords["cache"]  # type: ignore[assignment]
    col: torch.Tensor = coords["col"]  # type: ignore[assignment]
    scale = torch.where(col == cache.col_stepstones, torch.full_like(step_switches, 0.10), torch.ones_like(step_switches))
    return torch.nan_to_num(scale * step_switches, nan=0.0, posinf=16.0, neginf=0.0)


def _per_env_goal_distance(
    env: "ManagerBasedRlEnv",
    default_distance: float = 4.90,
) -> torch.Tensor:
    """Return per-env finish distance (dynamically extended for doubled/variable stepstones)."""
    cache = _get_strict_cache(env)
    terrain = getattr(env.scene, "terrain", None)
    row = terrain.terrain_levels.to(torch.long).clamp(0, cache.num_rows - 1)
    col = terrain.terrain_types.to(torch.long).clamp(0, cache.num_cols - 1)
    default_t = torch.full((env.num_envs,), float(default_distance), dtype=torch.float32, device=env.device)
    return torch.where(col == cache.col_stepstones, cache.row_stepstone_goal_x[row], default_t)


def rc2027_reached_goal(
    env: "ManagerBasedRlEnv",
    distance: float = 4.90,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """Per-track goal reached check supporting doubled/length-randomized stepstones."""
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    x_rel = torch.nan_to_num(asset.data.root_link_pos_w[:, 0] - env.scene.env_origins[:, 0], nan=0.0)
    tgt_dist = _per_env_goal_distance(env, default_distance=distance)
    return x_rel > tgt_dist


def rc2027_time_out_penalty(
    env: "ManagerBasedRlEnv",
    distance: float = 4.90,
    scale: float = -8.0,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """Scaled time-out penalty normalized by per-track goal distance."""
    from mjlab.envs import mdp as envs_mdp

    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    timed_out = envs_mdp.time_out(env).float()
    x_rel = torch.nan_to_num(asset.data.root_link_pos_w[:, 0] - env.scene.env_origins[:, 0], nan=0.0)
    tgt_dist = _per_env_goal_distance(env, default_distance=distance).clamp(min=1e-4)
    frac = torch.clamp(x_rel / tgt_dist, 0.0, 1.0)
    return timed_out * float(scale) * (1.0 - frac)


def rc2027_goal_reached_metric(
    env: "ManagerBasedRlEnv",
    distance: float = 4.90,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """Per-track goal reached metric for logging."""
    return rc2027_reached_goal(env, distance=distance, asset_cfg=asset_cfg).float()


def _cmd_axial_motion_gate(cmd: torch.Tensor, vel_b: torch.Tensor) -> torch.Tensor:
    """Zero out auxiliary standing/lateral/yaw rewards when an axial command (`|cmd_x|>=0.12` or `|cmd_y|>=0.12`) is refused."""
    ones = torch.ones_like(cmd[:, 0])
    aligned_x = cmd[:, 0].sign() * vel_b[:, 0]
    gate_x = torch.clamp(aligned_x / (cmd[:, 0].abs() * 0.65).clamp(min=0.08), min=0.0, max=1.0)
    aligned_y = cmd[:, 1].sign() * vel_b[:, 1]
    gate_y = torch.clamp(aligned_y / (cmd[:, 1].abs() * 0.60).clamp(min=0.06), min=0.05, max=1.0)
    return torch.where(cmd[:, 0].abs() >= 0.12, gate_x, torch.where(cmd[:, 1].abs() >= 0.12, gate_y, ones))


def rc2027_cmd_velocity_tracking(
    env: "ManagerBasedRlEnv",
    std: float = 0.12,
    command_name: str = "twist",
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """Strict-gated multi-axis positive velocity tracking with multiplicative motion gate (zero obstacle-parking exploit)."""
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    cmd = env.command_manager.get_command(command_name)
    vel_b = torch.nan_to_num(asset.data.root_link_lin_vel_b[:, :2], nan=0.0, posinf=3.0, neginf=-3.0)
    wz_b = torch.nan_to_num(asset.data.root_link_ang_vel_b[:, 2], nan=0.0, posinf=3.0, neginf=-3.0)

    err_x = (cmd[:, 0] - vel_b[:, 0]).abs()
    err_y = (cmd[:, 1] - vel_b[:, 1]).abs()
    err_w = (cmd[:, 2] - wz_b).abs()

    inv_var = 1.0 / max(std * std, 1e-4)
    rx = 0.50 * torch.exp(-err_x.square() * inv_var) + 0.50 * torch.exp(-err_x / 0.36)
    ry = 0.50 * torch.exp(-err_y.square() * inv_var) + 0.50 * torch.exp(-err_y / 0.28)
    rw = 0.50 * torch.exp(-err_w.square() / (0.20 * 0.20)) + 0.50 * torch.exp(-err_w / 0.60)
    m_gate = _cmd_axial_motion_gate(cmd, vel_b)
    pos_track = 0.54 * rx + m_gate * (0.26 * ry + 0.20 * rw)

    leak_stop = ((cmd[:, 0] <= 0.05) & (vel_b[:, 0] > 0.04)).float() * torch.clamp(vel_b[:, 0] - 0.04, min=0.0, max=0.60)
    leak_rev = ((cmd[:, 0] <= -0.10) & (vel_b[:, 0] > -0.03)).float() * torch.clamp(vel_b[:, 0] - cmd[:, 0], min=0.0, max=0.60)
    lat_stall = ((cmd[:, 1].abs() >= 0.12) & (cmd[:, 0].abs() < 0.08) & ((cmd[:, 1].sign() * vel_b[:, 1]) < 0.05)).float() * 0.28
    raw_track = torch.clamp(pos_track - 1.15 * leak_stop - 0.85 * leak_rev - lat_stall, min=-0.35, max=1.0)

    coords = _env_patch_coords(env)
    cache: _RC2027StrictCache = coords["cache"]  # type: ignore[assignment]
    col: torch.Tensor = coords["col"]  # type: ignore[assignment]
    upright = torch.clamp(-asset.data.projected_gravity_b[:, 2], 0.0, 0.85) / 0.85
    reward_gate, _ = compute_strict_support_mask(env)
    mult = torch.ones_like(reward_gate)
    mult = torch.where(col == cache.col_stepstones, torch.full_like(mult, 1.35), mult)
    mult = torch.where(col == cache.col_tires, torch.full_like(mult, 1.20), mult)
    return torch.nan_to_num(raw_track * upright * reward_gate * mult, nan=0.0, posinf=2.0, neginf=-1.0)


def rc2027_cmd_gated_track_y(
    env: "ManagerBasedRlEnv",
    std: float = 0.18,
    command_name: str = "twist",
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """Motion-gated lateral velocity tracking so forward obstacle parkers earn 0 standing credit."""
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    cmd = env.command_manager.get_command(command_name)
    vel_b = torch.nan_to_num(asset.data.root_link_lin_vel_b[:, :2], nan=0.0)
    err_y = (cmd[:, 1] - vel_b[:, 1]).abs()
    rew = 0.55 * torch.exp(-err_y.square() / max(std * std, 1e-4)) + 0.45 * torch.exp(-err_y / 0.30)
    upright = torch.clamp(-asset.data.projected_gravity_b[:, 2], 0.0, 0.85) / 0.85
    reward_gate, _ = compute_strict_support_mask(env)
    return torch.nan_to_num(rew * _cmd_axial_motion_gate(cmd, vel_b) * upright * reward_gate, nan=0.0, posinf=1.0, neginf=0.0)


def rc2027_cmd_gated_track_wz(
    env: "ManagerBasedRlEnv",
    std: float = 0.22,
    command_name: str = "twist",
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """Motion-gated yaw velocity tracking so forward obstacle parkers earn 0 standing credit."""
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    cmd = env.command_manager.get_command(command_name)
    vel_b = torch.nan_to_num(asset.data.root_link_lin_vel_b[:, :2], nan=0.0)
    wz_b = torch.nan_to_num(asset.data.root_link_ang_vel_b[:, 2], nan=0.0)
    err_w = (cmd[:, 2] - wz_b).abs()
    rew = 0.55 * torch.exp(-err_w.square() / max(std * std, 1e-4)) + 0.45 * torch.exp(-err_w / 0.55)
    upright = torch.clamp(-asset.data.projected_gravity_b[:, 2], 0.0, 0.85) / 0.85
    reward_gate, _ = compute_strict_support_mask(env)
    return torch.nan_to_num(rew * _cmd_axial_motion_gate(cmd, vel_b) * upright * reward_gate, nan=0.0, posinf=1.0, neginf=0.0)


def rc2027_cmd_stall_penalty(
    env: "ManagerBasedRlEnv",
    command_name: str = "twist",
    idle_steps: int = 45,
    min_gain: float = 0.07,
    scale: float = -3.2,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """Penalize parking in front of gantry/bridge/stepstones ONLY when forward command `cmd_vx >= 0.15` is active."""
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    cmd = env.command_manager.get_command(command_name)
    x_rel = torch.nan_to_num(asset.data.root_link_pos_w[:, 0] - env.scene.env_origins[:, 0], nan=0.0)
    buf = env.episode_length_buf.to(torch.long)

    attr = "_rc2027_cmd_stall_state"
    st = getattr(env, attr, None)
    if st is None or st["best_x"].shape[0] != env.num_envs:
        st = {
            "best_x": x_rel.detach().clone(),
            "stall_steps": torch.zeros(env.num_envs, dtype=torch.long, device=env.device),
            "last_buf": torch.full((env.num_envs,), -1, dtype=torch.long, device=env.device),
        }
        setattr(env, attr, st)

    if not torch.equal(buf, st["last_buf"]):
        reset_mask = (buf <= 1) | (buf < st["last_buf"]) | (cmd[:, 0] < 0.15)
        if bool(reset_mask.any()):
            st["best_x"][reset_mask] = x_rel[reset_mask]
            st["stall_steps"][reset_mask] = 0
        fwd_active = ~reset_mask
        progressed = fwd_active & ((x_rel - st["best_x"]) >= float(min_gain))
        if bool(progressed.any()):
            st["best_x"][progressed] = x_rel[progressed]
            st["stall_steps"][progressed] = 0
        stalled_inc = fwd_active & (~progressed)
        if bool(stalled_inc.any()):
            st["stall_steps"][stalled_inc] += 1
        st["last_buf"] = buf.detach().clone()

    is_stalled = (cmd[:, 0] >= 0.15) & (st["stall_steps"] >= int(idle_steps))
    return is_stalled.float() * float(scale)


def rc2027_cmd_timeout_penalty(
    env: "ManagerBasedRlEnv",
    command_name: str = "twist",
    distance: float = 4.90,
    scale: float = -14.0,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """Timeout penalty ONLY for forward-commanded episodes (`cmd_vx >= 0.15`) that failed to reach finish."""
    from mjlab.envs import mdp as envs_mdp

    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    cmd = env.command_manager.get_command(command_name)
    timed_out = envs_mdp.time_out(env).float() * (cmd[:, 0] >= 0.15).float()
    x_rel = torch.nan_to_num(asset.data.root_link_pos_w[:, 0] - env.scene.env_origins[:, 0], nan=0.0)
    tgt_dist = _per_env_goal_distance(env, default_distance=distance).clamp(min=1e-4)
    frac = torch.clamp(x_rel / tgt_dist, 0.0, 1.0)
    return timed_out * float(scale) * (1.0 - frac)


def rc2027_cmd_directed_progress(
    env: "ManagerBasedRlEnv",
    command_name: str = "twist",
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """Command-aligned velocity progress: rewards forward progress ONLY when cmd_vx > 0.06, and reverse when cmd_vx < -0.06."""
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    asset: Entity = env.scene[asset_cfg.name]
    cmd = env.command_manager.get_command(command_name)
    vel_b = torch.nan_to_num(asset.data.root_link_lin_vel_b[:, :2], nan=0.0)
    cmd_xy = cmd[:, :2]
    cmd_norm = torch.norm(cmd_xy, dim=1)
    dir_xy = cmd_xy / cmd_norm.clamp(min=1e-4).unsqueeze(1)
    proj_v = (vel_b * dir_xy).sum(dim=1)
    active = (cmd_norm > 0.06).float()
    ratio = torch.clamp(proj_v / cmd_norm.clamp(min=0.12), min=-0.5, max=1.10)
    upright = torch.clamp(-asset.data.projected_gravity_b[:, 2], 0.0, 0.85) / 0.85
    reward_gate, _ = compute_strict_support_mask(env)
    coords = _env_patch_coords(env)
    cache: _RC2027StrictCache = coords["cache"]  # type: ignore[assignment]
    col: torch.Tensor = coords["col"]  # type: ignore[assignment]
    mult = torch.ones_like(reward_gate)
    mult = torch.where(col == cache.col_stepstones, torch.full_like(mult, 1.85), mult)
    mult = torch.where(col == cache.col_tires, torch.full_like(mult, 1.45), mult)
    return torch.nan_to_num(ratio * active * upright * reward_gate * mult, nan=0.0, posinf=0.0, neginf=0.0)


def rc2027_parsimonious_goal_bonus(
    env: "ManagerBasedRlEnv",
    distance: float = 4.90,
    cmd_deadband: float = 0.045,
    ref_cmd_count: float = 1800.0,
    asset_cfg: SceneEntityCfg | None = None,
) -> torch.Tensor:
    """Terminal goal bonus rewarding fewer total motor command updates across the episode (not faster arrival)."""
    if asset_cfg is None:
        asset_cfg = SceneEntityCfg("robot")
    reached = rc2027_reached_goal(env, distance=distance, asset_cfg=asset_cfg).float()

    _, ep_cmd_count = _step_motor_command_counter(env, cmd_deadband=cmd_deadband)
    parsimony = torch.exp(-ep_cmd_count / max(float(ref_cmd_count), 100.0))
    out = reached * (0.70 + 1.10 * parsimony)
    return torch.nan_to_num(out, nan=0.0, posinf=2.0, neginf=0.0)


__all__ = [
    "_env_patch_coords",
    "reset_strict_cache",
    "compute_strict_support_mask",
    "strict_off_board_or_stone_death",
    "strict_gated_forward_progress",
    "strict_gated_velocity_tracking",
    "rc2027_cmd_velocity_tracking",
    "rc2027_cmd_gated_track_y",
    "rc2027_cmd_gated_track_wz",
    "rc2027_cmd_stall_penalty",
    "rc2027_cmd_timeout_penalty",
    "rc2027_cmd_directed_progress",
    "rc2027_track_corridor_guidance_reward",
    "strict_bridge_and_stone_precision_reward",
    "rc2027_adaptive_leg_lift_reward",
    "rc2027_adaptive_cadence_reward",
    "rc2027_gantry_crouch_reward",
    "rc2027_gantry_inward_fold_reward",
    "rc2027_gantry_inward_crouch_reset_assist",
    "rc2027_all_body_collision_penalty",
    "rc2027_torque_smoothness_penalty",
    "rc2027_peak_torque_penalty",
    "rc2027_action_smoothness_penalty",
    "rc2027_high_speed_impact_penalty",
    "rc2027_excessive_foot_motion_penalty",
    "rc2027_soft_gantry_and_body_ground_penalty",
    "rc2027_motor_command_count_penalty",
    "rc2027_reached_goal",
    "rc2027_time_out_penalty",
    "rc2027_goal_reached_metric",
    "rc2027_parsimonious_goal_bonus",
    "rc2027_high_com_balance_reward",
    "rc2027_posture_tilt_and_low_com_penalty",
    "rc2027_base_too_low",
    "rc2027_base_ground_contact_filtered",
    "rc2027_analytical_stone_touch_reward",
    "rc2027_strict_reward_gate_metric",
    "rc2027_lac_terrain_levels",
]
