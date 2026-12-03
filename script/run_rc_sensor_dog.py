"""Drive the MuJoCo robot and publish head-mounted returns and poses to ROS 2."""

from collections import deque
import faulthandler
import json
import signal
import time

import glfw
import mujoco
import mujoco.viewer
import numpy as np
import rclpy
from geometry_msgs.msg import PoseStamped, TransformStamped
from nav_msgs.msg import Path
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, qos_profile_sensor_data
from sensor_msgs.msg import JointState, PointCloud2
from sensor_msgs_py.point_cloud2 import create_cloud_xyz32
from std_msgs.msg import Header, String
from tf2_ros import StaticTransformBroadcaster, TransformBroadcaster

from rc_head_sensors import HeadSensors, MOUNTS, draw_sensors, sensor_poses
from run_rc_course import CourseRobot, Route, motion, start_pose
from plot_jump_trace import JOINTS, LEGS


def transform(parent, child, position, rotation, stamp):
    msg = TransformStamped(header=Header(frame_id=parent, stamp=stamp), child_frame_id=child)
    t, q = msg.transform.translation, msg.transform.rotation
    t.x, t.y, t.z = map(float, position)
    quat = np.empty(4)
    mujoco.mju_mat2Quat(quat, rotation.ravel())
    q.w, q.x, q.y, q.z = map(float, quat)
    return msg


class SensorsNode(Node):
    def __init__(self):
        super().__init__("rc_sensor_dog")
        self.scanner = HeadSensors()
        self.dynamic_tf = TransformBroadcaster(self)
        self.mounts_tf = StaticTransformBroadcaster(self)
        self.clouds = {name: self.create_publisher(PointCloud2, "/rc/demo/" + name, qos_profile_sensor_data)
                       for name in MOUNTS}
        self.mounts_tf.sendTransform([transform("base_link", name + "_frame", *pose, self.get_clock().now().to_msg())
                                      for name, pose in MOUNTS.items()])
        self.path_pub = self.create_publisher(Path, "/rc/path", QoSProfile(depth=1,
                                                durability=DurabilityPolicy.TRANSIENT_LOCAL))
        self.path = deque(maxlen=600)
        self.joints_pub = self.create_publisher(JointState, "/rc/joint_states", qos_profile_sensor_data)
        self.status_pub = self.create_publisher(String, "/rc/run_status", qos_profile_sensor_data)

    def scan(self, robot, base, axes, poses):
        stamp = self.get_clock().now().to_msg()
        tf = transform("map", "base_link", base, axes, stamp)
        self.dynamic_tf.sendTransform(tf)
        if self.scanner.scan_number % 5 == 0:
            pose = PoseStamped(header=tf.header)
            pose.pose.position.x, pose.pose.position.y, pose.pose.position.z = map(float, base)
            pose.pose.orientation = tf.transform.rotation
            self.path.append(pose)
            self.path_pub.publish(Path(header=tf.header, poses=list(self.path)))
        counts = {}
        for name, (xyz, rot) in poses.items():
            points = self.scanner.sample(robot, xyz, rot, name)
            header = Header(frame_id=name + "_frame", stamp=stamp)
            self.clouds[name].publish(create_cloud_xyz32(header, points))
            counts[name] = len(points)
        return counts


def main():
    faulthandler.register(signal.SIGUSR1)
    rclpy.init()
    node = SensorsNode()
    robot = CourseRobot("ramp")
    data = robot.data
    names = [leg + part + "_joint" for leg in LEGS for part in JOINTS]
    joints = [robot.model.joint(name) for name in names]
    dofs = [joint.dofadr[0] for joint in joints]
    addresses = [joint.qposadr[0] for joint in joints]
    route = Route("ramp")
    start_y = start_pose("ramp")[0][1]
    returning = False
    bottom_time = None
    keys = deque()
    paused = False
    counts = {"lidar": 0, "camera": 0}
    tick = 0
    with mujoco.viewer.launch_passive(robot.model, data, key_callback=keys.append,
                                      show_left_ui=False, show_right_ui=False) as viewer:
        with viewer.lock():
            viewer.cam.azimuth, viewer.cam.elevation, viewer.cam.distance = 25, -20, 2.75
        while viewer.is_running() and rclpy.ok():
            start = time.monotonic()
            while keys:
                if keys.popleft() == glfw.KEY_SPACE:
                    paused = not paused
            if not paused:
                with viewer.lock():
                    for step in range(10):
                        if not returning:
                            target = motion(robot, route)
                            if route.arrival is not None and data.time - route.arrival > 1.5:
                                returning = True
                        else:
                            # Back down facing uphill; settle at the foot before the next pass.
                            y_error = start_y - data.qpos[1]
                            heading = np.arctan2(data.xmat[robot.chassis, 4], data.xmat[robot.chassis, 1])
                            error = np.arctan2(np.sin(-np.pi / 2 - heading), np.cos(-np.pi / 2 - heading))
                            target = np.array([-np.clip(1.6 * y_error, 0, 0.5), 0, np.clip(error, -0.3, 0.3), 0])
                            if y_error < 0.09:
                                target[:] = 0
                                bottom_time = data.time if bottom_time is None else bottom_time
                                if data.time - bottom_time > 1.3:
                                    returning, bottom_time = False, None
                                    route = Route("ramp")
                                    route.deadline += data.time
                        if step == 9 and tick % 5 == 0:
                            pre_speed = data.qvel[dofs].copy()
                        robot.drive(target)
                    mujoco.mj_forward(robot.model, data)
                    base, axes, poses = sensor_poses(robot)
                    if tick % 5 == 0:
                        counts = node.scan(robot, base, axes, poses)
                        node.joints_pub.publish(JointState(
                            header=Header(stamp=node.get_clock().now().to_msg(), frame_id="base_link"),
                            name=names, position=data.qpos[addresses].tolist(), velocity=pre_speed.tolist(),
                            effort=(data.qfrc_applied[dofs] + data.qfrc_actuator[dofs]).tolist()))
                        node.status_pub.publish(String(data=json.dumps({
                            "sim_time": data.time, "phase": "下坡" if returning else ("平台停车" if route.arrival else "上坡"),
                            "pitch": float(np.rad2deg(np.arcsin(np.clip(axes[2, 0], -1, 1)))),
                            "x": float(base[0]), "y": float(base[1]), "lidar": counts["lidar"], "camera": counts["camera"]
                        })))
                    draw_sensors(viewer.user_scn, poses)
                    viewer.cam.lookat[:] = base + [0, 0, 0.03]
                tick += 1
                if tick % 500 == 1:
                    node.get_logger().info(f"Sensor run t={data.time:.2f} s, y={base[1]:.3f} m")
                pitch = np.rad2deg(np.arcsin(np.clip(axes[2, 0], -1, 1)))
                status = "descending" if returning else ("on deck" if route.arrival else "climbing")
                viewer.set_texts((None, None, f"78dog   {data.time:.1f} s   {status}   pitch {pitch:+.1f} deg\n"
                    f"MID-360L  {counts['lidar']}/10000      D435i  {counts['camera']}/6400", ""))
                viewer.sync()
            time.sleep(max(0.002, 0.020 - (time.monotonic() - start)))
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
