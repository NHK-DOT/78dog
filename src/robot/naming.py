"""dog naming, geometry and pose contract for the ported 16-DOF task.

This port drives the custom 32.760 kg 16-DOF wheel-leg robot ``dog/dog.xml``
(converted from ``dog_raw/robot.urdf`` with RL frame alignment +X front, +Y left,
+Z up and symmetric knees-in X-stance), which uses

    joints : FL_hip_joint, FL_thigh_joint, FL_calf_joint, FL_wheel_joint
    bodies : base_link, FL_hip, FL_thigh, FL_calf, FL_wheel_link

Every model-dependent name, pose and geometric constant lives in this module so
that all task environments share a single physical contract.
"""

# ---------------------------------------------------------------------------
# Naming
# ---------------------------------------------------------------------------
BASE_BODY = "base_link"

#: Joint order inside the MJCF (= go2w motor/leg order), each leg has 4 joints.
LEG_ORDER = ("FL", "FR", "RL", "RR")

#: Abduction joint (roll about x).
HIP_JOINT_PATTERNS = (".*_hip_joint",)
#: Hip pitch joint (about y).
THIGH_JOINT_PATTERNS = (".*_thigh_joint",)
#: Knee joint (about y).
CALF_JOINT_PATTERNS = (".*_calf_joint",)
#: Wheel joint (about y, continuous).
WHEEL_JOINT_PATTERNS = (".*_wheel_joint",)

LEG_JOINT_PATTERNS = (
    ".*_hip_joint",
    ".*_thigh_joint",
    ".*_calf_joint",
)
SAGITTAL_JOINT_PATTERNS = (".*_thigh_joint", ".*_calf_joint")

#: Bodies that must not touch the terrain or obstacles (torso / legs).
BODY_COLLISION_PATTERNS = ("base_link", ".*_hip", ".*_thigh", ".*_calf")

#: Wheel bodies in joint order (FL, FR, RL, RR).
WHEEL_BODY_PATTERNS = tuple(f"{leg}_wheel_link" for leg in LEG_ORDER)

#: Diagonal mirrors used by the gait-shaping rewards: FL<->RR, FR<->RL.
MIRROR_SAGITTAL_PAIRS = (
    ("FL_(thigh|calf)_joint", "RR_(thigh|calf)_joint"),
    ("FR_(thigh|calf)_joint", "RL_(thigh|calf)_joint"),
)
#: Same-side front/back abduction mirrors: FL<->RL, FR<->RR.
MIRROR_ABDUCTION_PAIRS = (
    ("FL_hip_joint", "RL_hip_joint"),
    ("FR_hip_joint", "RR_hip_joint"),
)

# ---------------------------------------------------------------------------
# Geometry and nominal poses measured from xylsdog latest model (48V 78dog)
# ---------------------------------------------------------------------------
#: Rubber tire tread radius matching xylsdog/script/run_mujoco_demo.py (0.0704 m).
WHEEL_RADIUS = 0.0704
#: Exact distance between left and right rubber tread centers (|y| = 0.2813 m -> 0.5626 m).
WHEEL_TRACK = 0.5626
#: Exact vertical offset from base_link origin to top surface of chassis CAD (+0.1204 m).
TORSO_TOP_OFFSET = 0.1204

#: Nominal stance used for the flat / rough tasks (symmetric X-stance ><: thigh 0.75, knee -1.50).
STAND_JOINT_POS = {"hip": 0.0, "thigh": 0.75, "calf": -1.50}
#: Base height for that stance (unloaded FK gives 0.470 m; gravity hover ~0.456 m).
STAND_BASE_HEIGHT = 0.47

#: 29cm-gantry compliant low-stance (monotonic knees-in crouch inside [-1.57, 1.57] URDF range:
#: unloaded spawn height 0.2723 m settles under 48V Kp=90 gravity to base_z ~0.153 m ->
#: robot_top_z ~0.273 m < 0.290 m gantry beam, bot_z +0.033 m > 0, width 0.769 m < 0.800 m pillars, tau 18.5 Nm < 31.7 Nm).
CRAWL_JOINT_POS = {"hip": 0.28, "thigh": 1.45, "calf": -1.02}
CRAWL_BASE_HEIGHT = 0.2723
#: Reward target for ``crawl_height_reward`` (gravity-settled base height keeping roof below 0.280 m).
CRAWL_TARGET_HEIGHT = 0.155

# ---------------------------------------------------------------------------
# Wheel command signs
# ---------------------------------------------------------------------------
#: Sign that converts a commanded forward speed into a wheel joint velocity.
#: All four dog wheel joints spin about +y, so ``+v / R`` drives the robot
#: forward for every leg.  For a yaw rate ``wz`` the left wheels (FL, RL, y > 0)
#: must run slower than the right wheels, hence the side factor below.
WHEEL_SIDE_SIGNS = (-1.0, 1.0, -1.0, 1.0)  # FL, FR, RL, RR

# ---------------------------------------------------------------------------
# Exact 48V Actuator limits from xylsdog URDF & script/motor_limits.py
# ---------------------------------------------------------------------------
#: Unitree IM6014 (N6014B-12.6 @ 48V): URDF effort=34.4 Nm (brake peak), drive peak=31.7 Nm, no-load=43.36 rad/s.
EFFORT_HIP = 34.4
EFFORT_THIGH = 34.4
EFFORT_CALF = 34.4
EFFORT_LEG_DRIVE = 31.7
VEL_LIMIT_LEG = 43.36

#: DM-H55 (@ 48V): URDF effort=9.0 Nm (peak), continuous=3.5 Nm, no-load=124.09291 rad/s (1185 rpm).
EFFORT_WHEEL = 9.0
VEL_LIMIT_WHEEL = 124.09291
