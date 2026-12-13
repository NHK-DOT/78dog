"""SuperMimic with privileged course state and a frozen MoE labelling real states."""
import hashlib

import torch
from torch.nn import functional as F

from .dog78 import Dog78Runner, Dog78Task, GUIDED_SPEC, read_checkpoint
from .moe78 import StrictActor
from .supermimic import TaskState
from .supermimic.policy import ProofTeacherActor, make_actor


class ResidualActor(ProofTeacherActor):
    """A self-contained MoE prior plus a bounded, history-dependent SuperMimic correction."""
    def __init__(self, task, config, prior=None):
        super().__init__(task.spec, config, task.observation_term_dims)
        self.prior = StrictActor(prior).requires_grad_(False)
        torch.nn.init.zeros_(self.actor.network[-1].weight)

    def policy_parameters(self):
        return (p for p in self.parameters() if p.requires_grad)

    def forward(self, history, heightmap, mask):
        current = history.reshape(-1, self.history_length, self.observation_dim)[:, -1]
        base = self.prior(torch.cat((current, heightmap * mask), -1))
        correction = super().forward(history, heightmap, mask)
        return base + .06 * correction.tanh()


def load_actor(data, task, config):
    if data.get("residual"):
        actor = ResidualActor(task, config)
    else:
        actor = make_actor(task.spec, config, task.observation_term_dims)
    actor.load_state_dict(data["actor"], strict=True)
    return actor


class GuidedTask(Dog78Task):
    spec = GUIDED_SPEC
    model_input_dim = Dog78Task.model_input_dim + 13

    # Delays, course x/y, yaw, best x, idle anchor, idle seconds, time left,
    # five track indicators and terrain level. Never passed to either actor.
    def _context(self, delay, x, y, yaw, remaining, terrain, previous):
        if previous is None:
            best, anchor, idle = x, x, torch.zeros_like(x)
        else:
            best = torch.maximum(previous[..., 5], x)
            gained = x >= previous[..., 6] + .05
            anchor = torch.where(gained, x, previous[..., 6])
            idle = torch.where(gained, 0., previous[..., 7] + self.dt)
        progress = torch.stack((x, y, yaw, best, anchor, idle, remaining), -1)
        return torch.cat((delay, progress, terrain), -1)

    def measured_context(self, sim, course, delay, previous):
        data = sim.scene["robot"].data
        position = data.root_link_pos_w - sim.scene.env_origins
        w, i, j, k = data.root_link_quat_w.unbind(-1)
        yaw = torch.atan2(2 * (w * k + i * j), 1 - 2 * (j.square() + k.square()))
        terrain = delay.new_zeros((len(delay), 6))
        if course == "rc2027" and sim.cfg.scene.terrain.terrain_generator is not None:
            t = sim.scene.terrain
            terrain[:, :5].scatter_(1, t.terrain_types.long()[:, None], 1.)
            terrain[:, 5] = t.terrain_levels
        remaining = (sim.max_episode_length - sim.episode_length_buf).float() * self.dt
        return self._context(delay, position[:, 0], position[:, 1], yaw, remaining, terrain,
                             previous.context if previous is not None else None)

    def model_input_from_heightmap(self, state, action, heightmap):
        inputs = super().model_input_from_heightmap(state, action, heightmap)
        return torch.cat((inputs, state.context[..., 2:]), -1)

    def advance(self, state, action, physical):
        c = state.context
        # Integrate the model's body velocity in the course frame. Real steps
        # always use the measured pose, so drift cannot cross a replay boundary.
        yaw = c[..., 4] + 4 * self.dt * physical[..., 2]
        vx, vy = physical[..., 34], physical[..., 35]
        x = c[..., 2] + self.dt * (vx * yaw.cos() - vy * yaw.sin())
        y = c[..., 3] + self.dt * (vx * yaw.sin() + vy * yaw.cos())
        context = self._context(c[..., :2], x, y, yaw, (c[..., 8] - self.dt).clamp_min(0),
                                c[..., 9:], c)
        return TaskState(physical, torch.cat((action, state.memory[..., :48]), -1), state.command, context)

    def soft_termination(self, state):
        c = state.context
        course = c[..., 9:14].sum(-1)
        off = torch.maximum(c[..., 3].abs() - .52, -.45 - c[..., 2])
        return torch.maximum(super().soft_termination(state), course * torch.sigmoid(40 * off))

    def reward(self, state, action, following, failure):
        c, n = state.context, following.context
        vx = (n[..., 2] - c[..., 2]) / self.dt
        target = state.command[..., 0]
        forward = target > .1
        gain = ((n[..., 5] - c[..., 5]) / self.dt).clamp(0, .8)
        # Penalise stalling at the start too. Flat reverse/stop commands remain valid.
        stall = torch.sigmoid(10 * (n[..., 7] - .9))
        progress = torch.where(forward, 2 * gain - 2 * F.relu(-vx) - .8 * stall, 0.)
        v = self.body_linear_velocity(following)
        tracking = torch.exp(-4 * (v[..., :2] - state.command[..., :2]).square().sum(-1))
        yaw = torch.exp(-2 * (4 * following.physical[..., 2] - state.command[..., 2]).square())
        tilt = following.physical[..., 3:5].square().sum(-1)
        smooth = (action - state.memory[..., :16]).square().mean(-1)
        return (tracking + .25 * yaw + progress - tilt - .04 * smooth
                - following.physical[..., -1] - 4 * failure)


class Guidance:
    def __init__(self, task, path, device, residual=False):
        self.residual = residual
        self.task = task
        self.digest = hashlib.sha256(path.read_bytes()).hexdigest()
        self.teacher = StrictActor(path).eval().requires_grad_(False).to(device)
        self.iteration = 0

    @property
    def teacher_probability(self):
        if self.residual:
            return 0.
        return min(1., max(0., (1200 - self.iteration) / 900))

    @property
    def model_weight(self):
        if self.residual:
            return .025
        return .1 * min(1., max(0., (self.iteration - 300) / 600))

    @torch.no_grad()
    def label(self, state):
        obs = torch.cat((self.task.observe(state), self.task.actor_heightmap(state)), -1)
        return self.teacher(obs)

    def imitation_loss(self, actor, seed):
        s = seed.state
        student = actor(seed.history, self.task.actor_heightmap(s), self.task.actor_mask(s))
        return F.mse_loss(student, self.label(s))


class GuidedRunner(Dog78Runner):
    def __init__(self, env, config, *, teacher, level=None, residual=False, **kwargs):
        self.prior = teacher if residual else None
        super().__init__(env, config, **kwargs)
        self.level = level
        self.guide = Guidance(self.task, teacher, self.device, residual=residual)
        self.learner.guidance = self.guide

    def _make_actor(self):
        if self.prior is not None:
            return ResidualActor(self.task, self.config, self.prior)
        return super()._make_actor()

    def initialize_dynamics(self, path):
        data = read_checkpoint(path)
        if (data["format"] != GUIDED_SPEC.model_id or data["course"] != self.env.course
                or data.get("teacher_sha256") != self.guide.digest):
            raise ValueError("Dynamics transfer requires the same guided course and teacher")
        self.model.load_state_dict(data["world_model"], strict=True)
        self.critic.load_state_dict(data["critic"], strict=True)

    def _override_actions(self, action, history, observation):
        self.guide.iteration = self.iteration
        if self.guide.teacher_probability == 0:
            return action
        use_teacher = torch.rand_like(action[:, :1]) < self.guide.teacher_probability
        return torch.where(use_teacher, self.guide.label(self.current), action)

    def _checkpoint_state(self):
        return {**super()._checkpoint_state(), "teacher_sha256": self.guide.digest, "level": self.level,
                "residual": self.guide.residual}

    def load(self, path, *, continue_run=True):
        if continue_run and read_checkpoint(path).get("teacher_sha256") != self.guide.digest:
            raise ValueError("Teacher changed. Use --init-actor to transfer the policy only.")
        super().load(path, continue_run=continue_run)

    def _collection_step_metrics(self):
        values = super()._collection_step_metrics()
        c = self.current.context
        values["guidance/teacher_probability"] = self.guide.teacher_probability
        values["guidance/model_weight"] = self.guide.model_weight
        values["guidance/mean_x"] = c[:, 2].mean()
        return values
