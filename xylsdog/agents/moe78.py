"""Inference network shared by CAD replay and on-policy teacher labelling."""
# Copyright (c) 2026 WUSI321. MIT license, see ../LICENSE.
import torch
from torch import nn

class ExpertEncoder(nn.Module):
    """Inference form of xylsdog's MIT-licensed MoEEncoder."""

    def __init__(self):
        super().__init__()
        self.experts_backbone = nn.Sequential(nn.Linear(347, 512), nn.ELU(), nn.Linear(512, 256), nn.ELU())
        self.experts_hidden = nn.Sequential(nn.Linear(256, 8 * 256), nn.ELU())
        self.experts_out = nn.Conv1d(8 * 256, 8 * 32, 1, groups=8)
        self.gating_network = nn.Sequential(
            nn.Linear(347, 512), nn.ELU(), nn.Linear(512, 256), nn.ELU(), nn.Linear(256, 8), nn.Softmax(dim=-1)
        )

    def forward(self, obs):
        weights = self.gating_network(obs)
        hidden = self.experts_hidden(self.experts_backbone(obs))
        latents = self.experts_out(hidden.unsqueeze(-1)).reshape(-1, 8, 32)
        return nn.functional.normalize((weights.unsqueeze(-1) * latents).sum(dim=1), dim=-1)


class StrictActor(nn.Module):
    def __init__(self, checkpoint):
        super().__init__()
        self.moe_encoder = ExpertEncoder()
        self.mlp = nn.Sequential(
            nn.Linear(379, 512), nn.ELU(), nn.Linear(512, 256), nn.ELU(),
            nn.Linear(256, 128), nn.ELU(), nn.Linear(128, 16),
        )
        if checkpoint is None:  # Fully populated by the enclosing residual checkpoint.
            return
        weights = torch.load(checkpoint, map_location="cpu", weights_only=True)["actor_state_dict"]
        # Deterministic Gaussian mean uses the MLP output and no learned standard deviation.
        self.load_state_dict({k: v for k, v in weights.items() if k != "distribution.log_std_param"})
        self.eval()

    def forward(self, obs):
        return self.mlp(torch.cat((self.moe_encoder(obs), obs), dim=-1))
