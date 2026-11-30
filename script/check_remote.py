"""Exercise keyboard-equivalent motion commands and the Xbox stick convention."""

from types import SimpleNamespace

import numpy as np

from remote_control import FULL_SCALE, RemoteRobot
from run_mujoco_remote import pad_axes


def main():
    pad = SimpleNamespace(axes=[-.5, -1., 1., .1, 0., 0.])
    np.testing.assert_allclose(pad_axes(pad), [1., (.5-.16)/.84, -1., 0.])
    robot = RemoteRobot()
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

    # Queue a jump while rolling and continue stepping through recovery.
    robot.reset()
    for i in range(950):
        robot.drive(idle if i < 300 else np.array([.5, 0, 0, 0]))
    peak_clearance = 0.
    for i in range(2200):
        robot.drive(idle, jump=i == 0)
        if robot.phase == "Airborne":
            peak_clearance = max(peak_clearance, robot.wheel_clearance())
    assert robot.touchdown is not None and robot.touchdown - robot.takeoff > .15
    assert peak_clearance > .04 and not robot.jumping and not robot.jump_requested
    start = robot.data.qpos[1]
    for _ in range(650):
        robot.drive(np.array([.4, 0, 0, 0]))
    assert robot.data.qpos[1] - start > .25 and not np.any(robot.data.warning.number)
    print(f"Queued jump reached {100*peak_clearance:.1f} cm; drive resumed after landing")


if __name__ == "__main__":
    main()
