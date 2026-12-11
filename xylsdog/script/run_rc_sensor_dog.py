"""Drive the MuJoCo robot and publish head-mounted returns and poses to ROS 2."""

from collections import deque
from pathlib import Path as FilePath
import faulthandler
import json
import signal
import time
import xml.etree.ElementTree as ET

import mujoco
import numpy as np
import rclpy
from geometry_msgs.msg import PoseStamped, TransformStamped
from nav_msgs.msg import Path
from rclpy._rclpy_pybind11 import RCLError
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, qos_profile_sensor_data
from sensor_msgs.msg import Image, JointState, PointCloud2
from sensor_msgs_py.point_cloud2 import create_cloud_xyz32
from std_msgs.msg import Header, String
from std_srvs.srv import SetBool
from visualization_msgs.msg import Marker, MarkerArray
from rc_depth_camera import DepthCamera
from rc_observer_camera import VideoStream
from rc_scene_lines import robot_lines, scene_reference
from tf2_ros import StaticTransformBroadcaster, TransformBroadcaster

from rc_head_sensors import CHASSIS_TO_FLU, HeadSensors, MOUNTS, sensor_poses
from rc_sensor_model import cached_ramp_robot
from run_rc_course import Route, motion, start_pose
from plot_jump_trace import JOINTS, LEGS


def transform(parent, child, position, rotation, stamp):
    msg = TransformStamped(header=Header(frame_id=parent, stamp=stamp), child_frame_id=child)
    t, q = msg.transform.translation, msg.transform.rotation
    t.x, t.y, t.z = map(float, position)
    quat = np.empty(4)
    mujoco.mju_mat2Quat(quat, rotation.ravel())
    q.w, q.x, q.y, q.z = map(float, quat)
    return msg


def rviz_description(model):
    urdf = FilePath(__file__).resolve().parents[1] / "model/robot_fixed.urdf"
    description = ET.parse(urdf).getroot()
    visual_geoms = np.flatnonzero((model.geom_group == 1) & (model.geom_type == mujoco.mjtGeom.mjGEOM_MESH))
    colors = {model.mesh(model.geom_dataid[g]).name: model.geom_rgba[g] for g in visual_geoms}
    for visual in description.findall("link/visual"):
        mesh = visual.find("geometry/mesh")
        if mesh is not None and visual.find("material") is None:
            color = colors.get(FilePath(mesh.attrib["filename"]).stem)
            if color is not None:
                rgba = " ".join(map(str, color))
                material = ET.SubElement(visual, "material", name="mujoco_" + rgba.replace(" ", "_"))
                ET.SubElement(material, "color", rgba=rgba)
    for mesh in description.iter("mesh"):
        mesh.set("filename", (urdf.parent / mesh.attrib["filename"]).resolve(strict=True).as_uri())
    return description


class SensorsNode(Node):
    def __init__(self, robot):
        super().__init__("rc_sensor_dog")
        self.scanner = HeadSensors()
        self.dynamic_tf = TransformBroadcaster(self)
        self.mounts_tf = StaticTransformBroadcaster(self)
        self.clouds = {name: self.create_publisher(PointCloud2, "/rc/demo/" + name, qos_profile_sensor_data)
                       for name in MOUNTS}
        stamp = self.get_clock().now().to_msg()
        chassis = robot.model.body(robot.chassis).name
        self.mounts_tf.sendTransform([
            transform("base_link", chassis, np.zeros(3), CHASSIS_TO_FLU.T, stamp),
            *(transform("base_link", name + "_frame", *pose, stamp) for name, pose in MOUNTS.items()),
        ])
        description = rviz_description(robot.model)
        self.description_pub = self.create_publisher(String, "/robot_description",
            QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL))
        self.description_pub.publish(String(data=ET.tostring(description, encoding="unicode")))
        self.link_pairs = [(robot.model.body(joint.find("parent").attrib["link"]),
                            robot.model.body(joint.find("child").attrib["link"]))
                           for joint in description.findall("joint")]
        self.path_pub = self.create_publisher(Path, "/rc/path", QoSProfile(depth=1,
                                                durability=DurabilityPolicy.TRANSIENT_LOCAL))
        self.path = deque(maxlen=600)
        self.joints_pub = self.create_publisher(JointState, "/rc/joint_states", qos_profile_sensor_data)
        self.status_pub = self.create_publisher(String, "/rc/run_status", qos_profile_sensor_data)

        self.video_pub = self.create_publisher(Image, "/rc/mujoco/image", qos_profile_sensor_data)
        self.geometry_pub = self.create_publisher(Marker, "/rc/robot_lines", qos_profile_sensor_data)
        self.reference_pub = self.create_publisher(MarkerArray, "/rc/scene_reference",
            QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL))
        self.paused = False
        self.fault = None
        self.last_status = None
        self.create_service(SetBool, "/rc/pause", self.pause)

    def pause(self, request, response):
        if self.fault:
            response.message = self.fault
            return response
        self.paused = request.data
        if self.last_status is not None:
            self.last_status["paused"] = self.paused
            self.status_pub.publish(String(data=json.dumps(self.last_status)))
        response.success = True
        return response

    def scan(self, robot, base, axes, poses, stamp, depth):
        tf = transform("map", "base_link", base, axes, stamp)
        link_tf = [tf]
        for parent, child in self.link_pairs:
            parent_axes = robot.data.xmat[parent.id].reshape(3, 3)
            delta = robot.data.xpos[child.id] - robot.data.xpos[parent.id]
            rotation = parent_axes.T @ robot.data.xmat[child.id].reshape(3, 3)
            link_tf.append(transform(parent.name, child.name, parent_axes.T @ delta, rotation, stamp))
        self.dynamic_tf.sendTransform(link_tf)
        if self.scanner.scan_number % 5 == 0:
            pose = PoseStamped(header=tf.header)
            pose.pose.position.x, pose.pose.position.y, pose.pose.position.z = map(float, base)
            pose.pose.orientation = tf.transform.rotation
            self.path.append(pose)
            self.path_pub.publish(Path(header=tf.header, poses=list(self.path)))
        counts = {}
        for name, (xyz, rot) in poses.items():
            points = self.scanner.finish_lidar(xyz, rot) if name == "lidar" else depth.points(robot, xyz, rot)
            header = Header(frame_id=name + "_frame", stamp=stamp)
            self.clouds[name].publish(create_cloud_xyz32(header, points))
            counts[name] = len(points)
        self.scanner.scan_number += 1
        return counts


def run(node, robot, observer, depth):
    data = robot.data
    names = [leg + part + "_joint" for leg in LEGS for part in JOINTS]
    joints = [robot.model.joint(name) for name in names]
    dofs = [joint.dofadr[0] for joint in joints]
    addresses = [joint.qposadr[0] for joint in joints]
    route = Route("ramp")
    start_y = start_pose("ramp")[0][1]
    returning = False
    bottom_time = None
    ids = [joint.id for joint in joints]
    node.reference_pub.publish(scene_reference(robot, node.get_clock().now().to_msg()))
    tick = 0
    while rclpy.ok():
        start = time.monotonic()
        rclpy.spin_once(node, timeout_sec=0)
        if node.paused:
            time.sleep(0.02)
            continue
        for step in range(10):
            if not returning:
                try:
                    target = motion(robot, route)
                except RuntimeError as error:
                    node.fault = str(error)
                    node.paused = True
                    node.get_logger().error(node.fault)
                    break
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
            if step == 9 and tick % 5 == 4:
                pre_speed = data.qvel[dofs].copy()
            robot.drive(target)
            node.scanner.trace_step(robot)
        mujoco.mj_forward(robot.model, data)
        base, axes, poses = sensor_poses(robot)
        observer.submit(data.qpos)
        if tick % 5 == 4 or node.fault:
            stamp = node.get_clock().now().to_msg()
            if not node.scanner.lidar_hits:
                node.scanner.lidar_hits.append(np.empty((0, 3)))
            counts = node.scan(robot, base, axes, poses, stamp, depth)
            if node.geometry_pub.get_subscription_count():
                node.geometry_pub.publish(robot_lines(robot, ids, stamp))
            node.joints_pub.publish(JointState(
                header=Header(stamp=stamp, frame_id="base_link"),
                name=names, position=data.qpos[addresses].tolist(), velocity=(data.qvel[dofs] if node.fault else pre_speed).tolist(),
                effort=(data.qfrc_applied[dofs] + data.qfrc_actuator[dofs]).tolist()))
            node.last_status = {
                "fault": node.fault, "paused": node.paused,
                "sim_time": data.time, "phase": "下坡" if returning else ("平台停车" if route.arrival else "上坡"),
                "lidar_active": True, "lidar_source": "实测方向",
                "pitch": float(np.rad2deg(np.arcsin(np.clip(axes[2, 0], -1, 1)))),
                "x": float(base[0]), "y": float(base[1]), "lidar": counts["lidar"], "camera": counts["camera"]
            }
            node.status_pub.publish(String(data=json.dumps(node.last_status)))
        tick += 1
        time.sleep(max(0.002, 0.020 - (time.monotonic() - start)))


def main():
    faulthandler.register(signal.SIGUSR1)
    robot = cached_ramp_robot()
    rclpy.init()
    node = SensorsNode(robot)
    depth = DepthCamera(robot.model)
    observer = VideoStream(robot, node)
    try:
        run(node, robot, observer, depth)
    except RCLError:
        if rclpy.ok():
            raise
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        depth.close()
        observer.close()
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
