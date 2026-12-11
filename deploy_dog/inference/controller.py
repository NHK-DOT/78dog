"""Zero-dependency RL deployment inference controller for the 38.3 kg 16-DOF ``dog`` robot.

Features:
- Zero dependency on ``mjlab`` or ``rsl_rl``.
- Supports 3 interchangeable neural inference backends out-of-the-box:
  1. ``onnx``        : ``onnxruntime.InferenceSession`` (or ``onnx.reference.ReferenceEvaluator``)
  2. ``torchscript`` : ``torch.jit.load``
  3. ``numpy``       : Pure NumPy float32 MLP forward pass (only ``numpy`` required!)
- Bit-exact reproduction of ``mjlab`` observation scaling, quaternion projected gravity,
  yaw-aligned 273-dim ``height_scan`` & 21-dim ``ceiling_scan`` grid encoders,
  5 Hz / 15 Hz low-pass action filters, and MIT-mode PD torque laws.
- Built-in soft stand-up interpolation and roll/pitch emergency damping protection.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import math
import pathlib
from typing import Any, Literal

import numpy as np


# ---------------------------------------------------------------------------
# Exact 48 V IM6014 & DM-H55 4-quadrant motor curves (xylsdog/script/motor_limits.py)
# ---------------------------------------------------------------------------
_IM6014_BRAKE_PEAK = np.float32(34.4)
_IM6014_DRIVE_PEAK = np.float32(31.7)
_IM6014_SPEED_TABLE = np.array(
    [
        54.2 * (48.0 / 60.0) * (rpm / 6620.0)
        for rpm in (4400, 4501, 4722, 4950, 5179, 5416, 5645, 5865, 6077, 6280, 6458, 6620)
    ],
    dtype=np.float32,
)
_IM6014_TORQUE_TABLE = (
    _IM6014_DRIVE_PEAK
    * np.array([2.61, 2.50, 2.25, 2.00, 1.75, 1.50, 1.25, 1.00, 0.75, 0.50, 0.25, 0.0], dtype=np.float32)
    / np.float32(2.61)
).astype(np.float32)

_H55_PEAK = np.float32(9.0)
_H55_NO_LOAD_RAD_S = np.float32(124.09291)
_H55_RATED_RAD_S = np.float32(758.0 * 2.0 * math.pi / 60.0)
_H55_SPEED_TABLE = np.array([0.0, float(_H55_RATED_RAD_S), float(_H55_NO_LOAD_RAD_S)], dtype=np.float32)
_H55_TORQUE_TABLE = np.array([float(_H55_PEAK), float(_H55_PEAK), 0.0], dtype=np.float32)


def clip_48v_motor_torques(tau_req_16: np.ndarray, dq_16: np.ndarray) -> np.ndarray:
    """Apply exact 4-quadrant 48 V IM6014 (leg 0:12) and DM-H55 (wheel 12:16) limits."""
    tau = np.asarray(tau_req_16, dtype=np.float32).copy()
    dq = np.asarray(dq_16, dtype=np.float32)

    # Legs [0..11]: IM6014 drive envelope vs 34.4 Nm braking peak
    dq_leg = dq[:12]
    drive_leg = np.interp(np.abs(dq_leg), _IM6014_SPEED_TABLE, _IM6014_TORQUE_TABLE).astype(np.float32)
    sign_leg = np.where(tau[:12] >= 0.0, np.float32(1.0), np.float32(-1.0))
    motoring_leg = (tau[:12] * dq_leg) > 0.0
    max_mag_leg = np.where(motoring_leg, drive_leg, _IM6014_BRAKE_PEAK)
    tau[:12] = np.clip(tau[:12], -max_mag_leg, max_mag_leg)
    _ = sign_leg

    # Wheels [12..15]: DM-H55 9.0 Nm envelope
    dq_whl = dq[12:16]
    drive_whl = np.interp(np.abs(dq_whl), _H55_SPEED_TABLE, _H55_TORQUE_TABLE).astype(np.float32)
    motoring_whl = (tau[12:16] * dq_whl) > 0.0
    max_mag_whl = np.where(motoring_whl, drive_whl, _H55_PEAK)
    tau[12:16] = np.clip(tau[12:16], -max_mag_whl, max_mag_whl)
    return tau.astype(np.float32, copy=False)


@dataclass
class RobotSensorState:
    """Single-step sensor snapshot from real robot or simulator (in policy order unless mapped via HardwareAdapter)."""

    quat_wxyz: np.ndarray  # shape (4,), unit quaternion [w, x, y, z] of base_link in world/odom frame
    base_ang_vel_b: np.ndarray  # shape (3,), body-frame gyroscope [wx, wy, wz] in rad/s
    leg_pos_rad: np.ndarray  # shape (12,), [FL(hip,thigh,calf), FR(...), RL(...), RR(...)] in rad
    leg_vel_rad_s: np.ndarray  # shape (12,), leg joint velocities in rad/s
    wheel_vel_rad_s: np.ndarray  # shape (4,), [FL_wheel, FR_wheel, RL_wheel, RR_wheel] in rad/s
    height_scan_273: np.ndarray | None = None  # optional pre-encoded (273,) ground height map
    ceiling_scan_21: np.ndarray | None = None  # optional pre-encoded (21,) overhead clearance map
    pointcloud_body_xyz: np.ndarray | None = None  # optional raw (M, 3) LiDAR/depth points in base_link frame


@dataclass
class MotorCommandPacket:
    """50 Hz motor command output ready for MIT-mode CAN/EtherCAT actuators or MuJoCo."""

    raw_policy_action: np.ndarray  # (16,) unfiltered network output
    leg_pos_target_rad: np.ndarray  # (12,) desired leg joint positions in policy order
    wheel_vel_target_rad_s: np.ndarray  # (4,) desired wheel joint velocities in policy order
    kp_16: np.ndarray  # (16,) [12 leg kp, 4 wheel kp=0]
    kd_16: np.ndarray  # (16,) [12 leg kd, 4 wheel kd]
    q_des_16: np.ndarray  # (16,) [12 leg q_des, 4 wheel 0.0]
    dq_des_16: np.ndarray  # (16,) [12 leg 0.0, 4 wheel dq_des]
    tau_limit_16: np.ndarray  # (16,) torque clamp limits in N*m
    tau_pd_clamped_16: np.ndarray  # (16,) explicit clamped PD torque if driving raw torque motors
    emergency_tripped: bool = False
    mode_state: Literal["STARTUP_RAMP", "RL_ACTIVE", "EMERGENCY_DAMPING"] = "RL_ACTIVE"


def quat_to_projected_gravity(quat: np.ndarray, order: str = "wxyz") -> np.ndarray:
    """Compute gravity unit vector [0, 0, -1] expressed in body frame (exact match to mjlab)."""
    q = np.asarray(quat, dtype=np.float64).reshape(4)
    if order.lower() == "xyzw":
        q = np.array([q[3], q[0], q[1], q[2]], dtype=np.float64)
    norm = float(np.linalg.norm(q))
    if norm < 1e-9:
        return np.array([0.0, 0.0, -1.0], dtype=np.float32)
    w, x, y, z = q / norm
    gx = 2.0 * (w * y - x * z)
    gy = -2.0 * (w * x + y * z)
    gz = 2.0 * (x * x + y * y) - 1.0
    return np.array([gx, gy, gz], dtype=np.float32)


def quat_roll_pitch_level_matrix(quat_wxyz: np.ndarray) -> np.ndarray:
    """Return 3x3 rotation R_yaw_from_body that removes roll & pitch while keeping yaw=0."""
    q = np.asarray(quat_wxyz, dtype=np.float64).reshape(4)
    norm = float(np.linalg.norm(q))
    if norm < 1e-9:
        return np.eye(3, dtype=np.float32)
    w, x, y, z = q / norm
    yaw = math.atan2(2.0 * (w * z + x * y), 1.0 - 2.0 * (y * y + z * z))
    cy, sy = math.cos(-yaw), math.sin(-yaw)
    # R_world_from_body
    r_wb = np.array(
        [
            [1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
            [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
            [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)],
        ],
        dtype=np.float64,
    )
    r_yaw_inv = np.array([[cy, -sy, 0.0], [sy, cy, 0.0], [0.0, 0.0, 1.0]], dtype=np.float64)
    return (r_yaw_inv @ r_wb).astype(np.float32)


class HardwareAdapter:
    """Bidirectional mapping between real-robot motor/IMU conventions and policy conventions."""

    def __init__(self, hw_cfg_path: str | pathlib.Path | None = None):
        if hw_cfg_path is None:
            self.quat_order = "wxyz"
            self.gyro_signs = np.ones(3, dtype=np.float32)
            self.leg_hw_idx = np.arange(12, dtype=np.int64)
            self.leg_signs = np.ones(12, dtype=np.float32)
            self.leg_offsets = np.zeros(12, dtype=np.float32)
            self.wheel_hw_idx = np.arange(4, dtype=np.int64)
            self.wheel_signs = np.ones(4, dtype=np.float32)
            self.startup_duration_s = 3.0
            self.max_tilt_deg = 60.0
            self.emerg_leg_kd = 5.0
            self.emerg_wheel_kd = 4.0
            self.kp_scale = 1.0
            self.kd_scale = 1.0
            return

        p = pathlib.Path(hw_cfg_path)
        if p.suffix.lower() == ".json":
            cfg = json.loads(p.read_text(encoding="utf-8"))
        else:
            import yaml

            cfg = yaml.safe_load(p.read_text(encoding="utf-8"))

        self.quat_order = str(cfg["imu"].get("quat_order", "wxyz"))
        self.gyro_signs = np.asarray(cfg["imu"].get("gyro_axis_signs", [1, 1, 1]), dtype=np.float32)
        self.leg_hw_idx = np.asarray(cfg["leg_motors_12"]["hw_indices"], dtype=np.int64)
        self.leg_signs = np.asarray(cfg["leg_motors_12"]["axis_signs"], dtype=np.float32)
        self.leg_offsets = np.asarray(cfg["leg_motors_12"]["zero_offsets_rad"], dtype=np.float32)
        self.wheel_hw_idx = np.asarray(cfg["wheel_motors_4"]["hw_indices"], dtype=np.int64)
        self.wheel_signs = np.asarray(cfg["wheel_motors_4"]["axis_signs"], dtype=np.float32)

        scfg = cfg.get("safety", {})
        self.startup_duration_s = float(scfg.get("startup_stand_duration_s", 3.0))
        self.max_tilt_deg = float(scfg.get("max_tilt_deg", 60.0))
        self.emerg_leg_kd = float(scfg.get("emergency_damping_leg_kd", 5.0))
        self.emerg_wheel_kd = float(scfg.get("emergency_damping_wheel_kd", 4.0))
        self.kp_scale = float(scfg.get("kp_scale", 1.0))
        self.kd_scale = float(scfg.get("kd_scale", 1.0))

    def raw_hw_to_sensor_state(
        self,
        hw_quat: np.ndarray,
        hw_gyro_rad_s: np.ndarray,
        hw_leg_q_12: np.ndarray,
        hw_leg_dq_12: np.ndarray,
        hw_wheel_dq_4: np.ndarray,
        height_scan_273: np.ndarray | None = None,
        ceiling_scan_21: np.ndarray | None = None,
        pointcloud_body_xyz: np.ndarray | None = None,
    ) -> RobotSensorState:
        q = np.asarray(hw_quat, dtype=np.float32).reshape(4)
        if self.quat_order.lower() == "xyzw":
            q = np.array([q[3], q[0], q[1], q[2]], dtype=np.float32)
        gyro = np.asarray(hw_gyro_rad_s, dtype=np.float32).reshape(3) * self.gyro_signs

        leg_q = (np.asarray(hw_leg_q_12, dtype=np.float32)[self.leg_hw_idx] - self.leg_offsets) * self.leg_signs
        leg_dq = np.asarray(hw_leg_dq_12, dtype=np.float32)[self.leg_hw_idx] * self.leg_signs
        wheel_dq = np.asarray(hw_wheel_dq_4, dtype=np.float32)[self.wheel_hw_idx] * self.wheel_signs

        return RobotSensorState(
            quat_wxyz=q,
            base_ang_vel_b=gyro,
            leg_pos_rad=leg_q,
            leg_vel_rad_s=leg_dq,
            wheel_vel_rad_s=wheel_dq,
            height_scan_273=height_scan_273,
            ceiling_scan_21=ceiling_scan_21,
            pointcloud_body_xyz=pointcloud_body_xyz,
        )

    def policy_cmd_to_hw_arrays(self, pkt: MotorCommandPacket) -> dict[str, np.ndarray]:
        """Map policy-order motor targets back to hardware CAN motor array order."""
        hw_leg_q_des = np.zeros(12, dtype=np.float32)
        hw_leg_kp = np.zeros(12, dtype=np.float32)
        hw_leg_kd = np.zeros(12, dtype=np.float32)
        hw_leg_tau = np.zeros(12, dtype=np.float32)

        pol_leg_q = pkt.leg_pos_target_rad * self.leg_signs + self.leg_offsets
        hw_leg_q_des[self.leg_hw_idx] = pol_leg_q
        hw_leg_kp[self.leg_hw_idx] = pkt.kp_16[:12] * self.kp_scale
        hw_leg_kd[self.leg_hw_idx] = pkt.kd_16[:12] * self.kd_scale
        hw_leg_tau[self.leg_hw_idx] = pkt.tau_pd_clamped_16[:12] * self.leg_signs

        hw_wheel_dq_des = np.zeros(4, dtype=np.float32)
        hw_wheel_kd = np.zeros(4, dtype=np.float32)
        hw_wheel_tau = np.zeros(4, dtype=np.float32)
        hw_wheel_dq_des[self.wheel_hw_idx] = pkt.wheel_vel_target_rad_s * self.wheel_signs
        hw_wheel_kd[self.wheel_hw_idx] = pkt.kd_16[12:] * self.kd_scale
        hw_wheel_tau[self.wheel_hw_idx] = pkt.tau_pd_clamped_16[12:] * self.wheel_signs

        return {
            "hw_leg_q_des": hw_leg_q_des,
            "hw_leg_kp": hw_leg_kp,
            "hw_leg_kd": hw_leg_kd,
            "hw_leg_tau": hw_leg_tau,
            "hw_wheel_dq_des": hw_wheel_dq_des,
            "hw_wheel_kd": hw_wheel_kd,
            "hw_wheel_tau": hw_wheel_tau,
        }


class DogDeploymentController:
    """50 Hz RL deployment controller for ``flat``, ``rough``, ``crawl``, ``stepstone``, and ``full_obstacle``."""

    def __init__(
        self,
        deploy_root: str | pathlib.Path,
        mode: Literal["flat", "rough", "crawl", "stepstone", "full_obstacle"] = "rough",
        backend: Literal["auto", "onnx", "torchscript", "numpy"] = "auto",
        enable_startup_ramp: bool = False,
        startup_duration_s: float = 3.0,
        max_tilt_deg: float = 65.0,
    ):
        self.deploy_root = pathlib.Path(deploy_root).resolve()
        self.mode = mode

        cfg_json = self.deploy_root / "configs" / f"{mode}.json"
        if not cfg_json.is_file():
            raise FileNotFoundError(f"Deployment config not found: {cfg_json}")
        self.cfg: dict[str, Any] = json.loads(cfg_json.read_text(encoding="utf-8"))

        self.obs_dim = int(self.cfg["network"]["obs_dim"])
        self.act_dim = int(self.cfg["network"]["action_dim"])
        self.policy_dt = float(self.cfg["timing"]["policy_dt_s"])
        self.clip_actions = self.cfg["network"]["clip_actions"]

        # Load constants as float32 contiguous arrays
        jcfg = self.cfg["joints"]
        acfg = self.cfg["actions_and_pd"]
        self.default_leg_pos = np.asarray(jcfg["default_leg_joint_pos_rad"], dtype=np.float32)
        self.leg_scale = np.asarray(acfg["leg_position_control"]["scale_rad"], dtype=np.float32)
        self.leg_offset = np.asarray(acfg["leg_position_control"]["offset_rad"], dtype=np.float32)
        self.wheel_scale = np.asarray(acfg["wheel_velocity_control"]["scale_rad_per_s"], dtype=np.float32)

        lpf = acfg["lowpass_filter"]
        self.leg_alpha = np.float32(lpf["leg_alpha"])
        self.wheel_alpha = np.float32(lpf["wheel_alpha"])

        self.kp_16 = np.concatenate(
            [
                np.asarray(acfg["leg_position_control"]["kp_nm_per_rad"], dtype=np.float32),
                np.asarray(acfg["wheel_velocity_control"]["kp_nm_per_rad"], dtype=np.float32),
            ]
        )
        self.kd_16 = np.concatenate(
            [
                np.asarray(acfg["leg_position_control"]["kd_nms_per_rad"], dtype=np.float32),
                np.asarray(acfg["wheel_velocity_control"]["kd_nms_per_rad"], dtype=np.float32),
            ]
        )
        self.tau_limit_16 = np.concatenate(
            [
                np.asarray(acfg["leg_position_control"]["torque_limit_nm"], dtype=np.float32),
                np.asarray(acfg["wheel_velocity_control"]["torque_limit_nm"], dtype=np.float32),
            ]
        )

        self.nominal_height = float(self.cfg["robot_geometry"]["nominal_base_height_m"])
        self.term_names = [t["name"] for t in self.cfg["observations"]["terms"]]
        self.needs_height_scan = "height_scan" in self.term_names
        self.needs_ceiling_scan = "ceiling_scan" in self.term_names

        # Initialize neural inference backend
        self.backend_name, self._infer_fn = self._init_backend(backend)

        # Internal state buffers
        self.enable_startup_ramp = enable_startup_ramp
        self.startup_steps = max(1, int(round(startup_duration_s / self.policy_dt))) if enable_startup_ramp else 0
        self.max_tilt_cos = math.cos(math.radians(max_tilt_deg))
        self._step_count = 0
        self._startup_q0: np.ndarray | None = None
        self._emergency_latched = False
        self._last_raw_action = np.zeros(self.act_dim, dtype=np.float32)
        self._prev_leg_raw = np.zeros(12, dtype=np.float32)
        self._prev_wheel_raw = np.zeros(4, dtype=np.float32)

    def _init_backend(self, backend: str):
        mpaths = self.cfg["models"]
        onnx_path = self.deploy_root / mpaths["onnx"]
        jit_path = self.deploy_root / mpaths["torchscript"]
        npz_path = self.deploy_root / mpaths["numpy_npz"]

        order = ["onnx", "torchscript", "numpy"] if backend == "auto" else [backend]
        for b in order:
            if b == "onnx":
                try:
                    import onnxruntime as ort

                    sess = ort.InferenceSession(str(onnx_path), providers=["CPUExecutionProvider"])
                    return "onnxruntime", lambda x: sess.run(["actions"], {"obs": x[None, :]})[0][0]
                except ImportError:
                    if backend == "onnx":
                        import onnx
                        from onnx.reference import ReferenceEvaluator

                        ev = ReferenceEvaluator(onnx.load(str(onnx_path)))
                        return "onnx_reference", lambda x: ev.run(None, {"obs": x[None, :]})[0][0]
            elif b == "torchscript":
                try:
                    import torch

                    mod = torch.jit.load(str(jit_path), map_location="cpu").eval()

                    def _run_jit(x: np.ndarray) -> np.ndarray:
                        with torch.inference_mode():
                            return mod(torch.from_numpy(x[None, :])).numpy()[0]

                    return "torchscript", _run_jit
                except ImportError:
                    if backend == "torchscript":
                        raise
            elif b == "numpy":
                npz = dict(np.load(npz_path))
                n_layers = int(npz["num_layers"])
                layers = [(npz[f"w{i}"].astype(np.float32), npz[f"b{i}"].astype(np.float32)) for i in range(n_layers)]

                def _run_np(x: np.ndarray) -> np.ndarray:
                    h = x
                    for idx, (w, b_vec) in enumerate(layers):
                        h = h @ w.T + b_vec
                        if idx < n_layers - 1:
                            h = np.where(h > 0.0, h, np.expm1(np.minimum(h, 0.0))).astype(np.float32)
                    return h.astype(np.float32, copy=False)

                return "numpy", _run_np
        raise RuntimeError(f"Could not initialize any backend from {order}")

    def reset(self) -> None:
        """Reset low-pass filter states, action history, startup ramp, and safety latch."""
        self._step_count = 0
        self._startup_q0 = None
        self._emergency_latched = False
        self._last_raw_action.fill(0.0)
        self._prev_leg_raw.fill(0.0)
        self._prev_wheel_raw.fill(0.0)

    def encode_pointcloud_scans(
        self,
        points_body_xyz: np.ndarray,
        quat_wxyz: np.ndarray,
    ) -> tuple[np.ndarray, np.ndarray]:
        """Convert raw body-frame 3D point cloud (M, 3) into yaw-aligned 273-dim height_scan & 21-dim ceiling_scan.

        Properly separates **floating overhead gantry beams** (e.g. ``0.29 m`` clearance with open air
        below) from **ground-connected vertical obstacles** (e.g. ``0.30 m`` high walls or stairs):
        - Any high return (`pz - pz_floor >= 0.24 m`) inside the corridor ROI that lacks intermediate
          vertical returns (`0.06 <= pz - pz_floor <= 0.22 m`) in its ±1-cell neighborhood is classified
          as an overhead ceiling/gantry beam, routed ONLY into ``ceiling_scan`` and excluded from ``height_scan``.
        - Ground-connected obstacles populate the mid-band and therefore stay inside ``height_scan``.
        """
        pts = np.asarray(points_body_xyz, dtype=np.float32)
        if pts.ndim != 2 or pts.shape[1] != 3 or pts.shape[0] == 0:
            hs = np.full(273, self.nominal_height, dtype=np.float32)
            cs = np.ones(21, dtype=np.float32)
            return hs, cs

        # Rotate from tilted body frame to horizontal yaw-aligned frame centered at base_link
        r_level = quat_roll_pitch_level_matrix(quat_wxyz)
        pts_lvl = pts @ r_level.T
        px, py, pz = pts_lvl[:, 0], pts_lvl[:, 1], pts_lvl[:, 2]

        in_hs_roi = (px >= -0.84) & (px <= 0.84) & (py >= -0.54) & (py <= 0.50)
        if np.any(in_hs_roi):
            pz_floor = float(np.percentile(pz[in_hs_roi], 15))
            pz_floor = max(-0.65, min(-0.08, pz_floor))
        else:
            pz_floor = -float(self.nominal_height)

        h_above_floor = pz - np.float32(pz_floor)

        # Build mid-band solid support occupancy grid (0.06 m .. 0.22 m above local floor)
        # to distinguish solid walls/stairs/tires from floating overhead beams.
        mid_occ = np.zeros((13, 21), dtype=bool)
        mid_mask = in_hs_roi & (h_above_floor >= 0.06) & (h_above_floor <= 0.22)
        if np.any(mid_mask):
            m_col = np.clip(np.rint((px[mid_mask] - (-0.80)) / 0.08).astype(np.int32), 0, 20)
            m_row = np.clip(np.rint((py[mid_mask] - (-0.50)) / 0.08).astype(np.int32), 0, 12)
            mid_occ[m_row, m_col] = True
            # 1-cell (0.08 m) dilation covers wall edge quantization
            dil = mid_occ.copy()
            dil[1:, :] |= mid_occ[:-1, :]
            dil[:-1, :] |= mid_occ[1:, :]
            dil[:, 1:] |= mid_occ[:, :-1]
            dil[:, :-1] |= mid_occ[:, 1:]
            mid_occ = dil

        pt_col = np.clip(np.rint((px - (-0.80)) / 0.08).astype(np.int32), 0, 20)
        pt_row = np.clip(np.rint((py - (-0.50)) / 0.08).astype(np.int32), 0, 12)
        has_mid_support = np.where(in_hs_roi, mid_occ[pt_row, pt_col], False)

        # Floating overhead beam: high above floor (>= 0.24 m) OR above robot mid-plane without ground wall support
        floating_ceil = (
            (px >= -0.35)
            & (px <= 1.05)
            & (py >= -0.30)
            & (py <= 0.30)
            & (
                ((h_above_floor >= 0.24) & (~has_mid_support) & (pz <= 1.15))
                | (pz >= 0.14)
            )
        )

        # 1) Ground height_scan: 13 rows x 21 cols, excluding floating overhead beams
        ground_mask = (~floating_ceil) & in_hs_roi & (h_above_floor < 0.45)
        hs_grid = np.full(273, 1.0, dtype=np.float32)  # miss -> +1.0 after clip(-1, 1)
        if np.any(ground_mask):
            gx, gy, gz = px[ground_mask], py[ground_mask], pz[ground_mask]
            col = np.rint((gx - (-0.80)) / 0.08).astype(np.int32)
            row = np.rint((gy - (-0.50)) / 0.08).astype(np.int32)
            in_bounds = (col >= 0) & (col < 21) & (row >= 0) & (row < 13)
            flat_idx = row[in_bounds] * 21 + col[in_bounds]
            heights = -gz[in_bounds]  # z_base - z_ground; smaller h = higher obstacle
            np.minimum.at(hs_grid, flat_idx, heights)
        hs_grid = np.clip(hs_grid, -1.0, 1.0).astype(np.float32)

        # 2) Overhead ceiling_scan: 3 rows (y in [-0.20, +0.20]) x 7 cols (x in [-0.25, +0.95]), res = 0.20m
        #    rel_ceil = z_ceiling - z_base = pz (clipped to [-0.35, +1.0] matching OffsetGridPatternCfg)
        ceil_mask = floating_ceil | (
            (pz >= -0.15) & (pz <= 1.15) & (px >= -0.35) & (px <= 1.05) & (py >= -0.30) & (py <= 0.30) & (~has_mid_support)
        )
        cs_grid = np.ones(21, dtype=np.float32)
        if np.any(ceil_mask):
            cx, cy_p, cz = px[ceil_mask], py[ceil_mask], pz[ceil_mask]
            ccol = np.rint((cx - (-0.25)) / 0.20).astype(np.int32)
            crow = np.rint((cy_p - (-0.20)) / 0.20).astype(np.int32)
            in_cbounds = (ccol >= 0) & (ccol < 7) & (crow >= 0) & (crow < 3)
            c_idx = crow[in_cbounds] * 7 + ccol[in_cbounds]
            np.minimum.at(cs_grid, c_idx, cz[in_cbounds])
        cs_grid = np.clip(cs_grid, -0.35, 1.0).astype(np.float32)
        return hs_grid, cs_grid

    @staticmethod
    def compute_corridor_guidance_command(
        vx_desired: float,
        lateral_error_y_m: float,
        yaw_error_rad: float,
        in_stone_zone: bool = False,
    ) -> np.ndarray:
        """Closed-loop corridor centering command [vx, vy, wz] matching Stage 4 training."""
        vx = min(float(vx_desired), 0.38) if in_stone_zone else float(vx_desired)
        vy = float(np.clip(-1.2 * lateral_error_y_m, -0.5, 0.5))
        wz = float(np.clip(-1.6 * yaw_error_rad - 1.0 * lateral_error_y_m, -1.0, 1.0))
        return np.array([vx, vy, wz], dtype=np.float32)

    def build_observation(self, state: RobotSensorState, command_vx_vy_wz: np.ndarray) -> np.ndarray:
        """Assemble exact float32 observation vector (53 / 326 / 347 dims) matching mjlab."""
        proj_grav = quat_to_projected_gravity(state.quat_wxyz, order="wxyz")
        cmd = np.asarray(command_vx_vy_wz, dtype=np.float32).reshape(3)

        obs_parts: list[np.ndarray] = [
            np.asarray(state.base_ang_vel_b, dtype=np.float32).reshape(3) * 0.25,
            proj_grav,
            cmd,
            np.asarray(state.leg_pos_rad, dtype=np.float32).reshape(12) - self.default_leg_pos,
            np.asarray(state.leg_vel_rad_s, dtype=np.float32).reshape(12) * 0.05,
            np.asarray(state.wheel_vel_rad_s, dtype=np.float32).reshape(4) * 0.05,
            self._last_raw_action.copy(),
        ]

        if self.needs_height_scan or self.needs_ceiling_scan:
            hs = state.height_scan_273
            cs = state.ceiling_scan_21
            if (
                (self.needs_height_scan and hs is None) or (self.needs_ceiling_scan and cs is None)
            ) and state.pointcloud_body_xyz is not None:
                hs_pc, cs_pc = self.encode_pointcloud_scans(state.pointcloud_body_xyz, state.quat_wxyz)
                if hs is None:
                    hs = hs_pc
                if cs is None:
                    cs = cs_pc

            if self.needs_height_scan:
                if hs is None:
                    hs_arr = np.full(273, self.nominal_height, dtype=np.float32)
                else:
                    hs_arr = np.nan_to_num(
                        np.asarray(hs, dtype=np.float32).reshape(273), nan=0.0, posinf=5.0, neginf=-5.0
                    )
                obs_parts.append(np.clip(hs_arr, -1.0, 1.0))

            if self.needs_ceiling_scan:
                if cs is None:
                    cs_arr = np.ones(21, dtype=np.float32)
                else:
                    cs_arr = np.nan_to_num(
                        np.asarray(cs, dtype=np.float32).reshape(21), nan=1.0, posinf=1.0, neginf=-0.35
                    )
                obs_parts.append(np.clip(cs_arr, -0.35, 1.0))

        obs = np.concatenate(obs_parts, axis=0).astype(np.float32, copy=False)
        assert obs.shape == (self.obs_dim,), f"Expected obs ({self.obs_dim},), got {obs.shape}"
        return obs

    def step(self, state: RobotSensorState, command_vx_vy_wz: np.ndarray | tuple[float, float, float]) -> MotorCommandPacket:
        """Run one 50 Hz control tick: safety check -> obs -> policy -> lowpass -> PD targets."""
        proj_grav = quat_to_projected_gravity(state.quat_wxyz, order="wxyz")
        q_cur_16 = np.concatenate([state.leg_pos_rad, np.zeros(4, dtype=np.float32)])
        dq_cur_16 = np.concatenate([state.leg_vel_rad_s, state.wheel_vel_rad_s])

        # 1) Safety tilt check (-proj_grav[2] = cos(tilt_angle))
        if (-float(proj_grav[2])) < self.max_tilt_cos:
            self._emergency_latched = True

        if self._emergency_latched:
            kp_zero = np.zeros(16, dtype=np.float32)
            kd_emerg = np.array([5.0] * 12 + [4.0] * 4, dtype=np.float32)
            tau_emerg = np.clip(-kd_emerg * dq_cur_16, -self.tau_limit_16, self.tau_limit_16)
            return MotorCommandPacket(
                raw_policy_action=np.zeros(16, dtype=np.float32),
                leg_pos_target_rad=np.asarray(state.leg_pos_rad, dtype=np.float32).copy(),
                wheel_vel_target_rad_s=np.zeros(4, dtype=np.float32),
                kp_16=kp_zero,
                kd_16=kd_emerg,
                q_des_16=q_cur_16,
                dq_des_16=np.zeros(16, dtype=np.float32),
                tau_limit_16=self.tau_limit_16.copy(),
                tau_pd_clamped_16=tau_emerg,
                emergency_tripped=True,
                mode_state="EMERGENCY_DAMPING",
            )

        # 2) Optional smooth stand-up ramp on real hardware power-on
        if self.enable_startup_ramp and self._step_count < self.startup_steps:
            if self._startup_q0 is None:
                self._startup_q0 = np.asarray(state.leg_pos_rad, dtype=np.float32).copy()
            alpha = float(self._step_count + 1) / float(self.startup_steps)
            smooth = 0.5 * (1.0 - math.cos(math.pi * alpha))
            q_leg_des = (1.0 - smooth) * self._startup_q0 + smooth * self.default_leg_pos
            self._step_count += 1
            q_des_16 = np.concatenate([q_leg_des, np.zeros(4, dtype=np.float32)])
            dq_des_16 = np.zeros(16, dtype=np.float32)
            tau = np.clip(
                self.kp_16 * (q_des_16 - q_cur_16) + self.kd_16 * (dq_des_16 - dq_cur_16),
                -self.tau_limit_16,
                self.tau_limit_16,
            )
            return MotorCommandPacket(
                raw_policy_action=np.zeros(16, dtype=np.float32),
                leg_pos_target_rad=q_leg_des.astype(np.float32),
                wheel_vel_target_rad_s=np.zeros(4, dtype=np.float32),
                kp_16=self.kp_16.copy(),
                kd_16=self.kd_16.copy(),
                q_des_16=q_des_16.astype(np.float32),
                dq_des_16=dq_des_16,
                tau_limit_16=self.tau_limit_16.copy(),
                tau_pd_clamped_16=tau.astype(np.float32),
                emergency_tripped=False,
                mode_state="STARTUP_RAMP",
            )

        # 3) Standard RL inference + exact 2-tap FIR low-pass filter
        obs = self.build_observation(state, np.asarray(command_vx_vy_wz, dtype=np.float32))
        raw_action = self._infer_fn(obs).astype(np.float32, copy=False)
        if self.clip_actions is not None:
            raw_action = np.clip(raw_action, -float(self.clip_actions), float(self.clip_actions))

        leg_raw = raw_action[:12]
        wheel_raw = raw_action[12:16]

        leg_filt = self.leg_alpha * leg_raw + (np.float32(1.0) - self.leg_alpha) * self._prev_leg_raw
        wheel_filt = self.wheel_alpha * wheel_raw + (np.float32(1.0) - self.wheel_alpha) * self._prev_wheel_raw

        self._prev_leg_raw[:] = leg_raw
        self._prev_wheel_raw[:] = wheel_raw
        self._last_raw_action[:] = raw_action
        self._step_count += 1

        leg_pos_target = self.leg_offset + self.leg_scale * leg_filt
        wheel_vel_target = self.wheel_scale * wheel_filt

        q_des_16 = np.concatenate([leg_pos_target, np.zeros(4, dtype=np.float32)])
        dq_des_16 = np.concatenate([np.zeros(12, dtype=np.float32), wheel_vel_target])
        tau_pd = clip_48v_motor_torques(
            np.clip(
                self.kp_16 * (q_des_16 - q_cur_16) + self.kd_16 * (dq_des_16 - dq_cur_16),
                -self.tau_limit_16,
                self.tau_limit_16,
            ),
            dq_cur_16,
        )

        return MotorCommandPacket(
            raw_policy_action=raw_action.copy(),
            leg_pos_target_rad=leg_pos_target.astype(np.float32),
            wheel_vel_target_rad_s=wheel_vel_target.astype(np.float32),
            kp_16=self.kp_16.copy(),
            kd_16=self.kd_16.copy(),
            q_des_16=q_des_16.astype(np.float32),
            dq_des_16=dq_des_16.astype(np.float32),
            tau_limit_16=self.tau_limit_16.copy(),
            tau_pd_clamped_16=tau_pd.astype(np.float32),
            emergency_tripped=False,
            mode_state="RL_ACTIVE",
        )
