"""Stand and roll on level ground in the repaired MuJoCo scene."""

import argparse
from pathlib import Path
from threading import Event
import time

import mujoco
import mujoco.viewer
import numpy as np

from motor_limits import limit_h55, limit_im6014

SCENE = Path(__file__).resolve().parents[1] / "model" / "scene.xml"
FORWARD_START = 2.0
REVERSE_START = 8.0
ROLL_SECONDS = 4.8
RAMP_SECONDS = 1.6
CYCLE_SECONDS = 14.4
DEMO_LEG_EFFORT_LIMIT = 26.0
WHEEL_SPEED = 2.15
UPPER_LEG_SLOPE_DEG = 36.0
KNEE_OPENING_DEG = 75.0
DEMO_KNEE_LIMIT_DEG = 125.0
LEGS = (("左前", 1), ("右前", 1), ("左后", -1), ("右后", -1))
TREAD_CENTER_Z = {"左前轮": 0.057, "右前轮": -0.040, "左后轮": 0.040, "右后轮": -0.057}


def roll_ramp(elapsed: float) -> float:
    # Quintic easing gives zero slope and curvature at the ends of the ramp.
    ramp = min(1.0, max(0.0, min(elapsed, ROLL_SECONDS - elapsed) / RAMP_SECONDS))
    return ramp**3 * (10.0 + ramp * (-15.0 + 6.0 * ramp))


class Demo:
    def scene_spec(self):
        return mujoco.MjSpec.from_file(str(SCENE))

    def build_model(self):
        spec = self.scene_spec()
        # The CAD wheels stay visible. The demo uses a round collider at each measured tread band.
        for name, center_z in TREAD_CENTER_Z.items():
            (tread,) = (geom for geom in spec.body(name).geoms if geom.contype)
            tread.type = mujoco.mjtGeom.mjGEOM_CYLINDER
            tread.meshname = ""
            tread.pos = [0.0, 0.0, center_z]
            tread.quat = [1.0, 0.0, 0.0, 0.0]
            tread.size = [0.0704, 0.0085, 0.0]
        return spec.compile()

    def __init__(self) -> None:
        self.model = self.build_model()
        self.data = mujoco.MjData(self.model)
        self.chassis = self.model.body("机身").id

        hinges = np.flatnonzero(self.model.jnt_type == mujoco.mjtJoint.mjJNT_HINGE)
        wheel_joints = np.array([i for i in hinges if self.model.joint(i).name.endswith("轮_joint")])
        leg_joints = np.setdiff1d(hinges, wheel_joints)
        if len(wheel_joints) != 4 or len(leg_joints) != 12:
            raise ValueError("Expected four wheel joints and twelve leg joints")

        # Permit complete wheel turns for this rolling demonstration only.
        self.model.jnt_limited[wheel_joints] = 0
        self.wheel_dofs = self.model.jnt_dofadr[wheel_joints]
        self.leg_dofs = self.model.jnt_dofadr[leg_joints]
        self.leg_positions = self.model.jnt_qposadr[leg_joints]
        self.wheel_bodies = self.model.jnt_bodyid[wheel_joints]
        self.wheel_geoms = np.flatnonzero(
            (self.model.geom_contype > 0) & np.isin(self.model.geom_bodyid, self.wheel_bodies)
        )
        self.leg_bodies = np.array([
            [self.model.body(f"{leg}{part}").id for part in ("大腿", "小腿", "轮")]
            for leg, _ in LEGS
        ])

        self.home_qpos = self.solve_stance()
        self.leg_targets = self.home_qpos[self.leg_positions]
        self.set_stance_height()
        self.reset()

        # Balance the estimated vertical ground load in the nominal stance.
        vertical_force = -self.model.body_mass.sum() * self.model.opt.gravity[2] / len(self.wheel_bodies)
        self.stance_torque = self.data.qfrc_bias[self.leg_dofs].copy()
        jacobian = np.zeros((3, self.model.nv))
        for body in self.wheel_bodies:
            mujoco.mj_jacBody(self.model, self.data, jacobian, None, int(body))
            self.stance_torque -= vertical_force * jacobian[2, self.leg_dofs]

    def leg_angles(self) -> tuple[np.ndarray, np.ndarray]:
        thigh, knee, wheel = self.data.xpos[self.leg_bodies].transpose(1, 0, 2)
        upper = thigh - knee
        lower = wheel - knee
        links = np.stack((upper, lower))
        side_slopes = np.degrees(np.arctan2(np.abs(links[..., 2]), np.abs(links[..., 1])))
        norms = np.linalg.norm(upper, axis=1) * np.linalg.norm(lower, axis=1)
        cosine = np.sum(upper * lower, axis=1) / norms
        openings = np.degrees(np.arccos(np.clip(cosine, -1, 1)))
        return side_slopes, openings

    def solve_stance(self) -> np.ndarray:
        model = self.model
        data = self.data
        data.qpos[:] = model.qpos0
        directions = np.array([direction for _, direction in LEGS])
        thighs = [model.joint(f"{leg}大腿_joint").id for leg, _ in LEGS]
        knees = [model.joint(f"{leg}小腿_joint").id for leg, _ in LEGS]
        model.jnt_range[knees] = np.deg2rad([-DEMO_KNEE_LIMIT_DEG, DEMO_KNEE_LIMIT_DEG])
        data.qpos[model.jnt_qposadr[thighs]] = directions * np.deg2rad(90.0 - UPPER_LEG_SLOPE_DEG)

        lower = np.full(len(LEGS), 90.0)
        upper = np.full(len(LEGS), DEMO_KNEE_LIMIT_DEG)
        for _ in range(18):
            bend = (lower + upper) / 2
            data.qpos[model.jnt_qposadr[knees]] = -directions * np.deg2rad(bend)
            mujoco.mj_kinematics(model, data)
            _, openings = self.leg_angles()
            needs_more_bend = openings > KNEE_OPENING_DEG
            lower = np.where(needs_more_bend, bend, lower)
            upper = np.where(needs_more_bend, upper, bend)

        if np.any(np.abs(openings - KNEE_OPENING_DEG) > 0.1):
            raise RuntimeError("Could not reach the requested 3D knee opening")
        return data.qpos.copy()

    def set_stance_height(self) -> None:
        model = self.model
        data = self.data
        data.qpos[:] = self.home_qpos
        mujoco.mj_forward(model, data)
        # Start 4 mm above the floor and settle under gravity.
        self.home_qpos[2] += 0.004 - self.wheel_clearance()

    def wheel_clearance(self) -> float:
        model, data = self.model, self.data
        wheel_geoms = self.wheel_geoms
        axis_z = np.abs(data.geom_xmat[wheel_geoms, 8])
        radius = model.geom_size[wheel_geoms, 0]
        half_width = model.geom_size[wheel_geoms, 1]
        vertical_reach = radius * np.sqrt(np.maximum(0.0, 1.0 - axis_z**2)) + half_width * axis_z
        return float((data.geom_xpos[wheel_geoms, 2] - vertical_reach).min())

    def reset(self) -> None:
        mujoco.mj_resetData(self.model, self.data)
        self.data.qpos[:] = self.home_qpos
        mujoco.mj_forward(self.model, self.data)

    def step(self) -> None:
        data = self.data
        t = data.time % CYCLE_SECONDS
        wheel_speed = WHEEL_SPEED * (roll_ramp(t - FORWARD_START) - roll_ramp(t - REVERSE_START))

        leg_error = self.leg_targets - data.qpos[self.leg_positions]
        leg_torque = self.stance_torque + 260.0 * leg_error - 10.0 * data.qvel[self.leg_dofs]
        wheel_torque = 0.7 * (wheel_speed - data.qvel[self.wheel_dofs])
        leg_request = np.clip(leg_torque, -DEMO_LEG_EFFORT_LIMIT, DEMO_LEG_EFFORT_LIMIT)
        data.qfrc_applied[self.leg_dofs] = limit_im6014(leg_request, data.qvel[self.leg_dofs])
        data.qfrc_applied[self.wheel_dofs] = limit_h55(wheel_torque, data.qvel[self.wheel_dofs])
        mujoco.mj_step(self.model, data)

    def viewer_text(self) -> tuple[str, str]:
        t = self.data.time % CYCLE_SECONDS
        phase = "Standing"
        if FORWARD_START <= t < FORWARD_START + ROLL_SECONDS:
            phase = "Rolling forward"
        elif REVERSE_START <= t < REVERSE_START + ROLL_SECONDS:
            phase = "Rolling backward"
        travel = self.data.xpos[self.chassis, 1]
        slopes, openings = self.leg_angles()
        return (
            "Wheel-leg demo\nPhase\nThigh / shank vs horizontal\n3D knee opening\nTravel along Y\nReset",
            f"\n{phase}\n{slopes[0].mean():.1f} / {slopes[1].mean():.1f} deg\n"
            f"{openings.min():.1f}-{openings.max():.1f} deg\n{travel:+.2f} m\nR",
        )


def check(demo: Demo) -> None:
    data = demo.data
    steps = round(CYCLE_SECONDS / demo.model.opt.timestep)
    stand_step = round(FORWARD_START / demo.model.opt.timestep)
    positions = np.empty((steps, 3))
    upright = np.empty(steps)
    for i in range(steps):
        demo.step()
        positions[i] = data.xpos[demo.chassis]
        upright[i] = data.xmat[demo.chassis, 8]
        if i + 1 == stand_step:
            ground = demo.model.geom("ground").id
            standing_wheels = set()
            for contact in data.contact:
                first, second = contact.geom
                if ground in (first, second):
                    wheel = second if first == ground else first
                    standing_wheels.add(demo.model.geom_bodyid[wheel])
            slopes, openings = demo.leg_angles()
            if not set(demo.wheel_bodies).issubset(standing_wheels):
                raise RuntimeError("Expected all four wheels on the ground")
            if np.any(np.abs(openings - KNEE_OPENING_DEG) > 1.5):
                raise RuntimeError("Standing leg angles did not settle near the requested 3D opening")
            for (leg, direction), bodies in zip(LEGS, demo.leg_bodies):
                thigh, knee, wheel = data.xpos[bodies, 1]
                if min(direction * (thigh - knee), direction * (wheel - knee)) <= 0:
                    raise RuntimeError(f"Expected {leg} knee to point inward in side view")
            print(f"Standing slopes from horizontal: upper {slopes[0].min():.1f}-{slopes[0].max():.1f} deg, "
                  f"lower {slopes[1].min():.1f}-{slopes[1].max():.1f} deg")
            print(f"Knee opening: side view {slopes.sum(axis=0).min():.1f}-{slopes.sum(axis=0).max():.1f} deg, "
                  f"3D {openings.min():.1f}-{openings.max():.1f} deg")

    if not np.isfinite(positions).all() or np.any(data.warning.number):
        raise RuntimeError("Simulation produced a non-finite state or a numerical warning")
    min_height = positions[:, 2].min()
    peak_travel = positions[:, 1].max()
    return_offset = abs(positions[-1, 1])
    peak_tilt = np.degrees(np.arccos(np.clip(upright.min(), -1, 1)))
    if min_height < demo.home_qpos[2] - 0.06 or peak_tilt > 5 or peak_travel < 0.30 or return_offset > 0.08:
        raise RuntimeError("Stand and roll check failed")
    print(f"PASS: {data.time:.1f} s, min height {min_height:.3f} m, max tilt {peak_tilt:.1f} deg")
    print(f"Forward travel {peak_travel:.3f} m, return offset {return_offset:.3f} m")


def show(demo: Demo, lookat=(0.0, 0.22, 0.22)) -> None:
    reset_requested = Event()

    def key_callback(key: int) -> None:
        if key in (ord("R"), ord("r")):
            reset_requested.set()

    with mujoco.viewer.launch_passive(
        demo.model, demo.data, key_callback=key_callback, show_left_ui=False, show_right_ui=False
    ) as viewer:
        with viewer.lock():
            viewer.cam.lookat[:] = lookat
            viewer.cam.distance = 1.75
            viewer.cam.azimuth = 169
            viewer.cam.elevation = -12
        print("MuJoCo demo viewer opened", flush=True)

        timestep = demo.model.opt.timestep
        steps_per_frame = max(1, round(1 / (60 * timestep)))
        while viewer.is_running():
            frame_start = time.monotonic()
            with viewer.lock():
                if reset_requested.is_set():
                    demo.reset()
                    reset_requested.clear()
                for _ in range(steps_per_frame):
                    demo.step()

                labels, values = demo.viewer_text()
            viewer.set_texts((None, None, labels, values))
            viewer.sync()
            time.sleep(max(0.0, frame_start + steps_per_frame * timestep - time.monotonic()))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check one cycle without opening a window")
    args = parser.parse_args()
    demo = Demo()
    if args.check:
        check(demo)
    else:
        show(demo)


if __name__ == "__main__":
    main()
