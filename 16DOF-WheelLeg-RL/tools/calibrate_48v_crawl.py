"""Verify exact unloaded spawn height -> 48V gravity-settled 29cm-gantry height."""
from pathlib import Path
import mujoco
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DOG_XML = ROOT / "dog" / "dog.xml"


def eval_crawl_pose(model: mujoco.MjModel, hip: float, thigh: float, calf: float):
    qpos_adr = {
        mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_JOINT, i): model.jnt_qposadr[i]
        for i in range(model.njnt)
        if mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_JOINT, i)
    }
    data = mujoco.MjData(model)
    q = np.zeros(model.nq)
    q[3] = 1.0
    q[0:3] = (0.0, 0.0, 0.50)
    for leg in ("FL", "FR", "RL", "RR"):
        s = 1.0 if leg.endswith("L") else -1.0
        q[qpos_adr[f"{leg}_hip_joint"]] = s * hip
        q[qpos_adr[f"{leg}_thigh_joint"]] = thigh
        q[qpos_adr[f"{leg}_calf_joint"]] = calf
    data.qpos = q
    mujoco.mj_forward(model, data)

    wheel_lows = []
    all_max_y = 0.0
    for g in range(model.ngeom):
        body = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_BODY, model.geom_bodyid[g])
        if not body or body == "world":
            continue
        if model.geom_type[g] == mujoco.mjtGeom.mjGEOM_MESH:
            mid = model.geom_dataid[g]
            adr, num = model.mesh_vertadr[mid], model.mesh_vertnum[mid]
            verts = model.mesh_vert[adr : adr + num]
            rot = data.geom_xmat[g].reshape(3, 3)
            world = verts @ rot.T + data.geom_xpos[g]
            all_max_y = max(all_max_y, float(np.abs(world[:, 1]).max()))
            if body.endswith("_wheel_link"):
                wheel_lows.append(float(world[:, 2].min()))

    unloaded_h = 0.50 - float(np.mean(wheel_lows))
    return unloaded_h, 2.0 * all_max_y, int(data.ncon)


def main():
    model = mujoco.MjModel.from_xml_path(str(DOG_XML))
    candidates = []
    for hip in [0.28, 0.34, 0.38, 0.42]:
        for thigh in np.linspace(1.05, 1.45, 17):
            for calf in np.linspace(-2.16, -0.45, 25):
                h, width, ncon = eval_crawl_pose(model, hip, float(thigh), float(calf))
                if ncon == 0 and 0.195 <= h <= 0.275 and width <= 0.770:
                    candidates.append((hip, round(float(thigh), 3), round(float(calf), 3), h, width))

    spec = mujoco.MjSpec.from_file(str(DOG_XML))
    for act in list(spec.actuators):
        spec.delete(act)
    floor = spec.worldbody.add_geom(name="floor", type=mujoco.mjtGeom.mjGEOM_PLANE, size=(10.0, 10.0, 0.1))
    floor.friction = np.array([1.0, 0.02, 0.01])
    tm = spec.compile()
    tm.opt.timestep = 0.005

    good = []
    for hip, thigh, calf, h, width in candidates:
        td = mujoco.MjData(tm)
        q_nom = []
        for s in (1.0, -1.0, 1.0, -1.0):
            q_nom.extend([s * hip, thigh, calf, 0.0])
        q_nom = np.array(q_nom)
        td.qpos[0:3] = [0.0, 0.0, h]
        td.qpos[3:7] = [1.0, 0.0, 0.0, 0.0]
        td.qpos[7:23] = q_nom
        limits = np.array([31.7, 31.7, 31.7, 9.0] * 4)
        for step in range(300):
            q = td.qpos[7:23]
            dq = td.qvel[6:22]
            tau = np.zeros(16)
            w_cmd = 6.0 if step >= 150 else 0.0
            for i in range(4):
                sl = slice(i * 4, i * 4 + 3)
                tau[sl] = 90.0 * (q_nom[sl] - q[sl]) - 3.2 * dq[sl]
                tau[i * 4 + 3] = 1.8 * (w_cmd - dq[i * 4 + 3])
            tau = np.clip(tau, -limits, limits)
            td.qfrc_applied[6:22] = tau
            mujoco.mj_step(tm, td)
        sz = float(td.qpos[2])
        tz = sz + 0.1204
        bz = sz - 0.1204
        vx = float(td.qvel[0])
        max_tau = float(np.max(np.abs(tau.reshape(4, 4)[:, :3])))
        if 0.142 <= sz <= 0.162 and tz <= 0.283 and bz >= 0.020 and vx > 0.30:
            good.append((max_tau, hip, thigh, calf, h, sz, tz, bz, width, vx))

    good.sort(key=lambda x: x[0])
    print(f"Found {len(good)} exact 48V 29cm-gantry poses:")
    for tau_m, hip, thigh, calf, h, sz, tz, bz, w, vx in good[:12]:
        print(
            f"tau={tau_m:5.1f}Nm | hip={hip:.2f} thigh={thigh:.3f} calf={calf:.3f} | "
            f"CRAWL_BASE_HEIGHT={h:.4f} -> settled_z={sz:.4f} (top={tz:.4f}<0.290, bot={bz:+.4f}>0) width={w:.3f} vx={vx:+.3f}"
        )


if __name__ == "__main__":
    main()
