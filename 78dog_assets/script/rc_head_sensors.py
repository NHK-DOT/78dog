"""Head-mounted first-return sensor geometry for the live MuJoCo obstacle course."""

import json
import os
from pathlib import Path

import mujoco
import numpy as np

# Chassis native forward is +Y. Sensor transforms below use ROS forward-left-up.
CHASSIS_TO_FLU = np.array([[0., -1., 0.], [1., 0., 0.], [0., 0., 1.]])

def forward_tilt(degrees):
    angle = np.deg2rad(degrees)
    return np.array([[np.cos(angle), 0., np.sin(angle)], [0., 1., 0.], [-np.sin(angle), 0., np.cos(angle)]])


REFERENCE = Path(os.environ.get("RC_SENSOR_WS", Path(__file__).resolve().parents[1])) / "vendor/mid360s-reference"
K = json.loads((REFERENCE / "rc78-camera-factory.json").read_text())["depth_848x480"]
DEPTH_SIZE = (848, 480)
DEPTH_LIMITS = (0.3, 3.0)  # Existing near-field mapping gate, not hardware detection limits.
COLORS = {"lidar": [0.0, 0.82, 1.0, 1.0], "camera": [1.0, 0.42, 0.05, 1.0]}
COLLISION_MASK = np.array([1, 1, 1, 0, 0, 0], np.uint8)


def reference_mounts(lidar_origin, lidar_tilt_deg=30., camera_down_deg=None):
    calibration = json.loads((REFERENCE / "rc78-pair-calib.json").read_text())
    lidar_from_depth = np.linalg.inv(calibration["result"]["T_depth_lidar_raw_alignment"])
    # Orient the rig around the LiDAR's own vertical axis before tilting it forward.
    optical = lidar_from_depth[:3, 2]
    yaw = -np.arctan2(optical[1], optical[0])
    align = np.array([[np.cos(yaw), -np.sin(yaw), 0], [np.sin(yaw), np.cos(yaw), 0], [0, 0, 1]])
    axes = forward_tilt(lidar_tilt_deg) @ align
    camera_axes = axes @ lidar_from_depth[:3, :3]
    if camera_down_deg is not None:
        # Independent gimbal rotation about the optical centre, after rig tilt.
        forward = camera_axes[:, 2]
        current = np.rad2deg(np.arctan2(-forward[2], np.hypot(*forward[:2])))
        camera_axes = forward_tilt(camera_down_deg - current) @ camera_axes
    return {"lidar": (lidar_origin, axes),
            "camera": (lidar_origin + axes @ lidar_from_depth[:3, 3], camera_axes)}


MOUNTS = reference_mounts(np.array([0.205, 0., 0.185]))


def lidar_directions(azimuth, elevation):
    return np.column_stack((np.cos(azimuth) * np.cos(elevation),
                            np.sin(azimuth) * np.cos(elevation), np.sin(elevation)))


class HeadSensors:
    def __init__(self, mounts=None):
        self.mounts = MOUNTS if mounts is None else mounts
        with np.load(REFERENCE / "mid360s_recorded_pattern.npz", allow_pickle=False) as pattern:
            self.azimuth = pattern["azimuth_cdeg"]
            self.zenith = pattern["zenith_cdeg"]
            self.period = float(pattern["ray_period_s"])
        self.ray_index = 0
        self.scan_number = 0
        self.lidar_hits = []

    def trace_step(self, robot, *, local_returns=False):
        count = round(robot.model.opt.timestep / self.period)
        indices = np.arange(self.ray_index, self.ray_index + count) % len(self.azimuth)
        self.ray_index = (self.ray_index + count) % len(self.azimuth)
        rays = lidar_directions(np.deg2rad(self.azimuth[indices] * .01),
                                np.deg2rad(90. - self.zenith[indices] * .01))
        # mj_step exposes geometry from the start of the physics interval.
        _, _, poses = sensor_poses(robot, self.mounts)
        origin, axes = poses["lidar"]
        world = rays @ axes.T
        ids = np.empty(count, dtype=np.int32)
        dist = np.empty(count)
        mujoco.mj_multiRay(robot.model, robot.data, origin, world.ravel(), COLLISION_MASK,
                           True, -1, ids, dist, None, count, 100.)
        valid = (ids >= 0) & (robot.model.geom_bodyid[np.maximum(ids, 0)] == 0) & (dist >= .1) & (dist <= 100.)
        if local_returns:
            return rays[valid] * dist[valid, None]
        self.lidar_hits.append(origin + world[valid] * dist[valid, None])

    def finish_lidar(self, origin, axes):
        points = (np.concatenate(self.lidar_hits) - origin) @ axes
        self.lidar_hits.clear()
        return points.astype(np.float32)


def sensor_poses(robot, mounts=None):
    data, chassis = robot.data, robot.chassis
    base = data.xpos[chassis].copy()
    rotation = data.xmat[chassis].reshape(3, 3) @ CHASSIS_TO_FLU
    mounts = MOUNTS if mounts is None else mounts
    poses = {name: (base + rotation @ xyz, rotation @ axes) for name, (xyz, axes) in mounts.items()}
    return base, rotation, poses


def fov_segments(sensor):
    """Line pairs in the frame used to generate the sensor's rays."""
    origin = np.zeros(3)
    if sensor == "camera":
        corners = 0.8 * np.array([[(u - K["cx"]) / K["fx"], (v - K["cy"]) / K["fy"], 1]
                                 for u, v in [(-.5, -.5), (847.5, -.5), (847.5, 479.5), (-.5, 479.5)]])
        return [(origin, end) for end in corners] + list(zip(corners, np.roll(corners, -1, axis=0)))
    az = np.linspace(0, 2 * np.pi, 33)
    lines = []
    for el in np.deg2rad([-7, 52]):
        rim = 0.62 * lidar_directions(az, np.full_like(az, el))
        lines.extend(zip(rim[:-1], rim[1:]))
        lines.extend((origin, end) for end in rim[:-1:8])
    return lines
