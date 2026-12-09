"""Build the browser collision model and body-local CAD geometry from the desktop robot."""

import gzip
import json
from pathlib import Path
import xml.etree.ElementTree as ET

import mujoco
import numpy as np

import motor_limits as motors
from remote_control import FULL_SCALE, GAIT_PERIOD, SLEW_RATE, RemoteRobot
from run_mujoco_demo import SCENE
from run_mujoco_jump import CROUCH_START, LANDING_DURATION, PUSH_DURATION, PUSH_START, RECOVERY_DURATION


OUT = SCENE.parents[1] / "web" / "public" / "generated"


def numbers(values):
    return " ".join(format(x, ".12g") for x in values)


def collision_model(robot):
    # MuJoCo uses a convex hull for each individual CAD collider. Keep those
    # vertices in the compiled mesh frame and discard the visual triangles.
    m = robot.model
    scene = ET.parse(SCENE)
    assets = scene.find("asset")
    meshes = {mesh.get("name"): mesh for mesh in assets.findall("mesh")}
    used = set()
    for body in scene.iter("body"):
        geoms = body.findall("geom")
        ids = np.flatnonzero(m.geom_bodyid == m.body(body.get("name")).id)
        for geom, idx in zip(geoms, ids, strict=True):
            if m.geom_group[idx] == 1:
                body.remove(geom)
                continue
            name = geom.attrib.pop("mesh")
            geom.set("pos", numbers(m.geom_pos[idx]))
            geom.set("quat", numbers(m.geom_quat[idx]))
            if idx in robot.wheel_geoms:
                geom.set("type", "cylinder")
                geom.set("size", numbers(m.geom_size[idx, :2]))
                continue
            geom.set("mesh", name)
            if name in used:
                continue
            used.add(name)
            mesh = m.geom_dataid[idx]
            start = m.mesh_vertadr[mesh]
            verts = m.mesh_vert[start:start + m.mesh_vertnum[mesh]]
            graph = m.mesh_graphadr[mesh]
            if graph >= 0:
                count = m.mesh_graph[graph]
                verts = verts[m.mesh_graph[graph + 2 + count:graph + 2 + 2 * count]]
            meshes[name].attrib = {"name": name, "vertex": numbers(verts.ravel())}
    for name in meshes.keys() - used:
        assets.remove(meshes[name])
    for joint in scene.iter("joint"):
        j = m.joint(joint.get("name")).id
        if not m.jnt_limited[j]:
            joint.set("limited", "false")
        elif "range" in joint.attrib:
            joint.set("range", numbers(m.jnt_range[j]))
    compiled = mujoco.MjModel.from_xml_string(ET.tostring(scene.getroot(), encoding="unicode"))
    np.testing.assert_allclose(compiled.body_inertia, m.body_inertia)
    np.testing.assert_allclose(compiled.body_mass, m.body_mass)
    assert compiled.ngeom == np.count_nonzero(m.geom_group != 1)
    return compiled


def render_meshes(m):
    blocks, layout = [], []
    for body in range(1, m.nbody):
        vertices, triangles = [], []
        offset = 0
        for g in np.flatnonzero((m.geom_bodyid == body) & (m.geom_group == 1)):
            mesh = m.geom_dataid[g]
            start, size = m.mesh_vertadr[mesh], m.mesh_vertnum[mesh]
            rotation = np.zeros(9)
            mujoco.mju_quat2Mat(rotation, m.geom_quat[g])
            vertices.append(m.mesh_vert[start:start+size] @ rotation.reshape(3, 3).T + m.geom_pos[g])
            start = m.mesh_faceadr[mesh]
            triangles.append(m.mesh_face[start:start+m.mesh_facenum[mesh]] + offset)
            offset += size
        # A 1 mm render grid welds overlapping CAD seams. Physics uses the hulls above.
        points, indices = np.unique(np.rint(np.concatenate(vertices)*1000).astype("<i2"),
                                    axis=0, return_inverse=True)
        faces = indices[np.concatenate(triangles)]
        faces = faces[(faces[:, 0] != faces[:, 1]) & (faces[:, 1] != faces[:, 2]) & (faces[:, 2] != faces[:, 0])]
        layout.append([body, len(points), faces.size])
        blocks.extend([points.tobytes(), faces.astype("<u4").tobytes()])
    (OUT / "cad.bin.gz").write_bytes(gzip.compress(b"".join(blocks), mtime=0))
    return layout


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    r = RemoteRobot()
    model = collision_model(r)
    buffer = np.empty(mujoco.mj_sizeModel(model), dtype=np.uint8)
    mujoco.mj_saveModel(model, buffer=buffer)
    (OUT / "robot.mjb.gz").write_bytes(gzip.compress(buffer.tobytes(), mtime=0))
    config = {key: getattr(r, key) for key in (
        "home_qpos", "leg_dofs", "leg_positions", "leg_index", "wheel_dofs", "wheel_bodies",
        "chassis", "leg_targets", "feet", "radius", "inverse_jac", "stance_torque",
        "home_load", "wheel_load", "crouched", "extended", "flight_pose", "landing_pose")}
    config.update(
        leg_limits=[bounds.tolist() if np.isfinite(bounds).all() else None for bounds in r.leg_limits],
        layout=render_meshes(r.model), dt=model.opt.timestep, full=FULL_SCALE, slew=SLEW_RATE,
        gait_period=GAIT_PERIOD, ground=model.geom("ground").id,
        wheel_geoms=np.flatnonzero(np.isin(model.geom_bodyid, r.wheel_bodies)),
        leg_joints=model.dof_jntid[r.leg_dofs], drive=[motors._DRIVE_SPEED, motors._DRIVE_TORQUE],
        hub=[motors._H55_SPEED, motors._H55_TORQUE], brake=motors.IM6014_BRAKE_PEAK, hub_peak=motors.H55_PEAK,
        crouch=CROUCH_START, push=PUSH_START, push_time=PUSH_DURATION, land=LANDING_DURATION, recover=RECOVERY_DURATION)
    (OUT / "robot.json").write_text(json.dumps(config, default=lambda x: x.tolist(), ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
