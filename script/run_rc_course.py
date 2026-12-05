"""Run 78dog from start zone 1 to the slalom on the supplied RC 2027 obstacle field."""

import argparse
import math
import time
import xml.etree.ElementTree as ET

import mujoco
import mujoco.viewer
import numpy as np

from remote_control import RemoteRobot
from run_mujoco_demo import SCENE

COURSE = SCENE.parent / "courses/Robocon2027.xml"
# Approach the slalom from the centre, then travel along the north side of its first leg.
WAYPOINTS = np.array([(2.25, -0.25), (2.82, -1.34), (4.35, -1.34), (5.25, -1.34)])
START_QUAT = np.array([math.sqrt(0.5), 0.0, 0.0, -math.sqrt(0.5)])
RAMP_WAYPOINTS = np.array([(-5.98, -0.43), (-5.98, -1.29), (-5.98, -1.96)])


def start_pose(route):
    if route == "ramp":
        return (-5.98, 0.03), (0.0, 0.0, 0.0, 1.0)
    return (0.0, 0.0), tuple(START_QUAT)


class CourseRobot(RemoteRobot):
    def scene_spec(self):
        field = ET.parse(self.course_path).getroot()
        robot = ET.parse(SCENE).getroot()
        # Use the robot model's physics settings; the field contributes static geometry.
        field.remove(field.find("option"))
        if robot.find("option") is not None:
            field.append(robot.find("option"))
        for mesh in robot.findall("asset/mesh"):
            mesh.set("file", str(SCENE.parent / mesh.get("file")))
            field.find("asset").append(mesh)
        field.find("worldbody").extend(robot.findall("worldbody/body"))
        spec = mujoco.MjSpec.from_string(ET.tostring(field, encoding="unicode"))
        spec.compiler.usethread = self.parallel_meshes
        return spec

    def build_model(self):
        if self.compiled_model is not None:
            return self.compiled_model
        return super().build_model()

    def __init__(self, route="slalom", course_path=COURSE, *, parallel_meshes=True, compiled_model=None):
        self.compiled_model = compiled_model
        self.course_path = course_path
        self.parallel_meshes = parallel_meshes
        super().__init__()
        self.home_qpos[:2], self.home_qpos[3:7] = start_pose(route)
        self.reset()


class Route:
    def __init__(self, name="slalom", *, final_radius=0.16):
        self.name = name
        self.final_radius = final_radius
        self.points = RAMP_WAYPOINTS if name == "ramp" else WAYPOINTS
        self.index = 0
        self.distance = 0.0
        self.last_xy = None
        self.arrival = None
        self.deadline = 60.0

    def target(self, xy, heading, t):
        if self.last_xy is not None:
            self.distance += float(np.linalg.norm(xy - self.last_xy))
        self.last_xy = xy.copy()
        if self.arrival is not None or t < 0.6:
            return np.zeros(4)
        delta = self.points[self.index] - xy
        distance = np.linalg.norm(delta)
        radius = self.final_radius if self.index == len(self.points) - 1 else 0.16
        if distance < radius:
            self.index += 1
            if self.index == len(self.points):
                self.arrival = t
                return np.zeros(4)
            delta = self.points[self.index] - xy
            distance = np.linalg.norm(delta)
        bearing = np.arctan2(delta[1], delta[0])
        error = np.arctan2(np.sin(bearing - heading), np.cos(bearing - heading))
        speed = min(0.75, max(0.55 if self.name == "ramp" else 0.0, distance))
        forward = speed * max(0.0, np.cos(error)) ** 3
        yaw = np.clip(2 * error, -0.48, 0.48) if abs(error) > 0.035 else 0.0
        return np.array([forward, 0.0, yaw, 0.0])

    def complete(self, t):
        return self.arrival is not None and t - self.arrival > 1.0


def motion(robot, route):
    d = robot.data
    xy = d.qpos[:2]
    r = d.xmat[robot.chassis].reshape(3, 3)
    if not np.isfinite(xy).all() or abs(xy[0]) > 7 or abs(xy[1]) > 3 or r[2, 2] < 0.80:
        raise RuntimeError(f"Robot tipped or left field at {d.time:.2f}s, {xy}")
    if d.time > route.deadline:
        raise RuntimeError(f"Waypoint {route.index + 1} timed out at {xy}")
    return route.target(xy, np.arctan2(r[1, 1], r[0, 1]), d.time)


def result(robot, route, support=None):
    wheels = robot.data.xpos[robot.wheel_bodies, 2] - robot.radius
    if route.name == "ramp":
        support = robot.wheel_support() if support is None else support
        if len(support) != 4 or not np.allclose(wheels, 0.36, atol=0.025):
            raise RuntimeError(f"Expected four supported wheels on the platform, wheel bottoms {wheels}")
    return (
        f"Reached {route.index}/{len(route.points)} waypoints in {route.arrival:.2f} s, "
        f"travel {route.distance:.3f} m, final xy {robot.data.qpos[:2].round(3)}, "
        f"lowest wheel bottom z={wheels.min():.3f} m"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--manual", action="store_true")
    parser.add_argument("--route", choices=("slalom", "ramp"), default="slalom")
    args = parser.parse_args()
    if args.manual:
        from run_mujoco_remote import main as remote

        remote(lambda: CourseRobot(args.route), "78dog | RC 2027 remote")
        return
    robot, route = CourseRobot(args.route), Route(args.route)
    if args.check:
        while not route.complete(robot.data.time):
            robot.drive(motion(robot, route))
        print(result(robot, route))
        return
    with mujoco.viewer.launch_passive(
        robot.model, robot.data, show_left_ui=False, show_right_ui=False
    ) as viewer:
        viewer.cam.lookat[:] = (0.0, 0.0, 0.0)
        viewer.cam.distance, viewer.cam.azimuth, viewer.cam.elevation = 14.0, 90.0, -52.0
        while viewer.is_running():
            start = time.monotonic()
            with viewer.lock():
                for _ in range(10):
                    robot.drive(motion(robot, route))
                if route.complete(robot.data.time) and robot.data.time - route.arrival > 3.0:
                    print(result(robot, route), flush=True)
                    robot.reset()
                    route = Route(args.route)
            viewer.set_texts((None, None, "78dog | RC 2027", f"Waypoint {route.index} / {len(route.points)}"))
            viewer.sync()
            time.sleep(max(0.0, 0.02 - (time.monotonic() - start)))


if __name__ == "__main__":
    main()
