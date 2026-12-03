"""Accumulate the highest observed surface per 5 cm cell in the RC arena frame."""

from collections import deque
from functools import partial

import numpy as np
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, qos_profile_sensor_data
from rclpy.time import Time
from scipy.spatial.transform import Rotation
from sensor_msgs.msg import PointCloud2, PointField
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
        self.counts = np.zeros((2, 120, 280), dtype=np.uint32)
        self.pending = deque(maxlen=30)
        self.dirty = False
        self.publisher = self.create_publisher(PointCloud2, "/rc/elevation",
            QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL))
        for i, topic in enumerate(("/livox/lidar", "/camera/camera/depth/color/points")):
            self.create_subscription(PointCloud2, topic, partial(self.receive, i), qos_profile_sensor_data)
        self.create_timer(0.05, self.retry)
        self.create_timer(0.5, self.publish)

    def receive(self, sensor, msg):
        if not self.update(sensor, msg):
            self.pending.append((self.get_clock().now().nanoseconds, sensor, msg))

    def retry(self):
        now = self.get_clock().now().nanoseconds
        for _ in range(len(self.pending)):
            arrival, sensor, msg = self.pending.popleft()
            if not self.update(sensor, msg):
                if now - arrival < 500_000_000:
                    self.pending.append((arrival, sensor, msg))
                else:
                    self.get_logger().warning(f"No timestamped TF for {msg.header.frame_id}", throttle_duration_sec=5)

    def update(self, sensor, msg):
        try:
            pose = self.tf.lookup_transform(self.frame, msg.header.frame_id, Time.from_msg(msg.header.stamp)).transform
        except TransformException:
            return False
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
        np.add.at(self.counts[sensor], (iy, ix), 1)
        self.dirty = True
        return True

    def publish(self):
        if not self.dirty:
            return
        iy, ix = np.where(np.isfinite(self.heights))
        xyz = np.column_stack(((ix + 0.5) * 0.05 - 7, (iy + 0.5) * 0.05 - 3, self.heights[iy, ix]))
        header = Header(frame_id=self.frame, stamp=self.get_clock().now().to_msg())
        names = ("x", "y", "z", "lidar_hits", "camera_hits")
        fields = [PointField(name=n, offset=i * 4, datatype=PointField.FLOAT32 if i < 3 else PointField.UINT32,
                             count=1) for i, n in enumerate(names)]
        points = np.empty(len(ix), dtype=point_cloud2.dtype_from_fields(fields))
        for i, name in enumerate(names[:3]):
            points[name] = xyz[:, i]
        points["lidar_hits"], points["camera_hits"] = self.counts[:, iy, ix]
        self.publisher.publish(point_cloud2.create_cloud(header, fields, points))
        self.dirty = False


if __name__ == "__main__":
    rclpy.init()
    node = Elevation()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
