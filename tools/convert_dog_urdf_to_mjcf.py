"""Convert CAD-exported dog_raw/robot.urdf into clean, RL-ready dog/dog.xml.

Key transformations applied:
1. Frame alignment: URDF CAD uses (+Y front, +X right, +Z up). Applies exact
   proper rotation Rz(-90 deg) so the MJCF uses standard RL coordinates
   (+X front, +Y left, +Z up).
2. Naming contract: Maps Chinese CAD link/joint names to the project contract:
   base_link, {FL,FR,RL,RR}_{hip,thigh,calf,wheel_link} and
   {FL,FR,RL,RR}_{hip,thigh,calf,wheel}_joint.
3. Visual mesh merging: Merges the 665 fine-grained CAD STL solids per link into
   17 per-link binary STL meshes under ``dog/assets/`` (visual group 2,
   contype=0, conaffinity=0 so height_scanner/ceiling_scanner never hit self).
4. GPU-friendly collision primitives: Adds fitted primitive geoms (box/cylinder)
   on group 3 (margin=0), with cylindrical wheel contact geoms (condim=6,
   priority=1, friction="0.8 0.02 0.01").
5. Symmetric X-configuration (knees-in ``><``): Front sagittal joints use +Y
   axis and rear sagittal joints use -Y axis so identical positive/negative
   angles (e.g. thigh=+0.75, calf=-1.50) produce a level symmetric X-stance,
   while all 4 continuous wheel joints use +Y axis (+vel -> +X forward).
"""

from __future__ import annotations

import struct
from pathlib import Path
import xml.etree.ElementTree as ET

import mujoco
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_URDF = PROJECT_ROOT / "dog_raw" / "robot.urdf"
RAW_MESH_DIR = PROJECT_ROOT / "dog_raw" / "meshes"
OUT_DIR = PROJECT_ROOT / "dog"
OUT_ASSETS = OUT_DIR / "assets"
OUT_XML = OUT_DIR / "dog.xml"

# Rz(-90 deg): maps URDF (+Y front, +X right, +Z up) -> RL (+X front, +Y left, +Z up)
RZ = np.array(
    [
        [0.0, 1.0, 0.0],
        [-1.0, 0.0, 0.0],
        [0.0, 0.0, 1.0],
    ],
    dtype=np.float64,
)

LINK_MAP = {
    "机身": "base_link",
    "左前髋": "FL_hip",
    "左前大腿": "FL_thigh",
    "左前小腿": "FL_calf",
    "左前轮": "FL_wheel_link",
    "右前髋": "FR_hip",
    "右前大腿": "FR_thigh",
    "右前小腿": "FR_calf",
    "右前轮": "FR_wheel_link",
    "左后髋": "RL_hip",
    "左后大腿": "RL_thigh",
    "左后小腿": "RL_calf",
    "左后轮": "RL_wheel_link",
    "右后髋": "RR_hip",
    "右后大腿": "RR_thigh",
    "右后小腿": "RR_calf",
    "右后轮": "RR_wheel_link",
}


def rpy_to_mat(rpy: tuple[float, float, float]) -> np.ndarray:
    r, p, y = rpy
    cr, sr = np.cos(r), np.sin(r)
    cp, sp = np.cos(p), np.sin(p)
    cy, sy = np.cos(y), np.sin(y)
    rx = np.array([[1, 0, 0], [0, cr, -sr], [0, sr, cr]])
    ry = np.array([[cp, 0, sp], [0, 1, 0], [-sp, 0, cp]])
    rz = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]])
    return rz @ ry @ rx


def mat_to_quat_wxyz(mat: np.ndarray) -> np.ndarray:
    q = np.zeros(4, dtype=np.float64)
    mujoco.mju_mat2Quat(q, mat.reshape(-1))
    return q


def read_stl_triangles(path: Path) -> np.ndarray:
    """Read binary or ASCII STL and return float64 array of shape (N_tri, 3, 3)."""
    raw = path.read_bytes()
    if len(raw) >= 84:
        n_tri = struct.unpack_from("<I", raw, 80)[0]
        if 84 + n_tri * 50 == len(raw):
            dt = np.dtype(
                [
                    ("normal", "<f4", (3,)),
                    ("v", "<f4", (3, 3)),
                    ("attr", "<u2"),
                ]
            )
            arr = np.frombuffer(raw, dtype=dt, offset=84, count=n_tri)
            return arr["v"].astype(np.float64)
    # Fallback ASCII STL
    verts = []
    for line in raw.decode("utf-8", errors="ignore").splitlines():
        s = line.strip()
        if s.startswith("vertex "):
            parts = s.split()
            verts.append([float(parts[1]), float(parts[2]), float(parts[3])])
    v = np.array(verts, dtype=np.float64)
    return v.reshape(-1, 3, 3)


def write_binary_stl(path: Path, tris: np.ndarray) -> None:
    """Write (N_tri, 3, 3) triangles in meters to binary STL."""
    tris_f32 = np.asarray(tris, dtype=np.float32)
    v0, v1, v2 = tris_f32[:, 0], tris_f32[:, 1], tris_f32[:, 2]
    normals = np.cross(v1 - v0, v2 - v0)
    norms = np.linalg.norm(normals, axis=1, keepdims=True)
    normals = np.divide(normals, np.maximum(norms, 1e-12))

    n_tri = len(tris_f32)
    dt = np.dtype(
        [
            ("normal", "<f4", (3,)),
            ("v", "<f4", (3, 3)),
            ("attr", "<u2"),
        ]
    )
    out = np.zeros(n_tri, dtype=dt)
    out["normal"] = normals
    out["v"] = tris_f32
    header = b"dog_mjcf_merged_stl".ljust(80, b"\0")
    with path.open("wb") as f:
        f.write(header)
        f.write(struct.pack("<I", n_tri))
        f.write(out.tobytes())


def fmt(arr) -> str:
    return " ".join(f"{float(x):.7g}" for x in arr)


def main() -> None:
    OUT_ASSETS.mkdir(parents=True, exist_ok=True)

    # 1. Compile raw URDF in MuJoCo to get exact kinematics & principal inertias
    assets = {}
    for p in RAW_MESH_DIR.glob("*.stl"):
        b = p.read_bytes()
        assets[f"meshes/{p.name}"] = b
        assets[p.name] = b

    urdf_text = RAW_URDF.read_text(encoding="utf-8")
    raw_spec = mujoco.MjSpec.from_string(urdf_text, assets=assets)
    raw_model = raw_spec.compile()
    raw_data = mujoco.MjData(raw_model)
    mujoco.mj_forward(raw_model, raw_data)

    # Parse URDF XML for visual meshes per link (avoiding duplicate collision entries)
    utree = ET.parse(RAW_URDF)
    uroot = utree.getroot()
    urdf_visuals: dict[str, list[tuple[str, np.ndarray, np.ndarray, np.ndarray]]] = {}
    for link_el in uroot.findall("link"):
        lname = link_el.attrib["name"]
        items = []
        for vis_el in link_el.findall("visual"):
            orig_el = vis_el.find("origin")
            xyz = (
                np.fromstring(orig_el.attrib.get("xyz", "0 0 0"), sep=" ")
                if orig_el is not None
                else np.zeros(3)
            )
            rpy = (
                tuple(np.fromstring(orig_el.attrib.get("rpy", "0 0 0"), sep=" "))
                if orig_el is not None
                else (0.0, 0.0, 0.0)
            )
            mesh_el = vis_el.find("geometry/mesh")
            assert mesh_el is not None
            fname = Path(mesh_el.attrib["filename"]).name
            scale = np.fromstring(mesh_el.attrib.get("scale", "1 1 1"), sep=" ")
            items.append((fname, xyz, rpy_to_mat(rpy), scale))
        urdf_visuals[lname] = items

    # Compute RL-aligned body origins, inertias, and merged visual STLs
    body_info: dict[str, dict] = {}
    for urdf_name, rl_name in LINK_MAP.items():
        bid = mujoco.mj_name2id(raw_model, mujoco.mjtObj.mjOBJ_BODY, urdf_name)
        assert bid >= 0, f"Missing body {urdf_name}"

        xpos_u = raw_data.xpos[bid].copy()
        xmat_u = raw_data.xmat[bid].reshape(3, 3).copy()
        xipos_u = raw_data.xipos[bid].copy()
        ximat_u = raw_data.ximat[bid].reshape(3, 3).copy()

        pos_rl = RZ @ xpos_u
        ipos_local_rl = RZ @ (xipos_u - xpos_u)
        imat_rl = RZ @ ximat_u
        iquat_rl = mat_to_quat_wxyz(imat_rl)
        mass = float(raw_model.body_mass[bid])
        diaginertia = raw_model.body_inertia[bid].copy()

        # Transform all visual triangles of this link into its RL local frame (origin=pos_rl, axes=RL world)
        tri_list = []
        for fname, v_xyz, v_rot, v_scale in urdf_visuals[urdf_name]:
            tris = read_stl_triangles(RAW_MESH_DIR / fname) * v_scale  # in mesh frame
            # mesh -> URDF link frame -> URDF world frame -> RL local frame
            tris_link_u = tris @ v_rot.T + v_xyz
            tris_world_u = tris_link_u @ xmat_u.T + xpos_u
            tris_local_rl = (tris_world_u - xpos_u) @ RZ.T
            tri_list.append(tris_local_rl)

        merged_tris = np.concatenate(tri_list, axis=0)
        max_chunk = 160_000
        if len(merged_tris) <= max_chunk:
            mesh_files = [f"{rl_name}.stl"]
            write_binary_stl(OUT_ASSETS / f"{rl_name}.stl", merged_tris)
        else:
            mesh_files = []
            for ci, start in enumerate(range(0, len(merged_tris), max_chunk)):
                chunk_name = f"{rl_name}_{ci}.stl"
                write_binary_stl(OUT_ASSETS / chunk_name, merged_tris[start : start + max_chunk])
                mesh_files.append(chunk_name)

        pts = merged_tris.reshape(-1, 3)
        vmin = pts.min(axis=0)
        vmax = pts.max(axis=0)

        body_info[rl_name] = {
            "pos_rl": pos_rl,
            "ipos": ipos_local_rl,
            "iquat": iquat_rl,
            "mass": mass,
            "diaginertia": diaginertia,
            "vmin": vmin,
            "vmax": vmax,
            "n_tris": len(merged_tris),
            "mesh_files": mesh_files,
        }
        print(
            f"[MESH] {rl_name:14s}: {len(urdf_visuals[urdf_name]):3d} parts -> {len(merged_tris):6d} tris | "
            f"mass={mass:6.3f} kg | bounds=[{fmt(np.round(vmin, 4))}]..[{fmt(np.round(vmax, 4))}]"
        )

    # 2. Build dog/dog.xml following go2w/go2w.xml structure
    def rel_pos(child: str, parent: str) -> np.ndarray:
        return body_info[child]["pos_rl"] - body_info[parent]["pos_rl"]

    leg_defs = []
    for leg in ("FL", "FR", "RL", "RR"):
        is_front = leg.startswith("F")
        is_left = leg.endswith("L")
        sag_axis = "0 1 0" if is_front else "0 -1 0"
        hip_name = f"{leg}_hip"
        thigh_name = f"{leg}_thigh"
        calf_name = f"{leg}_calf"
        wheel_name = f"{leg}_wheel_link"

        hip_b = body_info[hip_name]
        thigh_b = body_info[thigh_name]
        calf_b = body_info[calf_name]
        wheel_b = body_info[wheel_name]

        # Fitted collision primitives in RL local frame (group 3, margin 0)
        hip_center = 0.5 * (hip_b["vmin"] + hip_b["vmax"])
        thigh_y_mid = 0.5 * (thigh_b["vmin"][1] + thigh_b["vmax"][1])
        calf_x_mid = 0.5 * (calf_b["vmin"][0] + calf_b["vmax"][0])
        calf_y_mid = 0.5 * (calf_b["vmin"][1] + calf_b["vmax"][1])
        # Exact rubber tire tread offsets matching xylsdog/script/run_mujoco_demo.py (TREAD_CENTER_Z):
        # Places all 4 tread centers at exact y_rl = +-0.2813 m (WHEEL_TRACK = 0.5626 m).
        tread_y_map = {"FL": 0.057, "FR": -0.040, "RL": 0.040, "RR": -0.057}
        wheel_y_mid = tread_y_map[leg]
        wheel_radius = 0.0704
        wheel_half_w = 0.0085

        leg_xml = f"""      <body name="{hip_name}" pos="{fmt(rel_pos(hip_name, 'base_link'))}">
        <inertial pos="{fmt(hip_b['ipos'])}" quat="{fmt(hip_b['iquat'])}" mass="{hip_b['mass']:.6g}" diaginertia="{fmt(hip_b['diaginertia'])}" />
        <joint name="{leg}_hip_joint" class="abduction" />
        <geom mesh="{hip_name}" material="dark_gray" class="visual" />
        <geom type="cylinder" size="0.048 0.045" pos="{fmt(hip_center)}" quat="0.7071068 0 0.7071068 0" class="collision" />
        <body name="{thigh_name}" pos="{fmt(rel_pos(thigh_name, hip_name))}">
          <inertial pos="{fmt(thigh_b['ipos'])}" quat="{fmt(thigh_b['iquat'])}" mass="{thigh_b['mass']:.6g}" diaginertia="{fmt(thigh_b['diaginertia'])}" />
          <joint name="{leg}_thigh_joint" axis="{sag_axis}" class="hip_pitch" />
          <geom mesh="{thigh_name}" material="silver" class="visual" />
          <geom type="box" size="0.036 0.036 0.095" pos="0 {thigh_y_mid:.5f} -0.114" class="collision" />
          <body name="{calf_name}" pos="{fmt(rel_pos(calf_name, thigh_name))}">
            <inertial pos="{fmt(calf_b['ipos'])}" quat="{fmt(calf_b['iquat'])}" mass="{calf_b['mass']:.6g}" diaginertia="{fmt(calf_b['diaginertia'])}" />
            <joint name="{leg}_calf_joint" axis="{sag_axis}" class="knee" />
            <geom mesh="{calf_name}" material="silver" class="visual" />
            <geom type="cylinder" size="0.022 0.095" pos="{calf_x_mid * 0.5:.5f} {calf_y_mid:.5f} -0.125" class="collision" />
            <body name="{wheel_name}" pos="{fmt(rel_pos(wheel_name, calf_name))}">
              <inertial pos="{fmt(wheel_b['ipos'])}" quat="{fmt(wheel_b['iquat'])}" mass="{wheel_b['mass']:.6g}" diaginertia="{fmt(wheel_b['diaginertia'])}" />
              <joint name="{leg}_wheel_joint" axis="0 1 0" class="wheel" />
              <geom mesh="{wheel_name}" material="tire_black" class="visual" />
              <geom type="cylinder" size="{wheel_radius} {wheel_half_w}" pos="0 {wheel_y_mid:.5f} 0" quat="0.7071068 0.7071068 0 0" class="foot" />
            </body>
          </body>
        </body>
      </body>"""
        leg_defs.append(leg_xml)

    base_b = body_info["base_link"]
    mesh_asset_lines = []
    for rl_name, binfo in body_info.items():
        for mf in binfo["mesh_files"]:
            mname = Path(mf).stem
            mesh_asset_lines.append(f'    <mesh name="{mname}" file="{mf}" />')
    mesh_assets_xml = "\n".join(mesh_asset_lines)
    base_vis_xml = "\n".join(
        f'      <geom mesh="{Path(mf).stem}" material="chassis_gray" class="visual" />'
        for mf in base_b["mesh_files"]
    )

    actuators_xml = []
    sensors_pos_xml = []
    sensors_vel_xml = []
    sensors_trq_xml = []
    for leg in ("FR", "FL", "RR", "RL"):
        actuators_xml.append(f'    <motor class="abduction" name="{leg}_hip" joint="{leg}_hip_joint" />')
        actuators_xml.append(f'    <motor class="hip_pitch" name="{leg}_thigh" joint="{leg}_thigh_joint" />')
        actuators_xml.append(f'    <motor class="knee" name="{leg}_calf" joint="{leg}_calf_joint" />')
        sensors_pos_xml.extend(
            [
                f'    <jointpos name="{leg}_hip_pos" joint="{leg}_hip_joint" />',
                f'    <jointpos name="{leg}_thigh_pos" joint="{leg}_thigh_joint" />',
                f'    <jointpos name="{leg}_calf_pos" joint="{leg}_calf_joint" />',
            ]
        )
        sensors_vel_xml.extend(
            [
                f'    <jointvel name="{leg}_hip_vel" joint="{leg}_hip_joint" />',
                f'    <jointvel name="{leg}_thigh_vel" joint="{leg}_thigh_joint" />',
                f'    <jointvel name="{leg}_calf_vel" joint="{leg}_calf_joint" />',
            ]
        )
        sensors_trq_xml.extend(
            [
                f'    <jointactuatorfrc name="{leg}_hip_torque" joint="{leg}_hip_joint" />',
                f'    <jointactuatorfrc name="{leg}_thigh_torque" joint="{leg}_thigh_joint" />',
                f'    <jointactuatorfrc name="{leg}_calf_torque" joint="{leg}_calf_joint" />',
            ]
        )
    for leg in ("FR", "FL", "RR", "RL"):
        actuators_xml.append(f'    <motor class="wheel" name="{leg}_wheel" joint="{leg}_wheel_joint" />')
        sensors_pos_xml.append(f'    <jointpos name="{leg}_wheel_pos" joint="{leg}_wheel_joint" />')
        sensors_vel_xml.append(f'    <jointvel name="{leg}_wheel_vel" joint="{leg}_wheel_joint" />')
        sensors_trq_xml.append(f'    <jointactuatorfrc name="{leg}_wheel_torque" joint="{leg}_wheel_joint" />')

    mjcf_xml = f"""<mujoco model="dog">
  <compiler angle="radian" meshdir="assets" autolimits="true" />

  <option cone="elliptic" impratio="100" />

  <default>
    <default class="dog">
      <geom friction="0.4" margin="0.0" condim="1" />
      <joint damping="0.05" armature="0.015" frictionloss="0.05" />
      <motor ctrlrange="-34.4 34.4" />
      <default class="abduction">
        <joint axis="1 0 0" range="-1.57 1.57" />
      </default>
      <default class="hip_pitch">
        <joint range="-1.57 1.57" />
      </default>
      <default class="knee">
        <joint range="-2.18166 2.18166" />
        <motor ctrlrange="-34.4 34.4" />
      </default>
      <default class="wheel">
        <joint limited="false" damping="0.01" armature="0.005" frictionloss="0.01" />
        <motor ctrlrange="-9.0 9.0" />
      </default>
      <default class="visual">
        <geom type="mesh" contype="0" conaffinity="0" group="2" />
      </default>
      <default class="collision">
        <geom group="3" contype="0" conaffinity="1" />
        <default class="foot">
          <geom priority="1" condim="6" friction="0.8 0.02 0.01" />
        </default>
      </default>
    </default>
  </default>

  <asset>
    <material name="silver" rgba="0.76 0.78 0.82 1" />
    <material name="dark_gray" rgba="0.28 0.30 0.34 1" />
    <material name="chassis_gray" rgba="0.22 0.24 0.27 1" />
    <material name="tire_black" rgba="0.14 0.14 0.15 1" />

{mesh_assets_xml}
  </asset>

  <worldbody>
    <body name="base_link" pos="0 0 0.47" childclass="dog">
      <inertial pos="{fmt(base_b['ipos'])}" quat="{fmt(base_b['iquat'])}" mass="{base_b['mass']:.6g}" diaginertia="{fmt(base_b['diaginertia'])}" />
      <freejoint />
{base_vis_xml}
      <geom type="box" size="0.226 0.148 0.114" pos="0 0 0" class="collision" />
      <site name="imu" pos="0 0 0" />
{chr(10).join(leg_defs)}
    </body>
  </worldbody>

  <actuator>
{chr(10).join(actuators_xml)}
  </actuator>

  <sensor>
{chr(10).join(sensors_pos_xml)}
{chr(10).join(sensors_vel_xml)}
{chr(10).join(sensors_trq_xml)}
    <framequat name="imu_quat" objtype="site" objname="imu" />
    <gyro name="imu_gyro" site="imu" />
    <accelerometer name="imu_acc" site="imu" />
    <framepos name="frame_pos" objtype="site" objname="imu" />
    <framelinvel name="frame_vel" objtype="site" objname="imu" />
  </sensor>
</mujoco>
"""
    OUT_XML.write_text(mjcf_xml, encoding="utf-8")
    print(f"\n[OK] Wrote {OUT_XML} ({len(mjcf_xml)} bytes)")

    # 3. Compile & run rigorous equivalence + physics drop + wheel drive tests!
    dog_model = mujoco.MjModel.from_xml_path(str(OUT_XML))
    dog_data = mujoco.MjData(dog_model)
    dog_data.qpos[0:3] = [0.0, 0.0, 0.0]
    dog_data.qpos[3:7] = [1.0, 0.0, 0.0, 0.0]
    mujoco.mj_forward(dog_model, dog_data)

    mass_urdf = float(raw_model.body_mass[1:].sum())
    mass_dog = float(dog_model.body_mass[1:].sum())
    assert abs(mass_urdf - mass_dog) < 1e-4, f"Mass mismatch: {mass_urdf} vs {mass_dog}"
    print(f"[CHECK] Total mass exact match: {mass_dog:.4f} kg (ngeom={dog_model.ngeom}, nmesh={dog_model.nmesh})")

    # Check FK equivalence at nominal stand (hip=0, thigh=0.75, calf=-1.50)
    d_raw = mujoco.MjData(raw_model)
    d_dog = mujoco.MjData(dog_model)
    d_dog.qpos[0:3] = [0.0, 0.0, 0.0]
    d_dog.qpos[3:7] = [1.0, 0.0, 0.0, 0.0]
    for leg_i, sign_sag in enumerate([1.0, 1.0, -1.0, -1.0]):
        d_raw.qpos[leg_i * 4 + 1] = sign_sag * 0.75
        d_raw.qpos[leg_i * 4 + 2] = sign_sag * (-1.50)
        d_dog.qpos[7 + leg_i * 4 + 1] = 0.75
        d_dog.qpos[7 + leg_i * 4 + 2] = -1.50
    mujoco.mj_forward(raw_model, d_raw)
    mujoco.mj_forward(dog_model, d_dog)

    max_fk_err = 0.0
    for u_name, rl_name in LINK_MAP.items():
        b_u = mujoco.mj_name2id(raw_model, mujoco.mjtObj.mjOBJ_BODY, u_name)
        b_d = mujoco.mj_name2id(dog_model, mujoco.mjtObj.mjOBJ_BODY, rl_name)
        err = np.linalg.norm((RZ @ d_raw.xpos[b_u]) - d_dog.xpos[b_d])
        max_fk_err = max(max_fk_err, float(err))
    assert max_fk_err < 1e-5, f"FK mismatch: {max_fk_err}"
    print(f"[CHECK] Stand pose FK equivalence vs URDF: max_err = {max_fk_err:.2e} m, self_contacts = {d_dog.ncon}")

    # Check crawl pose self-contacts (29cm-gantry compliant: hip=+-0.28, thigh=1.45, calf=-1.02)
    d_crawl = mujoco.MjData(dog_model)
    d_crawl.qpos[0:3] = [0.0, 0.0, 0.2723]
    d_crawl.qpos[3:7] = [1.0, 0.0, 0.0, 0.0]
    for leg_i, h_sign in enumerate([1.0, -1.0, 1.0, -1.0]):
        d_crawl.qpos[7 + leg_i * 4 + 0] = h_sign * 0.28
        d_crawl.qpos[7 + leg_i * 4 + 1] = 1.45
        d_crawl.qpos[7 + leg_i * 4 + 2] = -1.02
    mujoco.mj_forward(dog_model, d_crawl)
    print(f"[CHECK] Crawl pose self_contacts = {d_crawl.ncon}")
    for c_i in range(d_crawl.ncon):
        c = d_crawl.contact[c_i]
        b1 = mujoco.mj_id2name(dog_model, mujoco.mjtObj.mjOBJ_BODY, dog_model.geom_bodyid[c.geom1])
        b2 = mujoco.mj_id2name(dog_model, mujoco.mjtObj.mjOBJ_BODY, dog_model.geom_bodyid[c.geom2])
        print(f"   Crawl contact: {b1} <-> {b2} dist={c.dist:.4f}")

    # 4. Physics settling & forward/yaw wheel drive test on flat floor under 48V IM6014 & H55 limits!
    test_spec = mujoco.MjSpec.from_file(str(OUT_XML))
    for act in list(test_spec.actuators):
        test_spec.delete(act)
    floor = test_spec.worldbody.add_geom(
        name="floor",
        type=mujoco.mjtGeom.mjGEOM_PLANE,
        size=(10.0, 10.0, 0.1),
    )
    floor.friction = np.array([0.8, 0.02, 0.01])
    tm = test_spec.compile()
    tm.opt.timestep = 0.005
    td = mujoco.MjData(tm)
    q_nom = np.array([0.0, 0.75, -1.50, 0.0] * 4)
    td.qpos[0:3] = [0.0, 0.0, 0.470]
    td.qpos[3:7] = [1.0, 0.0, 0.0, 0.0]
    td.qpos[7:23] = q_nom

    kp = 90.0
    kd = 3.2
    kd_w = 1.8
    limits = np.array([31.7, 31.7, 31.7, 9.0] * 4)

    # Phase A: settle under gravity for 1.5s (300 steps, wheel vel = 0)
    for _ in range(300):
        q = td.qpos[7:23]
        dq = td.qvel[6:22]
        tau = np.zeros(16)
        for leg_i in range(4):
            idx = slice(leg_i * 4, leg_i * 4 + 3)
            tau[idx] = kp * (q_nom[idx] - q[idx]) - kd * dq[idx]
            tau[leg_i * 4 + 3] = -kd_w * dq[leg_i * 4 + 3]
        tau = np.clip(tau, -limits, limits)
        td.qfrc_applied[6:22] = tau
        mujoco.mj_step(tm, td)

    print(
        f"[PHYSICS SETTLE] After 1.5s hover: base_pos={np.round(td.qpos[0:3], 4)}, "
        f"quat={np.round(td.qpos[3:7], 4)}, max_knee_tau={np.max(np.abs(tau[2::4])):.1f} Nm, ncon={td.ncon}"
    )

    # Phase B: command +4.0 rad/s forward wheel spin for 1.0s
    x0 = float(td.qpos[0])
    for _ in range(200):
        q = td.qpos[7:23]
        dq = td.qvel[6:22]
        tau = np.zeros(16)
        for leg_i in range(4):
            idx = slice(leg_i * 4, leg_i * 4 + 3)
            tau[idx] = kp * (q_nom[idx] - q[idx]) - kd * dq[idx]
            tau[leg_i * 4 + 3] = kd_w * (4.0 - dq[leg_i * 4 + 3])
        tau = np.clip(tau, -limits, limits)
        td.qfrc_applied[6:22] = tau
        mujoco.mj_step(tm, td)
    dx = float(td.qpos[0]) - x0
    vx = float(td.qvel[0])
    print(f"[PHYSICS DRIVE +4 rad/s] dx={dx:+.4f} m, vx={vx:+.4f} m/s (expected ~ +0.28 m/s)")
    assert dx > 0.15 and vx > 0.20, f"Forward drive failed: dx={dx}, vx={vx}"

    # Phase C: command differential yaw spin [-8, +8, -8, +8] rad/s under 48V 9.0 Nm DM-H55 limits
    for _ in range(250):
        q = td.qpos[7:23]
        dq = td.qvel[6:22]
        tau = np.zeros(16)
        w_des = [-8.0, 8.0, -8.0, 8.0]
        for leg_i in range(4):
            idx = slice(leg_i * 4, leg_i * 4 + 3)
            tau[idx] = kp * (q_nom[idx] - q[idx]) - kd * dq[idx]
            tau[leg_i * 4 + 3] = kd_w * (w_des[leg_i] - dq[leg_i * 4 + 3])
        tau = np.clip(tau, -limits, limits)
        td.qfrc_applied[6:22] = tau
        mujoco.mj_step(tm, td)
    wz = float(td.qvel[5])
    print(f"[PHYSICS YAW [-8,+8,-8,+8]] wz={wz:+.4f} rad/s (expected > +0.08 rad/s CCW)")
    assert wz > 0.08, f"Yaw sign failed: wz={wz}"
    print("\nALL CONVERSION & PHYSICS CHECKS PASSED!")


if __name__ == "__main__":
    main()
