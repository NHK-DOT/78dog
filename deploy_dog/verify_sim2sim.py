"""纯独立 MuJoCo Sim2Sim 闭环验证脚本（零 mjlab / 零 rsl_rl 依赖！）。

功能：
1. 仅使用 ``deploy_dog/`` 目录下的导出模型（分别测试 ONNX / TorchScript / 纯 NumPy 三种推理后端）、
   配置文件 ``configs/*.json`` 与独立模型 ``robot_model/dog_deploy.xml``；
2. 以真实控制频率 50 Hz（物理步长 0.005s × decimation 4）闭环运行全部 5 个策略：
   - ``flat``          : 平地前向巡航 (vx = 0.60 m/s)
   - ``rough``         : 平地/盲走巡航 + 横摆转向测试 (vx = 0.55 m/s, wz = 0.35 rad/s)
   - ``crawl``         : 超低姿匍匐前进测试 (验证机身自动维持 ~0.21m 低高度不触地倾覆)
   - ``stepstone``     : 326 维地面雷达点云实时栅格化 + 闭环前进测试
   - ``full_obstacle`` : 347 维双雷达（含模拟低矮限高横梁点云触发主动下蹲！）闭环潜行测试
"""

from __future__ import annotations

import pathlib
import sys
import time
import mujoco
import numpy as np

DEPLOY_ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(DEPLOY_ROOT))

from inference.controller import DogDeploymentController, RobotSensorState


def load_mujoco_model(xml_path: pathlib.Path) -> mujoco.MjModel:
    """支持含中文或任意路径的 MuJoCo 模型加载。"""
    assets: dict[str, bytes] = {}
    root = xml_path.parent
    for p in root.rglob("*"):
        if p.is_file() and p.suffix.lower() != ".xml":
            assets[p.name] = p.read_bytes()
    return mujoco.MjModel.from_xml_string(xml_path.read_text(encoding="utf-8"), assets)


def extract_sim_sensor_state(
    mj_model: mujoco.MjModel,
    mj_data: mujoco.MjData,
    leg_qpos_adr: np.ndarray,
    leg_qvel_adr: np.ndarray,
    wheel_qvel_adr: np.ndarray,
    pointcloud_body_xyz: np.ndarray | None = None,
) -> RobotSensorState:
    quat_wxyz = mj_data.qpos[3:7].astype(np.float32).copy()
    # freejoint qvel[3:6] in MuJoCo is ALREADY angular velocity in body (root) frame!
    ang_vel_b = mj_data.qvel[3:6].astype(np.float32).copy()
    leg_q = mj_data.qpos[leg_qpos_adr].astype(np.float32).copy()
    leg_dq = mj_data.qvel[leg_qvel_adr].astype(np.float32).copy()
    wheel_dq = mj_data.qvel[wheel_qvel_adr].astype(np.float32).copy()
    return RobotSensorState(
        quat_wxyz=quat_wxyz,
        base_ang_vel_b=ang_vel_b,
        leg_pos_rad=leg_q,
        leg_vel_rad_s=leg_dq,
        wheel_vel_rad_s=wheel_dq,
        pointcloud_body_xyz=pointcloud_body_xyz,
    )


def build_synthetic_lidar_pointcloud(
    base_x: float,
    base_z: float,
    overhead_beam_world_z: float | None = None,
    beam_world_x_range: tuple[float, float] = (0.96, 1.84),
) -> np.ndarray:
    """构造机体系模拟 3D 点云（地面平坦点阵 + 可选真实世界坐标头顶限高横梁）以测试点云->栅格编码器。"""
    xs = np.linspace(-0.80, 0.80, 21, dtype=np.float32)
    ys = np.linspace(-0.50, 0.46, 13, dtype=np.float32)
    gx, gy = np.meshgrid(xs, ys, indexing="xy")
    gz = np.full_like(gx, -float(base_z))
    pts = [np.stack([gx.ravel(), gy.ravel(), gz.ravel()], axis=-1)]

    if overhead_beam_world_z is not None:
        bx_w = np.linspace(beam_world_x_range[0], beam_world_x_range[1], 12, dtype=np.float32)
        cx = bx_w - float(base_x)
        cx = cx[(cx >= -0.30) & (cx <= 1.00)]
        if len(cx) > 0:
            cy = np.linspace(-0.20, 0.20, 3, dtype=np.float32)
            bx, by = np.meshgrid(cx, cy, indexing="xy")
            bz = np.full_like(bx, float(overhead_beam_world_z - base_z))
            pts.append(np.stack([bx.ravel(), by.ravel(), bz.ravel()], axis=-1))

    return np.concatenate(pts, axis=0)


def run_mode_test(
    mj_model: mujoco.MjModel,
    mode: str,
    backend: str,
    cmd_vel: tuple[float, float, float],
    steps_50hz: int = 200,
    simulate_low_gantry: bool = False,
) -> dict[str, float]:
    ctrl = DogDeploymentController(DEPLOY_ROOT, mode=mode, backend=backend, enable_startup_ramp=False)
    mj_data = mujoco.MjData(mj_model)

    # Resolve joint qpos / qvel addresses from controller config names
    leg_names = ctrl.cfg["joints"]["leg_12_order"]
    wheel_names = ctrl.cfg["joints"]["wheel_4_order"]
    leg_jids = [mujoco.mj_name2id(mj_model, mujoco.mjtObj.mjOBJ_JOINT, n) for n in leg_names]
    wheel_jids = [mujoco.mj_name2id(mj_model, mujoco.mjtObj.mjOBJ_JOINT, n) for n in wheel_names]
    leg_qpos_adr = np.array([mj_model.jnt_qposadr[j] for j in leg_jids], dtype=np.int64)
    leg_qvel_adr = np.array([mj_model.jnt_dofadr[j] for j in leg_jids], dtype=np.int64)
    wheel_qvel_adr = np.array([mj_model.jnt_dofadr[j] for j in wheel_jids], dtype=np.int64)

    # Initialize nominal pose
    mujoco.mj_resetData(mj_model, mj_data)
    mj_data.qpos[0:3] = [0.0, 0.0, ctrl.nominal_height]
    mj_data.qpos[3:7] = [1.0, 0.0, 0.0, 0.0]
    mj_data.qpos[leg_qpos_adr] = ctrl.default_leg_pos
    mujoco.mj_forward(mj_model, mj_data)

    decimation = int(ctrl.cfg["timing"]["decimation"])
    infer_times_ms: list[float] = []
    min_base_z = 999.0
    mean_base_z_accum = 0.0

    for step_i in range(steps_50hz):
        base_x = float(mj_data.qpos[0])
        base_z = float(mj_data.qpos[2])
        pc = None
        if ctrl.needs_height_scan or ctrl.needs_ceiling_scan:
            # For full_obstacle, simulate approaching real Robocon2027.xml 0.290m gantry at x=[0.96, 1.84]!
            gantry_z = 0.29 if simulate_low_gantry else None
            pc = build_synthetic_lidar_pointcloud(base_x=base_x, base_z=base_z, overhead_beam_world_z=gantry_z)

        state = extract_sim_sensor_state(mj_model, mj_data, leg_qpos_adr, leg_qvel_adr, wheel_qvel_adr, pc)
        step_cmd = cmd_vel
        if mode == "full_obstacle":
            qw, qx, qy, qz = mj_data.qpos[3:7]
            yaw_cur = float(np.arctan2(2.0 * (qw * qz + qx * qy), 1.0 - 2.0 * (qy * qy + qz * qz)))
            step_cmd = ctrl.compute_corridor_guidance_command(cmd_vel[0], float(mj_data.qpos[1]), yaw_cur)
        t0 = time.perf_counter()
        pkt = ctrl.step(state, step_cmd)
        infer_times_ms.append((time.perf_counter() - t0) * 1000.0)

        assert not pkt.emergency_tripped, f"[{mode}/{backend}] Emergency tilt tripped at step {step_i}!"

        # Feed position targets [0..11] and velocity targets [12..15] into dog_deploy.xml actuators
        mj_data.ctrl[:12] = pkt.leg_pos_target_rad
        mj_data.ctrl[12:16] = pkt.wheel_vel_target_rad_s
        for _ in range(decimation):
            mujoco.mj_step(mj_model, mj_data)

        cur_z = float(mj_data.qpos[2])
        min_base_z = min(min_base_z, cur_z)
        mean_base_z_accum += cur_z

    dx = float(mj_data.qpos[0])
    dy = float(mj_data.qpos[1])
    end_z = float(mj_data.qpos[2])
    mean_z = mean_base_z_accum / steps_50hz
    avg_ms = float(np.mean(infer_times_ms[5:]))
    print(
        f"  [PASS] mode={mode:13s} | backend={ctrl.backend_name:14s} | "
        f"dx={dx:+5.2f}m, dy={dy:+5.2f}m | mean_z={mean_z:.3f}m (min_z={min_base_z:.3f}m, end_z={end_z:.3f}m) | "
        f"infer={avg_ms:.3f} ms/step"
    )
    return {"dx": dx, "mean_z": mean_z, "min_z": min_base_z, "avg_ms": avg_ms}


def main() -> int:
    xml_path = DEPLOY_ROOT / "robot_model" / "dog_deploy.xml"
    print(f"[SIM2SIM] Loading standalone MuJoCo model: {xml_path}")
    mj_model = load_mujoco_model(xml_path)

    print("[SIM2SIM] Running 4.0s (200 steps @ 50Hz) closed-loop verification across all 5 policies & 3 backends:")
    r_flat = run_mode_test(mj_model, "flat", "numpy", (0.60, 0.0, 0.0), steps_50hz=200)
    r_rough = run_mode_test(mj_model, "rough", "torchscript", (0.55, 0.0, 0.30), steps_50hz=200)
    r_crawl = run_mode_test(mj_model, "crawl", "onnx", (0.50, 0.0, 0.0), steps_50hz=200)
    r_stone = run_mode_test(mj_model, "stepstone", "numpy", (0.55, 0.0, 0.0), steps_50hz=200)
    r_full = run_mode_test(
        mj_model, "full_obstacle", "torchscript", (0.55, 0.0, 0.0), steps_50hz=200, simulate_low_gantry=True
    )

    assert r_flat["dx"] > 1.2, f"flat forward distance too low: {r_flat['dx']}"
    assert r_rough["dx"] > 0.8, f"rough forward distance too low: {r_rough['dx']}"
    assert r_crawl["dx"] > 1.0 and r_crawl["mean_z"] < 0.26, f"crawl failed height/progress check: {r_crawl}"
    assert r_stone["dx"] > 1.2, f"stepstone forward distance too low: {r_stone['dx']}"
    assert r_full["dx"] > 1.2 and r_full["min_z"] < 0.26, (
        f"full_obstacle failed progress or active 0.29m gantry crouch check: {r_full}"
    )

    print("[SUCCESS] All 5 exported models + standalone controller passed closed-loop Sim2Sim verification!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
