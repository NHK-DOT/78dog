"""Check the side-view downward fold and screen symmetric level poses in the RC gantry."""

import argparse
import csv
from pathlib import Path

import mujoco
import numpy as np
import torch

from train_gantry_clearance import Gantry, rollout


class FoldCheck(Gantry):
    def __init__(self):
        super().__init__()
        joints = self.model.dof_jntid[self.leg_dofs].reshape(4, 3)
        self.thigh_joints, self.knee_joints = joints[:, 1], joints[:, 2]
        self.inward = np.array([-1., -1., 1., 1.])

    def side_view(self):
        data = self.data
        forward = data.xmat[self.chassis].reshape(3, 3)[:, 1]
        hip, knee = data.xanchor[self.thigh_joints], data.xanchor[self.knee_joints]
        wheel = data.geom_xpos[self.wheel_geoms]
        separation = ((wheel[:2] - wheel[2:]) @ forward).min()
        # Each knee must project toward the other axle from both ends of its leg.
        bend = np.minimum(((knee - hip) @ forward) * self.inward,
                          ((knee - wheel) @ forward) * self.inward).min()
        vertical = np.minimum(hip[:, 2] - knee[:, 2], knee[:, 2] - wheel[:, 2]).min()
        return separation, bend, vertical

    def reset_trial(self, *args):
        super().reset_trial(*args)
        self.crossed_steps = 0
        self.minimum_separation = self.side_view()[0]

    def drive_targets(self, joints, wheels, observer=None):
        def record(robot, time, pose, velocity):
            separation = self.side_view()[0]
            self.crossed_steps += int(separation <= 0)
            self.minimum_separation = min(self.minimum_separation, separation)
            if observer is not None:
                observer(robot, time, pose, velocity)

        super().drive_targets(joints, wheels, record)


def screen_level_poses(robot, hip_count, pitch_count):
    robot.reset_trial(0., 0., -.30)
    limit = robot.leg_limits[0, 1]
    width = robot.side_max - robot.side_min
    count = fits = 0
    best = None
    hip_samples = [0.] if hip_count == 1 else np.linspace(-limit, limit, hip_count)
    for hip in hip_samples:
        for thigh in np.linspace(0, limit, pitch_count):
            for knee in np.linspace(-limit, 0, pitch_count):
                robot.data.qpos[robot.leg_positions] = [
                    hip, thigh, knee, -hip, thigh, knee,
                    -hip, -thigh, -knee, hip, -thigh, -knee]
                mujoco.mj_kinematics(robot.model, robot.data)
                if min(robot.side_view()) <= 0:
                    continue
                count += 1
                # Allow the wheels to tilt. Translate all four until the lowest rim touches ground.
                ids = robot.wheel_geoms
                axis_z = robot.data.geom_xmat[ids, 8]
                rim = robot.radius * np.sqrt(np.maximum(0, 1 - axis_z**2))
                rim += robot.model.geom_size[ids, 1] * abs(axis_z)
                bottom = robot.data.geom_xpos[ids, 2] - rim
                if np.ptp(bottom) > .002:
                    continue
                lower, upper = robot.envelope(exact=True)
                if upper[1] - lower[1] > width or lower[2] < bottom.min() - .002:
                    continue
                height = upper[2] - bottom.min()
                fits += int(height < robot.ceiling)
                if best is None or height < best[0]:
                    best = (height, hip, thigh, knee)
    return count, fits, best


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--csv", type=Path, required=True)
    args = parser.parse_args()
    robot = FoldCheck()
    with args.csv.open(encoding="utf-8") as stream:
        recorded = max(csv.DictReader(stream), key=lambda row: (
            -int(row["frame_contact_steps"]), float(row["min_clearance_m"])))
    weights = torch.load(args.checkpoint, map_location="cpu", weights_only=True)["weights"].numpy()
    pose = (float(recorded["offset_m"]), float(recorded["yaw_rad"]), float(recorded["start_x_m"]))
    _, result = rollout(robot, weights, *pose, audit=True)
    for key, value in result.items():
        if str(value) != recorded[key]:
            raise ValueError(f"Replay disagrees with CSV at {key}: {value} / {recorded[key]}")
    print(f"Recorded trial: minimum signed axle separation {robot.minimum_separation:.4f} m; "
          f"same-side wheel order reversed or coincident for {robot.crossed_steps * robot.model.opt.timestep:.3f} s")
    for hip_count, pitch_count in ((1, 100), (41, 40)):
        count, fits, best = screen_level_poses(robot, hip_count, pitch_count)
        print(f"Grid {hip_count} x {pitch_count} x {pitch_count}: shape matches {count}, "
              f"fits below {robot.ceiling:.3f} m {fits}, lowest (height_m, hip_rad, thigh_rad, knee_rad) {best}")


if __name__ == "__main__":
    main()
