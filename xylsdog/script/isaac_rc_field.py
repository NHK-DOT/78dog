"""Translate the compiled static MJCF field into USD geometry and PhysX collisions."""

import mujoco
from pxr import Gf, UsdGeom, UsdPhysics, UsdShade, Vt

from run_rc_course import COURSE


def build_field(stage):
    model = mujoco.MjModel.from_xml_path(str(COURSE))
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    root = "/World/RC"
    UsdGeom.Xform.Define(stage, root)
    materials = {}
    identity = (1.0, 0.0, 0.0, 0.0)
    for i in range(model.ngeom):
        name = model.geom(i).name or f"tire_collision_{i}"
        path = f"{root}/{name}"
        kind = model.geom_type[i]
        size = model.geom_size[i]
        scale = None
        if kind == mujoco.mjtGeom.mjGEOM_BOX:
            geom = UsdGeom.Cube.Define(stage, path)
            geom.CreateSizeAttr(2.0)
            scale = size
        elif kind == mujoco.mjtGeom.mjGEOM_CYLINDER:
            geom = UsdGeom.Cylinder.Define(stage, path)
            geom.CreateAxisAttr("Z")
            geom.CreateRadiusAttr(size[0])
            geom.CreateHeightAttr(2 * size[1])
        elif kind == mujoco.mjtGeom.mjGEOM_PLANE:
            geom = UsdGeom.Plane.Define(stage, path)
            geom.CreateAxisAttr("Z")
            geom.CreateWidthAttr(40.0)
            geom.CreateLengthAttr(40.0)
        elif kind == mujoco.mjtGeom.mjGEOM_MESH:
            geom = UsdGeom.Mesh.Define(stage, path)
            m = model.geom_dataid[i]
            start, n = model.mesh_vertadr[m], model.mesh_vertnum[m]
            geom.CreatePointsAttr(Vt.Vec3fArray.FromNumpy(model.mesh_vert[start : start + n].copy()))
            start, n = model.mesh_faceadr[m], model.mesh_facenum[m]
            geom.CreateFaceVertexCountsAttr([3] * n)
            geom.CreateFaceVertexIndicesAttr(model.mesh_face[start : start + n].ravel().tolist())
            geom.CreateSubdivisionSchemeAttr("none")
            geom.CreateDoubleSidedAttr(True)
        else:
            raise ValueError(f"Unsupported RC field geom {name}: {kind}")

        prim = geom.GetPrim()
        geom.AddTranslateOp().Set(Gf.Vec3d(*data.geom_xpos[i]))
        q = model.geom_quat[i]
        if tuple(q) != identity:
            geom.AddOrientOp(UsdGeom.XformOp.PrecisionDouble).Set(Gf.Quatd(q[0], Gf.Vec3d(*q[1:])))
        if scale is not None:
            geom.AddScaleOp().Set(Gf.Vec3f(*map(float, scale)))
        color = (0.08, 0.20, 0.38) if name == "ground" else model.geom_rgba[i, :3]
        geom.CreateDisplayColorAttr([Gf.Vec3f(*map(float, color))])
        if model.geom_group[i] == 3:
            geom.MakeInvisible()
        if model.geom_contype[i] or model.geom_conaffinity[i]:
            UsdPhysics.CollisionAPI.Apply(prim)
            # MuJoCo uses a convex collision hull for the wedge. The tire meshes are visual only.
            if kind == mujoco.mjtGeom.mjGEOM_MESH:
                UsdPhysics.MeshCollisionAPI.Apply(prim).CreateApproximationAttr("convexHull")
            friction = float(model.geom_friction[i, 0])
            if friction not in materials:
                mat = UsdShade.Material.Define(stage, f"{root}/friction_{len(materials)}")
                api = UsdPhysics.MaterialAPI.Apply(mat.GetPrim())
                api.CreateStaticFrictionAttr(friction)
                api.CreateDynamicFrictionAttr(friction)
                materials[friction] = mat
            UsdShade.MaterialBindingAPI.Apply(prim).Bind(materials[friction], materialPurpose="physics")
    return model.ngeom
