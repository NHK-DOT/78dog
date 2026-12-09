"""Add a free base and a flat floor to the repaired URDF for MuJoCo."""

from pathlib import Path

import mujoco


MODEL_DIR = Path(__file__).resolve().parents[1] / "model"


def main() -> None:
    spec = mujoco.MjSpec.from_file(str(MODEL_DIR / "robot_fixed.urdf"))
    fixed = spec.compile()
    data = mujoco.MjData(fixed)
    mujoco.mj_forward(fixed, data)

    lowest_z = []
    for geom_id in range(fixed.ngeom):
        if not fixed.geom_contype[geom_id]:
            continue
        mesh_id = fixed.geom_dataid[geom_id]
        start = fixed.mesh_vertadr[mesh_id]
        stop = start + fixed.mesh_vertnum[mesh_id]
        world_vertical = data.geom_xmat[geom_id].reshape(3, 3)[2]
        vertices_z = fixed.mesh_vert[start:stop] @ world_vertical + data.geom_xpos[geom_id, 2]
        lowest_z.append(float(vertices_z.min()))

    # Keep duplicate collision geometry available for physics and hidden in the default view.
    for geom in spec.geoms:
        if geom.contype:
            geom.group = 3

    chassis = spec.body("机身")
    # Output-shaft equivalent rotor inertia in kg m², before adding the free base.
    for joint in spec.joints:
        joint.armature = 0.0005 if joint.name.endswith("轮_joint") else 0.0072
    chassis.add_freejoint(name="base_free")
    chassis.pos[2] += 0.01 - min(lowest_z)
    spec.worldbody.add_geom(
        name="ground",
        type=mujoco.mjtGeom.mjGEOM_PLANE,
        size=[2, 2, 0.05],
        rgba=[0.24, 0.29, 0.34, 1],
    )
    spec.stat.center = [0, 0, 0.31]
    spec.stat.extent = 0.9
    spec.visual.global_.azimuth = 156
    spec.visual.global_.elevation = -23
    spec.visual.headlight.ambient = [0.42, 0.42, 0.42]
    spec.visual.headlight.diffuse = [0.65, 0.65, 0.65]

    scene = MODEL_DIR / "scene.xml"
    scene.write_text(spec.to_xml(), encoding="utf-8")
    print(f"Wrote {scene}")


if __name__ == "__main__":
    main()
