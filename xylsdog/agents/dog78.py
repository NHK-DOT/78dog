"""SuperMimic dynamics, observations and objective for the 48 V, 16-axis 78dog."""
import math
from dataclasses import asdict, dataclass, replace

import torch
from torch.nn import functional as F

from .supermimic import AlgorithmSpec, SuperMimicRunner, TaskState, WorldModel
from .supermimic.buffer import Window

# Physical = scaled omega, projected gravity, relative leg q, scaled leg and
# wheel speeds, body velocity (SI), base height, scans, four contacts, self hit.
CORE, CONTINUOUS, PHYSICAL = 38, 332, 337
SPEC = AlgorithmSpec(
    state_dim=PHYSICAL, delta_dim=PHYSICAL, action_dim=16, observation_dim=53,
    privileged_dim=PHYSICAL + 64 + 3 + 2, context_dim=2, memory_dim=64, command_dim=3,
    semantic_id="78dog_32.760kg_48v_50hz_delay4_scan273_21_roll_v2",
    heightmap_dim=294, history_length=10, model_id="supermimic_78dog_proof_v1",
)


GUIDED_SPEC = replace(SPEC, context_dim=15, privileged_dim=SPEC.privileged_dim + 13,
                      model_id="supermimic_78dog_guided_v1")


class Dog78Task:
    spec = SPEC
    observation_term_dims = (3, 3, 3, 12, 12, 4, 16)
    model_input_dim = PHYSICAL + 16
    dt = 0.02

    def __init__(self, device):
        self.replay_feature_indices = torch.tensor([5, 36, 336], device=device)
        self.wheel_side = torch.tensor([-1., 1., -1., 1.], device=device)
        self.alpha = torch.tensor([1 - math.exp(-2 * math.pi * hz * self.dt)
                                   for hz in [5] * 12 + [15] * 4], device=device)
        self.noise = torch.tensor([.05] * 6 + [0.] * 3 + [.01] * 12 +
                                  [.075] * 12 + [.05] * 4 + [0.] * 16, device=device)

    def observe(self, state, noisy=False):
        p = state.physical
        frame = torch.cat((p[..., :6], state.command, p[..., 6:34], state.memory[..., :16]), -1)
        if noisy:
            frame = frame + (2 * torch.rand_like(frame) - 1) * self.noise
        return frame

    def actor_heightmap(self, state):
        return state.physical[..., CORE:CONTINUOUS]

    def actor_mask(self, state):
        return torch.ones_like(state.command[..., :1])

    def body_linear_velocity(self, state):
        return state.physical[..., 34:37]

    def privileged(self, state):
        return state.data

    def privileged_from_heightmap(self, state, heightmap):
        return state.data  # Already contains this scan.

    def filtered_action(self, state, action):
        # Newest first. The two taps are the delayed raw values at t and t-1.
        queue = torch.cat((action, state.memory), -1).unflatten(-1, (5, 16))
        delays = state.context[..., :2].long()
        index = torch.cat((delays[..., :1].expand_as(action[..., :12]),
                           delays[..., 1:].expand_as(action[..., 12:])), -1).unsqueeze(-2)
        now = queue.gather(-2, index).squeeze(-2)
        previous = queue.gather(-2, index + 1).squeeze(-2)
        return self.alpha * now + (1 - self.alpha) * previous

    def model_input_from_heightmap(self, state, action, heightmap):
        p = state.physical
        return torch.cat((p[..., :CORE], heightmap, p[..., CONTINUOUS:],
                          self.filtered_action(state, action)), -1)

    def model_input(self, state, action):
        return self.model_input_from_heightmap(state, action, self.actor_heightmap(state))

    def supervised_model_input(self, state, action, recorded_current):
        return self.model_input(state, action)

    def model_target(self, state, target):
        return target.physical - state.physical

    def model_error(self, current, predicted, target, recorded_current):
        return predicted.physical - target.physical

    def integrate(self, state, action, delta):
        y = state.physical[..., :CONTINUOUS] + delta[..., :CONTINUOUS]
        return torch.cat((y[..., :3], F.normalize(y[..., 3:6], dim=-1), y[..., 6:CORE],
                          y[..., CORE:311].clamp(-1, 1), y[..., 311:].clamp(-.35, 1),
                          delta[..., CONTINUOUS:].sigmoid()), -1)

    def advance(self, state, action, physical):
        memory = torch.cat((action, state.memory[..., :48]), -1)
        return TaskState(physical, memory, state.command, state.context)

    def soft_termination(self, state):
        p = state.physical
        tilt = torch.sigmoid((p[..., 5] + math.cos(math.radians(65))) * 25)
        low = torch.sigmoid((.105 - p[..., 37]) * 100)
        return 1 - (1 - tilt) * (1 - low)

    def reward(self, state, action, following, failure):
        p = following.physical
        v = self.body_linear_velocity(following)
        track = torch.exp(-4 * (v[..., :2] - state.command[..., :2]).square().sum(-1))
        turn = torch.exp(-2 * (4 * p[..., 2] - state.command[..., 2]).square())
        tilt = p[..., 3:5].square().sum(-1)
        smooth = (action - state.memory[..., :16]).square().mean(-1)
        # A low beam is a clearance constraint, not a pre-recorded motion.
        ceiling = p[..., 311:CONTINUOUS].amin(-1)
        clearance = F.relu(.14 - ceiling).square()
        # Wheel surface velocity from the mainline wheel_roll_tracking geometry.
        # Include delayed setpoint error so the model cannot reward reversed drive
        # solely by predicting spurious positive body velocity.
        reference = state.command[..., :1] + .2813 * self.wheel_side * state.command[..., 2:3]
        wheel_speed = p[..., 30:34] * (.0704 / .05)
        setpoint = self.filtered_action(state, action)[..., 12:] * (.0704 * 10)
        rolling = (wheel_speed - reference).square().mean(-1)
        drive = (setpoint - reference).square().mean(-1)
        level = (state.physical[..., CORE:311].std(-1) < .035) & (ceiling > .4)
        # Allow larger deviations over obstacles and under low beams.
        flat_cost = 8 * drive + 2 * rolling + 1.5 * action[..., :12].square().mean(-1)
        return (2 * track + .5 * turn + .2 * p[..., -5:-1].mean(-1)
                - torch.where(level, flat_cost, .1 * flat_cost)
                - 2 * tilt - .2 * v[..., 2].square() - .08 * smooth
                - .01 * action.square().mean(-1) - 3 * p[..., -1]
                - 8 * clearance - 5 * failure)

    def replay_selection_from_features(self, features, valid):
        gravity_z, vz, hit = features[:, 1:].unbind(-1)
        score = ((1 + gravity_z + .2 * vz.abs() + 2 * hit) * valid).amax(-1)
        return score, score > .15


class ContactModel(WorldModel):
    """Regress continuous deltas and classify contact events on the same rollout."""

    @torch.no_grad()
    def update_stats(self, state, action, target, mask=None):
        super().update_stats(state, action, target, mask)
        # The last five outputs are logits, even in batches with zero collisions.
        self.output_norm.mean[CONTINUOUS:].zero_()
        self.output_norm.var[CONTINUOUS:].fill_(1.)

    def supervised_loss(self, current, predicted, target, recorded_current, delta, scale):
        error = self.task.model_error(current, predicted, target, recorded_current)
        norm = error[..., :CONTINUOUS] / scale[:CONTINUOUS].clamp_min(.005)
        events = F.binary_cross_entropy_with_logits(
            delta[..., CONTINUOUS:], target.physical[..., CONTINUOUS:], reduction="none")
        return (norm[..., :CORE].square().mean(-1) + .25 * norm[..., CORE:].square().mean(-1)
                + .25 * events[..., :4].mean(-1) + events[..., 4])


@dataclass
class CourseBatch:
    dynamics: Window
    state: TaskState
    action: torch.Tensor
    reward: torch.Tensor
    done: torch.Tensor

    @property
    def valid(self):
        return self.dynamics.valid


class CourseModel(ContactModel):
    """Predict MjLab's step reward and finite-episode continuation from real transitions."""

    def __init__(self, task, hidden):
        super().__init__(task, hidden)
        # Physics sees the delayed action. Penalties also depend on the current command
        # and raw action change, which are not recoverable from that delayed action.
        width = task.model_input_dim + self.spec.command_dim + self.spec.action_dim
        self.outcome = torch.nn.Sequential(torch.nn.Linear(width, 128), torch.nn.SiLU(),
                                           torch.nn.Linear(128, 64), torch.nn.SiLU(),
                                           torch.nn.Linear(64, 2))
        # A 50% initial hazard would eliminate nearly the entire imagined horizon.
        torch.nn.init.constant_(self.outcome[-1].bias[1:], -6.)

    def outcome_logits(self, state, action, inputs):
        change = action - state.memory[..., :self.spec.action_dim]
        x = torch.cat((self.input_norm(inputs), state.command, change), -1)
        return self.outcome(x.clamp(-5., 5.)).unbind(-1)

    def predict_outcome(self, state, action, inputs, predicted):
        reward, logit = self.outcome_logits(state, action, inputs)
        # Retain the known tilt/height limits even for unseen falls.
        stop = torch.maximum(logit.sigmoid(), self.task.soft_termination(predicted))
        return reward, stop

    def loss(self, batch):
        physical = super().loss(batch.dynamics)
        inputs = self.task.model_input(batch.state, batch.action)
        reward, logit = self.outcome_logits(batch.state, batch.action, inputs)
        # Uniform single steps include the terminal transition. Never train dynamics
        # against the post-reset observation or overweight the failure archive.
        return (physical + F.mse_loss(reward, batch.reward)
                + F.binary_cross_entropy_with_logits(logit, batch.done.float()))


def read_checkpoint(path):
    data = torch.load(path, map_location="cpu", weights_only=True)
    if (not isinstance(data, dict) or data.get("course") not in ("flat", "rc2027")
            or not any(data.get("format") == s.model_id and data.get("spec") == asdict(s)
                       for s in (SPEC, GUIDED_SPEC))):
        raise ValueError("Expected a 78dog SuperMimic checkpoint. PPO and S-Dog are incompatible.")
    return data


class Dog78Runner(SuperMimicRunner):
    def __init__(self, env, config, **kwargs):
        self.strict_rewards = getattr(env, "strict_rewards", False)
        super().__init__(env, config, **kwargs)
        self.learner.actor_frozen_until = config.warmup_iterations + config.critic_warmup_iterations

    def _checkpoint_state(self):
        return {**super()._checkpoint_state(), "course": self.env.course,
                "strict_rewards": self.strict_rewards,
                "lr_multiplier": self.learner.lr_multiplier, "ramp_start": self.learner.ramp_start}

    def load(self, path, *, continue_run=True):
        data = read_checkpoint(path)
        if self.current is not None:
            raise RuntimeError("Load before starting the collector")
        if continue_run and (data["spec"] != asdict(self.spec) or self.env.course != data["course"]
                             or data["config"] != asdict(self.config)
                             or self.strict_rewards != data.get("strict_rewards", False)):
            raise ValueError("Resume requires identical course and recipe. Use --init-actor for transfer.")
        self.actor.load_state_dict(data["actor"], strict=True)
        if continue_run:
            self.model.load_state_dict(data["world_model"], strict=True)
            self.critic.load_state_dict(data["critic"], strict=True)
            self.learner.load_state_dict(data["learner"])
            self.learner.lr_multiplier = data["lr_multiplier"]
            self.learner.ramp_start = data["ramp_start"]
            self.iteration, self.real_steps = data["iteration"], data["real_steps"]
            self.imagined_steps = data["imagined_steps"]
            self._remember_safe_policy()

    def _make_world_model(self):
        model = CourseModel if self.strict_rewards else ContactModel
        return model(self.task, self.config.wm_hidden)

    def _model_batch(self, *, device_indices=False):
        window = super()._model_batch(device_indices=device_indices)
        if not self.strict_rewards:
            return window
        replay = self.replay
        rows, slots = replay.sample_window_indices(self.config.wm_batch, 0, device_indices=device_indices)
        idx = (slots, rows)
        return CourseBatch(window, replay.states.index(idx), replay.actions[idx],
                           replay.rewards[idx], replay.done[idx])

    def _collection_step_metrics(self):
        metrics = {"dog78/self_contact_fraction": self.env.contact_fraction,
                   "dog78/goal_fraction": self.env.goal_fraction}
        if self.strict_rewards:
            # Report prediction errors on the freshly collected step before fitting it.
            slot = (self.replay.clock - 1) % self.replay.capacity
            state = self.replay.states.index(slot)
            action = self.replay.actions[slot]
            reward, logit = self.model.outcome_logits(state, action, self.task.model_input(state, action))
            metrics["dog78/reward_mae"] = (reward - self.replay.rewards[slot]).abs().mean()
            metrics["dog78/end_brier"] = (logit.sigmoid() - self.replay.done[slot].float()).square().mean()
        return metrics
