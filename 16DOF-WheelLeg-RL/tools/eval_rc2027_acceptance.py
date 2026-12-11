"""Standalone MuJoCo Acceptance Evaluator on Official xylsdog/model/courses/Robocon2027.xml.

Tests any trained PyTorch/TorchScript checkpoint directly inside the exact new-repo
``Robocon2027.xml`` competition field under strict 48V IM6014 & DM-H55 motor curves.
"""

from __future__ import annotations

import argparse
import json
import math
import pathlib
import sys
import xml.etree.ElementTree as ET

import mujoco
import numpy as np
import torch

ROOT = pathlib.Path(__file__).resolve().parents[1]
XYL_ROOT = ROOT.parent / "xylsdog"
COURSE_XML = XYL_ROOT / "model" / "courses" / "Robocon2027.xml"
DOG_XML = ROOT / "dog" / "dog.xml"

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "deploy_dog"))

from robot import naming, robot_cfg  # noqa: E402
from inference.controller import (  # noqa: E402
    clip_48v_motor_torques,
    quat_to_projected_gravity,
)


def _quat_from_yaw(yaw: float) -> np.ndarray:
    return np.array([math.cos(0.5 * yaw), 0.0, 0.0, math.sin(0.5 * yaw)], dtype=np.float64)


def _yaw_from_quat_wxyz(q: np.ndarray) -> float:
    w, x, y, z = float(q[0]), float(q[1]), float(q[2]), float(q[3])
    return math.atan2(2.0 * (w * z + x * y), 1.0 - 2.0 * (y * y + z * z))


def _build_course_model() -> tuple[mujoco.MjModel, list[int]]:
    """Merge dog/dog.xml into official Robocon2027.xml with exact geoms & tire_col visible to raycasts."""
    field = ET.parse(COURSE_XML).getroot()
    robot_xml = ET.parse(DOG_XML).getroot()

    # Use robot solver/cone options
    old_opt = field.find("option")
    if old_opt is not None:
        field.remove(old_opt)
    opt = robot_xml.find("option")
    if opt is not None:
        field.append(opt)
    else:
        opt = ET.SubElement(field, "option")
    opt.set("timestep", "0.005")

    # Tag all course geoms into group=0 (except overhead limit_frame_beam_* -> group=1 for ceiling_scanner,
    # and keep non-colliding dashed line visual markers contype=0 in group=4!)
    wb = field.find("worldbody")
    for g in wb.findall("geom"):
        name = g.attrib.get("name", "")
        cls = g.attrib.get("class", "")
        if g.attrib.get("contype") == "0" and not name.startswith("tire_ring"):
            g.set("group", "4")
        elif name.startswith("limit_frame_beam"):
            g.set("group", "1")
            g.set("contype", "1")
            g.set("conaffinity", "1")
        elif cls == "tire_col":
            # Move tire cylinders from group=3 into group=0 so downward height_scan hits real tire rims!
            g.set("group", "0")
        elif name.startswith("tire_ring"):
            g.set("group", "2")
        else:
            g.set("group", "0")

    # Prefix robot asset paths so MjSpec resolves from memory/filesystem
    assets: dict[str, bytes] = {}
    for stl_p in (DOG_XML.parent / "assets").glob("*.stl"):
        assets[stl_p.name] = stl_p.read_bytes()
        assets[f"assets/{stl_p.name}"] = assets[stl_p.name]

    f_default = field.find("default")
    r_default = robot_xml.find("default")
    if f_default is not None and r_default is not None:
        for child in r_default:
            f_default.append(child)

    f_asset = field.find("asset")
    for item in robot_xml.find("asset"):
        f_asset.append(item)

    for b in robot_xml.find("worldbody").findall("body"):
        wb.append(b)

    spec = mujoco.MjSpec.from_string(ET.tostring(field, encoding="unicode"), assets=assets)
    for geom in spec.geoms:
        geom.margin = 0.0
    for act in list(spec.actuators):
        spec.delete(act)

    model = spec.compile()
    model.opt.timestep = 0.005

    beam_geom_ids = [
        i
        for i in range(model.ngeom)
        if (mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_GEOM, i) or "").startswith("limit_frame_beam")
    ]
    return model, beam_geom_ids


# Official Robocon2027.xml segment start/goal benchmarks (along local +X or waypoint direction)
SEGMENTS: dict[str, dict[str, object]] = {
    "bridge": {
        "spawn_xy": (-4.10, 2.00),
        "yaw": 0.0,
        "goal_xy": (-0.25, 2.00),
        "board_span_x": (-3.35, -0.60),
        "board_y_center": 2.00,
        "board_half_w": 0.20,
        "board_h": 0.10,
        "timeout_s": 14.0,
    },
    "stepstones": {
        "spawn_xy": (2.25, 2.00),
        "yaw": 0.0,
        "goal_xy": (6.15, 2.00),
        "stone_span_x": (3.70, 5.45),
        "stone_h": 0.10,
        "timeout_s": 15.0,
    },
    "tires": {
        "spawn_xy": (-3.50, -1.83),
        "yaw": 0.0,
        "goal_xy": (-0.50, -1.83),
        "timeout_s": 14.0,
    },
    "gantry": {
        "spawn_xy": (-0.15, -1.92),
        "yaw": 0.0,
        "goal_xy": (1.75, -1.92),
        "timeout_s": 12.0,
    },
    "high_wall": {
        "spawn_xy": (0.45, 2.00),
        "yaw": 0.0,
        "goal_xy": (1.65, 2.00),
        "timeout_s": 12.0,
    },
}


def _load_actor_callable(ckpt_path: pathlib.Path, device: str = "cpu"):
    raw = torch.load(str(ckpt_path), map_location=device, weights_only=False)
    if "actor_state_dict" in raw:
        sd = raw["actor_state_dict"]
        mlp_sd = {k.removeprefix("mlp."): v for k, v in sd.items() if k.startswith("mlp.")}
        wkeys = sorted([k for k in mlp_sd if k.endswith(".weight")], key=lambda s: int(s.split(".")[0]))
        layers: list[torch.nn.Module] = []
        for idx, wk in enumerate(wkeys):
            p = wk[: -len(".weight")]
            w = mlp_sd[wk].float()
            b = mlp_sd[f"{p}.bias"].float()
            lin = torch.nn.Linear(w.shape[1], w.shape[0])
            with torch.no_grad():
                lin.weight.copy_(w)
                lin.bias.copy_(b)
            layers.append(lin)
            if idx < len(wkeys) - 1:
                layers.append(torch.nn.ELU(alpha=1.0))
        net = torch.nn.Sequential(*layers).eval()
        obs_dim = int(mlp_sd[wkeys[0]].shape[1])

        def _fn(obs_np: np.ndarray) -> np.ndarray:
            with torch.inference_mode():
                return net(torch.from_numpy(obs_np[None, :])).numpy()[0]

        return obs_dim, _fn
    mod = torch.jit.load(str(ckpt_path), map_location=device).eval()

    def _fn_jit(obs_np: np.ndarray) -> np.ndarray:
        with torch.inference_mode():
            return mod(torch.from_numpy(obs_np[None, :])).numpy()[0]

    return 347, _fn_jit


def _raycast_scans(model: mujoco.MjModel, data: mujoco.MjData, base_id: int) -> tuple[np.ndarray, np.ndarray]:
    """Exact reproduction of mjlab height_scanner (273, group 0) + ceiling_scanner (21, group 1)."""
    pos = data.xpos[base_id].copy()
    yaw = _yaw_from_quat_wxyz(data.xquat[base_id])
    cy, sy = math.cos(yaw), math.sin(yaw)

    # 1) Ground height_scan: 13 rows (y in [-0.50, 0.46]) x 21 cols (x in [-0.80, 0.80]), dir (0, 0, -1)
    g0 = np.array([1, 0, 0, 0, 0, 0], dtype=np.uint8)
    xs = np.linspace(-0.80, 0.80, 21)
    ys = np.linspace(-0.50, 0.46, 13)
    hs = np.empty(273, dtype=np.float32)
    dir_down = np.array([0.0, 0.0, -1.0], dtype=np.float64)
    geomid = np.zeros(1, dtype=np.int32)
    idx = 0
    for y_l in ys:
        for x_l in xs:
            p_w = np.array([pos[0] + cy * x_l - sy * y_l, pos[1] + sy * x_l + cy * y_l, pos[2]], dtype=np.float64)
            dist = mujoco.mj_ray(model, data, p_w, dir_down, g0, 1, base_id, geomid)
            hs[idx] = np.clip(float(dist) if (dist >= 0.0 and dist <= 5.0) else 1.0, -1.0, 1.0)
            idx += 1

    # 2) Ceiling scan: 3 rows (y in [-0.20, 0.20]) x 7 cols (x in [-0.25, 0.95]), z_offset=-0.25, dir (0, 0, 1), group 1
    g1 = np.array([0, 1, 0, 0, 0, 0], dtype=np.uint8)
    cxs = np.linspace(-0.25, 0.95, 7)
    cys = np.linspace(-0.20, 0.20, 3)
    cs = np.empty(21, dtype=np.float32)
    dir_up = np.array([0.0, 0.0, 1.0], dtype=np.float64)
    idx = 0
    for y_l in cys:
        for x_l in cxs:
            rx = pos[0] + cy * x_l - sy * y_l
            ry = pos[1] + sy * x_l + cy * y_l
            p_w = np.array([rx, ry, pos[2] - 0.25], dtype=np.float64)
            dist = mujoco.mj_ray(model, data, p_w, dir_up, g1, 1, base_id, geomid)
            val = np.clip(float(dist) - 0.25, -0.35, 1.0) if (dist >= 0.0 and dist <= 1.5) else 1.0
            # Match 0.20 m LiDAR voxel occupancy & rc2027_strict_course limit_frame roof canopy (0.290 m clearance)
            if (0.56 <= rx <= 1.44) and (-2.34 <= ry <= -1.50) and (p_w[2] < 0.290):
                val = min(val, float(np.clip(0.290 - pos[2], -0.35, 1.0)))
            cs[idx] = val
            idx += 1
    return hs, cs


def evaluate_segment(
    model: mujoco.MjModel,
    beam_geom_ids: list[int],
    seg_name: str,
    obs_dim: int,
    policy_fn,
    trace: bool = False,
) -> dict[str, object]:
    spec_cfg = SEGMENTS[seg_name]
    data = mujoco.MjData(model)
    mujoco.mj_resetData(model, data)

    leg_names = [f"{leg}_{jt}_joint" for leg in naming.LEG_ORDER for jt in ("hip", "thigh", "calf")]
    wheel_names = [f"{leg}_wheel_joint" for leg in naming.LEG_ORDER]
    leg_qadr = np.array([model.jnt_qposadr[mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, n)] for n in leg_names])
    leg_dadr = np.array([model.jnt_dofadr[mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, n)] for n in leg_names])
    whl_dadr = np.array([model.jnt_dofadr[mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, n)] for n in wheel_names])

    default_leg = np.array(
        [naming.STAND_JOINT_POS["hip"], naming.STAND_JOINT_POS["thigh"], naming.STAND_JOINT_POS["calf"]] * 4,
        dtype=np.float32,
    )
    leg_scale = np.array([robot_cfg.HIP_POS_SCALE, robot_cfg.LEG_POS_SCALE, robot_cfg.LEG_POS_SCALE] * 4, dtype=np.float32)
    whl_scale = np.float32(robot_cfg.WHEEL_VEL_SCALE)
    alpha_leg = np.float32(1.0 - math.exp(-2.0 * math.pi * 5.0 * 0.02))
    alpha_whl = np.float32(1.0 - math.exp(-2.0 * math.pi * 15.0 * 0.02))

    sx, sy = spec_cfg["spawn_xy"]  # type: ignore[misc]
    gx, gy = spec_cfg["goal_xy"]   # type: ignore[misc]
    yaw0 = float(spec_cfg["yaw"])  # type: ignore[arg-type]

    data.qpos[0:3] = [sx, sy, naming.STAND_BASE_HEIGHT]
    data.qpos[3:7] = _quat_from_yaw(yaw0)
    data.qpos[leg_qadr] = default_leg
    mujoco.mj_forward(model, data)

    base_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, "base_link")
    wheel_body_ids = [mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, f"{leg}_wheel_link") for leg in naming.LEG_ORDER]
    tread_y = np.array([0.057, -0.040, 0.040, -0.057], dtype=np.float64)

    prev_raw = np.zeros(16, dtype=np.float32)
    last_raw = np.zeros(16, dtype=np.float32)
    leg_tgt = default_leg.copy()
    whl_tgt = np.zeros(4, dtype=np.float32)

    total_dist = max(0.2, math.hypot(gx - sx, gy - sy))
    max_prog = 0.0
    peak_leg_tau = 0.0
    peak_whl_tau = 0.0
    beam_hits = 0
    off_board_fall = False
    passed = False

    n_steps = int(round(float(spec_cfg["timeout_s"]) / 0.02))  # type: ignore[arg-type]
    for step_i in range(n_steps):
        px, py, pz = float(data.qpos[0]), float(data.qpos[1]), float(data.qpos[2])
        yaw = _yaw_from_quat_wxyz(data.qpos[3:7])
        _ = yaw
        # Robot-RC2027Strict-v0 trains exclusively with (vx in [0.40, 0.75], vy=0, wz=0); corridor centering is learned visually
        cmd = np.array([0.60, 0.0, 0.0], dtype=np.float32)

        q_leg = data.qpos[leg_qadr].astype(np.float32)
        dq_leg = data.qvel[leg_dadr].astype(np.float32)
        dq_whl = data.qvel[whl_dadr].astype(np.float32)
        hs, cs = _raycast_scans(model, data, base_id)
        parts = [
            data.qvel[3:6].astype(np.float32) * 0.25,
            quat_to_projected_gravity(data.qpos[3:7], order="wxyz"),
            cmd,
            q_leg - default_leg,
            dq_leg * 0.05,
            dq_whl * 0.05,
            last_raw,
        ]
        if obs_dim >= 326:
            parts.append(hs)
        if obs_dim >= 347:
            parts.append(cs)
        obs = np.concatenate(parts, axis=0).astype(np.float32)
        raw = policy_fn(obs).astype(np.float32)

        leg_filt = alpha_leg * raw[:12] + (1.0 - alpha_leg) * prev_raw[:12]
        whl_filt = alpha_whl * raw[12:16] + (1.0 - alpha_whl) * prev_raw[12:16]
        prev_raw[:] = raw
        last_raw[:] = raw
        leg_tgt = default_leg + leg_scale * leg_filt
        whl_tgt = whl_scale * whl_filt

        for _sub in range(4):
            ql = data.qpos[leg_qadr].astype(np.float32)
            dql = data.qvel[leg_dadr].astype(np.float32)
            dqw = data.qvel[whl_dadr].astype(np.float32)
            tau_req = np.concatenate([
                robot_cfg.STIFFNESS_LEG * (leg_tgt - ql) - robot_cfg.DAMPING_LEG * dql,
                robot_cfg.DAMPING_WHEEL * (whl_tgt - dqw),
            ])
            dq16 = np.concatenate([dql, dqw])
            tau = clip_48v_motor_torques(tau_req, dq16)
            peak_leg_tau = max(peak_leg_tau, float(np.max(np.abs(tau[:12]))))
            peak_whl_tau = max(peak_whl_tau, float(np.max(np.abs(tau[12:16]))))
            data.qfrc_applied[leg_dadr] = tau[:12]
            data.qfrc_applied[whl_dadr] = tau[12:16]
            mujoco.mj_step(model, data)

            for c_i in range(data.ncon):
                c = data.contact[c_i]
                if c.geom1 in beam_geom_ids or c.geom2 in beam_geom_ids:
                    beam_hits += 1

        prog = (float(data.qpos[0]) - sx) / total_dist
        max_prog = max(max_prog, prog)
        if float(data.qpos[0]) >= gx:
            passed = True
            break

        # Strict bridge / stepstone fall checks matching Robocon2027 rules
        wbz = []
        wy_list = []
        wx_list = []
        for idx_w, bid in enumerate(wheel_body_ids):
            rm = data.xmat[bid].reshape(3, 3)
            wp = data.xpos[bid] + tread_y[idx_w] * rm[:, 1]
            wx_list.append(float(wp[0]))
            wy_list.append(float(wp[1]))
            wbz.append(float(wp[2]) - naming.WHEEL_RADIUS)

        if trace and (step_i % 25 == 0 or pz < 0.08):
            min_cs = float(np.min(cs))
            wy_abs = [round(abs(wy - sy), 3) for wy in wy_list]
            wz_r = [round(z, 3) for z in wbz]
            print(
                f"  [{seg_name:10s} t={step_i*0.02:4.1f}s] x={px:6.2f} y={py:5.2f} z={pz:.3f} "
                f"min_cs={min_cs:+.3f} hits={beam_hits} wy_off={wy_abs} wbz={wz_r}",
                flush=True,
            )

        if seg_name == "bridge" and (-3.25 <= px <= -0.60):
            if any(((-3.35 <= wx <= -0.60) and wbz[i] < 0.05) for i, wx in enumerate(wx_list)):
                off_board_fall = True
                break
        if seg_name == "stepstones" and (3.00 <= px <= 5.75):
            if sum((3.70 <= wx <= 5.45) and wbz[i] < 0.045 for i, wx in enumerate(wx_list)) >= 1:
                off_board_fall = True
                break
        if seg_name == "high_wall" and abs(py - sy) > 0.45:
            off_board_fall = True
            break
        if seg_name in ("tires", "gantry") and abs(py - sy) > 0.55:
            off_board_fall = True
            break
        if pz < 0.08:
            break

    return {
        "segment": seg_name,
        "passed": passed,
        "progress_pct": round(min(100.0, max(0.0, max_prog * 100.0)), 1),
        "off_board_fall": off_board_fall,
        "gantry_beam_contacts": beam_hits,
        "peak_leg_tau_nm": round(peak_leg_tau, 2),
        "peak_wheel_tau_nm": round(peak_whl_tau, 2),
    }


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--checkpoint", required=True)
    p.add_argument("--segment", choices=("all", *SEGMENTS.keys()), default="all")
    p.add_argument("--trace", action="store_true")
    args = p.parse_args()

    obs_dim, policy_fn = _load_actor_callable(pathlib.Path(args.checkpoint))
    model, beam_ids = _build_course_model()
    targets = list(SEGMENTS.keys()) if args.segment == "all" else [args.segment]
    results = [evaluate_segment(model, beam_ids, s, obs_dim, policy_fn, trace=args.trace) for s in targets]
    print(json.dumps({"checkpoint": args.checkpoint, "obs_dim": obs_dim, "results": results}, indent=2, ensure_ascii=False))
    return 0 if all(r["passed"] for r in results) else 2


if __name__ == "__main__":
    raise SystemExit(main())
