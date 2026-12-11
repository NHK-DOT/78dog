"""Replay a 78dog trajectory on the current course, or inspect the archived ramp run."""

import argparse
import csv
from collections import deque
from pathlib import Path
import time

import glfw
import mujoco
import mujoco.viewer
import numpy as np

from run_rc_course import CourseRobot

CSV_DIR = Path(__file__).resolve().parents[1] / "artifacts" / "csv"
RECORDED_COURSE = CSV_DIR.parents[1] / "old/xml/RC2027障碍场_原始布局_坡道回放_20261203_0414.xml"
INCIDENT = CSV_DIR / "78dog坡道_Isaac失稳4.08秒_机身平面坐标_20261203_0429.csv"
TRAJECTORY = CSV_DIR / "78dog坡道_MuJoCo50Hz_成功上坡位姿回放_20261203_0836.csv"


def load_trajectory(model, path=TRAJECTORY):
    columns = ["time_s", "base_x_m", "base_y_m", "base_z_m", "base_qw", "base_qx", "base_qy", "base_qz"]
    for joint in range(model.njnt):
        if model.jnt_type[joint] == mujoco.mjtJoint.mjJNT_HINGE:
            columns.append(model.joint(joint).name + "_rad")
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames or not set(columns).issubset(reader.fieldnames):
            raise ValueError(f"Missing time, base pose or joint columns in {path}")
        frames = np.array([[float(row[column]) for column in columns] for row in reader])
    if (not len(frames) or frames.shape[1] != 1 + model.nq
            or not np.isfinite(frames).all() or np.any(np.diff(frames[:, 0]) <= 0)):
        raise ValueError("Invalid trajectory timestamps or poses")
    return frames


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--incident-only", action="store_true", help="Open the field with only the logged XY marker")
    mode.add_argument("--trajectory", type=Path, help="Play this state CSV on the current RC field")
    args = parser.parse_args()
    if args.trajectory:
        robot = CourseRobot(parallel_meshes=False)
        model, data = robot.model, robot.data
        frames = load_trajectory(model, args.trajectory)
    elif args.incident_only:
        model = mujoco.MjModel.from_xml_path(str(RECORDED_COURSE))
        data = mujoco.MjData(model)
        frames = None
    else:
        robot = CourseRobot("ramp", course_path=RECORDED_COURSE)
        model, data = robot.model, robot.data
        frames = load_trajectory(model)
    if frames is not None:
        data.time = frames[0, 0]
        data.qpos[:] = frames[0, 1:]
    mujoco.mj_forward(model, data)

    keys = deque()
    with mujoco.viewer.launch_passive(
        model, data, key_callback=keys.append, show_left_ui=False, show_right_ui=False
    ) as viewer:
        with viewer.lock():
            viewer.cam.distance, viewer.cam.azimuth, viewer.cam.elevation = 3.7, 23, -27
            if args.trajectory:
                viewer.cam.type = mujoco.mjtCamera.mjCAMERA_TRACKING
                viewer.cam.trackbodyid = robot.chassis
                viewer.cam.lookat[:] = data.qpos[:3]
                annotation = "Current RC course"
            else:
                event_time, x, y = np.loadtxt(INCIDENT, delimiter=",", skiprows=1)
                viewer.cam.lookat[:] = (-6.2, -1.23, 0.32)
                # The marker height comes from the deck. The incident log contains only XY.
                deck = model.geom("platform_09")
                deck_z = data.geom_xpos[deck.id, 2] + deck.size[2]
                scene = viewer.user_scn
                mujoco.mjv_initGeom(
                    scene.geoms[0], mujoco.mjtGeom.mjGEOM_CYLINDER, [0.022, 0.075, 0.0],
                    [x, y, deck_z + 0.075], np.eye(3).ravel(), [1.0, 0.12, 0.04, 1.0],
                )
                scene.ngeom = 1
                annotation = f"Isaac incident XY   ({x:.3f}, {y:.3f}) m at {event_time:.2f} s"
        viewer.sync()

        if frames is None:
            viewer.set_texts((None, None, annotation, ""))
            while viewer.is_running():
                time.sleep(0.1)
            return

        stamps = frames[:, 0]
        index = 0
        playing = False
        previous = None
        start = time.monotonic()
        while viewer.is_running():
            now = time.monotonic()
            while keys:
                key = keys.popleft()
                if key == glfw.KEY_SPACE:
                    if index == len(frames) - 1:
                        index = 0
                    playing = not playing
                    start = now - stamps[index]
                elif key in (glfw.KEY_J, glfw.KEY_K, glfw.KEY_R, glfw.KEY_T):
                    playing = False
                    if key == glfw.KEY_R:
                        index = 0
                    elif key == glfw.KEY_T:
                        index = len(stamps) - 1 if args.trajectory else int(np.argmin(np.abs(stamps - event_time)))
                    else:
                        index = max(0, min(len(frames) - 1, index + (1 if key == glfw.KEY_K else -1)))
            if playing:
                index = int(np.searchsorted(stamps, now - start, side="right")) - 1
                index = max(0, min(index, len(frames) - 1))
                playing = index < len(frames) - 1
            if (index, playing) != previous:
                with viewer.lock():
                    data.time = stamps[index]
                    data.qpos[:] = frames[index, 1:]
                    mujoco.mj_forward(model, data)
                state = "Playing" if playing else "Paused"
                viewer.set_texts((None, None, f"MuJoCo   {data.time:.2f} / {stamps[-1]:.2f} s   {state}\n{annotation}", ""))
                viewer.sync(state_only=True)
                previous = (index, playing)
            time.sleep(0.01 if playing else 0.04)


if __name__ == "__main__":
    main()
