"""Run the exported full_obstacle actor on the current 48 V CAD dog and RC field."""
import argparse
import csv
import json
import math
import sys
from contextlib import ExitStack
from collections import defaultdict
from pathlib import Path

import mujoco
import numpy as np

from motor_limits import limit_h55, limit_im6014
from rc_sensor_model import cached_ramp_robot
from run_rc_course import COURSE, START_QUAT


# A centreline itinerary, not an automatic contact/referee scoring system.
STAGES = {
    "slalom": [(2.8, -1.88), (3.2, -1.43), (4.1, -2.34), (5.0, -1.43),
               (5.56, -1.80), (6.20, -2.18), (6.34, -1.83), (5.46, -0.98),
               (6.34, -0.08), (5.90, 0.32)],
    "stones": [(6.55, 0.88), (6.60, 2.0), (5.925, 2.0), (3.225, 2.0), (2.46, 2.0)],
    "wall": [(1.80, 2.0), (0.64, 2.0)],
    "bridge": [(-0.08, 2.0), (-2.0, 2.0), (-3.93, 2.0)],
    "pit": [(-4.87, 1.88), (-5.88, 1.88), (-5.88, 0.84), (-5.88, -0.06)],
    "ravine": [(-5.98, -0.50), (-5.98, -1.97), (-4.82, -1.97), (-3.44, -1.97)],
    "tires": [(-3.35, -1.83), (-1.85, -1.83), (-0.32, -1.83)],
    "gantry": [(0.10, -1.92), (1.00, -1.92), (1.96, -1.92)],
    "return": [(1.98, -0.72), (0.0, 0.0)],
}
# All exits face +X. First two coordinates are a clear ground start; the last
# target extends beyond the exit so the entire collision envelope can clear it.
ISOLATED = {
    "stones": ((2.21, 2.00), [(6.83, 2.00)], 6.325),
    "wall": ((0.10, 2.00), [(1.89, 2.00)], 1.24),
    "bridge": ((-3.94, 2.00), [(0.05, 2.00)], -0.50),
    "pit": ((-5.88, -0.09), [(-5.88, 1.88), (-3.82, 1.88)], -4.38),
    "ravine": ((-5.98, -0.04), [(-5.98, -1.97), (-3.22, -1.97)], -3.78),
    "tires": ((-3.365, -1.83), [(-0.18, -1.83)], -0.75),
    "gantry": ((-0.05, -1.92), [(2.05, -1.92)], 1.44),
}
# Columns express forward, left and up of the policy in the CAD chassis frame.
CAD_FROM_POLICY = np.array([[0., -1., 0.], [1., 0., 0.], [0., 0., 1.]])
LEGS = dict(FL="左前", FR="右前", RL="左后", RR="右后")
PARTS = dict(hip="髋", thigh="大腿", calf="小腿", wheel="轮")


def joint_map(model, config):
    """Resolve policy order and signs from compiled CAD axes at zero pose."""
    zero = mujoco.MjData(model)
    mujoco.mj_forward(model, zero)
    names = config["leg_12_order"] + config["wheel_4_order"]
    ids, signs = [], []
    for name in names:
        leg, part, _ = name.split("_")
        j = model.joint(LEGS[leg] + PARTS[part] + "_joint").id
        direction = CAD_FROM_POLICY @ config["joint_axes_in_base_frame"][name]
        alignment = zero.xaxis[j] @ direction
        if not np.isclose(abs(alignment), 1.0, atol=1e-6):
            raise ValueError(f"CAD and policy joint axes disagree for {name}: {alignment}")
        ids.append(j)
        signs.append(np.sign(alignment))
    return model.jnt_qposadr[ids], model.jnt_dofadr[ids], np.asarray(signs)


class FieldScan:
    """Yaw-aligned ideal rays cast into the current field's collision surfaces."""
    def __init__(self, config):
        self.model = mujoco.MjModel.from_xml_path(str(COURSE))
        self.data = mujoco.MjData(self.model)
        # Only this separate ray model uses custom group numbers.
        self.model.geom_group[:] = (self.model.geom_contype | self.model.geom_conaffinity) != 0
        self.mask = np.array([0, 1, 0, 0, 0, 0], dtype=np.uint8)
        mujoco.mj_forward(self.model, self.data)
        self.grids = []
        for label in ("height_scan", "ceiling_scan"):
            spec = config[label]
            x, y = np.meshgrid(spec["x_coords_m"], spec["y_coords_m"])
            self.grids.append((np.column_stack([x.ravel(), y.ravel()]), spec))

    def sample(self, xyz, yaw):
        c, s = math.cos(yaw), math.sin(yaw)
        rotation = np.array([[c, s], [-s, c]])
        values = []
        for grid, spec in self.grids:
            origins = np.empty((len(grid), 3))
            origins[:, :2] = grid @ rotation + xyz[:2]
            offset = spec["z_offset_m"]
            origins[:, 2] = xyz[2] + offset
            direction = np.asarray(spec["ray_direction_local"], dtype=float)
            distances = np.fromiter(
                (mujoco.mj_ray(self.model, self.data, p, direction, self.mask, True, -1, None)
                 for p in origins), dtype=float, count=len(grid))
            # The ceiling observation is relative to the base, its ray starts 15 cm lower.
            relative = np.where(distances < 0, spec["miss_value"], distances + direction[2] * offset)
            values.append(np.clip(relative, *spec["clip"]))
        return values


def steering(delta, yaw, speed):
    error = math.remainder(math.atan2(delta[1], delta[0]) - yaw, 2 * math.pi)
    # Orient towards the waypoint; limit translational overshoot near corners.
    forward = min(speed, 1.8 * np.linalg.norm(delta)) * max(0., math.cos(error))
    return (forward, 0., np.clip(1.6 * error, -1., 1.))


class ContactTrace:
    def __init__(self, file, robot):
        self.robot = robot
        m = robot.model
        self.writer = csv.writer(file)
        self.wheels = [next(g for g in robot.wheel_geoms if m.geom_bodyid[g] == m.body(leg + "轮").id)
                       for leg in LEGS.values()]
        self.geom_names = [m.geom(i).name or f"#geom{i}" for i in range(m.ngeom)]
        self.body_names = [m.body(i).name for i in range(m.nbody)]
        self.force = np.zeros(6)
        self.writer.writerow(["time_s", "base_x_m", "base_y_m", "base_z_m",
                              *(leg + "_" + axis for leg in LEGS for axis in "xyz"), "contacts_json"])

    def record(self, stamp):
        r = self.robot
        m, d = r.model, r.data
        contacts = []
        for i, c in enumerate(d.contact):
            a, b = c.geom
            ba, bb = m.geom_bodyid[c.geom]
            if c.efc_address < 0 or (ba == 0) == (bb == 0):
                continue
            mujoco.mj_contactForce(m, d, i, self.force)
            if self.force[0] <= 0:
                continue
            body, field, normal = (bb, a, c.frame[:3]) if ba == 0 else (ba, b, -c.frame[:3])
            numbers = np.round(np.r_[c.pos, normal, self.force[0]], 7)
            contacts.append([self.body_names[body], self.geom_names[field], *numbers.tolist()])
        self.writer.writerow([round(stamp, 6), *np.round(d.xpos[r.chassis], 8),
                              *np.round(d.geom_xpos[self.wheels].ravel(), 8),
                              json.dumps(contacts, ensure_ascii=False, separators=(",", ":"))])


def rear_extent_x(model, data, geoms):
    # World X minimum of the oriented collision bounding boxes. Conservative for meshes.
    axes = data.geom_xmat[geoms, :3]
    centres = data.geom_xpos[geoms, 0] + (axes * model.geom_aabb[geoms, :3]).sum(axis=1)
    return (centres - (np.abs(axes) * model.geom_aabb[geoms, 3:]).sum(axis=1)).min()


class StoneWheelContact:
    """Oracle for an isolated A/B test on the six flat stepping-stone tops."""

    def __init__(self, robot):
        model = robot.model
        self.wheel_index = {model.body(leg + "轮").id: i for i, leg in enumerate(LEGS.values())}
        self.top_z = {i: robot.data.geom_xpos[i, 2] + model.geom_size[i, 2]
                      for i in range(model.ngeom) if model.geom(i).name.startswith("stepping_stones_")}
        self.support = np.zeros(4, dtype=bool)
        self.force = np.zeros(6)
        self.velocity = np.zeros(6)

    def sample(self, model, data):
        # mj_step leaves contacts, cvel and geometry transforms from the same pre-integration state.
        # The stones are fixed. Evaluate the wheel material velocity at each contact point.
        loads, slip = np.zeros(4), np.zeros(4)
        for i, contact in enumerate(data.contact):
            a, b = contact.geom
            if a in self.top_z:
                stone, wheel, normal = a, b, contact.frame[:3]
            elif b in self.top_z:
                stone, wheel, normal = b, a, -contact.frame[:3]
            else:
                continue
            idx = self.wheel_index.get(model.geom_bodyid[wheel])
            if (idx is None or contact.efc_address < 0 or normal[2] <= 0.95
                    or abs(contact.pos[2] - self.top_z[stone]) > 0.005):
                continue
            mujoco.mj_contactForce(model, data, i, self.force)
            if self.force[0] <= 0:
                continue
            mujoco.mj_objectVelocity(model, data, mujoco.mjtObj.mjOBJ_GEOM, wheel, self.velocity, 0)
            v = self.velocity[3:] + np.cross(self.velocity[:3], contact.pos - data.geom_xpos[wheel])
            tangent = v - np.dot(v, normal) * normal
            loads[idx] += self.force[0]
            slip[idx] += self.force[0] * np.linalg.norm(tangent)
        self.support[:] = loads > 0
        return (slip[self.support] / loads[self.support]).sum()


def run(args, bus=None):
    from inference.controller import DogDeploymentController, RobotSensorState

    ctrl = DogDeploymentController(args.deploy_root, mode=args.policy, backend="numpy")
    multirate = args.terrain_source == "multirate"
    fused = args.terrain_source in ("fused", "multirate")
    head = args.terrain_source == "head" or fused
    if fused:
        from rc_fused_scan import FusedHeadScan, InertialCourseRobot
        robot = InertialCourseRobot(parallel_meshes=False)
    else:
        robot = cached_ramp_robot()
    model, d = robot.model, robot.data
    # Use the same terrain acquisition and physically admissible standing start
    # for all actors. Each deployment config selects its own observation terms.
    reference = json.loads((args.deploy_root / "configs/full_obstacle.json").read_text())
    specs = reference["observations"]["ray_sensors"]
    for name, spec in ctrl.cfg["observations"]["ray_sensors"].items():
        if spec != specs[name]:
            raise ValueError(f"{args.policy} requires an incompatible {name} grid")
    pos, dof, signs = joint_map(model, ctrl.cfg["joints"])
    mujoco.mj_resetData(model, d)
    start = np.zeros(2)
    d.qpos[:3] = (0., 0., reference["robot_geometry"]["nominal_base_height_m"])
    d.qpos[3:7] = START_QUAT
    if args.obstacle:
        start, route, exit_x = ISOLATED[args.obstacle]
        start = np.asarray(start)
        targets = [(args.obstacle, np.asarray(point)) for point in route]
        direction = targets[0][1] - start
        cad_yaw = math.atan2(direction[1], direction[0]) - math.pi / 2
        d.qpos[:2] = start
        d.qpos[3:7] = [math.cos(cad_yaw / 2), 0., 0., math.sin(cad_yaw / 2)]
        collision_geoms = np.flatnonzero((model.geom_bodyid != 0) & (model.geom_contype | model.geom_conaffinity != 0))
    else:
        targets = [(stage, np.asarray(point)) for stage, points in STAGES.items() for point in points]
    d.qpos[pos[:12]] = signs[:12] * np.array(reference["joints"]["default_leg_joint_pos_rad"], dtype=np.float32)
    mujoco.mj_forward(model, d)
    wheel_trial = getattr(args, "stone_wheel_control", None)
    stone_contact = StoneWheelContact(robot) if wheel_trial else None
    feedback = None
    if bus is not None:
        bus.command(d.qpos[pos[:12]], np.zeros(12), np.zeros(12))
        feedback = bus.feedback(d.qpos[pos[:12]], d.qvel[dof[:12]], np.zeros(12))
    substeps = round(ctrl.policy_dt / model.opt.timestep)
    if not np.isclose(substeps * model.opt.timestep, ctrl.policy_dt):
        raise ValueError("Policy period must be a multiple of the scene timestep")
    index = 0
    pose_cols = ["base_x_m", "base_y_m", "base_z_m", "base_qw", "base_qx", "base_qy", "base_qz"]
    pose_cols += [model.joint(j).name + "_rad" for j in range(model.njnt)
                  if model.jnt_type[j] == mujoco.mjtJoint.mjJNT_HINGE]
    columns = ["time_s", *pose_cols, "target_stage", "waypoints_reached", "distance_to_target_m",
               "cmd_vx_m_s", "cmd_vy_m_s", "cmd_wz_rad_s", "tilt_deg", "leg_clipped_fraction",
               "wheel_clipped_fraction", "leg_peak_applied_nm", "wheel_peak_applied_nm",
               "virtual_tx_frames", "virtual_rx_frames", "status"]
    if stone_contact:
        columns += ["stone_supported_wheel_steps", "stone_slip_speed_sum_m_s",
                    "stone_abs_wheel_speed_sum_rad_s", "stone_braked_wheel_steps"]
    args.csv.parent.mkdir(parents=True, exist_ok=True)
    with ExitStack() as files:
        if head:
            from rc_policy_head_scan import HeadPolicyScan
            from rc_head_sensors import MOUNTS, reference_mounts
            mounts = reference_mounts(MOUNTS["lidar"][0], args.lidar_tilt, args.camera_down)
            if fused:
                initial_yaw = math.atan2(direction[1], direction[0]) if args.obstacle else 0.
                scan = FusedHeadScan(robot, specs, mounts,
                                     [*start, reference["robot_geometry"]["nominal_base_height_m"]], initial_yaw,
                                     (args.camera_hz or 30) if multirate else None)
            else:
                scan = HeadPolicyScan(robot, specs, mounts)
            files.callback(scan.close)
        else:
            scan = FieldScan(specs)
        diagnostics = None
        if args.sensor_diagnostics:
            args.sensor_diagnostics.parent.mkdir(parents=True, exist_ok=True)
            diag_file = files.enter_context(args.sensor_diagnostics.open("xb"))
            diagnostics = defaultdict(list)
        f = files.enter_context(args.csv.open("x", newline="", encoding="utf-8"))
        trace = None
        if args.contacts:
            args.contacts.parent.mkdir(parents=True, exist_ok=True)
            trace = ContactTrace(files.enter_context(args.contacts.open("x", newline="", encoding="utf-8")), robot)
        writer = csv.writer(f)
        writer.writerow(columns)
        last_stage = None
        deadline = 25 if args.obstacle else 180
        for tick in range(round(deadline / ctrl.policy_dt) + 1):
            # mj_step advances qpos after its last kinematics update. Rays and IMU need the current pose.
            mujoco.mj_kinematics(model, d)
            rotation = d.xmat[robot.chassis].reshape(3, 3) @ CAD_FROM_POLICY
            truth_yaw = math.atan2(rotation[1, 0], rotation[0, 0])
            if fused:
                height, ceiling = scan.sample_estimate(diagnostics is not None)
                rotation = scan.rotation
            nav_xy = scan.position[:2] if fused else d.qpos[:2]
            quat = np.empty(4)
            mujoco.mju_mat2Quat(quat, rotation.ravel())
            yaw = math.atan2(rotation[1, 0], rotation[0, 0])
            tilt = math.degrees(math.acos(np.clip(rotation[2, 2], -1., 1.)))
            stage, target = targets[min(index, len(targets) - 1)]
            delta = target - nav_xy
            origin = targets[index - 1][1] if index else start
            reached = np.linalg.norm(delta) < 0.12
            if args.obstacle:
                # Turn at the bend. Stop at the last station only after the
                # complete dog crosses the exit plane; lateral validity is judged from contacts.
                reached = index < len(targets) - 1 and (reached or np.dot(delta, target - origin) <= 0)
            if index < len(targets) and reached:
                index += 1
                stage, target = targets[min(index, len(targets) - 1)]
                delta = target - nav_xy
            if stage != last_stage:
                print(f"{d.time:.2f}s stage={stage}, waypoint={index + 1}", flush=True)
                last_stage = stage
            speed = 0.38 if stage == "stones" else 0.55
            if index == len(targets):
                cmd = (0., 0., 0.)
            elif args.guidance == "point":
                cmd = steering(delta, yaw, speed)
            else:
                origin = targets[index - 1][1] if index else start
                path = target - origin
                heading = math.atan2(path[1], path[0])
                cross_track = (nav_xy[1] - origin[1]) * math.cos(heading) - (nav_xy[0] - origin[0]) * math.sin(heading)
                cmd = ctrl.compute_corridor_guidance_command(
                    speed, cross_track, math.remainder(yaw - heading, 2 * math.pi), stage == "stones")
            if not fused:
                height, ceiling = scan.sample(d.qpos[:3], yaw)
            leg_q = feedback.q if feedback is not None else d.qpos[pos[:12]]
            leg_dq = feedback.dq if feedback is not None else d.qvel[dof[:12]]
            state = RobotSensorState(quat, scan.gyro if fused else CAD_FROM_POLICY.T @ d.qvel[3:6],
                                     signs[:12] * leg_q, signs[:12] * leg_dq,
                                     signs[12:] * d.qvel[dof[12:]], height, ceiling)
            if diagnostics is not None:
                # Capture the same unmodified input before step advances the previous-action buffer.
                diagnostics["obs"].append(ctrl.build_observation(state, cmd))
            packet = ctrl.step(state, cmd)
            if diagnostics is not None:
                sample = dict(time_s=d.time, height_scan=height, ceiling_scan=ceiling,
                              leg_target_rad=packet.leg_pos_target_rad, leg_q_rad=state.leg_pos_rad,
                              wheel_target_rad_s=packet.wheel_vel_target_rad_s, cmd=cmd,
                              raw_action=packet.raw_policy_action, mode_state=packet.mode_state,
                              quat_wxyz=quat, base_xyz=d.qpos[:3].copy())
                if head:
                    sample.update(scan.stats, ground_valid=scan.ground_valid, ceiling_valid=scan.ceiling_valid)
                if fused:
                    sample.update(estimated_xyz=scan.position.copy(), estimated_yaw=yaw, truth_yaw=truth_yaw,
                                  ground_age_s=scan.ground_age_s)
                for name, value in sample.items():
                    diagnostics[name].append(value)
            status = "running"
            if not np.isfinite(d.qpos).all() or not np.isfinite(d.qvel).all() or np.any(d.warning.number):
                status = "numerical_error"
            elif packet.emergency_tripped:
                status = "emergency_tilt"
            elif abs(d.qpos[0]) > 7 or abs(d.qpos[1]) > 3:
                status = "base_left_field"
            elif args.obstacle and rear_extent_x(model, d, collision_geoms) > exit_x:
                status = "exit_plane_crossed"
            elif index == len(targets) and np.linalg.norm(delta) < 0.12 and np.linalg.norm(d.qvel[:6]) < 0.1:
                status = "waypoints_and_stop"
            elif tick * ctrl.policy_dt >= deadline:
                status = f"{deadline}s_timeout"
            row = [round(d.time, 6), *np.round(d.qpos, 9), stage, index, round(np.linalg.norm(delta), 6),
                   *np.round(cmd, 6), round(tilt, 6)]
            if status != "running":
                if diagnostics is not None:
                    metadata = {"source": args.terrain_source, "policy": args.policy}
                    if head:
                        metadata.update(lidar_tilt_deg=args.lidar_tilt, camera_down_deg=np.rad2deg(
                            np.arcsin(np.clip(-mounts["camera"][1][2, 2], -1., 1.))))
                    if multirate:
                        metadata.update(camera_hz=scan.camera_hz, lidar_hz=10)
                    np.savez_compressed(diag_file, **metadata, **diagnostics)
                if trace:
                    mujoco.mj_forward(model, d)
                    trace.record(d.time)
                writer.writerow([*row, "", "", "", "", bus.frames_tx if bus else 0,
                                 bus.frames_rx if bus else 0, status] + ([""] * 4 if stone_contact else []))
                print(f"{status}: {d.time:.3f}s xy={d.qpos[:2]} tilt={tilt:.2f}deg "
                      f"waypoints={index}/{len(targets)}, stage={stage}, csv={args.csv}", flush=True)
                return status
            # Hold the target, close the impedance loop at each physical step with tau_ff = 0.
            clipped = np.zeros(16, dtype=int)
            support_steps = brake_steps = 0
            slip_sum = spin_sum = 0.
            peak = np.zeros(2)
            leg_target = signs[:12] * packet.q_des_16[:12]
            dq_target = signs * packet.dq_des_16
            kp, kd = packet.kp_16[:12], packet.kd_16.copy()
            tau_ff = np.zeros(12)
            if bus is not None:
                wire = bus.command(leg_target, kp, kd[:12])
                leg_target, dq_target[:12], kp, kd[:12], tau_ff = wire.q, wire.dq, wire.kp, wire.kd, wire.tau_ff
            for _ in range(substeps):
                if multirate:
                    scan.sample_sensors()
                vel = d.qvel[dof]
                requested = kd * (dq_target - vel)
                if wheel_trial == "brake":
                    support = stone_contact.support
                    requested[12:] = kd[12:] * (np.where(support, 0., dq_target[12:]) - vel[12:])
                    brake_steps += np.count_nonzero(support)
                requested[:12] += kp * (leg_target - d.qpos[pos[:12]]) + tau_ff
                requested = np.clip(requested, -packet.tau_limit_16, packet.tau_limit_16)
                leg = limit_im6014(requested[:12], vel[:12])
                wheel = limit_h55(requested[12:], vel[12:])
                applied = np.concatenate([leg, wheel])
                clipped += np.abs(applied - requested) > 1e-6
                peak = np.maximum(peak, (np.max(np.abs(leg)), np.max(np.abs(wheel))))
                d.qfrc_applied[dof] = applied
                mujoco.mj_step(model, d)
                if head:
                    scan.after_step()
                if stone_contact:
                    slip_sum += stone_contact.sample(model, d)
                    support_steps += np.count_nonzero(stone_contact.support)
                    spin_sum += np.abs(vel[12:][stone_contact.support]).sum()
                if trace:
                    # Contacts, forces and FK in mj_step are evaluated at the pre-integration state.
                    trace.record(d.time - model.opt.timestep)
            if bus is not None:
                feedback = bus.feedback(d.qpos[pos[:12]], d.qvel[dof[:12]], leg)
            metrics = [support_steps, slip_sum, spin_sum, brake_steps] if stone_contact else []
            writer.writerow([*row, round(clipped[:12].mean() / substeps, 5),
                             round(clipped[12:].mean() / substeps, 5), *np.round(peak, 5),
                             bus.frames_tx if bus else 0, bus.frames_rx if bus else 0, status, *metrics])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--deploy-root", type=Path, required=True, help="Extracted deploy_dog directory")
    parser.add_argument("--guidance", choices=("corridor", "point"), default="corridor")
    parser.add_argument("--virtual-485", action="store_true", help="Use 12 simulated RS485 IM6014 endpoints")
    parser.add_argument("--sdk", type=Path, help="Built IM6014 SDK with native Python binding")
    parser.add_argument("--csv", type=Path, required=True, help="New trajectory and diagnostics CSV")
    parser.add_argument("--obstacle", choices=tuple(ISOLATED), help="Start a single obstacle at its entry")
    parser.add_argument("--policy", choices=("full_obstacle", "stepstone", "crawl"), default="full_obstacle")
    parser.add_argument("--lidar-tilt", type=float, default=30.,
                        help="Rigid rig tilt forward from vertical in degrees (default 30)")
    parser.add_argument("--camera-down", type=float,
                        help="Camera optical-axis depression in degrees; default follows the rigid rig")
    parser.add_argument("--terrain-source", choices=("head", "fused", "multirate", "ideal"), default="head",
                        help="Head returns, fused mapping, independent LiDAR/depth clocks, or ideal field rays")
    parser.add_argument("--camera-hz", type=int, choices=(30, 60, 90),
                        help="D435 depth rate in multirate mode (default 30); MID-360S registration runs at 10 Hz")
    parser.add_argument("--sensor-diagnostics", type=Path,
                        help="Save the per-tick policy input, motor targets and observed joints in a new NPZ")
    parser.add_argument("--contacts", type=Path, help="New CSV with every physical step and contact force")
    parser.add_argument("--stone-wheel-control", choices=("observe", "brake"),
                        help="Measure slip on small stone tops; brake sets supported wheels' target speed to zero")
    options = parser.parse_args()
    if options.camera_hz is not None and options.terrain_source != "multirate":
        parser.error("--camera-hz requires --terrain-source multirate")
    if not -90 <= options.lidar_tilt <= 90 or (options.camera_down is not None and
                                                not -90 <= options.camera_down <= 90):
        parser.error("Sensor angles must be finite and within [-90, 90] degrees")
    if options.terrain_source == "ideal" and (options.lidar_tilt != 30 or options.camera_down is not None):
        parser.error("Sensor angles require --terrain-source head, fused or multirate")
    if options.stone_wheel_control and options.obstacle != "stones":
        parser.error("--stone-wheel-control requires --obstacle stones")
    sys.path.insert(0, str(options.deploy_root.resolve()))
    if options.virtual_485:
        from rc_policy_485 import DEFAULT_SDK, VirtualMotorBus
        with VirtualMotorBus(options.sdk or DEFAULT_SDK) as motor_bus:
            outcome = run(options, motor_bus)
    else:
        outcome = run(options)
    sys.exit(0 if outcome in ("waypoints_and_stop", "exit_plane_crossed") else 2)
