"""Publish lightweight RViz-compatible geometry from the physics model."""

from itertools import product

import numpy as np
from geometry_msgs.msg import Point
from std_msgs.msg import ColorRGBA, Header
from visualization_msgs.msg import Marker, MarkerArray

from rc_head_sensors import COLORS, fov_segments


def marker(name, frame, stamp, lines, color, width):
    msg = Marker(header=Header(frame_id=frame, stamp=stamp), ns=name, id=0,
                 type=Marker.LINE_LIST, action=Marker.ADD)
    msg.pose.orientation.w = 1.0
    msg.frame_locked = frame != "map"
    msg.scale.x = width
    msg.color = ColorRGBA(r=color[0], g=color[1], b=color[2], a=1.0)
    msg.points = [Point(x=float(x), y=float(y), z=float(z)) for pair in lines for x, y, z in pair]
    return msg


def scene_reference(robot, stamp):
    m, d = robot.model, robot.data
    lines = []
    for name in ("ramp_10", "platform_09", "platform_08", "stairs_07_00", "stairs_07_01"):
        geom = m.geom(name)
        if name == "ramp_10":
            mesh = geom.dataid[0]
            va, fa = m.mesh_vertadr[mesh], m.mesh_faceadr[mesh]
            vertices = m.mesh_vert[va:va + m.mesh_vertnum[mesh]]
            faces = m.mesh_face[fa:fa + m.mesh_facenum[mesh]]
            edges = {tuple(sorted((a, b))) for face in faces for a, b in zip(face, np.roll(face, 1))}
        else:
            signs = np.array(list(product((-1, 1), repeat=3)))
            vertices = signs * geom.size
            edges = [(a, b) for a in range(8) for b in range(a) if (signs[a] != signs[b]).sum() == 1]
        xyz = vertices @ d.geom_xmat[geom.id].reshape(3, 3).T + d.geom_xpos[geom.id]
        lines.extend((xyz[a], xyz[b]) for a, b in edges)
    markers = [marker("terrain", "map", stamp, lines, (0.45, 0.52, 0.52), 0.005)]
    for name in COLORS:
        markers.append(marker(name, name + "_frame", stamp, fov_segments(name), COLORS[name], 0.004))
    return MarkerArray(markers=markers)


def robot_lines(robot, joint_ids, stamp):
    d = robot.data
    chains = d.xanchor[joint_ids].reshape(4, 4, 3)
    hips = chains[[0, 1, 3, 2], 0]
    lines = list(zip(hips, np.roll(hips, 1, axis=0)))
    for chain in chains:
        lines.extend(zip(chain[:-1], chain[1:]))
    angles = np.linspace(0, 2 * np.pi, 17)
    circle = np.column_stack((np.cos(angles), np.sin(angles), np.zeros(len(angles))))
    for geom, radius in zip(robot.wheel_geoms, robot.radius):
        center = d.geom_xpos[geom]
        rim = center + radius * circle @ d.geom_xmat[geom].reshape(3, 3).T
        lines.extend(zip(rim[:-1], rim[1:]))
        lines.append((center, rim[0]))
    return marker("robot", "map", stamp, lines, (0.92, 0.94, 0.95), 0.012)
