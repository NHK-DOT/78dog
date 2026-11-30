"""Joint-space control for the interactive wheel-leg simulation."""

import mujoco
import numpy as np

from motor_limits import limit_h55, limit_im6014
from run_mujoco_demo import LEGS
from run_mujoco_jump import CROUCH_START, JumpDemo


# Forward (m/s), left (m/s), turn left (rad/s), nose up (rad).
FULL_SCALE = np.array([0.75, 0.12, 0.48, np.deg2rad(8)])
SLEW_RATE = np.array([1.0, 0.26, 1.1, 0.32])
GAIT_PERIOD = 0.64


class RemoteRobot(JumpDemo):
    def __init__(self):
        super().__init__()
        m = self.model
        self.leg_index = np.array([
            [np.flatnonzero(self.leg_dofs == m.joint(leg + part + "_joint").dofadr[0]).item()
             for part in ("髋", "大腿", "小腿")] for leg, _ in LEGS
        ])
        self.feet = self.data.xpos[self.wheel_bodies] - self.data.xpos[self.chassis]
        self.radius = m.geom_size[self.wheel_geoms, 0]
        self.inverse_jac = []
        for body, indices in zip(self.wheel_bodies, self.leg_index):
            mujoco.mj_jacBody(m, self.data, self.jac, None, body)
            self.inverse_jac.append(np.linalg.inv(self.jac[:, self.leg_dofs[indices]]))
        self.inverse_jac = np.array(self.inverse_jac)
        self.home_load = self.stance_torque - self.data.qfrc_bias[self.leg_dofs]
        self.leg_limits = m.jnt_range[m.dof_jntid[self.leg_dofs]]

    def reset(self):
        super().reset()
        self.command = np.zeros(4)
        self.gait = 0.0
        self.jump_requested = False
        self.jumping = False
        self.still_time = 0.0
        self.last_offsets = np.zeros((4, 3))
        self.heading_ref = None

    def drive(self, target, jump=False):
        d, m = self.data, self.model
        dt = m.opt.timestep
        if jump and not self.jumping:
            self.jump_requested = True
        if self.jumping:
            super().step()
            if self.touchdown is not None and self.phase == "Standing":
                self.jumping = False
            return

        desired = np.zeros(4) if self.jump_requested else np.clip(target, -FULL_SCALE, FULL_SCALE)
        self.command += np.clip(desired - self.command, -SLEW_RATE * dt, SLEW_RATE * dt)
        forward, left, yaw, pitch = self.command
        # Correct heading drift while alternating support. The wheels and legs
        # share the same corrected yaw request in the chassis frame.
        active = min(1., max(abs(left)/.05, abs(yaw)/.18))
        heading = np.arctan2(-d.xmat[self.chassis, 1], d.xmat[self.chassis, 4])
        if self.heading_ref is None or active < .02:
            self.heading_ref = heading
        self.heading_ref += yaw * dt
        error = self.heading_ref - heading
        yaw += active * np.clip(1.8 * np.arctan2(np.sin(error), np.cos(error)), -.25, .25)
        # Use diagonal pairs. The stance wheel travels backwards relative to
        # the body; the opposite pair swings clear and returns to the front.
        self.gait = (self.gait + dt / GAIT_PERIOD) % 1
        phase = (self.gait + np.array([0.0, 0.5, 0.5, 0.0])) % 1
        travel = np.where(phase < .5, .25 - phase, phase - .75) * GAIT_PERIOD
        swing = np.where(phase >= .5, np.sin(2 * np.pi * phase)**2, 0.)
        lateral = -left - yaw * self.feet[:, 1]
        wheel_offset = np.zeros((4, 3))
        wheel_offset[:, 0] = lateral * travel
        wheel_offset[:, 2] = active * (.056 * swing - .040)
        # Raise the front or rear by extending that pair of legs.
        wheel_offset[:, 2] -= pitch * self.feet[:, 1] + .30 * abs(pitch)
        targets = self.leg_targets.copy()
        offsets = np.einsum("ijk,ik->ij", self.inverse_jac, wheel_offset)
        targets[self.leg_index] += offsets
        targets = np.clip(targets, self.leg_limits[:, 0], self.leg_limits[:, 1])
        leg_speed = d.qvel[self.leg_dofs]
        torque = self.stance_torque + 360 * (targets - d.qpos[self.leg_positions]) - 9 * leg_speed
        torque[self.leg_index] += 8 * (offsets - self.last_offsets) / dt
        transfer = active * np.sin(2 * np.pi * phase)
        torque[self.leg_index] += transfer[:, None] * self.home_load[self.leg_index]
        self.last_offsets = offsets
        d.qfrc_applied[self.leg_dofs] = limit_im6014(torque, leg_speed)
        wheel_speed = d.qvel[self.wheel_dofs]
        wheel_target = (forward + yaw * self.feet[:, 0]) / self.radius
        d.qfrc_applied[self.wheel_dofs] = limit_h55(.75 * (wheel_target-wheel_speed), wheel_speed)
        mujoco.mj_step(m, d)
        self.phase = "Drive" if np.any(self.command) else "Standing"
        if self.jump_requested:
            self.phase = "Settling"
            supported = {m.geom_bodyid[b if a == self.ground else a] for c in d.contact
                         for a, b in [c.geom] if c.efc_address >= 0 and self.ground in (a, b)}
            ready = (np.linalg.norm(self.command) < .001 and np.linalg.norm(d.qvel[:6]) < .12
                     and all(w in supported for w in self.wheel_bodies))
            self.still_time = self.still_time + dt if ready else 0
            if self.still_time >= .15:
                self.start_cycle()
                self.cycle_start -= CROUCH_START
                self.jump_requested = False
                self.jumping = True
                self.still_time = 0
