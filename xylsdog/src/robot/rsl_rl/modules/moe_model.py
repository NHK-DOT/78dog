"""RoboGauge-style 8-Expert Mixture-of-Experts (MoE) Actor-Critic model for rsl_rl."""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F
from rsl_rl.models import MLPModel
from tensordict import TensorDict


class MoEEncoder(nn.Module):
    """Parallel 8-expert MoE encoder matching RoboGauge's ``StudentMoEEncoder``.

    Architecture:
        - ``gating_network``: ``obs -> 512 -> 256 -> num_experts -> Softmax``
        - ``experts_backbone``: ``obs -> 512 -> 256`` (shared trunk)
        - ``experts_hidden``: ``256 -> num_experts * 256`` (per-expert hidden)
        - ``experts_out``: grouped ``Conv1d(num_experts * 256, num_experts * latent_dim, k=1, groups=num_experts)``
        - weighted sum over experts + ``L2Norm`` -> ``(B, latent_dim)``
    """

    def __init__(self, obs_dim: int, num_experts: int = 8, latent_dim: int = 32) -> None:
        super().__init__()
        self.obs_dim = obs_dim
        self.expert_num = num_experts
        self.latent_dim = latent_dim

        self.experts_backbone = nn.Sequential(
            nn.Linear(obs_dim, 512),
            nn.ELU(),
            nn.Linear(512, 256),
            nn.ELU(),
        )
        self.experts_hidden = nn.Sequential(
            nn.Linear(256, num_experts * 256),
            nn.ELU(),
        )
        self.experts_out = nn.Conv1d(
            in_channels=num_experts * 256,
            out_channels=num_experts * latent_dim,
            kernel_size=1,
            groups=num_experts,
        )
        self.gating_network = nn.Sequential(
            nn.Linear(obs_dim, 512),
            nn.ELU(),
            nn.Linear(512, 256),
            nn.ELU(),
            nn.Linear(256, num_experts),
            nn.Softmax(dim=-1),
        )
        self.last_weights: torch.Tensor | None = None

    def forward(self, obs: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        weights = self.gating_network(obs)  # (B, E)
        self.last_weights = weights
        shared = self.experts_backbone(obs)  # (B, 256)
        hidden = self.experts_hidden(shared).unsqueeze(-1)  # (B, E*256, 1)
        expert_latent = self.experts_out(hidden).reshape(-1, self.expert_num, self.latent_dim)  # (B, E, L)
        latent = torch.sum(weights.unsqueeze(-1) * expert_latent, dim=1)  # (B, L)
        latent = F.normalize(latent, p=2, dim=-1)
        return latent, weights


class RoboGaugeMoEModel(MLPModel):
    """rsl_rl ``MLPModel`` augmented with a RoboGauge 8-expert ``MoEEncoder``.

    Concatenates ``[moe_latent (32), obs]`` before the downstream MLP head
    (e.g. ``512 -> 256 -> 128 -> out_dim``).
    """

    def __init__(
        self,
        obs: TensorDict,
        obs_groups: dict[str, list[str]],
        obs_set: str,
        output_dim: int,
        hidden_dims: tuple[int, ...] | list[int] = (512, 256, 128),
        activation: str = "elu",
        obs_normalization: bool = False,
        distribution_cfg: dict | None = None,
        num_experts: int = 8,
        latent_dim: int = 32,
    ) -> None:
        self.expert_num = int(num_experts)
        self.latent_dim = int(latent_dim)
        super().__init__(
            obs=obs,
            obs_groups=obs_groups,
            obs_set=obs_set,
            output_dim=output_dim,
            hidden_dims=hidden_dims,
            activation=activation,
            obs_normalization=obs_normalization,
            distribution_cfg=distribution_cfg,
        )
        self.moe_encoder = MoEEncoder(
            obs_dim=self.obs_dim,
            num_experts=self.expert_num,
            latent_dim=self.latent_dim,
        )

    def _get_latent_dim(self) -> int:
        return self.obs_dim + self.latent_dim

    def get_latent(
        self,
        obs: TensorDict,
        masks: torch.Tensor | None = None,
        hidden_state=None,
    ) -> torch.Tensor:
        x = super().get_latent(obs, masks, hidden_state)
        moe_latent, _ = self.moe_encoder(x)
        return torch.cat([moe_latent, x], dim=-1)
