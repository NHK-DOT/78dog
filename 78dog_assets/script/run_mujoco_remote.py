"""Interactive keyboard and Xbox wheel-leg simulation."""

from concurrent.futures import ThreadPoolExecutor
import time

import glfw
import mujoco
import numpy as np

from remote_control import FULL_SCALE, RemoteRobot
from remote_trace import DriveTrace, export_trace


def pad_axes(state):
    stick = np.array([state.axes[glfw.GAMEPAD_AXIS_LEFT_Y], state.axes[glfw.GAMEPAD_AXIS_LEFT_X],
                      state.axes[glfw.GAMEPAD_AXIS_RIGHT_X], state.axes[glfw.GAMEPAD_AXIS_RIGHT_Y]])
    return -np.sign(stick) * np.clip((np.abs(stick) - .16) / .84, 0, 1)


class Controls:
    def __init__(self, window):
        self.window = window
        self.events = set()
        self.pad = None
        self.buttons = set()
        self.next_scan = 0
        glfw.set_key_callback(window, self.on_key)

    def on_key(self, window, key, scancode, action, mods):
        if action == glfw.PRESS:
            events = {glfw.KEY_SPACE: "jump", glfw.KEY_P: "export", glfw.KEY_R: "reset"}
            if key in events:
                self.events.add(events[key])
            elif key == glfw.KEY_ESCAPE:
                glfw.set_window_should_close(window, True)

    def read(self):
        now = time.monotonic()
        if self.pad is None and now >= self.next_scan:
            self.pad = next((i for i in range(glfw.JOYSTICK_LAST + 1) if glfw.joystick_is_gamepad(i)), None)
            self.next_scan = now + 1
        state = glfw.get_gamepad_state(self.pad) if self.pad is not None else None
        if state is None:
            self.pad = None
        focused = glfw.get_window_attrib(self.window, glfw.FOCUSED)
        axes = np.zeros(4)
        pressed = set()
        if state:
            axes = pad_axes(state)
            pressed = {i for i, value in enumerate(state.buttons) if value}
            for button, event in ((glfw.GAMEPAD_BUTTON_A, "jump"), (glfw.GAMEPAD_BUTTON_Y, "export"),
                                  (glfw.GAMEPAD_BUTTON_START, "reset")):
                if button in pressed - self.buttons:
                    self.events.add(event)
        self.buttons = pressed
        events, self.events = self.events, set()
        if not focused:
            return np.zeros(4), set()

        def held(*keys):
            return int(any(glfw.get_key(self.window, key) == glfw.PRESS for key in keys))

        axes += [held(glfw.KEY_W) - held(glfw.KEY_S), held(glfw.KEY_A) - held(glfw.KEY_D),
                 held(glfw.KEY_Q, glfw.KEY_LEFT) - held(glfw.KEY_E, glfw.KEY_RIGHT),
                 held(glfw.KEY_UP) - held(glfw.KEY_DOWN)]
        return np.clip(axes, -1, 1) * FULL_SCALE, events


def draw_grid(scene, position):
    kind = mujoco.mjtGeom.mjGEOM_LINE
    center = np.round(position[:2] * 2) / 2
    for axis in (0, 1):
        for n in range(-5, 6):
            start = np.r_[center, .001]
            start[axis] += .5 * n
            start[1 - axis] -= 2.5
            end = start.copy()
            end[1 - axis] += 5.
            geom = scene.geoms[scene.ngeom]
            mujoco.mjv_initGeom(geom, kind, np.zeros(3), start, np.eye(3).ravel(), [.38, .42, .47, 1.])
            mujoco.mjv_connector(geom, kind, 1., start, end)
            scene.ngeom += 1


def run(window, robot):
    model, data = robot.model, robot.data
    keys = Controls(window)
    trace = DriveTrace(robot)
    camera, option = mujoco.MjvCamera(), mujoco.MjvOption()
    camera.distance, camera.azimuth, camera.elevation = 1.8, 148, -19
    scene = mujoco.MjvScene(model, maxgeom=model.ngeom + 150)
    context = mujoco.MjrContext(model, mujoco.mjtFontScale.mjFONTSCALE_150)
    dt = model.opt.timestep
    last, credit = time.monotonic(), 0.
    pending = None
    status = ""
    try:
        with ThreadPoolExecutor(max_workers=1) as exporter:
            while not glfw.window_should_close(window):
                glfw.poll_events()
                target, events = keys.read()
                if "reset" in events:
                    robot.reset()
                    trace.count = 0
                if "jump" in events and not robot.jumping:
                    robot.request_jump(target)
                if pending is not None and pending.done():
                    try:
                        paths = pending.result()
                        print("Saved", *paths, sep="\n", flush=True)
                        status = "Saved CSV + PDF in artifacts"
                    except Exception as error:
                        status = f"Export failed: {error}"
                        print(status, flush=True)
                    pending = None
                if "export" in events and pending is None and trace.count > 1:
                    pending = exporter.submit(export_trace, trace.snapshot(), trace.names)
                    status = "Exporting CSV + PDF..."

                now = time.monotonic()
                credit += min(now-last, .08)
                last = now
                while credit >= dt:
                    trace.step(robot, target, False)
                    credit -= dt

                camera.lookat[:] = data.xpos[robot.chassis]
                mujoco.mjv_updateScene(model, data, option, None, camera, mujoco.mjtCatBit.mjCAT_ALL, scene)
                draw_grid(scene, camera.lookat)
                width, height = glfw.get_framebuffer_size(window)
                if width and height:
                    rect = mujoco.MjrRect(0, 0, width, height)
                    mujoco.mjr_render(rect, scene, context)
                    rotation = data.xmat[robot.chassis].reshape(3, 3)
                    velocity = rotation.T @ data.qvel[:3]
                    hud = ("W/S forward/back   A/D strafe   Q/E or Left/Right turn\n"
                           "Up/Down pitch   Space jump   P export   R reset   Esc exit\n"
                           "Xbox: LS move   RS turn/pitch   A jump   Y export   Menu reset\n\n"
                           f"{robot.phase}   {data.time:.1f} s\n"
                           f"Forward {velocity[1]:+.2f} m/s   Left {-velocity[0]:+.2f} m/s\n"
                           f"Yaw {np.rad2deg(data.qvel[5]):+.1f} deg/s   "
                           f"Pitch {np.rad2deg(np.arcsin(np.clip(rotation[2,1],-1,1))):+.1f} deg\n"
                           f"Target F/L {robot.command[0]:+.2f} / {robot.command[1]:+.2f} m/s\n"
                           f"{'Gamepad connected' if keys.pad is not None else 'Keyboard'}\n{status}\n"
                           f"{robot.jump_feedback if data.time < robot.feedback_until else ''}")
                    mujoco.mjr_overlay(mujoco.mjtFont.mjFONT_NORMAL, mujoco.mjtGridPos.mjGRID_TOPLEFT,
                                       rect, hud, "", context)
                    glfw.swap_buffers(window)
                time.sleep(max(0, now + 1/60 - time.monotonic()))
    finally:
        context.free()


def main(robot_factory=RemoteRobot, title="78dog | Remote control"):
    if not glfw.init():
        raise RuntimeError("Could not initialize GLFW on the desktop display")
    try:
        window = glfw.create_window(1050, 690, title, None, None)
        if not window:
            raise RuntimeError("Could not open the MuJoCo window")
        glfw.make_context_current(window)
        glfw.swap_interval(1)
        run(window, robot_factory())
    finally:
        glfw.terminate()


if __name__ == "__main__":
    main()
