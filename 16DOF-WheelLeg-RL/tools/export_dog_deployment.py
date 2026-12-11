"""Export all 5 trained ``dog`` RL policies, exact configs, and standalone MJCF for deployment.

Outputs to ``deploy_dog/``:
- ``models/<mode>/policy.onnx``          (ONNX opset 17, input ``obs`` -> output ``actions``)
- ``models/<mode>/policy.jit.pt``        (Standalone TorchScript actor, zero rsl_rl/mjlab dependency)
- ``models/<mode>/policy_weights.npz``   (Pure NumPy float32 MLP weights for dependency-free inference)
- ``models/<mode>/actor_state_dict.pt``  (Clean PyTorch state_dict + metadata)
- ``configs/<mode>.json`` & ``.yaml``    (Ground-truth joint order, defaults, scales, filters, PD, ray grids)
- ``configs/hardware_mapping.yaml``      (Real-robot CAN motor mapping, axis signs, zero offsets, safety limits)
- ``robot_model/dog_deploy.xml`` + ``assets/*.stl`` (Standalone MuJoCo model with aligned 16 actuators)
"""

from __future__ import annotations

from dataclasses import asdict
import json
import math
import pathlib
import shutil
import sys
from typing import Any

import mujoco
import numpy as np
import onnx
from onnx.reference import ReferenceEvaluator
import torch
import torch.nn as nn
import yaml

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import robot  # noqa: F401 - registers Robot-* tasks
from robot import naming, robot_cfg
from mjlab.envs import ManagerBasedRlEnv
from mjlab.rl import MjlabOnPolicyRunner, RslRlVecEnvWrapper
from mjlab.tasks.registry import load_env_cfg, load_rl_cfg
from mjlab.utils.spec import create_position_actuator, create_velocity_actuator


DEPLOY_DIR = PROJECT_ROOT / "deploy_dog"

STAGE_SPECS: list[dict[str, Any]] = [
    {
        "mode": "flat",
        "task_id": "Robot-Flat-v0",
        "ckpt": PROJECT_ROOT / "artifacts/checkpoints_48v/s1_flat_48v_model_199.pt",
        "description": "Stage 1 48V 平地全向巡航策略（53维纯本体盲走，适合实车首次上电联调与平地遥控）",
        "recommended_cmd_ranges": {"vx": [-1.0, 1.0], "vy": [-0.5, 0.5], "wz": [-1.0, 1.0]},
    },
    {
        "mode": "rough",
        "task_id": "Robot-Rough-v0",
        "ckpt": PROJECT_ROOT / "artifacts/checkpoints_48v/s2a_rough_48v_model_249.pt",
        "description": "Stage 2A 48V 全地形盲走策略（53维纯本体无雷达，覆盖楼梯/斜坡/碎石/矮墙，推荐实车无雷达主力模式）",
        "recommended_cmd_ranges": {"vx": [-1.0, 1.0], "vy": [-0.5, 0.5], "wz": [-1.0, 1.0]},
    },
    {
        "mode": "crawl",
        "task_id": "Robot-Crawl-v0",
        "ckpt": PROJECT_ROOT / "artifacts/checkpoints_48v/s2b_crawl_48v_model_159.pt",
        "description": "Stage 2B 超低姿匍匐潜行策略（53维纯本体无雷达，基座高0.20m/顶高0.32m，一键钻低矮限高杆）",
        "recommended_cmd_ranges": {"vx": [-0.8, 0.8], "vy": [-0.3, 0.3], "wz": [-0.8, 0.8]},
    },
    {
        "mode": "stepstone",
        "task_id": "Robot-StepStone-v0",
        "ckpt": PROJECT_ROOT / "artifacts/checkpoints_48v/s3_stepstone_48v_model_498.pt",
        "description": "Stage 3 局部高程感知梅花桩策略（326维 = 53本体 + 273地面高程图，无需顶部雷达）",
        "recommended_cmd_ranges": {"vx": [0.3, 0.8], "vy": [-0.2, 0.2], "wz": [-0.4, 0.4]},
    },
    {
        "mode": "full_obstacle",
        "task_id": "Robot-RC2027Strict-v0",
        "ckpt": PROJECT_ROOT / "artifacts/checkpoints_48v/s22_robocon2027_lac_v22_model_550.pt",
        "description": "Stage 22 48V Robocon2027.xml 全五赛道低冲击策略（347维，L3五赛道全通过+限高慢收+弹性橡胶轮胎+峰值力矩/动作收敛+少电机命令完成奖励+翻倍随机梅花桩）",
        "recommended_cmd_ranges": {"vx": [0.34, 0.64], "vy": [-0.4, 0.4], "wz": [-0.8, 0.8]},
    },
]


class StandaloneActorMLP(nn.Module):
    """Pure PyTorch deterministic actor MLP (zero external custom classes) for JIT & ONNX export."""

    def __init__(self, mlp_state_dict: dict[str, torch.Tensor], obs_dim: int):
        super().__init__()
        # Extract sequential Linear layers sorted by index: "0.weight", "2.weight", "4.weight", "6.weight"
        weight_keys = sorted(
            [k for k in mlp_state_dict if k.endswith(".weight")],
            key=lambda s: int(s.split(".")[0]),
        )
        layers: list[nn.Module] = []
        for idx, wk in enumerate(weight_keys):
            prefix = wk[: -len(".weight")]
            w = mlp_state_dict[wk].detach().cpu().float()
            b = mlp_state_dict[f"{prefix}.bias"].detach().cpu().float()
            lin = nn.Linear(w.shape[1], w.shape[0], bias=True)
            with torch.no_grad():
                lin.weight.copy_(w)
                lin.bias.copy_(b)
            layers.append(lin)
            if idx < len(weight_keys) - 1:
                layers.append(nn.ELU(alpha=1.0))
        self.net = nn.Sequential(*layers)
        self.obs_dim = obs_dim

    def forward(self, obs: torch.Tensor) -> torch.Tensor:
        return self.net(obs)


def numpy_mlp_forward(obs: np.ndarray, weights_npz: dict[str, np.ndarray]) -> np.ndarray:
    """Reference pure-NumPy forward pass matching ELU(alpha=1.0) MLP."""
    x = obs.astype(np.float32, copy=False)
    n_layers = int(weights_npz["num_layers"])
    for i in range(n_layers):
        w = weights_npz[f"w{i}"]
        b = weights_npz[f"b{i}"]
        x = x @ w.T + b
        if i < n_layers - 1:
            x = np.where(x > 0.0, x, np.expm1(np.minimum(x, 0.0))).astype(np.float32)
    return x


def build_standalone_deploy_mjcf(out_robot_dir: pathlib.Path) -> pathlib.Path:
    """Export standalone ``dog_deploy.xml`` + ``assets/*.stl`` with exact mjlab PD actuators in policy order."""
    out_robot_dir.mkdir(parents=True, exist_ok=True)
    src_assets = PROJECT_ROOT / "dog" / "assets"
    dst_assets = out_robot_dir / "assets"
    if dst_assets.exists():
        shutil.rmtree(dst_assets)
    shutil.copytree(src_assets, dst_assets)

    spec = robot_cfg.get_spec()
    spec.option.timestep = 0.005
    spec.option.impratio = 100.0
    spec.option.cone = mujoco.mjtCone.mjCONE_ELLIPTIC

    # Add ground plane + directional light for standalone Sim2Sim testing
    ground = spec.worldbody.add_geom(
        name="terrain",
        type=mujoco.mjtGeom.mjGEOM_PLANE,
        size=(0.0, 0.0, 0.01),
        rgba=(0.24, 0.27, 0.31, 1.0),
    )
    ground.friction = np.array([1.0, 0.02, 0.01])
    ground.group = 0

    light = spec.worldbody.add_light(
        name="sun",
        pos=(0.0, 0.0, 3.0),
        dir=(0.2, -0.2, -1.0),
        type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL,
    )
    _ = light

    # Add 16 actuators in EXACT policy action order using mjlab's native spec helpers:
    # [0..11]: FL_hip, FL_thigh, FL_calf, FR_hip, FR_thigh, FR_calf, RL_..., RR_calf (position PD)
    # [12..15]: FL_wheel, FR_wheel, RL_wheel, RR_wheel (velocity D)
    leg_joint_names = [f"{leg}_{jt}_joint" for leg in naming.LEG_ORDER for jt in ("hip", "thigh", "calf")]
    wheel_joint_names = [f"{leg}_wheel_joint" for leg in naming.LEG_ORDER]

    for jname in leg_joint_names:
        is_calf = jname.endswith("_calf_joint")
        lim = naming.EFFORT_CALF if is_calf else naming.EFFORT_HIP
        create_position_actuator(
            spec,
            jname,
            stiffness=robot_cfg.STIFFNESS_LEG,
            damping=robot_cfg.DAMPING_LEG,
            effort_limit=lim,
        )

    for jname in wheel_joint_names:
        create_velocity_actuator(
            spec,
            jname,
            damping=robot_cfg.DAMPING_WHEEL,
            effort_limit=naming.EFFORT_WHEEL,
        )

    # Compile once to validate and serialize XML cleanly
    _ = spec.compile()
    xml_str = spec.to_xml()
    out_xml = out_robot_dir / "dog_deploy.xml"
    out_xml.write_text(xml_str, encoding="utf-8")
    return out_xml


def extract_and_export_stage(stage: dict[str, Any], device: str = "cuda:0") -> dict[str, Any]:
    mode = stage["mode"]
    task_id = stage["task_id"]
    ckpt_path: pathlib.Path = stage["ckpt"]
    assert ckpt_path.is_file(), f"Missing checkpoint for {mode}: {ckpt_path}"

    env_cfg = load_env_cfg(task_id, play=True)
    env_cfg.scene.num_envs = 2
    if env_cfg.scene.terrain is not None:
        env_cfg.scene.terrain.num_envs = 2
        if env_cfg.scene.terrain.terrain_generator is not None:
            env_cfg.scene.terrain.terrain_generator.num_rows = 2
            env_cfg.scene.terrain.terrain_generator.num_cols = max(
                1, min(2, int(env_cfg.scene.terrain.terrain_generator.num_cols))
            )

    env = ManagerBasedRlEnv(cfg=env_cfg, device=device)
    agent_cfg = load_rl_cfg(task_id)
    env_wrapped = RslRlVecEnvWrapper(env, clip_actions=agent_cfg.clip_actions)
    runner = MjlabOnPolicyRunner(env_wrapped, asdict(agent_cfg), device=device)
    runner.load(str(ckpt_path), load_cfg={"actor": True}, strict=True, map_location=device)
    mjlab_policy = runner.get_inference_policy(device=device)

    obs_td, _ = env_wrapped.reset()
    actor_obs_tensor = obs_td["actor"]
    obs_dim = int(actor_obs_tensor.shape[-1])
    act_dim = int(env.action_manager.total_action_dim)

    robot_ent = env.scene["robot"]
    all_joint_names = list(robot_ent.joint_names)
    default_jpos_all = robot_ent.data.default_joint_pos[0].detach().cpu().numpy().astype(float).tolist()
    soft_limits = robot_ent.data.soft_joint_pos_limits[0].detach().cpu().numpy().astype(float).tolist()
    hard_limits = robot_ent.data.joint_pos_limits[0].detach().cpu().numpy().astype(float).tolist()

    # Resolve leg (12) and wheel (4) indices in MJCF joint table
    leg_term = env.action_manager.get_term("leg_joint_pos")
    wheel_term = env.action_manager.get_term("wheel_joint_vel")

    leg_ids = [int(i) for i in leg_term._target_ids]
    wheel_ids = [int(i) for i in wheel_term._target_ids]
    leg_names = [all_joint_names[i] for i in leg_ids]
    wheel_names = [all_joint_names[i] for i in wheel_ids]

    leg_scale = (
        leg_term._scale[0].detach().cpu().numpy().astype(float).tolist()
        if isinstance(leg_term._scale, torch.Tensor)
        else [float(leg_term._scale)] * len(leg_ids)
    )
    leg_offset = (
        leg_term._offset[0].detach().cpu().numpy().astype(float).tolist()
        if isinstance(leg_term._offset, torch.Tensor)
        else [float(leg_term._offset)] * len(leg_ids)
    )
    wheel_scale = (
        wheel_term._scale[0].detach().cpu().numpy().astype(float).tolist()
        if isinstance(wheel_term._scale, torch.Tensor)
        else [float(wheel_term._scale)] * len(wheel_ids)
    )

    # Extract exact raycast grids if used in actor obs
    actor_term_names = list(env_cfg.observations["actor"].terms.keys())
    obs_layout: list[dict[str, Any]] = []
    cursor = 0
    for tname in actor_term_names:
        tcfg = env_cfg.observations["actor"].terms[tname]
        if tname in ("base_ang_vel", "projected_gravity", "command"):
            dim = 3
        elif tname in ("joint_pos", "joint_vel"):
            dim = 12
        elif tname == "wheel_vel":
            dim = 4
        elif tname == "actions":
            dim = 16
        elif tname == "height_scan":
            dim = 273
        elif tname == "ceiling_scan":
            dim = 21
        else:
            raise ValueError(f"Unexpected actor obs term: {tname}")
        obs_layout.append(
            {
                "name": tname,
                "start": cursor,
                "end": cursor + dim,
                "dim": dim,
                "scale": float(tcfg.scale) if tcfg.scale is not None else 1.0,
                "clip": list(tcfg.clip) if tcfg.clip is not None else None,
            }
        )
        cursor += dim
    assert cursor == obs_dim, f"Obs dim mismatch: cursor={cursor} vs obs_dim={obs_dim}"

    ray_sensors_cfg: dict[str, Any] = {}
    if "height_scan" in actor_term_names:
        hs_sensor = env.scene["height_scanner"]
        hs_offsets = hs_sensor._local_offsets.detach().cpu().numpy().astype(float)
        xs = sorted(np.unique(np.round(hs_offsets[:, 0], 6)).tolist())
        ys = sorted(np.unique(np.round(hs_offsets[:, 1], 6)).tolist())
        ray_sensors_cfg["height_scan"] = {
            "num_rays": int(hs_offsets.shape[0]),
            "grid_shape_rows_cols": [len(ys), len(xs)],
            "resolution_m": 0.08,
            "x_coords_m": xs,
            "y_coords_m": ys,
            "z_offset_m": 0.0,
            "ray_direction_local": [0.0, 0.0, -1.0],
            "alignment": "yaw_only",
            "formula": "clip(valid ? (z_base - z_ground) : +5.0, -1.0, +1.0)",
            "miss_value": 1.0,
            "clip": [-1.0, 1.0],
            "flatten_order": "row_major_y_outer_x_inner (idx = row_y * 21 + col_x)",
            "ray_xy_coords_m": np.round(hs_offsets[:, :2], 5).tolist(),
        }
    if "ceiling_scan" in actor_term_names:
        cs_sensor = env.scene["ceiling_scanner"]
        cs_offsets = cs_sensor._local_offsets.detach().cpu().numpy().astype(float)
        cxs = sorted(np.unique(np.round(cs_offsets[:, 0], 6)).tolist())
        cys = sorted(np.unique(np.round(cs_offsets[:, 1], 6)).tolist())
        ray_sensors_cfg["ceiling_scan"] = {
            "num_rays": int(cs_offsets.shape[0]),
            "grid_shape_rows_cols": [len(cys), len(cxs)],
            "resolution_m": 0.20,
            "x_coords_m": cxs,
            "y_coords_m": cys,
            "z_offset_m": -0.15,
            "ray_direction_local": [0.0, 0.0, 1.0],
            "alignment": "yaw_only",
            "formula": "clip(valid ? (z_ceiling - z_base) : +1.0, -0.35, +1.0)",
            "miss_value": 1.0,
            "clip": [-0.35, 1.0],
            "flatten_order": "row_major_y_outer_x_inner (idx = row_y * 7 + col_x)",
            "ray_xyz_origins_rel_base_m": np.round(cs_offsets, 5).tolist(),
        }

    # Build standalone actor & export all 4 model formats
    raw_ckpt = torch.load(str(ckpt_path), map_location="cpu", weights_only=False)
    actor_sd = raw_ckpt["actor_state_dict"]
    mlp_sd = {k.removeprefix("mlp."): v for k, v in actor_sd.items() if k.startswith("mlp.")}

    standalone_actor = StandaloneActorMLP(mlp_sd, obs_dim=obs_dim).eval()
    model_dir = DEPLOY_DIR / "models" / mode
    model_dir.mkdir(parents=True, exist_ok=True)

    # 1) Clean PyTorch state_dict
    pt_out = model_dir / "actor_state_dict.pt"
    torch.save(
        {
            "mode": mode,
            "task_id": task_id,
            "obs_dim": obs_dim,
            "action_dim": act_dim,
            "mlp_state_dict": mlp_sd,
            "source_checkpoint": str(ckpt_path),
        },
        pt_out,
    )

    # 2) Standalone TorchScript (.jit.pt)
    dummy_obs = torch.zeros(1, obs_dim, dtype=torch.float32)
    jit_module = torch.jit.trace(standalone_actor, dummy_obs)
    jit_out = model_dir / "policy.jit.pt"
    torch.jit.save(jit_module, str(jit_out))

    # 3) ONNX (opset 17, single self-contained file, no external .data sidecar)
    onnx_out = model_dir / "policy.onnx"
    torch.onnx.export(
        standalone_actor,
        dummy_obs,
        str(onnx_out),
        input_names=["obs"],
        output_names=["actions"],
        dynamic_axes={"obs": {0: "batch_size"}, "actions": {0: "batch_size"}},
        opset_version=17,
        dynamo=False,
    )
    onnx_model = onnx.load(str(onnx_out))
    onnx.checker.check_model(onnx_model)

    # 4) Pure NumPy weights (.npz)
    weight_keys = sorted([k for k in mlp_sd if k.endswith(".weight")], key=lambda s: int(s.split(".")[0]))
    npz_dict: dict[str, Any] = {"num_layers": np.int32(len(weight_keys)), "obs_dim": np.int32(obs_dim)}
    for idx, wk in enumerate(weight_keys):
        prefix = wk[: -len(".weight")]
        npz_dict[f"w{idx}"] = mlp_sd[wk].detach().cpu().float().numpy()
        npz_dict[f"b{idx}"] = mlp_sd[f"{prefix}.bias"].detach().cpu().float().numpy()
    npz_out = model_dir / "policy_weights.npz"
    np.savez(npz_out, **npz_dict)

    # Numerical bit-exact verification across 32 random test vectors!
    rng = np.random.default_rng(2026)
    test_np = rng.standard_normal((32, obs_dim)).astype(np.float32) * 0.5
    with torch.inference_mode():
        obs_dev = torch.from_numpy(test_np).to(device)
        # MjlabOnPolicyRunner inference policy accepts TensorDict({"actor": ...})
        from tensordict import TensorDict

        ref_out = mjlab_policy(TensorDict({"actor": obs_dev}, batch_size=[32])).detach().cpu().numpy()
        loaded_jit = torch.jit.load(str(jit_out), map_location="cpu")
        jit_pred = loaded_jit(torch.from_numpy(test_np)).detach().cpu().numpy()

    onnx_eval = ReferenceEvaluator(onnx_model)
    onnx_pred = onnx_eval.run(None, {"obs": test_np})[0]
    loaded_npz = dict(np.load(npz_out))
    np_pred = numpy_mlp_forward(test_np, loaded_npz)

    err_jit = float(np.max(np.abs(ref_out - jit_pred)))
    err_onnx = float(np.max(np.abs(ref_out - onnx_pred)))
    err_numpy = float(np.max(np.abs(ref_out - np_pred)))
    assert max(err_jit, err_onnx, err_numpy) < 1e-5, (
        f"Export parity error too high on {mode}: jit={err_jit}, onnx={err_onnx}, numpy={err_numpy}"
    )

    # Build complete config dictionary
    leg_alpha = 1.0 - math.exp(-2.0 * math.pi * 5.0 / 50.0)
    wheel_alpha = 1.0 - math.exp(-2.0 * math.pi * 15.0 / 50.0)

    cfg_dict: dict[str, Any] = {
        "mode": mode,
        "task_id": task_id,
        "description": stage["description"],
        "models": {
            "onnx": f"models/{mode}/policy.onnx",
            "torchscript": f"models/{mode}/policy.jit.pt",
            "numpy_npz": f"models/{mode}/policy_weights.npz",
            "pytorch_state_dict": f"models/{mode}/actor_state_dict.pt",
        },
        "timing": {
            "policy_dt_s": float(env.step_dt),
            "policy_freq_hz": round(1.0 / float(env.step_dt), 2),
            "physics_or_motor_dt_s": float(env_cfg.sim.mujoco.timestep),
            "decimation": int(env_cfg.decimation),
        },
        "network": {
            "obs_dim": obs_dim,
            "action_dim": act_dim,
            "hidden_dims": [512, 256, 128],
            "activation": "elu",
            "obs_normalization": False,
            "clip_actions": agent_cfg.clip_actions,
        },
        "robot_geometry": {
            "total_mass_kg": 38.292,
            "wheel_radius_m": naming.WHEEL_RADIUS,
            "wheel_track_m": naming.WHEEL_TRACK,
            "wheelbase_m": 0.580,
            "nominal_base_height_m": (
                naming.CRAWL_BASE_HEIGHT if mode == "crawl" else naming.STAND_BASE_HEIGHT
            ),
            "wheel_side_signs_fl_fr_rl_rr": list(naming.WHEEL_SIDE_SIGNS),
        },
        "joints": {
            "mjcf_all_16_order": all_joint_names,
            "leg_12_order": leg_names,
            "wheel_4_order": wheel_names,
            "leg_mjcf_indices": leg_ids,
            "wheel_mjcf_indices": wheel_ids,
            "default_leg_joint_pos_rad": leg_offset,
            "default_all_16_joint_pos_rad": default_jpos_all,
            "hard_joint_pos_limits_rad": {
                all_joint_names[i]: [round(hard_limits[i][0], 5), round(hard_limits[i][1], 5)]
                for i in leg_ids
            },
            "soft_joint_pos_limits_rad": {
                all_joint_names[i]: [round(soft_limits[i][0], 5), round(soft_limits[i][1], 5)]
                for i in leg_ids
            },
            "joint_axes_in_base_frame": {
                "FL_hip_joint": [1, 0, 0],
                "FL_thigh_joint": [0, 1, 0],
                "FL_calf_joint": [0, 1, 0],
                "FL_wheel_joint": [0, 1, 0],
                "FR_hip_joint": [1, 0, 0],
                "FR_thigh_joint": [0, 1, 0],
                "FR_calf_joint": [0, 1, 0],
                "FR_wheel_joint": [0, 1, 0],
                "RL_hip_joint": [1, 0, 0],
                "RL_thigh_joint": [0, -1, 0],
                "RL_calf_joint": [0, -1, 0],
                "RL_wheel_joint": [0, 1, 0],
                "RR_hip_joint": [1, 0, 0],
                "RR_thigh_joint": [0, -1, 0],
                "RR_calf_joint": [0, -1, 0],
                "RR_wheel_joint": [0, 1, 0],
            },
        },
        "observations": {
            "total_dim": obs_dim,
            "quaternion_convention": "wxyz",
            "terms": obs_layout,
            "scales": {
                "base_ang_vel": 0.25,
                "projected_gravity": 1.0,
                "command": 1.0,
                "joint_pos": 1.0,
                "joint_vel": 0.05,
                "wheel_vel": 0.05,
                "actions": 1.0,
            },
            "ray_sensors": ray_sensors_cfg,
        },
        "actions_and_pd": {
            "action_layout": "action[0:12] = leg_joint_pos (FL,FR,RL,RR x hip,thigh,calf), action[12:16] = wheel_joint_vel (FL,FR,RL,RR)",
            "last_action_obs_uses_unfiltered_raw_action": True,
            "lowpass_filter": {
                "formula": "a_filt[t] = alpha * a_raw[t] + (1 - alpha) * a_raw_prev[t-1]; then a_raw_prev = a_raw[t]",
                "note": "Exact FIR 2-tap filter from src/robot/mdp/lowpass_actions.py (uses previous RAW action, not recursive IIR!)",
                "leg_cutoff_hz": 5.0,
                "leg_alpha": round(leg_alpha, 8),
                "leg_one_minus_alpha": round(1.0 - leg_alpha, 8),
                "wheel_cutoff_hz": 15.0,
                "wheel_alpha": round(wheel_alpha, 8),
                "wheel_one_minus_alpha": round(1.0 - wheel_alpha, 8),
            },
            "leg_position_control": {
                "scale_rad": [round(s, 6) for s in leg_scale],
                "offset_rad": [round(o, 6) for o in leg_offset],
                "target_formula": "q_des = offset_rad + scale_rad * a_leg_filt",
                "kp_nm_per_rad": [robot_cfg.STIFFNESS_LEG] * 12,
                "kd_nms_per_rad": [robot_cfg.DAMPING_LEG] * 12,
                "torque_limit_nm": [
                    naming.EFFORT_CALF if n.endswith("_calf_joint") else naming.EFFORT_HIP
                    for n in leg_names
                ],
                "mit_torque_law": "tau_leg = clamp(kp * (q_des - q) + kd * (0.0 - dq), -torque_limit, +torque_limit)",
            },
            "wheel_velocity_control": {
                "scale_rad_per_s": [round(s, 6) for s in wheel_scale],
                "target_formula": "dq_des = scale_rad_per_s * a_wheel_filt",
                "kp_nm_per_rad": [0.0] * 4,
                "kd_nms_per_rad": [robot_cfg.DAMPING_WHEEL] * 4,
                "torque_limit_nm": [naming.EFFORT_WHEEL] * 4,
                "mit_torque_law": "tau_wheel = clamp(kd * (dq_des - dq_wheel), -torque_limit, +torque_limit)",
            },
        },
        "recommended_command_ranges": stage["recommended_cmd_ranges"],
    }

    if mode == "full_obstacle":
        cfg_dict["corridor_guidance_optional"] = {
            "enabled_for_autonomous_track": True,
            "kp_y": 1.2,
            "kp_yaw": 1.6,
            "kp_y_yaw": 1.0,
            "vy_clip": [-0.5, 0.5],
            "wz_clip": [-1.0, 1.0],
            "stone_zone_vx_cap": 0.38,
            "formula": "vy_cmd = clip(-1.2 * dy, -0.5, 0.5); wz_cmd = clip(-1.6 * yaw_err - 1.0 * dy, -1.0, 1.0)",
        }

    cfg_dir = DEPLOY_DIR / "configs"
    cfg_dir.mkdir(parents=True, exist_ok=True)
    (cfg_dir / f"{mode}.json").write_text(json.dumps(cfg_dict, ensure_ascii=False, indent=2), encoding="utf-8")
    (cfg_dir / f"{mode}.yaml").write_text(
        yaml.safe_dump(cfg_dict, allow_unicode=True, sort_keys=False, default_flow_style=False),
        encoding="utf-8",
    )

    # End-to-end obs + action + lowpass parity check between mjlab env and DogDeploymentController!
    sys.path.insert(0, str(DEPLOY_DIR))
    from inference.controller import DogDeploymentController, RobotSensorState

    # For play=True, disable action delay randomization if present so step-by-step filter matches deterministically
    leg_term._active_delays[:] = 0
    wheel_term._active_delays[:] = 0
    leg_term._action_buffer.zero_()
    wheel_term._action_buffer.zero_()
    leg_term._prev_raw.zero_()
    wheel_term._prev_raw.zero_()
    env.action_manager._action.zero_()
    obs_td, _ = env_wrapped.reset()
    leg_term._active_delays[:] = 0
    wheel_term._active_delays[:] = 0

    ctrl_chk = DogDeploymentController(DEPLOY_DIR, mode=mode, backend="numpy", enable_startup_ramp=False)
    max_obs_diff = 0.0
    max_tgt_diff = 0.0
    for _ in range(5):
        mj_obs0 = obs_td["actor"][0].detach().cpu().numpy()
        cmd0 = mj_obs0[6:9].copy()
        hs0 = mj_obs0[53:326].copy() if "height_scan" in actor_term_names else None
        cs0 = mj_obs0[326:347].copy() if "ceiling_scan" in actor_term_names else None
        st0 = RobotSensorState(
            quat_wxyz=robot_ent.data.root_link_quat_w[0].detach().cpu().numpy(),
            base_ang_vel_b=robot_ent.data.root_link_ang_vel_b[0].detach().cpu().numpy(),
            leg_pos_rad=robot_ent.data.joint_pos[0, leg_ids].detach().cpu().numpy(),
            leg_vel_rad_s=robot_ent.data.joint_vel[0, leg_ids].detach().cpu().numpy(),
            wheel_vel_rad_s=robot_ent.data.joint_vel[0, wheel_ids].detach().cpu().numpy(),
            height_scan_273=hs0,
            ceiling_scan_21=cs0,
        )
        built_obs = ctrl_chk.build_observation(st0, cmd0)
        max_obs_diff = max(max_obs_diff, float(np.max(np.abs(mj_obs0 - built_obs))))
        pkt = ctrl_chk.step(st0, cmd0)

        with torch.inference_mode():
            act_dev = mjlab_policy(obs_td)
        obs_td, _, _, _ = env_wrapped.step(act_dev)
        mj_leg_tgt = leg_term._processed_actions[0].detach().cpu().numpy()
        mj_whl_tgt = wheel_term._processed_actions[0].detach().cpu().numpy()
        max_tgt_diff = max(
            max_tgt_diff,
            float(np.max(np.abs(mj_leg_tgt - pkt.leg_pos_target_rad))),
            float(np.max(np.abs(mj_whl_tgt - pkt.wheel_vel_target_rad_s))),
        )

    assert max_obs_diff < 1e-5 and max_tgt_diff < 1e-4, (
        f"Controller pipeline mismatch on {mode}: obs_diff={max_obs_diff}, tgt_diff={max_tgt_diff}"
    )

    env.close()
    print(
        f"[OK] Exported {mode:13s} (obs={obs_dim:3d}, act={act_dim:2d}) | "
        f"net_err={max(err_jit, err_onnx, err_numpy):.2e} | obs_err={max_obs_diff:.2e} | ctrl_tgt_err={max_tgt_diff:.2e}"
    )
    return {
        "mode": mode,
        "obs_dim": obs_dim,
        "act_dim": act_dim,
        "err_jit": err_jit,
        "err_onnx": err_onnx,
        "err_numpy": err_numpy,
    }


def write_hardware_mapping_template(cfg_dir: pathlib.Path) -> None:
    hw_cfg = {
        "imu": {
            "quat_order": "wxyz",  # 若实车 IMU 输出 [x, y, z, w]（如 ROS sensor_msgs/Imu），改为 "xyzw"
            "gyro_in_body_frame_rad_s": True,
            "gyro_axis_signs": [1.0, 1.0, 1.0],
        },
        "leg_motors_12": {
            "policy_order": [
                "FL_hip_joint", "FL_thigh_joint", "FL_calf_joint",
                "FR_hip_joint", "FR_thigh_joint", "FR_calf_joint",
                "RL_hip_joint", "RL_thigh_joint", "RL_calf_joint",
                "RR_hip_joint", "RR_thigh_joint", "RR_calf_joint",
            ],
            # hw_indices[i] 表示策略第 i 个腿关节对应实车电机数组的下标。
            # 若实车底层按 Unitree 常见顺序 (FR:0..2, FL:3..5, RR:6..8, RL:9..11)，可改为 [3,4,5, 0,1,2, 9,10,11, 6,7,8]
            "hw_indices": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],
            # 注意！模型中 RL/RR 的 thigh/calf 轴向为 (0, -1, 0)，使四腿膝内收 >< 站姿符号统一为 (+0.75, -1.50)。
            # 若实车后腿编码器绕 +Y 为正（即膝内收站立时读数为 -0.75, +1.50），将 RL/RR 的 thigh/calf 改为 -1.0 即可！
            "axis_signs": [
                1.0, 1.0, 1.0,   # FL (hip, thigh, calf)
                1.0, 1.0, 1.0,   # FR (hip, thigh, calf)
                1.0, 1.0, 1.0,   # RL (hip, thigh, calf) -> 若后腿编码器绕 +Y 正向，改为 [1.0, -1.0, -1.0]
                1.0, 1.0, 1.0,   # RR (hip, thigh, calf) -> 若后腿编码器绕 +Y 正向，改为 [1.0, -1.0, -1.0]
            ],
            "zero_offsets_rad": [0.0] * 12,
        },
        "wheel_motors_4": {
            "policy_order": ["FL_wheel_joint", "FR_wheel_joint", "RL_wheel_joint", "RR_wheel_joint"],
            # 若实车轮电机按 (FR, FL, RR, RL) 排列，改为 [1, 0, 3, 2]
            "hw_indices": [0, 1, 2, 3],
            # 模型中四轮正转（+dq）均推动机身向 +X 前进；若右侧轮电机实车方向相反，将 FR/RR 设为 -1.0
            "axis_signs": [1.0, 1.0, 1.0, 1.0],
        },
        "safety": {
            "startup_stand_duration_s": 3.0,
            "max_tilt_deg": 60.0,
            "emergency_damping_leg_kd": 5.0,
            "emergency_damping_wheel_kd": 4.0,
            "kp_scale": 1.0,  # 实车首次悬空/落地测试建议先从 0.5 -> 0.8 -> 1.0 逐步上调
            "kd_scale": 1.0,
        },
    }
    (cfg_dir / "hardware_mapping.yaml").write_text(
        yaml.safe_dump(hw_cfg, allow_unicode=True, sort_keys=False, default_flow_style=False),
        encoding="utf-8",
    )


def main() -> int:
    DEPLOY_DIR.mkdir(parents=True, exist_ok=True)
    out_xml = build_standalone_deploy_mjcf(DEPLOY_DIR / "robot_model")
    print(f"[OK] Exported standalone MJCF -> {out_xml}")

    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    results = []
    for st in STAGE_SPECS:
        if not pathlib.Path(st["ckpt"]).is_file():
            print(f"[SKIP] {st['mode']:13s}: checkpoint not present ({st['ckpt']})")
            continue
        results.append(extract_and_export_stage(st, device=device))

    write_hardware_mapping_template(DEPLOY_DIR / "configs")
    print(f"[OK] Wrote hardware mapping template -> {DEPLOY_DIR / 'configs' / 'hardware_mapping.yaml'}")
    print(f"[SUCCESS] Exported {len(results)} stage policies & deployment configs (parity-verified).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
