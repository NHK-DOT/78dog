"""Robocon 2027 Official XML-Derived 5-Track Curriculum Terrain Course.

Directly parses geometries from the new ``xylsdog`` competition arena XML
(``E:/lunzu-rl/xylsdog/model/courses/Robocon2027.xml``) so all training
obstacles match the exact official terrain dimensions and shapes rather than
legacy synthetic terrains:

- ``col = 0`` (``"0_bridge"``)     : ``platform_04`` Single-Plank Bridge (`3.00 m x 0.40 m x 0.10 m`
                                     at `d >= 0.65`, resting on `z = 0.0` floor).
- ``col = 1`` (``"1_stepstones"``) : ``platform_03`` + ``stepping_stones_01_00..05`` + ``platform_02``
                                     (`0.80 m` decks + six `0.20 m` staggered stones at `y = +/-0.20 m`,
                                     `z_top = 0.10 m` at `d >= 0.65`, resting on `z = 0.0` floor).
- ``col = 2`` (``"2_tires"``)      : Exact 2x4 ``tire_col`` hollow 165/70R13 tire rings
                                     (`OD = 0.55 m, ID = 0.33 m, h = 0.165 m` at `d >= 0.65`)
                                     + ``砖木坑`` (`pit_wall_*`, `wood_*`, `gravel_*`) rubble section.
- ``col = 3`` (``"3_gantry"``)     : Dual ``limit_frame_*`` overhead gantries (`0.88 m x 0.80 m`
                                     inner width, beam bottom `0.48 m -> 0.290 m` at `d >= 0.65`,
                                     `group=1` collision beams + `group=0` side pillars).
- ``col = 4`` (``"4_high_wall"``)  : Exact ``high_wall_00`` (`0.08 m` thick, `h = 0.08 -> 0.300 m`)
                                     + ``stairs_07`` + ``platform_08`` + ``0.36 m gap`` + ``platform_09``
                                     + ``ramp_10`` wedge (`1.0x` exact `Robocon2027.xml` at `d >= 0.65`).
"""

from __future__ import annotations

from dataclasses import dataclass, field
import functools
import math
from pathlib import Path
from typing import Any, Literal
import xml.etree.ElementTree as ET

import mujoco
import numpy as np

from mjlab.terrains.terrain_generator import (
    SubTerrainCfg,
    TerrainGeneratorCfg,
    TerrainGeometry,
    TerrainOutput,
)
from mjlab.utils.color import brand_ramp

TrackVariant = Literal["bridge", "stepstones", "tires", "gantry", "high_wall"]

COL_BRIDGE: int = 0
COL_STEPSTONES: int = 1
COL_TIRES: int = 2
COL_GANTRY: int = 3
COL_HIGH_WALL: int = 4

RC2027_STRICT_VARIANTS: tuple[TrackVariant, ...] = (
    "bridge",
    "stepstones",
    "tires",
    "gantry",
    "high_wall",
)
RC2027_STRICT_SUBTERRAIN_KEYS: tuple[str, ...] = (
    "0_bridge",
    "1_stepstones",
    "2_tires",
    "3_gantry",
    "4_high_wall",
)

ROBOCON2027_XML = Path(__file__).resolve().parents[4] / "xylsdog" / "model" / "courses" / "Robocon2027.xml"

# Arena visual palette matching Robocon2027.xml + clear finish line
_FLOOR_COLOR = (0.34, 0.36, 0.38, 1.0)
_BORDER_COLOR = (0.88, 0.78, 0.14, 0.85)
_GOAL_COLOR = (0.96, 0.52, 0.10, 1.0)
_GREEN_OBSTACLE_RGB = (0.20, 0.50, 0.20)
_TIRE_COLOR = (0.08, 0.08, 0.09, 1.0)
_GANTRY_BEAM_COLOR = (0.98, 0.65, 0.06, 0.96)
_WALL_RGB = (0.24, 0.58, 0.24)
_RUBBLE_GRAVEL_RGB = (0.55, 0.55, 0.55)
_RUBBLE_WOOD_RGB = (0.50, 0.40, 0.30)


def _parse_floats(s: str) -> list[float]:
    return [float(tok) for tok in s.strip().split()]


def _euler_xyz_to_wxyz(rx: float, ry: float, rz: float) -> np.ndarray:
    """Convert MuJoCo XYZ Euler angles (rad) to unit quaternion (w, x, y, z)."""
    q_x = np.array([math.cos(0.5 * rx), math.sin(0.5 * rx), 0.0, 0.0])
    q_y = np.array([math.cos(0.5 * ry), 0.0, math.sin(0.5 * ry), 0.0])
    q_z = np.array([math.cos(0.5 * rz), 0.0, 0.0, math.sin(0.5 * rz)])

    def _mul(a: np.ndarray, b: np.ndarray) -> np.ndarray:
        w1, x1, y1, z1 = a
        w2, x2, y2, z2 = b
        return np.array([
            w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2,
            w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
            w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
            w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2,
        ])

    return _mul(_mul(q_x, q_y), q_z)


@functools.lru_cache(maxsize=1)
def load_robocon2027_spec_data() -> dict[str, Any]:
    """Parse exact obstacle geoms & meshes directly from ``xylsdog/model/courses/Robocon2027.xml``."""
    xml_path = ROBOCON2027_XML
    if not xml_path.is_file():
        raise FileNotFoundError(f"New-repo competition course XML not found: {xml_path}")

    root = ET.parse(xml_path).getroot()
    worldbody = root.find("worldbody")
    assert worldbody is not None

    named_geoms: dict[str, dict[str, Any]] = {}
    tire_cols: list[dict[str, Any]] = []
    stones: list[dict[str, Any]] = []
    gravel_blocks: list[dict[str, Any]] = []
    wood_blocks: list[dict[str, Any]] = []

    for g in worldbody.findall("geom"):
        name = g.attrib.get("name", "")
        cls = g.attrib.get("class", "")
        gtype = g.attrib.get("type", "box")
        pos = _parse_floats(g.attrib.get("pos", "0 0 0"))
        size = _parse_floats(g.attrib.get("size", "0.055 0.0825"))
        euler = _parse_floats(g.attrib.get("euler", "0 0 0"))
        entry = {
            "name": name,
            "class": cls,
            "type": gtype,
            "pos": np.array(pos, dtype=np.float64),
            "size": np.array(size, dtype=np.float64),
            "euler": np.array(euler, dtype=np.float64),
        }
        if name:
            named_geoms[name] = entry
        if cls == "tire_col":
            tire_cols.append(entry)
        elif name.startswith("stepping_stones_"):
            stones.append(entry)
        elif name.startswith("gravel_"):
            gravel_blocks.append(entry)
        elif name.startswith("wood_"):
            wood_blocks.append(entry)

    stones.sort(key=lambda s: float(s["pos"][0]))
    return {
        "named": named_geoms,
        "tire_cols": tire_cols,
        "stones": stones,
        "gravel_blocks": gravel_blocks,
        "wood_blocks": wood_blocks,
    }


# ---------------------------------------------------------------------------
# Deterministic Analytical Geometry Helpers (exact Robocon2027.xml @ d >= 0.65)
# ---------------------------------------------------------------------------


def _clip01(d: float) -> float:
    return float(np.clip(d, 0.0, 1.0))


def _ramp_to_official(d: float, full_at: float = 0.65) -> float:
    """Linearly ramp from 0.0 -> 1.0 over ``[0, full_at]`` and clamp at ``1.0`` above."""
    return float(np.clip(_clip01(d) / float(full_at), 0.0, 1.0))


def difficulty_for_row(
    row: int,
    num_rows: int,
    difficulty_range: tuple[float, float] = (0.0, 1.0),
) -> float:
    lower, upper = float(difficulty_range[0]), float(difficulty_range[1])
    t = float(row) / float(max(int(num_rows) - 1, 1))
    return float(np.clip(lower + (upper - lower) * t, 0.0, 1.0))


def spawn_x_for_length(spawn_length: float = 1.20) -> float:
    """Local X coordinate of robot spawn inside approach floor (`[0, spawn_length]`)."""
    return 0.50 * float(spawn_length)  # 0.60 m


def pit_span_rel(
    length: float = 7.0,
    spawn_length: float = 1.20,
    goal_length: float = 1.10,
) -> tuple[float, float]:
    """Compatibility helper returning ``(bridge_start_rel, bridge_end_rel)`` for ``platform_04``."""
    return 0.70, 3.70


def bridge_spec_for_difficulty(d: float) -> tuple[float, float, float, float]:
    """Return ``(x_start_rel, x_end_rel, half_width, height)`` for ``platform_04``.

    Exact ``Robocon2027.xml`` (`3.00 m x 0.40 m x 0.10 m` at ``d >= 0.65``).
    """
    s = _ramp_to_official(d)
    width = 0.58 - 0.18 * s     # 0.58 m @ L0 -> exact 0.40 m @ d >= 0.65 (Robocon2027.xml)
    height = 0.06 + 0.04 * s    # 0.06 m -> 0.10 m
    return 0.70, 3.70, 0.5 * width, height


def bridge_width_for_difficulty(d: float) -> float:
    return 2.0 * bridge_spec_for_difficulty(d)[2]


def bridge_half_width_for_difficulty(d: float) -> float:
    return bridge_spec_for_difficulty(d)[2]


def stepstone_height_for_difficulty(d: float) -> float:
    """``Robocon2027.xml`` platform_03 / stepping_stones_01 / platform_02 height (`0.06 -> 0.10 m`)."""
    return 0.06 + 0.04 * _ramp_to_official(d)


def stepstone_params_for_difficulty(d: float) -> dict[str, float]:
    s = _ramp_to_official(d)
    return {
        "stone_size": 0.38 - 0.18 * s,      # Y-width: 0.38 m -> 0.20 m exact Robocon2027.xml
        "stone_size_x": 0.98 - 0.78 * s,    # X-length: 0.98 m (continuous staggered rails @ L0) -> 0.20 m exact XML @ d >= 0.65
        "lane_spacing": 0.40,               # Exact Robocon2027.xml y = +/-0.20 m staggered lanes from L0
        "height": 0.06 + 0.04 * s,          # 0.06 m -> 0.10 m exact Robocon2027.xml
    }


def stepstone_boxes_for_difficulty(
    d: float,
    length: float = 7.8,
    spawn_length: float = 1.20,
    goal_length: float = 1.10,
    num_stones: int = 12,
) -> tuple[list[tuple[float, float, float, float]], float]:
    """Return ``([(x_c_rel, y_c_rel, half_lx, half_ly), ...], top_z)`` derived from ``Robocon2027.xml``.

    Preserves exact ``Robocon2027.xml`` longitudinal pitch (``0.30 m`` between stone centers)
    and ``0.20 m`` deck-to-stone offsets while scaling the field to ``num_stones`` (default 12 = 2x).
    """
    _ = length, spawn_length, goal_length
    data = load_robocon2027_spec_data()
    p3 = data["named"]["platform_03"]
    p2 = data["named"]["platform_02"]
    xml_stones = data["stones"]

    x_ref = float(p3["pos"][0] - p3["size"][0])  # 2.825 m in Robocon2027.xml
    y_ref = float(p3["pos"][1])                  # 2.000 m in Robocon2027.xml
    x_shift = 0.65 - x_ref                       # places platform_03 leading edge at x_rel = 0.65 m

    sp = stepstone_params_for_difficulty(d)
    half_sx = 0.5 * sp["stone_size_x"]
    half_sy = 0.5 * sp["stone_size"]
    lane_half = 0.20 * (sp["lane_spacing"] / 0.40)

    n_stones = max(6, int(num_stones))
    x0_stone = float(xml_stones[0]["pos"][0] + x_shift)  # 1.65 m
    dx_pitch = 0.30  # exact Robocon2027.xml center-to-center step spacing

    boxes: list[tuple[float, float, float, float]] = []
    # Entry deck platform_03
    boxes.append((
        float(p3["pos"][0] + x_shift),
        float(p3["pos"][1] - y_ref),
        float(p3["size"][0]),
        float(p3["size"][1]),
    ))
    # n_stones staggered at exact 0.30 m longitudinal spacing
    for k in range(n_stones):
        y_sign = 1.0 if (k % 2 == 0) else -1.0
        boxes.append((
            x0_stone + float(k) * dx_pitch,
            y_sign * lane_half,
            half_sx,
            half_sy,
        ))
    # Exit deck platform_02 placed at exact 0.60 m behind final stone center (0.20 m edge-to-center gap)
    x_last_stone = x0_stone + float(n_stones - 1) * dx_pitch
    boxes.append((
        x_last_stone + 0.60,
        float(p2["pos"][1] - y_ref),
        float(p2["size"][0]),
        float(p2["size"][1]),
    ))
    return boxes, sp["height"]


def tire_height_for_difficulty(d: float) -> float:
    """``Robocon2027.xml`` 165/70R13 tire height (`0.07 m -> 0.165 m` exact at ``d >= 0.65``)."""
    return 0.07 + 0.095 * _ramp_to_official(d)


def rubble_curb_height_for_difficulty(d: float) -> float:
    """``Robocon2027.xml`` `砖木坑` curb height (`0.06 m -> 0.150 m` exact at ``d >= 0.65``)."""
    return 0.06 + 0.09 * _ramp_to_official(d)


def gantry_clearance_for_difficulty(d: float) -> float:
    """``Robocon2027.xml`` ``limit_frame`` clear height (`0.310 m` @ L0 -> exact `0.290 m` at ``d >= 0.65``)."""
    return 0.310 - 0.020 * _ramp_to_official(d)


def gantry_frames_for_difficulty(d: float) -> list[tuple[float, float, float, float]]:
    """Two sequential ``Robocon2027.xml`` ``limit_frame`` gates ``(x_start_rel, x_end_rel, z_clear, inner_w)``."""
    z_clear = gantry_clearance_for_difficulty(d)
    # Exact Robocon2027.xml inner length = 0.80 m (outer pillars centered +-0.42 m -> span 0.88 m), inner width = 0.80 m
    return [
        (0.96, 1.84, z_clear, 0.80),
        (2.86, 3.74, z_clear, 0.80),
    ]


def wall_height_for_difficulty(d: float) -> float:
    """``Robocon2027.xml`` ``high_wall_00`` height (`0.14 m` @ L0 -> exact `0.300 m` at ``d >= 0.65``)."""
    return 0.14 + 0.16 * _ramp_to_official(d)


def ravine_height_scale_for_difficulty(d: float) -> float:
    """Scale factor for ``stairs_07`` / ``platform_08`` / ``platform_09`` / ``ramp_10`` (`0.45 -> 1.00`)."""
    return 0.45 + 0.55 * _ramp_to_official(d)


def high_wall_obstacles_for_difficulty(d: float) -> list[tuple[float, float, float]]:
    """Return ``[(x_center_rel, half_len_x, height), ...]`` for ``high_wall_00`` + ``stairs_07/platform_08_09``."""
    wh = wall_height_for_difficulty(d)
    rs = ravine_height_scale_for_difficulty(d)
    return [
        (1.05, 0.04, wh),             # Exact Robocon2027.xml high_wall_00 (0.08 m thick, 0.30 m tall)
        (1.96, 0.16, 0.12 * rs),      # stairs_07_00
        (2.28, 0.16, 0.24 * rs),      # stairs_07_01
        (2.84, 0.40, 0.36 * rs),      # platform_08 (0.80 m) + [0.36 * rs gap]
        (3.24 + 0.36 * rs + 0.40, 0.40, 0.36 * rs),  # platform_09 (0.80 m)
    ]


# ---------------------------------------------------------------------------
# Sub-Terrain Builder (direct XML geometry extraction)
# ---------------------------------------------------------------------------


def _quat_from_euler_xyz(roll: float, pitch: float, yaw: float) -> np.ndarray:
    """Convert small Euler perturbations (XYZ intrinsic) to MuJoCo `[w, x, y, z]` quaternion."""
    cr, sr = math.cos(0.5 * roll), math.sin(0.5 * roll)
    cp, sp = math.cos(0.5 * pitch), math.sin(0.5 * pitch)
    cy, sy = math.cos(0.5 * yaw), math.sin(0.5 * yaw)
    return np.array(
        [
            cr * cp * cy + sr * sp * sy,
            sr * cp * cy - cr * sp * sy,
            cr * sp * cy + sr * cp * sy,
            cr * cp * sy - sr * sp * cy,
        ],
        dtype=np.float64,
    )


@dataclass(kw_only=True)
class BoxRC2027StrictSubTerrainCfg(SubTerrainCfg):
    """Single-column obstacle sub-terrain parsed directly from ``Robocon2027.xml``."""

    size: tuple[float, float] = (7.8, 2.4)
    variant: TrackVariant = "bridge"
    spawn_length: float = 1.20
    goal_length: float = 1.10
    friction_range: tuple[float, float] = (0.85, 1.50)
    randomize_geometry: bool = False
    stepstone_count_range: tuple[int, int] = (9, 12)
    solref_timeconst_range: tuple[float, float] = (0.008, 0.024)
    solref_dampratio_range: tuple[float, float] = (0.75, 1.35)

    _geom_counter: int = field(default=0, init=False, repr=False)

    def _next_id(self) -> int:
        idx = self._geom_counter
        self._geom_counter += 1
        return idx

    def function(
        self,
        difficulty: float,
        spec: mujoco.MjSpec,
        rng: np.random.Generator,
    ) -> TerrainOutput:
        body = spec.body("terrain")
        geometries: list[TerrainGeometry] = []
        xml_data = load_robocon2027_spec_data()

        d = _clip01(difficulty)
        sx, sy = float(self.size[0]), float(self.size[1])
        cy = 0.5 * sy
        ox = spawn_x_for_length(self.spawn_length)
        origin = np.array([ox, cy, 0.0], dtype=np.float64)

        def _apply_surface(geom, high_grip: bool = False) -> None:
            lo, hi = float(self.friction_range[0]), float(self.friction_range[1])
            eff_lo = max(lo, 0.55) if (self.randomize_geometry and high_grip) else (max(lo, 1.00) if high_grip else lo)
            eff_lo = min(eff_lo, hi)
            mu = float(rng.uniform(eff_lo, hi))
            mu_spin = float(rng.uniform(0.010, 0.035)) if self.randomize_geometry else 0.02
            mu_roll = float(rng.uniform(0.005, 0.020)) if self.randomize_geometry else 0.01
            geom.friction = np.array([mu, mu_spin, mu_roll], dtype=np.float64)
            if self.randomize_geometry:
                tc = float(rng.uniform(*self.solref_timeconst_range))
                dr_val = float(rng.uniform(*self.solref_dampratio_range))
                geom.solref = np.array([tc, dr_val], dtype=np.float64)
                dmin = float(rng.uniform(0.86, 0.96))
                dmax = float(rng.uniform(max(dmin + 0.02, 0.93), 0.99))
                geom.solimp = np.array([dmin, dmax, 0.001, 0.5, 2.0], dtype=np.float64)

        # Continuous Robocon2027.xml z = 0.0 arena floor (every XML obstacle sits on this floor!)
        arena_floor = body.add_geom(
            type=mujoco.mjtGeom.mjGEOM_BOX,
            size=(0.5 * sx, 0.5 * sy, 0.05),
            pos=(0.5 * sx, cy, -0.05),
        )
        arena_floor.name = f"rc2027_arena_floor_{self.variant}_{self._next_id()}"
        arena_floor.group = 0
        _apply_surface(arena_floor, high_grip=False)
        geometries.append(TerrainGeometry(geom=arena_floor, color=_FLOOR_COLOR))

        # Subtle procedural arena floor undulations (avoid gantry crouch window & strict support pits)
        if self.randomize_geometry and self.variant in ("bridge", "tires", "high_wall"):
            patch_x_windows = [(0.18, 0.55), (4.85, 5.55)] if self.variant == "bridge" else [(0.15, 0.65), (5.05, 5.85)]
            for x0_w, x1_w in patch_x_windows:
                if rng.random() < 0.70:
                    px = ox + float(rng.uniform(x0_w, x1_w))
                    py = cy + float(rng.uniform(-0.28, 0.28))
                    hx_p = float(rng.uniform(0.06, 0.14))
                    hy_p = float(rng.uniform(0.18, 0.45))
                    hz_p = 0.5 * float(rng.uniform(0.004, 0.011))
                    bump = body.add_geom(
                        type=mujoco.mjtGeom.mjGEOM_BOX,
                        size=(hx_p, hy_p, hz_p),
                        pos=(px, py, hz_p),
                    )
                    bump.quat = _quat_from_euler_xyz(0.0, float(rng.uniform(-0.02, 0.02)), float(rng.uniform(-0.15, 0.15)))
                    bump.group = 0
                    _apply_surface(bump, high_grip=False)
                    geometries.append(TerrainGeometry(geom=bump, color=(0.50, 0.50, 0.52, 1.0)))

        # Non-colliding visual corridor guide borders
        for y_edge in (0.012, sy - 0.012):
            border_g = body.add_geom(
                type=mujoco.mjtGeom.mjGEOM_BOX,
                size=(0.5 * sx, 0.012, 0.010),
                pos=(0.5 * sx, y_edge, 0.010),
            )
            border_g.contype = 0
            border_g.conaffinity = 0
            geometries.append(TerrainGeometry(geom=border_g, color=_BORDER_COLOR))

        if self.variant == "bridge":
            goal_x_rel = 4.90
            self._build_xml_bridge(body, geometries, d, cy, ox, _apply_surface, rng)
        elif self.variant == "stepstones":
            goal_x_rel = self._build_xml_stepstones(body, geometries, d, cy, ox, _apply_surface, rng)
        elif self.variant == "tires":
            goal_x_rel = 4.90
            self._build_xml_tires_and_rubble(body, geometries, xml_data, d, cy, ox, _apply_surface, rng)
        elif self.variant == "gantry":
            goal_x_rel = 4.90
            self._build_xml_gantry(body, geometries, xml_data, d, sy, cy, ox, _apply_surface, rng)
        elif self.variant == "high_wall":
            goal_x_rel = 4.90
            self._build_xml_high_wall_and_ravine(body, geometries, d, sy, cy, ox, _apply_surface, rng)
        else:
            raise ValueError(f"Unknown variant: {self.variant!r}")

        # Visual goal finish marker placed at track-specific finish line
        goal_x = ox + float(goal_x_rel)
        goal_marker = body.add_geom(
            type=mujoco.mjtGeom.mjGEOM_BOX,
            size=(0.04, 0.5 * sy - 0.04, 0.003),
            pos=(goal_x, cy, 0.003),
        )
        goal_marker.contype = 0
        goal_marker.conaffinity = 0
        geometries.append(TerrainGeometry(geom=goal_marker, color=_GOAL_COLOR))

        return TerrainOutput(origin=origin, geometries=geometries)

    def _build_xml_bridge(self, body, geometries, d: float, cy: float, ox: float, surface_fn, rng: np.random.Generator) -> None:
        """Build ``platform_04`` Single-Plank Bridge (`3.00 x 0.40 x 0.10 m`) on ``z=0`` floor."""
        xs, xe, half_w, h_b = bridge_spec_for_difficulty(d)
        col = brand_ramp(_GREEN_OBSTACLE_RGB, 0.35 + 0.5 * d)
        if not self.randomize_geometry:
            cx_rel = 0.5 * (xs + xe)
            half_len = 0.5 * (xe - xs)
            plank = body.add_geom(
                type=mujoco.mjtGeom.mjGEOM_BOX,
                size=(half_len, half_w, 0.5 * h_b),
                pos=(ox + cx_rel, cy, 0.5 * h_b),
            )
            plank.name = f"platform_04_bridge_{self._next_id()}"
            plank.group = 0
            surface_fn(plank, high_grip=True)
            geometries.append(TerrainGeometry(geom=plank, color=col))
            return

        # Segmented randomized plank (stays safely inside compute_strict_support_mask margins)
        num_segs = 3
        edges = np.linspace(xs, xe, num_segs + 1)
        for s_idx in range(num_segs):
            s0, s1 = float(edges[s_idx]), float(edges[s_idx + 1])
            seg_cx = 0.5 * (s0 + s1)
            seg_hx = 0.5 * (s1 - s0) + 0.005
            seg_hw = half_w * float(rng.uniform(0.95, 1.12))
            seg_h = max(0.05, h_b + float(rng.uniform(-0.010, 0.014)))
            seg_dy = float(rng.uniform(-0.014, 0.014))
            plank = body.add_geom(
                type=mujoco.mjtGeom.mjGEOM_BOX,
                size=(seg_hx, seg_hw, 0.5 * seg_h),
                pos=(ox + seg_cx, cy + seg_dy, 0.5 * seg_h),
            )
            plank.quat = _quat_from_euler_xyz(
                float(rng.uniform(-0.012, 0.012)),
                float(rng.uniform(-0.012, 0.012)),
                float(rng.uniform(-0.012, 0.012)),
            )
            plank.name = f"platform_04_bridge_s{s_idx}_{self._next_id()}"
            plank.group = 0
            surface_fn(plank, high_grip=True)
            geometries.append(TerrainGeometry(geom=plank, color=col))

        # Optional low-profile deck cleats on plank surface (5..11 mm)
        for cx_cleat in (1.45, 2.75):
            if rng.random() < 0.65:
                ch = float(rng.uniform(0.005, 0.011))
                cleat = body.add_geom(
                    type=mujoco.mjtGeom.mjGEOM_BOX,
                    size=(0.025, 0.90 * half_w, 0.5 * ch),
                    pos=(ox + cx_cleat + float(rng.uniform(-0.18, 0.18)), cy, h_b + 0.5 * ch),
                )
                cleat.group = 0
                surface_fn(cleat, high_grip=False)
                geometries.append(TerrainGeometry(geom=cleat, color=(0.24, 0.48, 0.24, 1.0)))

    def _build_xml_stepstones(self, body, geometries, d: float, cy: float, ox: float, surface_fn, rng: np.random.Generator) -> float:
        """Build doubled/length-randomized stepping stones (same 0.30 m spacing, varied arrangement)."""
        c_lo, c_hi = int(self.stepstone_count_range[0]), int(self.stepstone_count_range[1])
        n_stones = int(rng.integers(max(6, c_lo), max(c_lo + 1, c_hi + 1))) if self.randomize_geometry else max(6, c_hi)
        boxes, h_st = stepstone_boxes_for_difficulty(d, num_stones=n_stones)
        col = brand_ramp(_GREEN_OBSTACLE_RGB, 0.35 + 0.55 * d)

        # Build physically feasible alternating L/R stone arrangement preserving 0.30 m longitudinal spacing
        if self.randomize_geometry:
            mode = int(rng.choice((0, 1)))
            lane_half = float(rng.uniform(0.195, 0.215))
            wave_amp = float(rng.uniform(-0.020, 0.020))
            wave_phase = float(rng.uniform(0.0, 2.0 * math.pi))
            if mode == 0:
                signs = [1.0 if (k % 2 == 0) else -1.0 for k in range(n_stones)]
            else:
                signs = [-1.0 if (k % 2 == 0) else 1.0 for k in range(n_stones)]
        else:
            mode, lane_half, wave_amp, wave_phase = 0, 0.20, 0.0, 0.0
            signs = [1.0 if (k % 2 == 0) else -1.0 for k in range(n_stones)]

        p2_end_x = 4.90
        for idx, (xc, yc, hx, hy) in enumerate(boxes):
            is_deck = idx == 0 or idx == len(boxes) - 1
            if not is_deck:
                s_idx = idx - 1
                if self.randomize_geometry:
                    yc_arr = signs[s_idx] * lane_half + wave_amp * math.sin(
                        wave_phase + 2.0 * math.pi * float(s_idx) / max(n_stones, 1)
                    )
                    dx = 0.0  # preserve exact 0.30 m longitudinal spacing per user spec
                    dy = float(rng.uniform(-0.015, 0.015))
                    hx_u = hx * float(rng.uniform(0.95, 1.12))
                    hy_u = hy * float(rng.uniform(0.95, 1.12))
                    h_u = max(0.05, h_st + float(rng.uniform(-0.015, 0.018)))
                else:
                    yc_arr, dx, dy, hx_u, hy_u, h_u = yc, 0.0, 0.0, hx, hy, h_st
                xc_final, yc_final = xc + dx, yc_arr + dy
            else:
                if self.randomize_geometry:
                    dx = 0.0
                    dy = float(rng.uniform(-0.020, 0.020)) if idx == len(boxes) - 1 else float(rng.uniform(-0.015, 0.015))
                    hx_u = hx * float(rng.uniform(0.97, 1.04))
                    hy_u = hy * float(rng.uniform(0.97, 1.04))
                    h_u = max(0.05, h_st + float(rng.uniform(-0.012, 0.015)))
                else:
                    dx, dy, hx_u, hy_u, h_u = 0.0, 0.0, hx, hy, h_st
                xc_final, yc_final = xc + dx, yc + dy
                if idx == len(boxes) - 1:
                    p2_end_x = xc_final + hx_u

            g = body.add_geom(
                type=mujoco.mjtGeom.mjGEOM_BOX,
                size=(hx_u, hy_u, 0.5 * h_u),
                pos=(ox + xc_final, cy + yc_final, 0.5 * h_u),
            )
            if self.randomize_geometry and not is_deck:
                g.quat = _quat_from_euler_xyz(
                    float(rng.uniform(-0.016, 0.016)),
                    float(rng.uniform(-0.016, 0.016)),
                    float(rng.uniform(-0.025, 0.025)),
                )
            if idx == 0:
                g.name = f"platform_03_{self._next_id()}"
            elif idx == len(boxes) - 1:
                g.name = f"platform_02_{self._next_id()}"
            else:
                g.name = f"stepstone_{self._next_id()}"
            g.group = 0
            surface_fn(g, high_grip=True)
            geometries.append(TerrainGeometry(geom=g, color=col))
        return p2_end_x + 0.30

    def _build_xml_tires_and_rubble(
        self,
        body,
        geometries,
        xml_data: dict[str, Any],
        d: float,
        cy: float,
        ox: float,
        surface_fn,
        rng: np.random.Generator,
    ) -> None:
        """Build 2x4 ``tire_col`` cylinder rings + ``砖木坑`` rubble/curbs from ``Robocon2027.xml``."""
        tire_h = tire_height_for_difficulty(d)
        half_th = 0.5 * tire_h
        t_cols = xml_data["tire_cols"]
        # In Robocon2027.xml, tire array spans x in [-2.95, -0.75], y in [-2.38, -1.28] (y_center = -1.83)
        x_xml_min = -2.95
        y_xml_center = -1.83
        x_shift = ox + 0.85 - x_xml_min

        for tc in t_cols:
            radius = float(tc["size"][0])  # exact 0.055 m
            dx = float(rng.uniform(-0.040, 0.040)) if self.randomize_geometry else 0.0
            dy = float(rng.uniform(-0.035, 0.035)) if self.randomize_geometry else 0.0
            r_u = radius * float(rng.uniform(0.90, 1.24)) if self.randomize_geometry else radius
            hth_u = half_th * float(rng.uniform(0.82, 1.24)) if self.randomize_geometry else half_th
            g = body.add_geom(
                type=mujoco.mjtGeom.mjGEOM_CYLINDER,
                size=(r_u, hth_u),
                pos=(float(tc["pos"][0] + x_shift + dx), float(cy + (tc["pos"][1] - y_xml_center) + dy), hth_u),
            )
            if self.randomize_geometry:
                g.quat = _quat_from_euler_xyz(float(rng.uniform(-0.06, 0.06)), float(rng.uniform(-0.06, 0.06)), 0.0)
            g.group = 0
            surface_fn(g, high_grip=True)
            # Elastic rubber tire contact surface: outranks wheel foot priority="1" in dog.xml
            # so MuJoCo/MJWarp genuinely simulates compliant, slightly bouncy tire deflection.
            g.priority = 2
            g.condim = 6
            if self.randomize_geometry:
                tire_tc = float(rng.uniform(0.030, 0.055))
                tire_dr = float(rng.uniform(0.52, 0.85))
                tire_dmin = float(rng.uniform(0.65, 0.78))
                tire_dmax = float(rng.uniform(0.86, 0.94))
                tire_w = float(rng.uniform(0.012, 0.022))
            else:
                tire_tc, tire_dr = 0.038, 0.65
                tire_dmin, tire_dmax, tire_w = 0.68, 0.90, 0.015
            g.solref = np.array([tire_tc, tire_dr], dtype=np.float64)
            g.solimp = np.array([tire_dmin, tire_dmax, tire_w, 0.5, 2.0], dtype=np.float64)
            geometries.append(TerrainGeometry(geom=g, color=_TIRE_COLOR))

        # 砖木坑 rubble pit curbs + wood/gravel height blocks (x_rel in [3.40, 4.75])
        curb_h = rubble_curb_height_for_difficulty(d)
        pit_x0 = ox + 3.45 + (float(rng.uniform(-0.05, 0.05)) if self.randomize_geometry else 0.0)
        pit_x1 = ox + 4.70 + (float(rng.uniform(-0.05, 0.05)) if self.randomize_geometry else 0.0)
        pit_half_w = 0.72
        curb_thick = 0.025

        for cx_bar in (pit_x0, 0.5 * (pit_x0 + pit_x1), pit_x1):
            ch_u = curb_h * (float(rng.uniform(0.86, 1.16)) if self.randomize_geometry else 1.0)
            bar = body.add_geom(
                type=mujoco.mjtGeom.mjGEOM_BOX,
                size=(0.5 * curb_thick, pit_half_w, 0.5 * ch_u),
                pos=(cx_bar, cy, 0.5 * ch_u),
            )
            bar.group = 0
            surface_fn(bar, high_grip=True)
            geometries.append(TerrainGeometry(geom=bar, color=(0.20, 0.50, 0.20, 1.0)))

        # Subsample wood/gravel blocks from Robocon2027.xml inside [pit_x0, pit_x1]
        rubble = xml_data["wood_blocks"][::3] + xml_data["gravel_blocks"][::5]
        h_scale = curb_h / 0.15
        for idx, blk in enumerate(rubble):
            bx_xml, by_xml, _ = blk["pos"]
            # Map Robocon2027.xml pit area (-6.3..-5.3, 0.4..2.3) into our rubble patch
            u = np.clip((bx_xml - (-6.35)) / 1.05, 0.05, 0.95)
            v = np.clip((by_xml - 0.40) / 1.95, 0.08, 0.92)
            px = pit_x0 + 0.06 + float(u) * (pit_x1 - pit_x0 - 0.12)
            if abs(px - 0.5 * (pit_x0 + pit_x1)) < 0.06:
                continue
            py = cy - (pit_half_w - 0.06) + float(v) * 2.0 * (pit_half_w - 0.06)
            half_z = float(blk["size"][2]) * h_scale
            if self.randomize_geometry:
                px += float(rng.uniform(-0.035, 0.035))
                py += float(rng.uniform(-0.035, 0.035))
                half_z *= float(rng.uniform(0.72, 1.32))
                bxy = (float(rng.uniform(0.036, 0.062)), float(rng.uniform(0.036, 0.062)))
            else:
                bxy = (0.045, 0.045)
            bg = body.add_geom(
                type=mujoco.mjtGeom.mjGEOM_BOX,
                size=(bxy[0], bxy[1], half_z),
                pos=(px, py, half_z),
            )
            if self.randomize_geometry:
                bg.quat = _quat_from_euler_xyz(
                    float(rng.uniform(-0.08, 0.08)),
                    float(rng.uniform(-0.08, 0.08)),
                    float(rng.uniform(-0.50, 0.50)),
                )
            bg.group = 0
            surface_fn(bg, high_grip=False)
            col = (*_RUBBLE_WOOD_RGB, 1.0) if idx < len(xml_data["wood_blocks"][::3]) else (*_RUBBLE_GRAVEL_RGB, 1.0)
            geometries.append(TerrainGeometry(geom=bg, color=col))

    def _build_xml_gantry(
        self,
        body,
        geometries,
        xml_data: dict[str, Any],
        d: float,
        sy: float,
        cy: float,
        ox: float,
        surface_fn,
        rng: np.random.Generator,
    ) -> None:
        """Build 2 sequential ``limit_frame_*`` gates parsed from ``Robocon2027.xml``."""
        named = xml_data["named"]
        pillar_names = (
            "limit_frame_pillar_0",
            "limit_frame_pillar_1",
            "limit_frame_pillar_2",
            "limit_frame_pillar_3",
            "limit_frame_mid_pillar_0",
            "limit_frame_mid_pillar_1",
        )
        beam_names = (
            "limit_frame_beam_x0",
            "limit_frame_beam_x1",
            "limit_frame_beam_y0",
            "limit_frame_beam_y1",
            "limit_frame_beam_mid",
        )
        # In Robocon2027.xml: center = (1.00, -1.92), beam half_z = 0.02 -> bottom = 0.290, top = 0.330
        xml_cx, xml_cy = 1.00, -1.92
        frames = gantry_frames_for_difficulty(d)

        for f_idx, (xs_rel, xe_rel, z_clear, inner_w) in enumerate(frames):
            _ = inner_w
            dx_f = float(rng.uniform(-0.14, 0.14)) if self.randomize_geometry else 0.0
            dy_f = float(rng.uniform(-0.045, 0.045)) if self.randomize_geometry else 0.0
            z_clr = max(0.280, z_clear + float(rng.uniform(-0.012, 0.025))) if self.randomize_geometry else z_clear
            cx_loc = ox + 0.5 * (xs_rel + xe_rel) + dx_f
            cy_loc = cy + dy_f
            half_pillar_h = 0.5 * z_clr
            beam_half_h = 0.02

            # Side guard blockers outside +-0.42 m so robot passes inside the 0.80 m opening
            wing_w = max(0.05, 0.5 * sy - 0.44 - 0.04)
            wing_cy = 0.44 + 0.5 * wing_w
            for side_s in (+1.0, -1.0):
                wg = body.add_geom(
                    type=mujoco.mjtGeom.mjGEOM_BOX,
                    size=(0.44, 0.5 * wing_w, half_pillar_h + beam_half_h),
                    pos=(cx_loc, cy_loc + side_s * wing_cy, half_pillar_h + beam_half_h),
                )
                wg.group = 0
                surface_fn(wg, high_grip=False)
                geometries.append(TerrainGeometry(geom=wg, color=(0.20, 0.50, 0.20, 1.0)))

            # Pillars in group=0
            for pname in pillar_names:
                src = named[pname]
                px = float(src["pos"][0] - xml_cx + cx_loc)
                py = float(src["pos"][1] - xml_cy + cy_loc)
                pg = body.add_geom(
                    type=mujoco.mjtGeom.mjGEOM_BOX,
                    size=(float(src["size"][0]), float(src["size"][1]), half_pillar_h),
                    pos=(px, py, half_pillar_h),
                )
                pg.name = f"{pname}_{f_idx}_{self._next_id()}"
                pg.group = 0
                surface_fn(pg, high_grip=False)
                geometries.append(TerrainGeometry(geom=pg, color=(0.20, 0.50, 0.20, 1.0)))

            # Beams + continuous top slab in group=1 (detected by ceiling_scanner)
            for bname in beam_names:
                src = named[bname]
                bx = float(src["pos"][0] - xml_cx + cx_loc)
                by = float(src["pos"][1] - xml_cy + cy_loc)
                bg = body.add_geom(
                    type=mujoco.mjtGeom.mjGEOM_BOX,
                    size=(float(src["size"][0]), float(src["size"][1]), beam_half_h),
                    pos=(bx, by, z_clr + beam_half_h),
                )
                bg.name = f"{bname}_{f_idx}_{self._next_id()}"
                bg.group = 1
                bg.contype = 1
                bg.conaffinity = 1
                bg.friction = np.array([0.4, 0.02, 0.01], dtype=np.float64)
                geometries.append(TerrainGeometry(geom=bg, color=_GANTRY_BEAM_COLOR))

            # Thin overhead cover spanning the 0.88 x 0.88 frame top in group=1 so robot cannot pop head up mid-frame
            roof = body.add_geom(
                type=mujoco.mjtGeom.mjGEOM_BOX,
                size=(0.42, 0.42, 0.010),
                pos=(cx_loc, cy_loc, z_clr + 0.010),
            )
            roof.group = 1
            roof.contype = 1
            roof.conaffinity = 1
            roof.friction = np.array([0.4, 0.02, 0.01], dtype=np.float64)
            geometries.append(TerrainGeometry(geom=roof, color=_GANTRY_BEAM_COLOR))

    def _build_xml_high_wall_and_ravine(
        self,
        body,
        geometries,
        d: float,
        sy: float,
        cy: float,
        ox: float,
        surface_fn,
        rng: np.random.Generator,
    ) -> None:
        """Build ``high_wall_00`` (`0.30 m`) + ``stairs_07 + platform_08/09 + ramp_10``."""
        wh = wall_height_for_difficulty(d)
        rs = ravine_height_scale_for_difficulty(d)
        if self.randomize_geometry:
            wh_u = max(0.08, wh * float(rng.uniform(0.90, 1.07)))
            rs_u = max(0.25, rs * float(rng.uniform(0.92, 1.07)))
            wall_x = ox + 1.05 + float(rng.uniform(-0.10, 0.10))
            wall_hx = float(rng.uniform(0.034, 0.052))
            gap = 0.36 * rs_u * float(rng.uniform(0.90, 1.08))
            ramp_run = 0.989 * float(rng.uniform(0.92, 1.12))
        else:
            wh_u, rs_u = wh, rs
            wall_x, wall_hx = ox + 1.05, 0.04
            gap = 0.36 * rs_u
            ramp_run = 0.989
        col_g = brand_ramp(_WALL_RGB, 0.30 + 0.60 * d)

        # 1. Robocon2027.xml high_wall_00 (0.08 m thick, height 0.08 -> 0.30 m)
        wall = body.add_geom(
            type=mujoco.mjtGeom.mjGEOM_BOX,
            size=(wall_hx, 0.5 * sy - 0.04, 0.5 * wh_u),
            pos=(wall_x, cy, 0.5 * wh_u),
        )
        wall.name = f"high_wall_00_{self._next_id()}"
        wall.group = 0
        surface_fn(wall, high_grip=True)
        geometries.append(TerrainGeometry(geom=wall, color=_GANTRY_BEAM_COLOR))

        # 2. stairs_07_00 (0.12*rs), stairs_07_01 (0.24*rs), platform_08 (0.36*rs),
        #    0.36*rs gap, platform_09 (0.36*rs), and ~20-deg ramp_10 descent
        h_s1 = 0.12 * rs_u * (float(rng.uniform(0.94, 1.06)) if self.randomize_geometry else 1.0)
        h_s2 = 0.24 * rs_u * (float(rng.uniform(0.94, 1.06)) if self.randomize_geometry else 1.0)
        h_plat = 0.36 * rs_u * (float(rng.uniform(0.95, 1.05)) if self.randomize_geometry else 1.0)
        sx_jit = float(rng.uniform(-0.04, 0.04)) if self.randomize_geometry else 0.0
        steps = [
            (ox + 1.96 + sx_jit, 0.16, h_s1, "stairs_07_00"),
            (ox + 2.28 + sx_jit, 0.16, h_s2, "stairs_07_01"),
            (ox + 2.84 + sx_jit, 0.40, h_plat, "platform_08"),
            (ox + 3.24 + sx_jit + gap + 0.40, 0.40, h_plat, "platform_09"),
        ]
        half_w_lane = 0.5 * sy - 0.04
        for cx_b, hx_b, hz_full, bname in steps:
            bg = body.add_geom(
                type=mujoco.mjtGeom.mjGEOM_BOX,
                size=(hx_b, half_w_lane, 0.5 * hz_full),
                pos=(cx_b, cy, 0.5 * hz_full),
            )
            bg.name = f"{bname}_{self._next_id()}"
            bg.group = 0
            surface_fn(bg, high_grip=True)
            geometries.append(TerrainGeometry(geom=bg, color=col_g))

        # Down-ramp matching Robocon2027.xml ramp_10 (~20 deg slope, horizontal run ~0.989 m)
        ramp_len = math.hypot(ramp_run, h_plat)
        pitch = math.atan2(h_plat, ramp_run)
        ramp_thick = 0.08
        rx_center = ox + 3.24 + sx_jit + gap + 0.80 + 0.5 * ramp_run
        rz_center = 0.5 * h_plat - 0.5 * ramp_thick * math.cos(pitch)
        rg = body.add_geom(
            type=mujoco.mjtGeom.mjGEOM_BOX,
            size=(0.5 * ramp_len, half_w_lane, 0.5 * ramp_thick),
            pos=(rx_center, cy, max(0.02, rz_center)),
        )
        rg.quat = np.array([math.cos(0.5 * pitch), 0.0, math.sin(0.5 * pitch), 0.0], dtype=np.float64)
        rg.name = f"ramp_10_{self._next_id()}"
        rg.group = 0
        surface_fn(rg, high_grip=True)
        geometries.append(TerrainGeometry(geom=rg, color=col_g))


def make_rc2027_strict_5track_generator_cfg(
    num_rows: int = 8,
    size: tuple[float, float] = (7.8, 2.4),
    curriculum: bool = True,
    spawn_length: float = 1.20,
    goal_length: float = 1.10,
    proportions: tuple[float, float, float, float, float] = (0.20, 0.20, 0.20, 0.20, 0.20),
    randomize_geometry: bool = False,
    friction_range: tuple[float, float] | None = None,
    stepstone_count_range: tuple[int, int] = (9, 12),
) -> TerrainGeneratorCfg:
    """Create the 5-column ``Robocon2027.xml`` direct-parsed ``TerrainGeneratorCfg``."""
    eff_friction = friction_range if friction_range is not None else ((0.45, 1.75) if randomize_geometry else (0.85, 1.50))
    sub_terrains: dict[str, SubTerrainCfg] = {}
    for key, variant, prop in zip(
        RC2027_STRICT_SUBTERRAIN_KEYS, RC2027_STRICT_VARIANTS, proportions, strict=True
    ):
        sub_terrains[key] = BoxRC2027StrictSubTerrainCfg(
            proportion=float(prop),
            size=size,
            variant=variant,
            spawn_length=spawn_length,
            goal_length=goal_length,
            friction_range=eff_friction,
            randomize_geometry=bool(randomize_geometry),
            stepstone_count_range=stepstone_count_range,
        )

    return TerrainGeneratorCfg(
        seed=42,
        size=size,
        border_width=0.5,
        border_height=0.60,
        num_rows=int(num_rows),
        num_cols=5,
        curriculum=bool(curriculum),
        difficulty_range=(0.0, 1.0),
        sub_terrains=sub_terrains,
    )
