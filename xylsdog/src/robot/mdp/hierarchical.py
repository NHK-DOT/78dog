"""Hierarchical 10 Hz high-level velocity planner over frozen 50 Hz low-level locomotion policy."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Sequence

import torch
import torch.nn as nn

from mjlab.managers.action_manager import ActionTerm, ActionTermCfg
from .rc2027_strict import _env_patch_coords, _RC2027StrictCache, compute_strict_support_mask

if TYPE_CHECKING:
    from mjlab.envs import ManagerBasedRlEnv


def _load_frozen_actor_mlp(ckpt_path: str, device: str) -> nn.Module:
    """Load frozen MLP actor (`mlp.0.weight`, ...) from an RSL-RL checkpoint."""
    ckpt = torch.load(ckpt_path, map_location=device, weights_only=False)
    sd = ckpt.get("actor_state_dict") or ckpt.get("model_state_dict")
    if sd is None:
        raise KeyError(f"Checkpoint {ckpt_path} has neither 'actor_state_dict' nor 'model_state_dict'")

    # Extract linear layer indices sorted numerically (supports both `mlp.0.weight` and `actor.0.weight`)
    prefixes = ("mlp.", "actor.", "")
    layer_ids: list[int] = []
    chosen_prefix = "mlp."
    for pref in prefixes:
        found = sorted(
            {
                int(k[len(pref) :].split(".")[0])
                for k in sd
                if k.startswith(pref) and k.endswith(".weight") and k[len(pref) :].split(".")[0].isdigit()
            }
        )
        if found:
            layer_ids = found
            chosen_prefix = pref
            break
    if not layer_ids:
        raise RuntimeError(f"Could not find linear layers in checkpoint {ckpt_path}: keys={list(sd.keys())[:10]}")

    modules: list[nn.Module] = []
    new_sd: dict[str, torch.Tensor] = {}
    for i, lid in enumerate(layer_ids):
        w = sd[f"{chosen_prefix}{lid}.weight"]
        b = sd[f"{chosen_prefix}{lid}.bias"]
        lin = nn.Linear(w.shape[1], w.shape[0], device=device)
        seq_idx = len(modules)
        new_sd[f"{seq_idx}.weight"] = w.to(device=device, dtype=torch.float32)
        new_sd[f"{seq_idx}.bias"] = b.to(device=device, dtype=torch.float32)
        modules.append(lin)
        if i < len(layer_ids) - 1:
            modules.append(nn.ELU(alpha=1.0))

    net = nn.Sequential(*modules).to(device)
    net.load_state_dict(new_sd, strict=True)
    net.eval()
    for p in net.parameters():
        p.requires_grad_(False)
    return net


class _FrozenActorCNN(nn.Module):
    """Frozen 2D-CNN + SpatialSoftmax + MLP low-level actor."""

    def __init__(self, sd: dict[str, torch.Tensor], device: str) -> None:
        super().__init__()
        from mjlab.rl.spatial_softmax import SpatialSoftmax

        c0_w = sd["cnns.height_map.cnn.0.weight"]
        c2_w = sd["cnns.height_map.cnn.2.weight"]
        self.cnn = nn.Sequential(
            nn.Conv2d(c0_w.shape[1], c0_w.shape[0], kernel_size=3, stride=1, padding=1),
            nn.ELU(alpha=1.0),
            nn.Conv2d(c2_w.shape[1], c2_w.shape[0], kernel_size=3, stride=1, padding=1),
            nn.ELU(alpha=1.0),
        ).to(device)
        self.spatial_softmax = SpatialSoftmax().to(device)
        self.cnn[0].weight.data.copy_(c0_w.to(device=device, dtype=torch.float32))
        self.cnn[0].bias.data.copy_(sd["cnns.height_map.cnn.0.bias"].to(device=device, dtype=torch.float32))
        self.cnn[2].weight.data.copy_(c2_w.to(device=device, dtype=torch.float32))
        self.cnn[2].bias.data.copy_(sd["cnns.height_map.cnn.2.bias"].to(device=device, dtype=torch.float32))

        mlp_mods: list[nn.Module] = []
        mlp_sd: dict[str, torch.Tensor] = {}
        layer_ids = sorted(
            {int(k[4:].split(".")[0]) for k in sd if k.startswith("mlp.") and k.endswith(".weight")}
        )
        for i, lid in enumerate(layer_ids):
            w = sd[f"mlp.{lid}.weight"]
            b = sd[f"mlp.{lid}.bias"]
            idx = len(mlp_mods)
            mlp_sd[f"{idx}.weight"] = w.to(device=device, dtype=torch.float32)
            mlp_sd[f"{idx}.bias"] = b.to(device=device, dtype=torch.float32)
            mlp_mods.append(nn.Linear(w.shape[1], w.shape[0], device=device))
            if i < len(layer_ids) - 1:
                mlp_mods.append(nn.ELU(alpha=1.0))
        self.mlp = nn.Sequential(*mlp_mods).to(device)
        self.mlp.load_state_dict(mlp_sd, strict=True)
        self.eval()
        for p in self.parameters():
            p.requires_grad_(False)

    def forward(self, obs_1d: torch.Tensor, height_map: torch.Tensor) -> torch.Tensor:
        feat = self.spatial_softmax(self.cnn(height_map))
        return self.mlp(torch.cat([obs_1d, feat], dim=-1))


def _load_frozen_actor(ckpt_path: str, device: str) -> tuple[nn.Module, bool]:
    """Load frozen low-level actor (auto-detecting 2D-CNN vs MLP)."""
    ckpt = torch.load(ckpt_path, map_location=device, weights_only=False)
    sd = ckpt.get("actor_state_dict") or ckpt.get("model_state_dict")
    if sd is not None and "cnns.height_map.cnn.0.weight" in sd:
        return _FrozenActorCNN(sd, device), True
    return _load_frozen_actor_mlp(ckpt_path, device), False


@dataclass(kw_only=True)
class RC2027HierarchicalCmdActionCfg(ActionTermCfg):
    """10 Hz high-level velocity command driving frozen 50 Hz 16-DOF low-level policy."""

    entity_name: str = "robot"
    low_level_ckpt: str
    low_level_obs_group: str = "low_level"
    low_level_height_group: str = "height_map"
    command_name: str = "twist"
    leg_action_cfg: ActionTermCfg
    wheel_action_cfg: ActionTermCfg
    low_level_decimation: int = 4
    vx_center: float = 0.21
    vx_half_span: float = 0.45
    vy_max: float = 0.22
    wz_max: float = 0.65
    straight_only: bool = False
    straight_p_center: bool = True

    def build(self, env: ManagerBasedRlEnv) -> RC2027HierarchicalCmdAction:
        return RC2027HierarchicalCmdAction(self, env)


class RC2027HierarchicalCmdAction(ActionTerm):
    """Wraps frozen 50 Hz 16-DOF policy + leg/wheel lowpass delayed actuators inside a 1D or 3D velocity action."""

    cfg: RC2027HierarchicalCmdActionCfg

    def __init__(self, cfg: RC2027HierarchicalCmdActionCfg, env: ManagerBasedRlEnv):
        super().__init__(cfg, env)
        self._act_dim = 1 if cfg.straight_only else 3
        self._raw_actions = torch.zeros((self.num_envs, self._act_dim), dtype=torch.float32, device=self.device)
        self._cmd_vel = torch.zeros((self.num_envs, 3), dtype=torch.float32, device=self.device)
        self._low_level_actions = torch.zeros((self.num_envs, 16), dtype=torch.float32, device=self.device)
        self._substep_counter = 0

        self._leg_action = cfg.leg_action_cfg.build(env)
        self._wheel_action = cfg.wheel_action_cfg.build(env)
        self._ll_actor, self._ll_is_cnn = _load_frozen_actor(cfg.low_level_ckpt, str(self.device))

    @property
    def action_dim(self) -> int:
        return self._act_dim

    @property
    def raw_action(self) -> torch.Tensor:
        return self._raw_actions

    @property
    def low_level_actions(self) -> torch.Tensor:
        return self._low_level_actions

    @property
    def cmd_vel(self) -> torch.Tensor:
        return self._cmd_vel

    def process_actions(self, actions: torch.Tensor) -> None:
        a = torch.clamp(torch.nan_to_num(actions, nan=0.0, posinf=1.0, neginf=-1.0), -1.0, 1.0)
        self._raw_actions[:] = a
        self._cmd_vel[:, 0] = self.cfg.vx_center + self.cfg.vx_half_span * a[:, 0]
        if self.cfg.straight_only:
            self._cmd_vel[:, 1] = 0.0
            if self.cfg.straight_p_center:
                robot = self._env.scene["robot"]
                dy = robot.data.root_link_pos_w[:, 1] - self._env.scene.env_origins[:, 1]
                q = robot.data.root_link_quat_w
                yaw = torch.atan2(
                    2.0 * (q[:, 0] * q[:, 3] + q[:, 1] * q[:, 2]),
                    1.0 - 2.0 * (q[:, 2] * q[:, 2] + q[:, 3] * q[:, 3]),
                )
                self._cmd_vel[:, 2] = torch.clamp(-1.35 * yaw - 0.85 * dy, -0.55, 0.55)
            else:
                self._cmd_vel[:, 2] = 0.0
        else:
            self._cmd_vel[:, 1] = self.cfg.vy_max * a[:, 1]
            self._cmd_vel[:, 2] = self.cfg.wz_max * a[:, 2]

        cmd_term = self._env.command_manager.get_term(self.cfg.command_name)
        if hasattr(cmd_term, "vel_command_b"):
            cmd_term.vel_command_b[:] = self._cmd_vel
        self._substep_counter = 0

    def apply_actions(self) -> None:
        if self._substep_counter % self.cfg.low_level_decimation == 0:
            if self._substep_counter > 0:
                self._env.sim.sense()
            ll_obs = self._env.observation_manager.compute_group(
                self.cfg.low_level_obs_group, update_history=False
            )
            with torch.inference_mode():
                if self._ll_is_cnn:
                    h2d = self._env.observation_manager.compute_group(
                        self.cfg.low_level_height_group, update_history=False
                    )
                    ll_act = torch.clamp(self._ll_actor(ll_obs, h2d), -10.0, 10.0)
                else:
                    ll_act = torch.clamp(self._ll_actor(ll_obs), -10.0, 10.0)
            self._low_level_actions[:] = ll_act
            self._leg_action.process_actions(ll_act[:, :12])
            self._wheel_action.process_actions(ll_act[:, 12:])

        self._leg_action.apply_actions()
        self._wheel_action.apply_actions()
        self._substep_counter += 1

    def reset(self, env_ids: torch.Tensor | Sequence[int] | None = None) -> None:
        self._raw_actions[env_ids] = 0.0
        self._cmd_vel[env_ids] = 0.0
        self._low_level_actions[env_ids] = 0.0
        self._leg_action.reset(env_ids)
        self._wheel_action.reset(env_ids)


# -- High-level observations & rewards --


def low_level_last_action(env: ManagerBasedRlEnv, action_term_name: str = "hl_cmd") -> torch.Tensor:
    """Expose 16-dim previous low-level action to the frozen low-level observation group."""
    term = env.action_manager.get_term(action_term_name)
    return term.low_level_actions


def hl_cmd_obs(env: ManagerBasedRlEnv, action_term_name: str = "hl_cmd") -> torch.Tensor:
    """Current mapped `[vx_cmd, vy_cmd, wz_cmd]` issued by the high-level planner."""
    term = env.action_manager.get_term(action_term_name)
    return term.cmd_vel


def _update_hl_stall_tracker(env: ManagerBasedRlEnv, min_gain: float = 0.05) -> tuple[torch.Tensor, torch.Tensor]:
    """Track `(dx_step, stall_steps)` at 10 Hz high-level step cadence."""
    robot = env.scene["robot"]
    x_rel = torch.nan_to_num(robot.data.root_link_pos_w[:, 0] - env.scene.env_origins[:, 0], nan=0.0)
    buf = env.episode_length_buf.to(torch.long)

    attr = "_rc2027_hl_stall_state"
    st = getattr(env, attr, None)
    if st is None or st["best_x"].shape[0] != env.num_envs:
        st = {
            "prev_x": x_rel.detach().clone(),
            "best_x": x_rel.detach().clone(),
            "dx_step": torch.zeros(env.num_envs, dtype=torch.float32, device=env.device),
            "stall_steps": torch.zeros(env.num_envs, dtype=torch.long, device=env.device),
            "last_buf": torch.full((env.num_envs,), -1, dtype=torch.long, device=env.device),
        }
        setattr(env, attr, st)

    if not torch.equal(buf, st["last_buf"]):
        reset_mask = (buf <= 1) | (buf < st["last_buf"])
        if bool(reset_mask.any()):
            st["prev_x"][reset_mask] = x_rel[reset_mask]
            st["best_x"][reset_mask] = x_rel[reset_mask]
            st["dx_step"][reset_mask] = 0.0
            st["stall_steps"][reset_mask] = 0

        active = ~reset_mask
        st["dx_step"] = torch.where(active, x_rel - st["prev_x"], torch.zeros_like(x_rel))
        st["prev_x"] = x_rel.detach().clone()

        gained = active & ((x_rel - st["best_x"]) >= float(min_gain))
        if bool(gained.any()):
            st["best_x"][gained] = x_rel[gained]
            st["stall_steps"][gained] = 0
        stalled = active & (~gained)
        if bool(stalled.any()):
            st["stall_steps"][stalled] += 1
        st["last_buf"] = buf.detach().clone()

    return st["dx_step"], st["stall_steps"]


def hl_nav_state(
    env: ManagerBasedRlEnv,
    noisy: bool = True,
    dy_noise: float = 0.03,
    yaw_noise: float = 0.05,
) -> torch.Tensor:
    """5-dim corridor localization + stall state `[dx_norm, dy, sin(yaw), cos(yaw)-1, stall_frac]`."""
    robot = env.scene["robot"]
    pos_rel = robot.data.root_link_pos_w - env.scene.env_origins
    dx_norm = torch.clamp(pos_rel[:, 0] / 6.0, -0.25, 1.5)
    dy = pos_rel[:, 1]
    q = robot.data.root_link_quat_w
    yaw = torch.atan2(2.0 * (q[:, 0] * q[:, 3] + q[:, 1] * q[:, 2]), 1.0 - 2.0 * (q[:, 2] ** 2 + q[:, 3] ** 2))

    if noisy:
        actor_group = env.cfg.observations.get("actor", None)
        if actor_group is not None and getattr(actor_group, "enable_corruption", False):
            dy = dy + (torch.rand_like(dy) * 2.0 - 1.0) * dy_noise
            yaw = yaw + (torch.rand_like(yaw) * 2.0 - 1.0) * yaw_noise

    _, stall_steps = _update_hl_stall_tracker(env)
    stall_frac = torch.clamp(stall_steps.float() / 20.0, 0.0, 1.5)
    return torch.nan_to_num(
        torch.stack((dx_norm, dy.clamp(-1.0, 1.0), torch.sin(yaw), torch.cos(yaw) - 1.0, stall_frac), dim=-1),
        nan=0.0,
    )


def rc2027_plan_progress_reward(env: ManagerBasedRlEnv) -> torch.Tensor:
    """Reward forward progress per 10 Hz step; capped on stepstones so sprinting > 0.36 m/s earns no extra progress."""
    dx_step, _ = _update_hl_stall_tracker(env)
    prog = torch.clamp(dx_step / 0.05, min=-0.5, max=1.4)
    reward_gate, _ = compute_strict_support_mask(env)
    coords = _env_patch_coords(env)
    cache: _RC2027StrictCache = coords["cache"]  # type: ignore[assignment]
    col: torch.Tensor = coords["col"]  # type: ignore[assignment]
    x_rel: torch.Tensor = coords["rel_pos"][:, 0]  # type: ignore[index]

    in_stones = (col == cache.col_stepstones) & (x_rel >= 0.85)
    prog = torch.where(in_stones, torch.clamp(prog, max=0.72), prog)

    mult = torch.ones_like(prog)
    mult = torch.where(col == cache.col_stepstones, torch.full_like(mult, 1.8), mult)
    mult = torch.where(col == cache.col_tires, torch.full_like(mult, 1.3), mult)
    mult = torch.where(col == cache.col_gantry, torch.full_like(mult, 1.5), mult)
    return torch.nan_to_num(prog * reward_gate * mult, nan=0.0, posinf=2.8, neginf=-1.0)


def rc2027_plan_stepstone_pacing_reward(env: ManagerBasedRlEnv) -> torch.Tensor:
    """Reward controlled 0.18..0.34 m/s pacing on stepstones and strongly penalize rushing > 0.38 m/s."""
    robot = env.scene["robot"]
    coords = _env_patch_coords(env)
    cache: _RC2027StrictCache = coords["cache"]  # type: ignore[assignment]
    col: torch.Tensor = coords["col"]  # type: ignore[assignment]
    x_rel: torch.Tensor = coords["rel_pos"][:, 0]  # type: ignore[index]

    in_stones = ((col == cache.col_stepstones) & (x_rel >= 0.85)).float()
    vx = torch.nan_to_num(robot.data.root_link_lin_vel_b[:, 0], nan=0.0)
    cmd_vx = env.action_manager.get_term("hl_cmd").cmd_vel[:, 0]

    pace_ok = 0.5 * torch.exp(-torch.square((vx - 0.26) / 0.11)) + 0.5 * torch.exp(-torch.square((cmd_vx - 0.26) / 0.10))
    overspeed = torch.clamp(vx - 0.38, min=0.0, max=0.6) + 1.5 * torch.clamp(cmd_vx - 0.38, min=0.0, max=0.6)
    reward_gate, _ = compute_strict_support_mask(env)
    return torch.nan_to_num(in_stones * (1.8 * pace_ok * reward_gate - 2.6 * overspeed), nan=0.0)


def rc2027_plan_unstick_penalty(env: ManagerBasedRlEnv, stall_thresh: int = 12) -> torch.Tensor:
    """Penalize blindly commanding forward vx > 0.15 when stalled >= 1.2s (encourages reverse/turn recovery)."""
    _, stall_steps = _update_hl_stall_tracker(env)
    cmd = env.action_manager.get_term("hl_cmd").cmd_vel
    stalled = (stall_steps >= int(stall_thresh)).float()
    blind_fwd = torch.clamp((cmd[:, 0] - 0.12) / 0.45, min=0.0, max=1.2)
    return stalled * blind_fwd


def rc2027_plan_corridor_alignment_reward(env: ManagerBasedRlEnv) -> torch.Tensor:
    """Dense reward for staying centered and yaw-aligned inside the 2m corridor (crucial for bridge/gantry)."""
    robot = env.scene["robot"]
    dy = robot.data.root_link_pos_w[:, 1] - env.scene.env_origins[:, 1]
    q = robot.data.root_link_quat_w
    yaw = torch.atan2(2.0 * (q[:, 0] * q[:, 3] + q[:, 1] * q[:, 2]), 1.0 - 2.0 * (q[:, 2] ** 2 + q[:, 3] ** 2))
    align = torch.exp(-torch.square(dy / 0.18)) * torch.exp(-torch.square(yaw / 0.25))
    reward_gate, _ = compute_strict_support_mask(env)
    return torch.nan_to_num(align * reward_gate, nan=0.0)


def height_map_2d(
    env: ManagerBasedRlEnv,
    sensor_name: str = "height_scanner",
    rows: int = 21,
    cols: int = 13,
    noisy: bool = True,
    noise_std: float = 0.02,
    dropout_prob: float = 0.05,
) -> torch.Tensor:
    """Reshape 273-ray height_scan into `(N, 1, 21, 13)` 2D elevation image for SpatialSoftmaxCNN."""
    from .rewards import safe_height_scan
    from .stepstone import noisy_height_scan

    if noisy:
        flat = noisy_height_scan(env, sensor_name=sensor_name, noise_std=noise_std, dropout_prob=dropout_prob)
    else:
        flat = safe_height_scan(env, sensor_name=sensor_name)
    flat = torch.clamp(torch.nan_to_num(flat, nan=0.0, posinf=1.0, neginf=-1.0), -1.0, 1.0)
    return flat.view(env.num_envs, 1, rows, cols)
