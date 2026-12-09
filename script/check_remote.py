"""Exercise keyboard-equivalent motion commands and the Xbox stick convention."""

from types import SimpleNamespace

import numpy as np

from remote_control import FULL_SCALE, RemoteRobot
from run_mujoco_remote import pad_axes


def main():
    pad = SimpleNamespace(axes=[-.5, -1., 1., .1, 0., 0.])
    np.testing.assert_allclose(pad_axes(pad), [1., (.5-.16)/.84, -1., 0.])
    robot = RemoteRobot()
    thighs_and_knees = robot.leg_index[:, 1:].ravel()
    for sign in (-1, 1):
        targets = robot.policy_leg_targets(np.full(12, sign))
        np.testing.assert_allclose(targets[thighs_and_knees], sign * 1.45)
        targets = robot.policy_leg_targets(np.full(12, sign * 2))
        np.testing.assert_allclose(targets[thighs_and_knees], sign * np.deg2rad(125))
        bounds = robot.leg_limits[robot.leg_index[:, 0]]
        np.testing.assert_allclose(targets[robot.leg_index[:, 0]], np.clip(sign * np.deg2rad(125), *bounds.T))
    robot.step_policy(robot.leg_targets / 1.45, np.zeros(4))
    assert np.isclose(robot.data.time, robot.model.opt.timestep)
    idle = np.zeros(4)
    for axis, name in enumerate(("forward", "left", "yaw", "pitch")):
        for sign in (-1, 1):
            robot.reset()
            target = idle.copy()
            target[axis] = sign * FULL_SCALE[axis]
            for i in range(2000):
                robot.drive(idle if i < 400 else target)
            d = robot.data
            rot = d.xmat[robot.chassis].reshape(3, 3)
            actual = (d.qpos[1], -d.qpos[0], np.arctan2(-rot[0, 1], rot[1, 1]), np.arcsin(rot[2, 1]))
            assert sign * actual[axis] > (1., .10, .32, .085)[axis], (name, sign, actual)
            assert rot[2, 2] > .94 and not np.any(d.warning.number)
            print(f"{name} {sign:+}: {actual[axis]:+.3f}")

    for speed in (-FULL_SCALE[0], 0., FULL_SCALE[0]):
        robot.reset()
        target = np.array([speed, 0, 0, 0])
        for _ in range(1150):
            robot.drive(target)
        assert abs(robot.data.qvel[1] - speed) < .05
        rpm = np.mean(robot.data.qvel[robot.wheel_dofs]) * 30/np.pi
        peak, positions = 0., []
        for i in range(1400):
            robot.drive(target, jump=i == 0)
            if robot.phase == "Airborne":
                positions.append(robot.data.qpos[1])
                peak = max(peak, robot.wheel_clearance())
        travel = positions[-1] - positions[0]
        assert robot.touchdown - robot.takeoff > .15 and peak > .05 and not robot.jumping
        assert abs(robot.data.qvel[1] - speed) < .05 and not np.any(robot.data.warning.number)
        assert not speed or travel * np.sign(speed) > .28
        print(f"Jump at {speed:+.2f} m/s ({rpm:+.1f} rpm): clearance {100*peak:.2f} cm, airborne travel {100*travel:+.1f} cm")

    for target in ([0, .12, 0, 0], [0, 0, -.48, 0], [.75, -.12, .48, 0]):
        robot.reset()
        for _ in range(350):
            robot.drive(idle)
        robot.drive(target, jump=True)
        assert not robot.jumping and "blocked" in robot.jump_feedback
        for _ in range(600):
            robot.drive(target)
        robot.drive(idle, jump=True)
        assert not robot.jumping and "blocked" in robot.jump_feedback
        for _ in range(700):
            robot.drive(idle)
        assert robot.takeoff is None
    print("Strafing, turning, mixed commands and residual motion blocked; no queued jumps")


if __name__ == "__main__":
    main()
