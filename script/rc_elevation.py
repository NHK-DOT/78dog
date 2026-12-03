"""Accumulate the highest observed surface per 5 cm cell in the RC arena frame."""

import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, qos_profile_sensor_data
from rclpy.time import Time
from scipy.spatial.transform import Rotation
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py import point_cloud2
from std_msgs.msg import Header
from tf2_ros import Buffer, TransformException, TransformListener


class Elevation(Node):
    def __init__(self):
        super().__init__("rc_elevation")
        self.frame = self.declare_parameter("map_frame", "map").value
        self.tf = Buffer()
        self.listener = TransformListener(self.tf, self)
        self.heights = np.full((120, 280), -np.inf, dtype=np.float32)
        self.dirty = False
        self.publisher = self.create_publisher(PointCloud2, "/rc/elevation",
            QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL))
        for topic in ("/livox/lidar", "/camera/camera/depth/color/points"):
            self.create_subscription(PointCloud2, topic, self.update, qos_profile_sensor_data)
        self.create_timer(0.5, self.publish)

    def update(self, msg):
        try:
            pose = self.tf.lookup_transform(self.frame, msg.header.frame_id, Time.from_msg(msg.header.stamp)).transform
        except TransformException as exc:
            self.get_logger().warning(f"Skipping scan: {exc}", throttle_duration_sec=5)
            return
        dtype = point_cloud2.dtype_from_fields(msg.fields, msg.point_step).newbyteorder(">" if msg.is_bigendian else "<")
        points = np.ndarray((msg.height, msg.width), dtype=dtype, buffer=msg.data, strides=(msg.row_step, msg.point_step))
        xyz = np.column_stack([points[n].ravel() for n in ("x", "y", "z")])
        xyz = xyz[np.isfinite(xyz).all(axis=1)]
        q, t = pose.rotation, pose.translation
        xyz = Rotation.from_quat([q.x, q.y, q.z, q.w]).apply(xyz) + [t.x, t.y, t.z]
        x, y, z = xyz.T
        keep = (x >= -7) & (x < 7) & (y >= -3) & (y < 3) & (z >= -0.02) & (z <= 0.60)
        ix = np.floor((x[keep] + 7) / 0.05).astype(int).clip(0, 279)
        iy = np.floor((y[keep] + 3) / 0.05).astype(int).clip(0, 119)
        np.maximum.at(self.heights, (iy, ix), z[keep])
        self.dirty = True

    def publish(self):
        if not self.dirty:
            return
        iy, ix = np.where(np.isfinite(self.heights))
        xyz = np.column_stack(((ix + 0.5) * 0.05 - 7, (iy + 0.5) * 0.05 - 3, self.heights[iy, ix]))
        header = Header(frame_id=self.frame, stamp=self.get_clock().now().to_msg())
        self.publisher.publish(point_cloud2.create_cloud_xyz32(header, xyz.astype(np.float32)))
        self.dirty = False


if __name__ == "__main__":
    rclpy.init()
    rclpy.spin(Elevation())
