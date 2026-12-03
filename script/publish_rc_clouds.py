"""Feed the recorded virtual viewpoints to the same ROS interfaces used on hardware."""

import sys

import numpy as np
import rclpy
from geometry_msgs.msg import TransformStamped
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py.point_cloud2 import create_cloud_xyz32
from std_msgs.msg import Header
from tf2_ros import StaticTransformBroadcaster


class Viewpoints(Node):
    def __init__(self, path):
        super().__init__("rc_virtual_viewpoints")
        self.clouds = []
        self.index = 0
        self.broadcaster = StaticTransformBroadcaster(self)
        pubs = {s: self.create_publisher(PointCloud2, f"/rc/demo/{s}", qos_profile_sensor_data)
                for s in ("lidar", "camera")}
        transforms = []
        with np.load(path) as archive:
            for frame in archive.files:
                if frame.endswith("_tf"):
                    continue
                x, y, z, qx, qy, qz, qw = archive[frame + "_tf"]
                tf = TransformStamped(header=Header(frame_id="map", stamp=self.get_clock().now().to_msg()),
                                      child_frame_id=frame)
                tf.transform.translation.x, tf.transform.translation.y, tf.transform.translation.z = x, y, z
                q = tf.transform.rotation
                q.x, q.y, q.z, q.w = qx, qy, qz, qw
                transforms.append(tf)
                msg = create_cloud_xyz32(Header(frame_id=frame), archive[frame])
                self.clouds.append((pubs[frame.split("_")[1]], msg))
        self.broadcaster.sendTransform(transforms)
        self.timer = self.create_timer(0.5, self.next_scan)

    def next_scan(self):
        pub, msg = self.clouds[self.index]
        if pub.get_subscription_count() == 0:
            return
        msg.header.stamp = self.get_clock().now().to_msg()
        pub.publish(msg)
        self.index = (self.index + 1) % len(self.clouds)


if __name__ == "__main__":
    rclpy.init()
    rclpy.spin(Viewpoints(sys.argv[1]))
