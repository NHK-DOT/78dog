"""Check whether the crouch can lower the chassis with all knee and wheel centres fixed."""

import mujoco
import numpy as np
from scipy.optimize import least_squares

from train_downward_fold import FoldCheck, reset


def centres(robot):
    d = robot.data
    return np.vstack((d.xanchor[robot.knee_joints], d.geom_xpos[robot.wheel_geoms]))


def level_hip_spacing(robot, drop):
    """Side-view hip spacing required by the fixed left knees and rigid thighs."""
    d = robot.data
    forward = d.xmat[robot.chassis].reshape(3, 3)[:, 1]
    ids = [0, 2]  # left front and left rear
    hips = d.xanchor[robot.thigh_joints[ids]]
    knees = d.xanchor[robot.knee_joints[ids]]
    along = (hips - knees) @ forward
    up = hips[:, 2] - knees[:, 2]
    # Preserve the starting bend direction on the two circular hip paths.
    shifted = np.sign(along) * np.sqrt(along**2 + up**2 - (up - drop)**2)
    return np.diff((knees @ forward) + shifted).item() * -1


def check(robot):
    reset(robot, 0.)
    m, d = robot.model, robot.data
    initial_q = d.qpos.copy()
    fixed = centres(robot)
    dofs = np.r_[np.arange(6), robot.leg_dofs]
    bodies = np.r_[m.jnt_bodyid[robot.knee_joints], m.geom_bodyid[robot.wheel_geoms]]
    jacobian = []
    for point, body in zip(fixed, bodies):
        jac = np.zeros((3, m.nv))
        mujoco.mj_jac(m, d, jac, None, point, body)
        jacobian.append(jac[:, dofs])
    jacobian = np.vstack(jacobian)
    _, singular, directions = np.linalg.svd(jacobian, full_matrices=False)
    rank = np.sum(singular > singular[0] * 1e-10)
    print(f"Starting pose: position Jacobian rank {rank}/{len(dofs)}, "
          f"vertical component of the null-space basis {directions[rank:, 2]}")

    # Prescribe only the base height, allowing XY translation, arbitrary
    # rotation and all 12 leg angles. Wheel spin cannot change its axle centre.
    free = np.r_[0, 1, 3:6, robot.leg_dofs]
    ranges = m.jnt_range[m.dof_jntid[robot.leg_dofs]] - initial_q[robot.leg_positions, None]
    lower = np.r_[np.full(5, -np.inf), ranges[:, 0]]
    upper = np.r_[np.full(5, np.inf), ranges[:, 1]]
    rng = np.random.default_rng(817)
    spacing = level_hip_spacing(robot, 0.)
    for drop in (0., .005, .0748):
        d.qpos[:] = initial_q
        mujoco.mj_kinematics(m, d)
        required = level_hip_spacing(robot, drop)

        def residual(x):
            velocity = np.zeros(m.nv)
            velocity[free], velocity[2] = x, -drop
            d.qpos[:] = initial_q
            mujoco.mj_integratePos(m, d.qpos, velocity, 1.)
            mujoco.mj_kinematics(m, d)
            return (centres(robot) - fixed).ravel()

        if drop == 0.:
            assert np.max(abs(residual(np.zeros(len(free))))) < 1e-12
            print(f"Zero-drop control: all eight points reproduced, hip spacing {spacing*1000:.2f} mm")
            continue
        best = None
        for restart in range(9):
            start = np.zeros(len(free))
            if restart:
                start = np.clip(rng.normal(0, .12, len(free)), lower+1e-8, upper-1e-8)
                start[2] = (-1)**restart * (.20 + .11*(restart//2))
            fit = least_squares(residual, start, bounds=(lower, upper), max_nfev=160,
                                ftol=1e-12, xtol=1e-12, gtol=1e-12)
            if best is None or fit.cost < best.cost:
                best = fit
        worst = np.linalg.norm(best.fun.reshape(-1, 3), axis=1).max()
        print(f"Drop {drop*1000:.1f} mm: level hips need {required*1000:.2f} mm spacing "
              f"(extra {(required-spacing)*1000:.2f} mm); best unrestricted IK trial "
              f"has {worst*1000:.2f} mm maximum centre error")


if __name__ == "__main__":
    check(FoldCheck())
