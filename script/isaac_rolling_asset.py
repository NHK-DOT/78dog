"""Prepare a PhysX training copy of the 78dog URDF, with one CAD mesh per link."""

from copy import deepcopy
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np
import trimesh
from scipy.spatial.transform import Rotation


SOURCE = Path(__file__).resolve().parents[1] / "model" / "robot_fixed.urdf"
LEGS = ("fl", "fr", "rl", "rr")
PARTS = ("hip", "thigh", "knee", "wheel")
LINK_NAMES = {
    "机身": "base",
    **{
        leg + part: new_leg + "_" + new_part
        for leg, new_leg in zip(("左前", "右前", "左后", "右后"), LEGS)
        for part, new_part in zip(("髋", "大腿", "小腿", "轮"), PARTS)
    },
}
TREAD_Z = dict(zip(LEGS, (0.057, -0.040, 0.040, -0.057)))
RADIUS = 0.0704
STANCE = {
    f"{leg}_{part}": sign * angle
    for leg, sign in zip(LEGS, (1, 1, -1, -1))
    for part, angle in zip(PARTS, (0.0, 0.73, -1.46, 0.0))
}


def transform(origin):
    result = np.eye(4)
    result[:3, :3] = Rotation.from_euler(
        "xyz", np.fromstring(origin.get("rpy", "0 0 0"), sep=" ")
    ).as_matrix()
    result[:3, 3] = np.fromstring(origin.get("xyz", "0 0 0"), sep=" ")
    return result


def prepare(directory, stance=STANCE, knee_limit=None):
    directory.mkdir(parents=True, exist_ok=True)
    robot = ET.parse(SOURCE)
    robot.getroot().set("name", "dog78")
    for link in robot.findall("link"):
        name = LINK_NAMES[link.get("name")]
        link.set("name", name)
        meshes = []
        for visual in link.findall("visual"):
            geom = visual.find("geometry/mesh")
            mesh = trimesh.load_mesh(SOURCE.parent / geom.get("filename"), process=False)
            mesh.apply_scale(np.fromstring(geom.get("scale", "1 1 1"), sep=" "))
            mesh.apply_transform(transform(visual.find("origin")))
            meshes.append(mesh)
            link.remove(visual)
        for collision in link.findall("collision"):
            link.remove(collision)
        filename = name + ".stl"
        trimesh.util.concatenate(meshes).export(directory / filename)
        visual = ET.SubElement(link, "visual")
        geometry = ET.SubElement(visual, "geometry")
        ET.SubElement(geometry, "mesh", filename=filename)
        collision = ET.SubElement(link, "collision")
        if name.endswith("_wheel"):
            ET.SubElement(collision, "origin", xyz=f"0 0 {TREAD_Z[name[:2]]}")
            ET.SubElement(ET.SubElement(collision, "geometry"), "cylinder", radius=str(RADIUS), length=".017")
        else:
            collision.append(deepcopy(geometry))

    frames = {"base": np.eye(4)}
    for joint in robot.findall("joint"):
        parent, child = (joint.find(key) for key in ("parent", "child"))
        name = LINK_NAMES[child.get("link")]
        child.set("link", name)
        parent.set("link", LINK_NAMES[parent.get("link")])
        joint.set("name", name)
        if name.endswith("_wheel"):
            joint.set("type", "continuous")
            for k in ("lower", "upper"):
                joint.find("limit").attrib.pop(k, None)
        elif knee_limit is not None and name.endswith("_knee"):
            joint.set("type", "revolute")
            joint.find("limit").set("lower", str(-knee_limit))
            joint.find("limit").set("upper", str(knee_limit))
        rotation = np.eye(4)
        axis = np.fromstring(joint.find("axis").get("xyz"), sep=" ")
        rotation[:3, :3] = Rotation.from_rotvec(axis * stance[name]).as_matrix()
        frames[name] = frames[parent.get("link")] @ transform(joint.find("origin")) @ rotation
    path = directory / "dog78.urdf"
    robot.write(path, encoding="utf-8", xml_declaration=True)
    tread_heights = [(frames[leg + "_wheel"] @ [0, 0, TREAD_Z[leg], 1])[2] - RADIUS for leg in LEGS]
    return path, float(0.004 - min(tread_heights))
