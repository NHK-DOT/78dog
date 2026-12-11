"""Drive 78dog in the RC field with PhysX and the MuJoCo remote's torque controller."""

import argparse
from collections import deque
from pathlib import Path
from tempfile import TemporaryDirectory
import time

from isaaclab.app import AppLauncher

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--check", action="store_true", help="Verify route then exit")
parser.add_argument("--check-actions", action="store_true", help="Measure each motion separately")
parser.add_argument("--manual", action="store_true", help="Start with keyboard/gamepad control")
parser.add_argument("--route", choices=("slalom", "ramp"), default="slalom")
AppLauncher.add_app_launcher_args(parser)
args = parser.parse_args()
app = AppLauncher(args).app

import carb.input
import glfw
import mujoco
import numpy as np
import omni.usd
import torch
from isaaclab import sim
from isaaclab.actuators import ImplicitActuatorCfg
from isaaclab.assets import Articulation, ArticulationCfg
from isaaclab.sensors import ContactSensor, ContactSensorCfg

from isaac_rc_field import build_field
from isaac_rolling_asset import LINK_NAMES, prepare
from remote_control import FULL_SCALE, RemoteRobot
from remote_trace import export_trace
from run_mujoco_demo import DEMO_KNEE_LIMIT_DEG
from run_mujoco_remote import pad_axes
from run_rc_course import Route, motion, result, start_pose


class PhysXDog:
    def __init__(self, cache):
        # A single CPU PhysX articulation allows synchronous feedback without GPU readbacks.
        self.controller = RemoteRobot()
        self.dt = self.controller.model.opt.timestep
        self.sim = sim.SimulationContext(sim.SimulationCfg(dt=self.dt, device="cpu", render_interval=10))
        stage = omni.usd.get_context().get_stage()
        print(f"Field: {build_field(stage)} geoms", flush=True)
        light = sim.DomeLightCfg(intensity=2300.0)
        light.func("/World/Light", light)
        m, c = self.controller.model, self.controller
        joint_ids = np.flatnonzero(m.jnt_type == mujoco.mjtJoint.mjJNT_HINGE)
        self.names = [m.joint(i).name for i in joint_ids]
        self.phys_names = [LINK_NAMES[n.removesuffix("_joint")] for n in self.names]
        self.positions, self.dofs = m.jnt_qposadr[joint_ids], m.jnt_dofadr[joint_ids]
        stance = dict(zip(self.phys_names, map(float, c.home_qpos[self.positions])))
        urdf, height = prepare(cache, stance, np.deg2rad(DEMO_KNEE_LIMIT_DEG))
        xy, orientation = start_pose("slalom" if args.check_actions else args.route)
        drive = sim.UrdfConverterCfg.JointDriveCfg(
            target_type="none",
            gains=sim.UrdfConverterCfg.JointDriveCfg.PDGainsCfg(stiffness=0.0, damping=0.0),
        )
        asset = ArticulationCfg(
            prim_path="/World/Dog",
            spawn=sim.UrdfFileCfg(
                asset_path=str(urdf),
                usd_dir=str(cache / "usd"),
                fix_base=False,
                joint_drive=drive,
                activate_contact_sensors=True,
            ),
            init_state=ArticulationCfg.InitialStateCfg(pos=(*xy, height), rot=orientation, joint_pos=stance),
            actuators={
                "legs": ImplicitActuatorCfg(
                    joint_names_expr=[".*_(hip|thigh|knee)"],
                    stiffness=0.0,
                    damping=0.0,
                    effort_limit_sim=34.4,
                    velocity_limit_sim=43.36,
                ),
                "wheels": ImplicitActuatorCfg(
                    joint_names_expr=[".*_wheel"],
                    stiffness=0.0,
                    damping=0.0,
                    effort_limit_sim=9.0,
                    velocity_limit_sim=124.09291,
                ),
            },
        )
        self.dog = Articulation(asset)
        self.contact = ContactSensor(ContactSensorCfg(prim_path="/World/Dog/.*_wheel", update_period=0.0))
        self.sim.reset()
        self.joints, _ = self.dog.find_joints(self.phys_names, preserve_order=True)
        self.wheel_sensors, _ = self.contact.find_bodies(
            [n for n in self.phys_names if n.endswith("_wheel")], preserve_order=True
        )
        assert len(self.joints) == 16 and len(self.wheel_sensors) == 4
        self.trace = deque(maxlen=round(60 / self.dt))
        self.reset()
        if not args.headless:
            if args.route == "ramp":
                self.sim.set_camera_view(eye=(-2.6, -3.7, 3.0), target=(-6.1, -1.15, 0.18))
            else:
                self.sim.set_camera_view(eye=(0.0, -9.4, 10.0), target=(0.0, 0.0, 0.0))

    def reset(self):
        self.controller.reset()
        self.dog.reset()
        r = self.dog.data.default_root_state.clone()
        self.dog.write_root_pose_to_sim(r[:, :7])
        self.dog.write_root_velocity_to_sim(r[:, 7:])
        self.dog.write_joint_state_to_sim(self.dog.data.default_joint_pos, self.dog.data.default_joint_vel)
        self.contact.reset()
        self.trace.clear()
        self.sync_state()

    def sync_state(self):
        # MuJoCo supplies kinematics, bias terms and Jacobians only. PhysX integrates every step.
        c = self.controller
        d, state = c.data, self.dog.data
        d.qpos[:3] = state.root_link_pos_w[0].numpy()
        d.qpos[3:7] = state.root_link_quat_w[0].numpy()
        d.qvel[:3] = state.root_link_lin_vel_w[0].numpy()
        d.qvel[3:6] = state.root_link_ang_vel_b[0].numpy()
        d.qpos[self.positions] = state.joint_pos[0, self.joints].numpy()
        d.qvel[self.dofs] = state.joint_vel[0, self.joints].numpy()
        mujoco.mj_kinematics(c.model, d)
        mujoco.mj_comPos(c.model, d)
        mujoco.mj_comVel(c.model, d)
        mujoco.mj_rne(c.model, d, 0, d.qfrc_bias)

    def wheel_support(self):
        force = self.contact.data.net_forces_w[0, self.wheel_sensors, 2].numpy()
        return set(self.controller.wheel_bodies[force > 0.1])

    def step(self, command, jump=False, render=False):
        c, d = self.controller, self.controller.data
        c.drive(command, jump, external_support=self.wheel_support())
        torque = d.qfrc_applied[self.dofs]
        self.trace.append(np.r_[d.time, d.qvel[self.dofs], torque])
        self.dog.set_joint_effort_target(torch.from_numpy(torque.astype(np.float32))[None, :], self.joints)
        self.dog.write_data_to_sim()
        self.sim.step(render=render)
        self.dog.update(self.dt)
        self.contact.update(self.dt)
        d.time += self.dt
        self.sync_state()


class RemoteInput:
    def __init__(self):
        import omni.appwindow

        self.api = carb.input.acquire_input_interface()
        self.keyboard = omni.appwindow.get_default_app_window().get_keyboard()
        self.keys, self.events, self.pad_buttons = set(), set(), set()
        self.sub = self.api.subscribe_to_keyboard_events(self.keyboard, self.on_key)
        self.glfw_active = glfw.init()

    def on_key(self, event, *_):
        name = event.input.name
        if event.type == carb.input.KeyboardEventType.KEY_PRESS:
            self.keys.add(name)
            self.events.add(name)
        elif event.type == carb.input.KeyboardEventType.KEY_RELEASE:
            self.keys.discard(name)
        return True

    def read(self):
        keys = self.keys
        axes = np.array(
            [
                int("W" in keys) - int("S" in keys),
                int("A" in keys) - int("D" in keys),
                int(bool(keys & {"Q", "LEFT"})) - int(bool(keys & {"E", "RIGHT"})),
                int("UP" in keys) - int("DOWN" in keys),
            ],
            dtype=float,
        )
        events, self.events = self.events, set()
        if self.glfw_active:
            glfw.poll_events()
            pad = next((i for i in range(glfw.JOYSTICK_LAST + 1) if glfw.joystick_is_gamepad(i)), None)
            state = glfw.get_gamepad_state(pad) if pad is not None else None
            pressed = set()
            if state:
                axes += pad_axes(state)
                pressed = {i for i, x in enumerate(state.buttons) if x}
                for button, key in [
                    (glfw.GAMEPAD_BUTTON_A, "SPACE"),
                    (glfw.GAMEPAD_BUTTON_Y, "P"),
                    (glfw.GAMEPAD_BUTTON_START, "R"),
                ]:
                    if button in pressed - self.pad_buttons:
                        events.add(key)
            self.pad_buttons = pressed
        return np.clip(axes, -1, 1) * FULL_SCALE, events

    def close(self):
        self.api.unsubscribe_to_keyboard_events(self.keyboard, self.sub)
        if self.glfw_active:
            glfw.terminate()


def check_actions(dog):
    c = dog.controller
    for axis, name in enumerate(("forward", "strafe", "yaw", "pitch")):
        for sign in (-1, 1):
            dog.reset()
            target = np.zeros(4)
            target[axis] = sign * FULL_SCALE[axis]
            for i in range(2000):
                dog.step(np.zeros(4) if i < 400 else target, jump=i == 1300 and axis in (1, 2))
            d = c.data
            rot = d.xmat[c.chassis].reshape(3, 3)
            values = (d.qpos[0], d.qpos[1], np.arctan2(rot[1, 1], rot[0, 1]), np.arcsin(rot[2, 1]))
            print(
                f"ACTION {name} {sign:+} {values[axis]:+.4f} up={rot[2, 2]:.4f} {c.jump_feedback}", flush=True
            )
            if sign * values[axis] <= (0.7, 0.04, 0.14, 0.065)[axis] or rot[2, 2] < 0.9:
                raise RuntimeError(f"{name} did not track its direction")
            if axis in (1, 2) and "blocked" not in c.jump_feedback:
                raise RuntimeError("Expected jump lockout")
    for speed in (0.0, 1.5, -1.5):
        dog.reset()
        target = np.array([speed, 0, 0, 0])
        peak = 0.0
        for i in range(2300):
            dog.step(target, jump=i == 1100)
            if c.phase == "Airborne":
                peak = max(peak, c.wheel_clearance())
        print(
            f"JUMP {speed:+.1f} m/s peak={peak * 100:.2f} cm takeoff={c.takeoff} landing={c.touchdown} {c.jump_feedback}",
            flush=True,
        )
        if peak < 0.015 or c.touchdown is None or c.jumping:
            raise RuntimeError("Jump did not complete")


def run(dog):
    c, route = dog.controller, Route(args.route)
    if args.check_actions:
        check_actions(dog)
        return
    if args.check:
        while not route.complete(c.data.time):
            dog.step(motion(c, route))
        print("PhysX", result(c, route, dog.wheel_support()), flush=True)
        return
    keys = RemoteInput()
    auto = not args.manual
    try:
        while app.is_running():
            start = time.monotonic()
            target, events = keys.read()
            if "ESCAPE" in events:
                break
            if "R" in events or "M" in events:
                dog.reset()
                route = Route(args.route)
                if "M" in events:
                    auto = not auto
            if np.any(target) or "SPACE" in events:
                auto = False
            if "P" in events and dog.trace:
                paths = export_trace(np.stack(dog.trace), dog.names, label="IsaacRC遥控_48V_16关节仿真曲线")
                print(*paths, sep="\n", flush=True)
            for i in range(10):
                dog.step(
                    motion(c, route) if auto else target, jump=i == 0 and "SPACE" in events, render=i == 9
                )
            if auto and route.complete(c.data.time) and c.data.time - route.arrival > 3.0:
                print("PhysX", result(c, route, dog.wheel_support()), flush=True)
                dog.reset()
                route = Route(args.route)
            time.sleep(max(0.0, 0.02 - (time.monotonic() - start)))
    finally:
        keys.close()


if __name__ == "__main__":
    with TemporaryDirectory(prefix="dog78-rc-") as temp:
        run(PhysXDog(Path(temp)))
    app.close()
