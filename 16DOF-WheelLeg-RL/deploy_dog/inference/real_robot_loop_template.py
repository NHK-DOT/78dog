"""50 Hz 真机部署控制主循环模板（直接对接实车 CAN/EtherCAT 电机 SDK、IMU 与可选激光雷达）。

使用方式：
1. 先修改 ``configs/hardware_mapping.yaml`` 中的 ``hw_indices``、``axis_signs``、``zero_offsets_rad``，
   并在悬空架上把 ``safety.kp_scale`` 设为 ``0.3`` 验证四腿缓起站姿 ``><`` 方向正确；
2. 将下方 ``read_hardware_sensors()`` 与 ``send_mit_motor_commands()`` 替换为你的实车底层驱动接口；
3. 首测推荐使用 ``mode="flat"`` 或 ``mode="rough"``（53维纯本体盲走，无需激光雷达）；
   接入雷达点云后切换为 ``mode="stepstone"`` 或 ``mode="full_obstacle"``。
"""

from __future__ import annotations

import pathlib
import sys
import time
import numpy as np

DEPLOY_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(DEPLOY_ROOT) not in sys.path:
    sys.path.insert(0, str(DEPLOY_ROOT))

from inference.controller import DogDeploymentController, HardwareAdapter


def read_hardware_sensors() -> dict[str, np.ndarray | None]:
    """TODO: 替换为你的实车 IMU + 16 电机编码器 + 可选雷达点云读取接口。"""
    return {
        "quat": np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32),  # IMU 四元数 (默认 wxyz，若为 xyzw 在 hardware_mapping.yaml 中切换)
        "gyro": np.zeros(3, dtype=np.float32),  # 机体系角速度 [wx, wy, wz] (rad/s)
        "leg_q": np.array([0.0, 0.75, -1.50] * 4, dtype=np.float32),  # 12 个腿电机角度 (rad)
        "leg_dq": np.zeros(12, dtype=np.float32),  # 12 个腿电机角速度 (rad/s)
        "wheel_dq": np.zeros(4, dtype=np.float32),  # 4 个轮电机角速度 (rad/s)
        "pointcloud_body_xyz": None,  # 若使用 stepstone / full_obstacle，传入 base_link 系下 (M, 3) 点云 (单位 m)
    }


def read_operator_command() -> np.ndarray:
    """TODO: 替换为遥控器手柄或上层导航下发的 [vx (m/s), vy (m/s), wz (rad/s)]。"""
    return np.array([0.40, 0.0, 0.0], dtype=np.float32)


def send_mit_motor_commands(hw_cmd: dict[str, np.ndarray]) -> None:
    """TODO: 替换为你的底层 MIT 电机控制帧发送函数：
    - 12 个腿电机：q_des = hw_cmd["hw_leg_q_des"], dq_des = 0, kp = hw_cmd["hw_leg_kp"], kd = hw_cmd["hw_leg_kd"], tau_ff = 0
    - 4 个轮电机 ：q_des = 0, dq_des = hw_cmd["hw_wheel_dq_des"], kp = 0, kd = hw_cmd["hw_wheel_kd"], tau_ff = 0
    （若底层为纯力矩透传模式，可直接发送 hw_cmd["hw_leg_tau"] 与 hw_cmd["hw_wheel_tau"]，建议在电机端保留 500~1000Hz 本地 PD）
    """
    _ = hw_cmd


def run_50hz_deploy_loop(mode: str = "rough", max_Debug_steps: int = 10) -> None:
    adapter = HardwareAdapter(DEPLOY_ROOT / "configs" / "hardware_mapping.yaml")
    ctrl = DogDeploymentController(
        deploy_root=DEPLOY_ROOT,
        mode=mode,  # 可选: "flat" | "rough" | "crawl" | "stepstone" | "full_obstacle"
        backend="auto",
        enable_startup_ramp=True,
        startup_duration_s=adapter.startup_duration_s,
        max_tilt_deg=adapter.max_tilt_deg,
    )
    print(f"[DEPLOY] Loaded mode='{mode}' via backend='{ctrl.backend_name}' @ {1.0 / ctrl.policy_dt:.0f} Hz")

    dt = ctrl.policy_dt  # 0.02s (50 Hz)
    next_tick = time.perf_counter()

    for step_idx in range(max_Debug_steps):
        raw = read_hardware_sensors()
        state = adapter.raw_hw_to_sensor_state(
            hw_quat=raw["quat"],
            hw_gyro_rad_s=raw["gyro"],
            hw_leg_q_12=raw["leg_q"],
            hw_leg_dq_12=raw["leg_dq"],
            hw_wheel_dq_4=raw["wheel_dq"],
            pointcloud_body_xyz=raw["pointcloud_body_xyz"],
        )
        cmd_vel = read_operator_command()

        pkt = ctrl.step(state, cmd_vel)
        hw_cmd = adapter.policy_cmd_to_hw_arrays(pkt)
        send_mit_motor_commands(hw_cmd)

        if step_idx in (0, max_Debug_steps - 1):
            print(
                f"  step={step_idx:4d} | state={pkt.mode_state:14s} | "
                f"FL_q_des={hw_cmd['hw_leg_q_des'][:3].round(3)} | wheel_dq_des={hw_cmd['hw_wheel_dq_des'].round(2)}"
            )

        next_tick += dt
        sleep_s = next_tick - time.perf_counter()
        if sleep_s > 0.0:
            time.sleep(sleep_s)
        else:
            next_tick = time.perf_counter()


if __name__ == "__main__":
    run_50hz_deploy_loop(mode="rough", max_Debug_steps=160)
