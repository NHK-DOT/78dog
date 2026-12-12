"""Closed-loop evaluation with the same CAD robot and stations as the PPO reference."""
from pathlib import Path
import sys

import torch

from run_rc2027_moe import main

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "xylsdog"))
from agents.dog78 import Dog78Task, SPEC, read_checkpoint
from agents.supermimic import SuperMimicConfig, append_history, make_actor


class SuperMimicActor:
    """Evaluate 78dog SuperMimic on the CAD model at 50 Hz."""

    def __init__(self, path):
        data = read_checkpoint(path)
        self.actor = make_actor(SPEC, SuperMimicConfig(**data["config"]), Dog78Task.observation_term_dims)
        self.actor.load_state_dict(data["actor"], strict=True)
        self.actor.eval()
        self.history = None

    def __call__(self, obs):
        frame, scan = obs.split((SPEC.observation_dim, SPEC.heightmap_dim), -1)
        if self.history is None:
            self.history = frame[:, None].repeat(1, SPEC.history_length, 1)
        else:
            self.history = append_history(self.history, frame)
        return self.actor(self.history, scan, torch.ones_like(frame[:, :1]))


if __name__ == "__main__":
    main(SuperMimicActor)
