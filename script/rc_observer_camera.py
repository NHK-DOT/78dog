"""Render the live MuJoCo state from an external tracking camera using EGL."""
from array import array
from threading import Condition, Thread
import time

import mujoco
import numpy as np
from geometry_msgs.msg import Vector3
from rclpy.qos import DurabilityPolicy, QoSProfile
from sensor_msgs.msg import Image
from std_msgs.msg import Header

from rc_head_sensors import COLORS, fov_segments, sensor_poses
from types import SimpleNamespace


class ObserverCamera:
    def __init__(self, model):
        # Display raster size. This observer is independent of the D435i depth stream.
        width, height = 800, 450
        model.vis.global_.offwidth = max(width, model.vis.global_.offwidth)
        model.vis.global_.offheight = max(height, model.vis.global_.offheight)
        self.renderer = mujoco.Renderer(model, height, width)
        self.camera = mujoco.MjvCamera()
        self.camera.azimuth, self.camera.elevation, self.camera.distance = 25, -20, 2.75
        self.fov = {name: np.array(fov_segments(name)) for name in COLORS}

    def frame(self, data, base, poses, header):
        self.camera.lookat[:] = base + (0, 0, 0.03)
        self.renderer.update_scene(data, camera=self.camera)
        scene = self.renderer.scene
        for name, (origin, axes) in poses.items():
            for start, end in self.fov[name] @ axes.T + origin:
                geom = scene.geoms[scene.ngeom]
                mujoco.mjv_initGeom(geom, mujoco.mjtGeom.mjGEOM_CAPSULE, np.zeros(3), start,
                                    np.eye(3).ravel(), COLORS[name])
                mujoco.mjv_connector(geom, mujoco.mjtGeom.mjGEOM_CAPSULE, 0.002, start, end)
                scene.ngeom += 1
        rgb = self.renderer.render()
        image = Image(header=header, height=rgb.shape[0], width=rgb.shape[1],
                      encoding="rgb8", step=rgb.shape[1] * 3)
        image.data = array("B", rgb.tobytes())
        return image

    def close(self):
        self.renderer.close()


class VideoStream:
    def __init__(self, robot, node):
        self.node = node
        self.robot = robot
        self.ready = Condition()
        self.latest = robot.data.qpos.copy()
        self.orbit = (25., -20., 2.75)
        self.dirty = True
        self.closed = False
        self.error = None
        node.create_subscription(Vector3, "/rc/mujoco/orbit", self.set_orbit,
                                 QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL))
        self.thread = Thread(target=self.render, name="MuJoCo RGB")
        self.thread.start()

    def submit(self, qpos):
        if self.error:
            raise RuntimeError("MuJoCo RGB renderer failed") from self.error
        if not self.node.video_pub.get_subscription_count():
            return
        with self.ready:
            self.latest = qpos.copy()
            self.dirty = True
            self.ready.notify()

    def set_orbit(self, msg):
        # The desktop sends absolute MuJoCo azimuth/elevation (degrees) and radius (m).
        if not np.isfinite((msg.x, msg.y, msg.z)).all() or msg.z <= 0:
            return
        with self.ready:
            self.orbit = (msg.x % 360, np.clip(msg.y, -89., 89.), np.clip(msg.z, .3, 30.))
            self.dirty = True
            self.ready.notify()

    def render(self):
        try:
            model = self.robot.model
            data = mujoco.MjData(model)
            proxy = SimpleNamespace(data=data, chassis=self.robot.chassis)
            observer = ObserverCamera(model)
            try:
                while True:
                    with self.ready:
                        self.ready.wait_for(lambda: self.closed or self.dirty)
                        if self.closed:
                            return
                        data.qpos[:] = self.latest
                        observer.camera.azimuth, observer.camera.elevation, observer.camera.distance = self.orbit
                        self.dirty = False
                    start = time.monotonic()
                    mujoco.mj_kinematics(model, data)
                    mujoco.mj_comPos(model, data)
                    mujoco.mj_camlight(model, data)
                    base, _, poses = sensor_poses(proxy)
                    header = Header(frame_id="map", stamp=self.node.get_clock().now().to_msg())
                    self.node.video_pub.publish(observer.frame(data, base, poses, header))
                    time.sleep(max(0., 1./30 - (time.monotonic() - start)))
            finally:
                observer.close()
        except Exception as error:
            self.error = error

    def close(self):
        with self.ready:
            self.closed = True
            self.ready.notify()
        self.thread.join()
