"""78dog 32.760 kg: 12 IM6014 position targets and four H55 wheel speeds."""

from __future__ import annotations

import functools
from pathlib import Path

import mujoco

from mjlab.entity import EntityArticulationInfoCfg, EntityCfg

from . import naming
from .motor_limits_48v import make_dm_h55_wheel_actuator_cfg, make_im6014_leg_actuator_cfg

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
ROBOT_XML = _PROJECT_ROOT / "dog" / "dog.xml"

# ---------------------------------------------------------------------------
# Control gains calibrated for 32.760 kg 78dog under 48V IM6014 (31.7/34.4 Nm)
# and DM-H55 (9.0 Nm) torque-speed curves.
# ---------------------------------------------------------------------------
STIFFNESS_LEG = 90.0
DAMPING_LEG = 3.2
DAMPING_WHEEL = 1.8

#: 48V IM6014 no-load joint velocity limit from URDF (rad/s).
MAX_JOINT_VEL = naming.VEL_LIMIT_LEG


@functools.lru_cache(maxsize=1)
def _mesh_assets() -> dict[str, bytes]:
    """Read every mesh/texture next to the MJCF into memory.

    MuJoCo's file loader cannot open non-ASCII paths on Windows, and this
    project may live under a Chinese directory name.  Loading the XML text and
    the assets ourselves keeps the model independent of the install path.
    """
    assets: dict[str, bytes] = {}
    root = ROBOT_XML.parent
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() == ".xml":
            continue
        data = path.read_bytes()
        rel = path.relative_to(root).as_posix()
        assets[rel] = data  # e.g. "assets/base_0.obj"
        assets[path.name] = data  # e.g. "base_0.obj"
    return assets


def get_spec() -> mujoco.MjSpec:
    """Load dog/dog.xml and use the 48 V actuators configured below."""
    xml = ROBOT_XML.read_text(encoding="utf-8")
    spec = mujoco.MjSpec.from_string(xml, assets=dict(_mesh_assets()))
    for geom in spec.geoms:
        geom.margin = 0.0
    for body in spec.bodies:
        if body.name and body.name.endswith("_wheel_link"):
            for geom in body.geoms:
                if geom.group == 0:
                    geom.group = 2
    for actuator in list(spec.actuators):
        spec.delete(actuator)
    return spec


# ---------------------------------------------------------------------------
# Actuators (48V IM6014 4-quadrant leg motors & 48V DM-H55 wheel hub motors)
# ---------------------------------------------------------------------------
HIP_THIGH_ACTUATOR_CFG = make_im6014_leg_actuator_cfg(
    target_names_expr=naming.HIP_JOINT_PATTERNS + naming.THIGH_JOINT_PATTERNS,
    stiffness=STIFFNESS_LEG,
    damping=DAMPING_LEG,
)

CALF_ACTUATOR_CFG = make_im6014_leg_actuator_cfg(
    target_names_expr=naming.CALF_JOINT_PATTERNS,
    stiffness=STIFFNESS_LEG,
    damping=DAMPING_LEG,
)

WHEEL_ACTUATOR_CFG = make_dm_h55_wheel_actuator_cfg(
    target_names_expr=naming.WHEEL_JOINT_PATTERNS,
    damping=DAMPING_WHEEL,
)

ARTICULATION_CFG = EntityArticulationInfoCfg(
    actuators=(HIP_THIGH_ACTUATOR_CFG, CALF_ACTUATOR_CFG, WHEEL_ACTUATOR_CFG),
    soft_joint_pos_limit_factor=0.96,
)


# ---------------------------------------------------------------------------
# Nominal states
# ---------------------------------------------------------------------------
def _joint_pos(hip: float, thigh: float, calf: float) -> dict[str, float]:
    """Build a joint-position spec from per-joint-type values."""
    return {
        ".*_hip_joint": hip,
        ".*_thigh_joint": thigh,
        ".*_calf_joint": calf,
        ".*_wheel_joint": 0.0,
    }


INIT_STATE = EntityCfg.InitialStateCfg(
    pos=(0.0, 0.0, naming.STAND_BASE_HEIGHT),
    joint_pos=_joint_pos(**naming.STAND_JOINT_POS),
    joint_vel={".*": 0.0},
)

CRAWL_INIT_STATE = EntityCfg.InitialStateCfg(
    pos=(0.0, 0.0, naming.CRAWL_BASE_HEIGHT),
    joint_pos={
        "(FL|RL)_hip_joint": naming.CRAWL_JOINT_POS["hip"],
        "(FR|RR)_hip_joint": -naming.CRAWL_JOINT_POS["hip"],
        ".*_thigh_joint": naming.CRAWL_JOINT_POS["thigh"],
        ".*_calf_joint": naming.CRAWL_JOINT_POS["calf"],
        ".*_wheel_joint": 0.0,
    },
    joint_vel={".*": 0.0},
)



def get_robot_cfg() -> EntityCfg:
    return EntityCfg(
        init_state=INIT_STATE,
        spec_fn=get_spec,
        articulation=ARTICULATION_CFG,
    )


def get_robot_crawl_cfg() -> EntityCfg:
    return EntityCfg(
        init_state=CRAWL_INIT_STATE,
        spec_fn=get_spec,
        articulation=ARTICULATION_CFG,
    )


# Action scale:
# - Hip abduction +-0.40 rad/unit (allows inward adduction onto 0.40m bridge & outward splay for 0.29m gantry)
# - Thigh/calf +-0.50 rad/unit (allows monotonic crouch to calf=-0.52 and high lift over 15-30cm walls/tires)
# - Wheel velocity +-10.0 rad/s (~0.704 m/s per unit action at R=0.0704 m, matching xylsdog 1.5 m/s envelope)
HIP_POS_SCALE = 0.40
LEG_POS_SCALE = 0.50
WHEEL_VEL_SCALE = 10.0
