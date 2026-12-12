"""Project head-mounted first returns into the deployed height/clearance grids.

Call after_step after each mj_step, and sample with the current pose every policy
tick. Each tenth of a simulated second delivers one packet window of the
recorded non-repetitive LiDAR pattern and one
848x480 depth image. At t=0 the camera alone is available. Returns are kept in
world coordinates using simulated odometry and reprojected while the latest
frame is held. There is no unobserved-terrain lookup or persistent height map.

The camera's and lidar's first-hit paths include the rendered/raycast robot;
their existing body-ID masks discard self hits without seeing through them.
Mount hardware is represented by the established reference extrinsics. Glass,
stereo failures, reflectivity and shadowing by missing mount meshes are unmodeled.
"""

import math

import numpy as np

from rc_depth_camera import DepthCamera
from rc_head_sensors import HeadSensors, sensor_poses


def _cells(points, spec):
    nx, ny = len(spec["x_coords_m"]), len(spec["y_coords_m"])
    spacing = spec["resolution_m"]
    c = np.floor((points[:, 0] - spec["x_coords_m"][0]) / spacing + 0.5).astype(int)
    r = np.floor((points[:, 1] - spec["y_coords_m"][0]) / spacing + 0.5).astype(int)
    inside = (c >= 0) & (c < nx) & (r >= 0) & (r < ny)
    return r[inside] * nx + c[inside], points[inside, 2]


class HeadPolicyScan:
    def __init__(self, robot, specs, mounts=None):
        self.robot = robot
        self.ground = specs["height_scan"]
        self.ceiling = specs["ceiling_scan"]
        self.scanner = HeadSensors(mounts)
        self.camera = DepthCamera(robot.model)
        self.interval = round(0.1 / robot.model.opt.timestep)
        if not np.isclose(self.interval * robot.model.opt.timestep, 0.1):
            self.close()
            raise ValueError("Expected a physics timestep dividing the 10 Hz sensor interval")
        self.steps = 0
        self.last_frame = -1
        self.points = np.empty((0, 3))
        self.stats = {}

    def close(self):
        self.camera.close()

    def after_step(self):
        self.scanner.trace_step(self.robot)
        self.steps += 1

    def sample(self, xyz, yaw):
        frame = self.steps // self.interval
        if frame != self.last_frame:
            if self.steps % self.interval or frame != self.last_frame + 1:
                raise RuntimeError("sample must include t=0 and each 10 Hz sensor boundary")
            _, _, poses = sensor_poses(self.robot, self.scanner.mounts)
            cam_origin, cam_axes = poses["camera"]
            depth = self.camera.points(self.robot, cam_origin, cam_axes) @ cam_axes.T + cam_origin
            lidar = self.scanner.lidar_hits
            self.points = np.concatenate([depth, *lidar])
            self.stats["lidar_hits"] = sum(len(batch) for batch in lidar)
            self.stats["depth_hits"] = len(depth)
            lidar.clear()
            self.last_frame = frame
        return self.project(self.points, xyz, yaw)

    def project(self, points, xyz, yaw, stamps=None):
        delta = points - xyz
        c, s = math.cos(yaw), math.sin(yaw)
        local = delta @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        # The ray contract overlaps below the base. For this single-frame
        # estimate, keep only the lowest observed band below the ceiling ray
        # origin as ground. High steps near the base can be classified as roof.
        fine, z = _cells(local, self.ground)
        lower = np.full(self.ground["num_rays"], np.inf)
        np.minimum.at(lower, fine, z)
        start = self.ceiling["z_offset_m"]
        lower_layer = (z < start) & (z - lower[fine] <= self.ground["resolution_m"])
        supports = np.full_like(lower, -np.inf)
        np.maximum.at(supports, fine[lower_layer], z[lower_layer])
        ground = np.full(len(lower), self.ground["miss_value"], dtype=np.float32)
        seen = np.isfinite(supports)
        ground[seen] = np.clip(-supports[seen], *self.ground["clip"])
        if stamps is not None:
            newest = np.full(len(lower), -np.inf)
            # Same cell assignment and support band as the height sent to the actor.
            nx, ny = len(self.ground["x_coords_m"]), len(self.ground["y_coords_m"])
            origin = [self.ground["x_coords_m"][0], self.ground["y_coords_m"][0]]
            ij = np.floor((local[:, :2] - origin) / self.ground["resolution_m"] + .5)
            inside = ((ij >= 0) & (ij < [nx, ny])).all(axis=1)
            top = lower_layer & (z >= supports[fine] - .02)
            np.maximum.at(newest, fine[top], stamps[inside][top])
            self.ground_age_s = np.where(seen, self.steps * self.robot.model.opt.timestep - newest, np.nan)

        coarse, cz = _cells(local, self.ceiling)
        floor = np.full(self.ceiling["num_rays"], np.inf)
        np.minimum.at(floor, coarse, cz)
        # A beam below the ceiling ray origin may still be visible above
        # another surface. Look for an empty height band within the coarse
        # cell. An edge or occluded riser can also produce such a gap.
        band = self.ground["resolution_m"]
        level = np.floor((cz - floor[coarse]) / band).astype(int)
        occupied = set(zip(coarse.tolist(), level.tolist()))
        gaps = {(i, k) for i, k in occupied if k > 1 and (i, k - 1) not in occupied}
        low = np.zeros(len(cz), dtype=bool)
        for i, k in gaps:
            low |= (coarse == i) & (level == k)
        overhead = (cz >= start) | (low & (cz >= self.ceiling["clip"][0]))
        roof = np.full(len(floor), np.inf)
        np.minimum.at(roof, coarse[overhead], cz[overhead])
        clear = np.full(len(roof), self.ceiling["miss_value"], dtype=np.float32)
        roof_seen = np.isfinite(roof)
        clear[roof_seen] = np.clip(roof[roof_seen], *self.ceiling["clip"])
        self.ground_valid, self.ceiling_valid = seen, roof_seen
        self.stats.update(ground_cells=int(seen.sum()), ceiling_cells=int(roof_seen.sum()),
                          ground_unknown=int((~seen).sum()), ceiling_unknown=int((~roof_seen).sum()))
        return ground, clear
