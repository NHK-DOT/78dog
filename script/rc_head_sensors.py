"""Head-mounted first-return sensor geometry for the live MuJoCo obstacle course."""

import mujoco
import numpy as np

# Chassis native forward is +Y. Sensor transforms below use ROS forward-left-up.
CHASSIS_TO_FLU = np.array([[0., -1., 0.], [1., 0., 0.], [0., 0., 1.]])
OPTICAL_TO_FLU = np.array([[0., 0., 1.], [-1., 0., 0.], [0., -1., 0.]])
def forward_tilt(degrees):
    angle = np.deg2rad(degrees)
    return np.array([[np.cos(angle), 0., np.sin(angle)], [0., 1., 0.], [-np.sin(angle), 0., np.cos(angle)]])


MOUNTS = {
    "lidar": (np.array([0.205, 0.0, 0.185]), forward_tilt(30)),
    "camera": (np.array([0.245, 0.0, 0.125]), forward_tilt(15) @ OPTICAL_TO_FLU),
}
COLORS = {"lidar": [0.0, 0.82, 1.0, 1.0], "camera": [1.0, 0.42, 0.05, 1.0]}
HALF_FOV = np.tan(np.deg2rad([87, 58]) / 2)
PIXELS = (100, 64)
COLLISION_MASK = np.array([1, 1, 1, 0, 0, 0], np.uint8)


def lidar_directions(azimuth, elevation):
    return np.column_stack((np.cos(azimuth) * np.cos(elevation),
                            np.sin(azimuth) * np.cos(elevation), np.sin(elevation)))


class HeadSensors:
    def __init__(self):
        i = np.arange(10000) + 0.5
        self.azimuth = 2 * np.pi * np.mod(i * ((5 ** 0.5 - 1) / 2), 1)
        sin_min, sin_max = np.sin(np.deg2rad([-10, 34]))
        self.elevation = np.arcsin(sin_min + (sin_max - sin_min) * i / len(i))
        u, v = np.meshgrid(*[((np.arange(n) + 0.5) * 2 / n - 1) * f for n, f in zip(PIXELS, HALF_FOV)])
        self.pixels = np.column_stack((u.ravel(), v.ravel(), np.ones(u.size)))
        self.pixels /= np.linalg.norm(self.pixels, axis=1, keepdims=True)
        self.scan_number = 0

    def sample(self, robot, origin, rotation, sensor):
        if sensor == "lidar":
            rays = lidar_directions(self.azimuth + 2.399963 * self.scan_number, self.elevation)
            self.scan_number += 1
            limit = 16.0
        else:
            rays = self.pixels
            limit = 3.0 / rays[:, 2].min()
        ids = np.empty(len(rays), dtype=np.int32)
        dist = np.empty(len(rays))
        mujoco.mj_multiRay(robot.model, robot.data, origin, (rays @ rotation.T).ravel(), COLLISION_MASK,
                           True, -1, ids, dist, None, len(rays), limit)
        valid = (ids >= 0) & (robot.model.geom_bodyid[np.maximum(ids, 0)] == 0)
        if sensor == "camera":
            depth = dist * rays[:, 2]
            valid &= (depth >= 0.3) & (depth <= 3.0)
        else:
            valid &= (dist >= 0.1) & (dist <= limit)
        return (rays[valid] * dist[valid, None]).astype(np.float32)


def sensor_poses(robot):
    data, chassis = robot.data, robot.chassis
    base = data.xpos[chassis].copy()
    rotation = data.xmat[chassis].reshape(3, 3) @ CHASSIS_TO_FLU
    poses = {name: (base + rotation @ xyz, rotation @ axes) for name, (xyz, axes) in MOUNTS.items()}
    return base, rotation, poses


def draw_sensors(scene, poses):
    scene.ngeom = 0

    def line(start, end, color):
        geom = scene.geoms[scene.ngeom]
        mujoco.mjv_initGeom(geom, mujoco.mjtGeom.mjGEOM_CAPSULE, np.zeros(3), start, np.eye(3).ravel(), color)
        mujoco.mjv_connector(geom, mujoco.mjtGeom.mjGEOM_CAPSULE, 0.003, start, end)
        scene.ngeom += 1

    for name, (pos, rot) in poses.items():
        color = COLORS[name]
        kind, size = ((mujoco.mjtGeom.mjGEOM_CYLINDER, [0.032, 0.025, 0]) if name == "lidar"
                      else (mujoco.mjtGeom.mjGEOM_BOX, [0.044, 0.014, 0.012]))
        mujoco.mjv_initGeom(scene.geoms[scene.ngeom], kind, size, pos, rot.ravel(), color)
        scene.ngeom += 1
        if name == "camera":
            corners = np.array([[x * HALF_FOV[0], y * HALF_FOV[1], 1]
                                for x, y in [(-1, -1), (1, -1), (1, 1), (-1, 1)]])
            edge = pos + 0.8 * corners @ rot.T
            for a, b in zip(edge, np.roll(edge, -1, axis=0)):
                line(pos, a, color)
                line(a, b, color)
        else:
            az = np.linspace(0, 2 * np.pi, 33)
            for el in np.deg2rad([-10, 34]):
                rim = pos + 0.62 * lidar_directions(az, np.full_like(az, el)) @ rot.T
                for a, b in zip(rim[:-1], rim[1:]):
                    line(a, b, color)
                for end in rim[:-1:8]:
                    line(pos, end, color)
