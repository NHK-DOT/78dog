"""Sample first-return LiDAR and depth-camera rays in the static RC obstacle field."""

import argparse
from pathlib import Path

import mujoco
import numpy as np

FIELD = Path(__file__).resolve().parents[1] / "model/courses/Robocon2027.xml"


def directions(sensor):
    if sensor == "lidar":
        az, el = np.meshgrid(np.deg2rad(np.arange(0, 360, 1.0)), np.deg2rad(np.linspace(-8, 42, 55)))
        return np.stack((np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el)), axis=-1).reshape(-1, 3)
    u, v = np.meshgrid(np.linspace(-0.93, 0.93, 144), np.linspace(-0.54, 0.54, 88))
    rays = np.column_stack((u.ravel(), v.ravel(), np.ones(u.size)))
    return rays / np.linalg.norm(rays, axis=1, keepdims=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    model = mujoco.MjModel.from_xml_path(str(FIELD))
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    # Viewpoints in free space. They are not head mounts or a robot trajectory.
    stations = [(-5, 0, -130), (-4, 0.2, 130), (-2, 0, -90), (-1, 0, 95),
                (0.3, -0.1, -65), (2.0, 0.3, 125), (3.0, 0.4, 45), (4.7, -0.2, -60)]
    output = {}
    optical = np.array([[0., 0., 1.], [-1., 0., 0.], [0., -1., 0.]])
    for i, (x, y, yaw) in enumerate(stations):
        a, b = np.deg2rad([yaw, 17])
        rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
        ry = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]])
        for sensor in ("lidar", "camera"):
            rotation = rz @ ry
            origin = np.array([x, y, 0.55])
            if sensor == "camera":
                origin += rotation @ [0.05, 0.04, -0.03]
                rotation = rotation @ optical
            rays = directions(sensor)
            ids = np.empty(len(rays), dtype=np.int32)
            dist = np.empty(len(rays))
            limit = 10.0 if sensor == "lidar" else 4.5
            # Group 3 is tire collision approximation; group 4 is painted floor marking.
            mujoco.mj_multiRay(model, data, origin, (rays @ rotation.T).ravel(),
                               np.array([1, 1, 1, 0, 0, 1], dtype=np.uint8), True, -1,
                               ids, dist, None, len(rays), limit)
            valid = (ids >= 0) & (dist >= 0.2) & (dist <= limit)
            frame = f"demo_{sensor}_{i}"
            quat = np.empty(4)
            mujoco.mju_mat2Quat(quat, rotation.ravel())
            output[frame] = (rays[valid] * dist[valid, None]).astype(np.float32)
            output[frame + "_tf"] = np.r_[origin, quat[1:], quat[0]]
    np.savez_compressed(args.output, **output)


if __name__ == "__main__":
    main()
