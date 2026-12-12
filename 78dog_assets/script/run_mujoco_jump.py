"""Jump in place in the four-wheel-leg MuJoCo scene."""

import argparse

import mujoco
import numpy as np

from motor_limits import IM6014_BRAKE_PEAK, limit_h55, limit_im6014
from run_mujoco_demo import LEGS, Demo, show


CROUCH_START = 0.8
PUSH_START = 1.32
PUSH_DURATION = 0.135
LANDING_DURATION = 0.28
RECOVERY_DURATION = 0.65
JUMP_SECONDS = 3.6


def trajectory(start, end, elapsed, duration):
    u = np.clip(elapsed / duration, 0.0, 1.0)
    blend = u**3 * (10 + u * (-15 + 6 * u))
    rate = 30 * u**2 * (1 - u)**2 / duration
    return start + (end - start) * blend, (end - start) * rate


class JumpDemo(Demo):
    def __init__(self, repeat=False):
        self.repeat = repeat
        super().__init__()
        self.ground = self.model.geom("ground").id
        self.crouched = self.pose_at_extension(-0.014)
        self.extended = self.pose_at_extension(0.125)
        self.flight_pose = self.pose_at_extension(0.055)
        self.landing_pose = self.pose_at_extension(0.015)
        self.zero_speed = np.zeros_like(self.leg_targets)
        self.jac = np.zeros((3, self.model.nv))
        self.wheel_load = -self.model.body_mass.sum() * self.model.opt.gravity[2] / len(LEGS)

    def pose_at_extension(self, extension):
        """Move each wheel vertically relative to the chassis, keeping its fore/aft position."""
        model = self.model
        state = mujoco.MjData(model)
        state.qpos[:] = self.home_qpos
        jac = np.zeros((3, model.nv))
        for leg, _ in LEGS:
            joints = [model.joint(leg + suffix).id for suffix in ("大腿_joint", "小腿_joint")]
            wheel = model.body(leg + "轮").id
            mujoco.mj_kinematics(model, state)
            goal = state.xpos[wheel, 1:3] - np.array([0.0, extension])
            for _ in range(16):
                delta = goal - state.xpos[wheel, 1:3]
                if np.linalg.norm(delta) < 1e-7:
                    break
                mujoco.mj_comPos(model, state)
                mujoco.mj_jacBody(model, state, jac, None, wheel)
                angles = np.linalg.solve(jac[1:3, model.jnt_dofadr[joints]], delta)
                state.qpos[model.jnt_qposadr[joints]] += np.clip(angles, -0.2, 0.2)
                mujoco.mj_kinematics(model, state)
            else:
                raise ValueError(f"Unreachable wheel extension for {leg}: {extension} m")
            angles = state.qpos[model.jnt_qposadr[joints]]
            outside = (angles < model.jnt_range[joints, 0]) | (angles > model.jnt_range[joints, 1])
            if np.any(model.jnt_limited[joints] & outside):
                raise ValueError(f"Wheel extension exceeds the joint range for {leg}")
        return state.qpos[self.leg_positions]

    def reset(self):
        super().reset()
        self.support = set()
        self.start_cycle()

    def start_cycle(self):
        self.cycle_start = self.data.time
        self.phase = "Standing"
        self.takeoff = None
        self.touchdown = None
        self.pushed_on_ground = False
        self.unsupported_since = None

    def wheel_support(self):
        model = self.model
        supported = set()
        for contact in self.data.contact:
            if contact.efc_address >= 0:
                a, b = model.geom_bodyid[contact.geom]
                wheel = b if a == 0 else a if b == 0 else -1
                if wheel in self.wheel_bodies:
                    supported.add(wheel)
        return supported

    def step(self, wheel_target=0.0, external_support=None):
        model, data = self.model, self.data
        if external_support is None:
            mujoco.mj_step1(model, data)
            self.support = self.wheel_support()
        else:
            self.support = external_support

        if (self.repeat and data.time - self.cycle_start >= JUMP_SECONDS
                and self.phase == "Standing" and len(self.support) == len(LEGS)):
            self.start_cycle()
        t = data.time - self.cycle_start
        if t >= PUSH_START and self.takeoff is None:
            if self.support:
                self.pushed_on_ground = True
                self.unsupported_since = None
            elif self.pushed_on_ground:
                if self.unsupported_since is None:
                    self.unsupported_since = t
                # A single missed contact during the push is common with rolling cylinders.
                if t - self.unsupported_since >= 0.004 - 1e-10:
                    self.takeoff = self.unsupported_since
        elif self.takeoff is not None and self.touchdown is None and self.support:
            self.touchdown = t

        kp, kd = 300.0, 12.0
        if t < CROUCH_START:
            self.phase = "Standing"
            q, v = self.leg_targets, self.zero_speed
        elif t < PUSH_START:
            self.phase = "Crouch"
            q, v = trajectory(self.leg_targets, self.crouched, t - CROUCH_START, PUSH_START - CROUCH_START)
        elif self.touchdown is not None:
            elapsed = t - self.touchdown
            if elapsed < LANDING_DURATION:
                self.phase = "Landing"
                kp, kd = 65.0, 5.0
                q, v = self.landing_pose, self.zero_speed
            else:
                self.phase = "Recover" if elapsed < LANDING_DURATION + RECOVERY_DURATION else "Standing"
                q, v = trajectory(self.landing_pose, self.leg_targets, elapsed - LANDING_DURATION, RECOVERY_DURATION)
        else:
            self.phase = "Push-off" if self.takeoff is None else "Airborne"
            if t < PUSH_START + PUSH_DURATION or self.takeoff is None:
                kp, kd = 440.0, 13.0
                q, v = trajectory(self.crouched, self.extended, t - PUSH_START, PUSH_DURATION)
            else:
                tuck_start = max(self.takeoff, PUSH_START + PUSH_DURATION)
                q, v = trajectory(self.extended, self.flight_pose, t - tuck_start, 0.12)

        torque = data.qfrc_bias[self.leg_dofs].copy()
        for wheel in self.support:
            mujoco.mj_jacBody(model, data, self.jac, None, wheel)
            torque -= self.wheel_load * self.jac[2, self.leg_dofs]
        torque += kp * (q - data.qpos[self.leg_positions]) + kd * (v - data.qvel[self.leg_dofs])
        data.qfrc_applied[self.leg_dofs] = limit_im6014(torque, data.qvel[self.leg_dofs])
        wheel_speed = data.qvel[self.wheel_dofs]
        data.qfrc_applied[self.wheel_dofs] = limit_h55(0.7 * (wheel_target - wheel_speed), wheel_speed)
        if external_support is None:
            mujoco.mj_step2(model, data)

    def viewer_text(self):
        return (
            "In-place jump\nPhase\nWheels on ground\nLowest tread\nReplay",
            f"\n{self.phase}\n{len(self.support)} / 4\n{max(0.0, self.wheel_clearance()) * 100:.1f} cm\nR",
        )


def check(demo):
    model, data = demo.model, demo.data
    peak_clearance = peak_rise = peak_tilt = peak_leg_torque = 0.0
    stand = None
    for _ in range(round(JUMP_SECONDS / model.opt.timestep)):
        demo.step()
        peak_leg_torque = max(peak_leg_torque, np.abs(data.qfrc_applied[demo.leg_dofs]).max())
        if not np.isfinite(data.qpos).all() or not np.isfinite(data.qvel).all() or np.any(data.warning.number):
            raise RuntimeError(f"Unstable simulation at {data.time:.3f} s")
        for contact in data.contact:
            if contact.efc_address < 0:
                continue
            if demo.ground not in contact.geom or not np.isin(contact.geom, demo.wheel_geoms).any():
                raise RuntimeError(f"Unexpected body contact at {data.time:.3f} s: {contact.geom}")
        chassis = data.xpos[demo.chassis]
        if CROUCH_START - 0.1 < data.time <= CROUCH_START:
            if len(demo.support) != 4:
                raise RuntimeError("Did not establish four-wheel support before crouching")
            stand = chassis.copy()
        tilt = np.degrees(np.arccos(np.clip(data.xmat[demo.chassis, 8], -1, 1)))
        peak_tilt = max(peak_tilt, tilt)
        if demo.phase == "Airborne" and stand is not None:
            peak_clearance = max(peak_clearance, demo.wheel_clearance())
            peak_rise = max(peak_rise, chassis[2] - stand[2])
        if demo.touchdown is not None and not demo.support:
            raise RuntimeError("Lost wheel contact again after landing")
        if data.time > JUMP_SECONDS - 0.4:
            if (stand is None or len(demo.support) != 4 or np.linalg.norm(chassis - stand) > 0.015
                    or np.linalg.norm(data.qvel[:6]) > 0.04):
                raise RuntimeError("Did not settle back into the starting stance")

    if demo.takeoff is None or demo.touchdown is None:
        raise RuntimeError("Missing takeoff or touchdown")
    airtime = demo.touchdown - demo.takeoff
    if peak_leg_torque > IM6014_BRAKE_PEAK:
        raise RuntimeError(f"Leg torque exceeded limit: {peak_leg_torque:.2f} N m")
    if airtime < 0.12 or peak_clearance < 0.025 or peak_rise < 0.08 or peak_tilt > 3.0:
        raise RuntimeError(f"Jump outside expected range: {airtime=:.3f}, {peak_clearance=:.3f}, {peak_rise=:.3f}, {peak_tilt=:.2f}")
    print(f"PASS: airborne {airtime:.3f} s, lowest tread clearance {peak_clearance * 100:.1f} cm, "
          f"chassis rise {peak_rise * 100:.1f} cm, maximum tilt {peak_tilt:.2f} deg, "
          f"peak applied leg torque {peak_leg_torque:.1f} N m")
    print("Landed and settled on four wheels, no self-contact or numerical warnings")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify one jump without opening a window")
    args = parser.parse_args()
    demo = JumpDemo(repeat=not args.check)
    if args.check:
        check(demo)
    else:
        show(demo, lookat=(0.0, 0.0, 0.29))
