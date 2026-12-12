"""Exact 48 V 4-quadrant motor torque-speed limit actuators for 78dog (xylsdog).

Implements vectorized GPU PyTorch equivalents of ``xylsdog/script/motor_limits.py``:
- 12 leg joints : Unitree IM6014 (N6014B-12.6 @ 48 V)
  * URDF peak effort = 34.4 N*m (braking peak), driving peak = 31.7 N*m
  * 48 V no-load speed = 43.36 rad/s (FOC curve tapers from 31.7 N*m @ ~25.24 rad/s to 0 @ 43.36 rad/s)
- 4 wheel joints: DM-H55 (@ 48 V)
  * URDF peak effort = 9.0 N*m (up to 758 rpm = 79.38 rad/s; continuous 3.5 N*m @ 1038 rpm)
  * 48 V no-load speed = 124.09291 rad/s (1185 rpm)
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import TYPE_CHECKING

import mujoco
import mujoco_warp as mjwarp
import numpy as np
import torch

from mjlab.actuator.pd_actuator import IdealPdActuator, IdealPdActuatorCfg

if TYPE_CHECKING:
    from mjlab.entity import Entity

# ---------------------------------------------------------------------------
# Exact constants from xylsdog/script/motor_limits.py (48 V bus)
# ---------------------------------------------------------------------------
IM6014_BRAKE_PEAK = 34.4
IM6014_DRIVE_PEAK = 31.7
BUS_VOLTAGE = 48.0
IM6014_REFERENCE_VOLTAGE = 60.0
IM6014_REFERENCE_SPEED = 54.2
IM6014_NO_LOAD_SPEED = IM6014_REFERENCE_SPEED * BUS_VOLTAGE / IM6014_REFERENCE_VOLTAGE  # 43.36 rad/s

_FOC_TORQUE = np.array(
    [2.61, 2.50, 2.25, 2.00, 1.75, 1.50, 1.25, 1.00, 0.75, 0.50, 0.25, 0.0],
    dtype=np.float32,
)
_FOC_RPM = np.array(
    [4400, 4501, 4722, 4950, 5179, 5416, 5645, 5865, 6077, 6280, 6458, 6620],
    dtype=np.float32,
)
IM6014_DRIVE_TORQUE_NP = (IM6014_DRIVE_PEAK * _FOC_TORQUE / _FOC_TORQUE[0]).astype(np.float32)
IM6014_DRIVE_SPEED_NP = (
    IM6014_REFERENCE_SPEED * _FOC_RPM / _FOC_RPM[-1] - (IM6014_REFERENCE_SPEED - IM6014_NO_LOAD_SPEED)
).astype(np.float32)

H55_PEAK = 9.0
H55_NO_LOAD_SPEED = 124.09291
H55_SPEED_NP = (
    np.array([758, 791, 824, 879, 929, 976, 1018, 1038, 1094, 1130, 1155, 1185], dtype=np.float32)
    * (math.pi / 30.0)
).astype(np.float32)
H55_TORQUE_NP = np.array([H55_PEAK, 8.5, 8.0, 7.0, 6.0, 5.0, 4.0, 3.5, 2.0, 1.0, 0.3, 0.0], dtype=np.float32)


def _interp1d_clamped(x: torch.Tensor, xp: torch.Tensor, yp: torch.Tensor) -> torch.Tensor:
    """Fast GPU piecewise-linear interpolation matching ``np.interp(x, xp, yp)``."""
    idx_hi = torch.bucketize(x, xp).clamp(min=1, max=xp.numel() - 1)
    idx_lo = idx_hi - 1
    x0 = xp[idx_lo]
    x1 = xp[idx_hi]
    y0 = yp[idx_lo]
    y1 = yp[idx_hi]
    t = ((x - x0) / (x1 - x0).clamp(min=1e-6)).clamp(0.0, 1.0)
    return y0 + t * (y1 - y0)


class _Tabulated48VActuator(IdealPdActuator):
    """IdealPdActuator with 4-quadrant speed-dependent drive/brake torque curve."""

    def __init__(
        self,
        cfg: "Tabulated48VActuatorCfg",
        entity: "Entity",
        target_ids: list[int],
        target_names: list[str],
    ) -> None:
        super().__init__(cfg, entity, target_ids, target_names)
        self._speed_pts: torch.Tensor | None = None
        self._torque_pts: torch.Tensor | None = None
        self._brake_peak: float = float(cfg.brake_peak)
        self._last_vel: torch.Tensor | None = None

    def initialize(
        self,
        mj_model: mujoco.MjModel,
        model: mjwarp.Model,
        data: mjwarp.Data,
        device: str,
    ) -> None:
        super().initialize(mj_model, model, data, device)
        self._speed_pts = torch.tensor(self.cfg.speed_table, dtype=torch.float32, device=device)
        self._torque_pts = torch.tensor(self.cfg.torque_table, dtype=torch.float32, device=device)

    def compute(self, cmd):
        self._last_vel = cmd.vel
        return super().compute(cmd)

    def _clip_effort(self, effort: torch.Tensor) -> torch.Tensor:
        assert self.force_limit is not None
        if self._speed_pts is None or self._torque_pts is None or self._last_vel is None:
            return torch.clamp(effort, -self.force_limit, self.force_limit)

        vel = self._last_vel
        drive_lim = _interp1d_clamped(vel.abs(), self._speed_pts, self._torque_pts)
        # Braking quadrant (effort * vel < 0) gets full brake_peak; driving/rest gets FOC drive curve.
        dyn_lim = torch.where(
            (effort * vel) < 0.0,
            torch.full_like(drive_lim, self._brake_peak),
            drive_lim,
        )
        lim = torch.minimum(dyn_lim, self.force_limit)
        return torch.clamp(effort, -lim, lim)


@dataclass(kw_only=True)
class Tabulated48VActuatorCfg(IdealPdActuatorCfg):
    """Configuration for 48 V tabulated 4-quadrant motor actuator."""

    brake_peak: float
    speed_table: tuple[float, ...]
    torque_table: tuple[float, ...]

    def build(
        self, entity: "Entity", target_ids: list[int], target_names: list[str]
    ) -> _Tabulated48VActuator:
        return _Tabulated48VActuator(self, entity, target_ids, target_names)


def make_im6014_leg_actuator_cfg(
    target_names_expr: tuple[str, ...],
    stiffness: float,
    damping: float,
    armature: float = 0.015,
    frictionloss: float = 0.05,
    viscous_damping: float = 0.05,
) -> Tabulated48VActuatorCfg:
    """Build 48 V Unitree IM6014 leg actuator config (31.7 Nm drive / 34.4 Nm brake, 43.36 rad/s max)."""
    return Tabulated48VActuatorCfg(
        target_names_expr=target_names_expr,
        stiffness=stiffness,
        damping=damping,
        effort_limit=IM6014_BRAKE_PEAK,
        brake_peak=IM6014_BRAKE_PEAK,
        speed_table=tuple(float(x) for x in IM6014_DRIVE_SPEED_NP),
        torque_table=tuple(float(x) for x in IM6014_DRIVE_TORQUE_NP),
        armature=armature,
        frictionloss=frictionloss,
        viscous_damping=viscous_damping,
    )


def make_dm_h55_wheel_actuator_cfg(
    target_names_expr: tuple[str, ...],
    damping: float,
    armature: float = 0.005,
    frictionloss: float = 0.01,
    viscous_damping: float = 0.01,
) -> Tabulated48VActuatorCfg:
    """Build 48 V DM-H55 wheel hub actuator config (9.0 Nm peak, 124.09291 rad/s max)."""
    return Tabulated48VActuatorCfg(
        target_names_expr=target_names_expr,
        stiffness=0.0,
        damping=damping,
        effort_limit=H55_PEAK,
        brake_peak=H55_PEAK,
        speed_table=tuple(float(x) for x in H55_SPEED_NP),
        torque_table=tuple(float(x) for x in H55_TORQUE_NP),
        armature=armature,
        frictionloss=frictionloss,
        viscous_damping=viscous_damping,
    )
