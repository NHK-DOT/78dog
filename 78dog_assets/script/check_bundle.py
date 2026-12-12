"""离线检查 78dog 交接包：python 78dog_assets/script/check_bundle.py。"""

import json
import xml.etree.ElementTree as ET

import mujoco
import numpy as np

from remote_control import ACTION_SCALE_LEG
from run_mujoco_demo import LEGS, SCENE
from run_rc_course import CourseRobot


def check_assets():
    directory = SCENE.parent
    names = [leg + part + "_joint" for leg, _ in LEGS for part in ("髋", "大腿", "小腿", "轮")]
    spec = json.loads((directory / "user_model.json").read_text(encoding="utf-8"))
    if {joint["name"]: joint["type"] for joint in spec["joints"]} != dict.fromkeys(names, "continuous"):
        raise ValueError("Unexpected user_model.json joint definitions")
    for filename in ("robot.urdf", "robot_fixed.urdf"):
        tree = ET.parse(directory / filename)
        meshes = {mesh.attrib["filename"] for mesh in tree.iter("mesh")}
        missing = sorted(path for path in meshes if not (directory / path).is_file())
        if missing:
            raise FileNotFoundError(f"{filename}: missing meshes: {missing}")
        if len(meshes) != 665 or len(tree.findall("link")) != 17:
            raise ValueError(f"{filename}: expected 665 meshes and 17 links")
        joints = {joint.attrib["name"]: joint.attrib["type"] for joint in tree.findall("joint")}
        if joints != dict.fromkeys(names, "continuous"):
            raise ValueError(f"{filename}: expected 16 continuous joints")
    for path in (directory / "robot_fixed.urdf", SCENE):
        model = mujoco.MjModel.from_xml_path(str(path))
        hinges = np.flatnonzero(model.jnt_type == mujoco.mjtJoint.mjJNT_HINGE)
        if [model.joint(index).name for index in hinges] != names or model.jnt_limited[hinges].any():
            raise ValueError(f"{path.name}: unexpected hinge order or position limits")
        np.testing.assert_allclose(model.body_mass.sum(), 32.760, rtol=0, atol=1e-6)
        print(f"[OK] {path.name}: {model.nmesh} meshes, 16 unlimited hinges, {model.body_mass.sum():.3f} kg")


def internal_contacts(model, data):
    for contact in data.contact:
        bodies = model.geom_bodyid[contact.geom]
        if contact.dist <= 0 and bodies.all():
            yield {model.body(index).name for index in bodies}


def check_course():
    robot = CourseRobot()
    model, data = robot.model, robot.data
    np.testing.assert_allclose(model.opt.timestep, 0.002)
    for suffix, expected_x in (("y1", 0.58), ("mid", 1.0), ("y0", 1.42)):
        beam = model.geom("limit_frame_beam_" + suffix)
        np.testing.assert_allclose([beam.pos[0], beam.pos[2] - beam.size[2]], [expected_x, 0.29])
    targets = robot.leg_targets / ACTION_SCALE_LEG
    wheels = np.zeros(4)
    np.testing.assert_allclose(robot.policy_leg_targets(targets), robot.leg_targets)
    for _ in range(500):
        robot.step_policy(targets, wheels)
        if any(internal_contacts(model, data)):
            raise RuntimeError(f"Self-contact during stand at {data.time:.3f} s")
    if not np.isfinite(data.qpos).all() or data.warning.number.any() or len(robot.wheel_support()) != 4:
        raise RuntimeError("Expected a finite, warning-free stand with four supporting wheels")
    print("[OK] Course: three beams, 500 controlled steps, four supported wheels, no self-contact")
    probe = mujoco.MjData(model)
    probe.qpos[:] = robot.home_qpos
    probe.joint("左前大腿_joint").qpos[0] = 1.2
    mujoco.mj_forward(model, probe)
    if {"左前大腿", "机身"} not in internal_contacts(model, probe):
        raise RuntimeError("Expected thigh/chassis contact in the static probe")
    print("[OK] Static self-contact probe: left front thigh / chassis")


if __name__ == "__main__":
    check_assets()
    check_course()
