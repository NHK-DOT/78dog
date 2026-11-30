"""Rebuild the five planar CAD meshes as thin solids for MuJoCo."""

from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np


MODEL_DIR = Path(__file__).resolve().parents[1] / "model"
FLAT_PARTS = (326, 327, 339, 367, 368)
FACET = np.dtype([("normal", "<f4", (3,)), ("vertices", "<f4", (3, 3)), ("flags", "<u2")])


def thicken_stl(source: Path, target: Path, thickness: float) -> None:
    raw = source.read_bytes()
    count = int.from_bytes(raw[80:84], "little")
    if not count or len(raw) != 84 + FACET.itemsize * count:
        raise ValueError(f"Expected a binary STL: {source}")

    triangles = np.frombuffer(raw, dtype=FACET, offset=84)["vertices"]
    vertices, indices = np.unique(triangles.reshape(-1, 3), axis=0, return_inverse=True)
    faces = indices.reshape(-1, 3)
    flat_axes = np.flatnonzero(np.ptp(vertices, axis=0) == 0)
    if len(flat_axes) != 1:
        raise ValueError(f"Expected one zero-thickness axis: {source}")
    axis = flat_axes[0]
    normals = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
    directions = normals[:, axis]
    if np.any(directions == 0):
        raise ValueError(f"Degenerate triangle in {source}")
    faces[directions < 0] = faces[directions < 0][:, ::-1]

    edges = Counter()
    for a, b, c in faces:
        edges.update(((a, b), (b, c), (c, a)))
    if any(count != 1 for count in edges.values()):
        raise ValueError(f"Inconsistent face winding or non-manifold edge in {source}")
    boundary = [(a, b) for a, b in edges if (b, a) not in edges]
    if not boundary or Counter(a for a, _ in boundary) != Counter(b for _, b in boundary):
        raise ValueError(f"Open or missing boundary in {source}")

    offset = np.zeros(3, dtype=vertices.dtype)
    offset[axis] = thickness / 2
    top = vertices + offset
    bottom = vertices - offset
    sides = []
    for a, b in boundary:
        sides.extend(((top[b], top[a], bottom[a]), (top[b], bottom[a], bottom[b])))
    shell = np.concatenate((top[faces], bottom[faces[:, ::-1]], np.asarray(sides)))
    normals = np.cross(shell[:, 1] - shell[:, 0], shell[:, 2] - shell[:, 0])
    facets = np.zeros(len(shell), dtype=FACET)
    facets["normal"] = normals / np.linalg.norm(normals, axis=1)[:, None]
    facets["vertices"] = shell
    header = f"Closed MuJoCo plate ({thickness:g} mm)".encode("ascii").ljust(80, b"\0")
    target.write_bytes(header + len(shell).to_bytes(4, "little") + facets.tobytes())


def main() -> None:
    tree = ET.parse(MODEL_DIR / "robot.urdf")
    robot = tree.getroot()
    chassis = robot.find("link[@name='机身']")
    if chassis is None:
        raise ValueError("Missing source chassis link")

    for part in FLAT_PARTS:
        original = f"meshes/part_{part}_surface_shell_{part}.stl"
        replacement = f"meshes/part_{part}_thickened.stl"
        for section in ("visual", "collision"):
            matches = chassis.findall(f"{section}/geometry/mesh[@filename='{original}']")
            if len(matches) != 1 or matches[0].get("scale") != "0.001 0.001 0.001":
                raise ValueError(f"Unexpected {section} mesh references for {original}")
            matches[0].set("filename", replacement)
        thicken_stl(MODEL_DIR / original, MODEL_DIR / replacement, thickness=1.0)
        print(f"{original} -> {replacement} (1 mm)")

    extension = ET.Element("mujoco")
    ET.SubElement(extension, "compiler", strippath="false", discardvisual="false", fusestatic="false")
    robot.insert(0, extension)
    ET.indent(tree)
    target = MODEL_DIR / "robot_fixed.urdf"
    tree.write(target, encoding="utf-8", xml_declaration=True)
    print(f"Wrote {target}")


if __name__ == "__main__":
    main()
