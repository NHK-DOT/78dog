"""MjLab adapter. Only MuJoCo transitions enter the SuperMimic replay."""
import torch
from mjlab.envs import ManagerBasedRlEnv
from robot.config.env_cfgs import flat_env_cfg, rc2027_strict_env_cfg
from robot.robot_cfg import get_spec

from .dog78 import Dog78Task
from .supermimic import EnvStep, TaskState


class Dog78Env:
    def __init__(self, course, num_envs, seed, device="cuda:0", *, strict_rewards=False,
                 guided=False, level=None):
        if course not in ("flat", "rc2027"):
            raise ValueError(course)
        if strict_rewards and course != "rc2027":
            raise ValueError("Strict rewards require RC2027")
        self.strict_rewards = strict_rewards
        self.course, self.num_envs, self.device = course, num_envs, device
        self.task = Dog78Task(device)
        if guided:
            from .guided78 import GuidedTask
            if strict_rewards:
                raise ValueError("Guided training uses analytical rewards")
            self.task = GuidedTask(device)
        cfg = rc2027_strict_env_cfg()
        if level is not None:
            if course != "rc2027" or not 0 <= level < cfg.scene.terrain.terrain_generator.num_rows:
                raise ValueError("Invalid RC2027 terrain level")
            cfg.curriculum.clear()
        elif guided and course == "rc2027":
            cfg.curriculum["terrain_levels"].params.update(init_col_levels=(0, 0, 0, 0, 0),
                                                            low_tier_min_level=0)
        if course == "flat":
            flat = flat_env_cfg()
            flat.scene.sensors += tuple(s for s in cfg.scene.sensors if s.name == "self_collision")
            flat.rewards["self_collision"] = cfg.rewards["self_collision"]
            cfg = flat
        cfg.auto_reset = False
        cfg.seed = seed
        cfg.scene.num_envs = cfg.scene.terrain.num_envs = num_envs
        # The clean critic group is the sensor source. Noise is added once, in observe().
        cfg.observations.pop("actor")
        factory = cfg.scene.entities["robot"].spec_fn
        model = factory().compile()
        if (factory is not get_spec or model.njnt != 17 or model.jnt_limited.any()
                or abs(model.body_mass.sum() - 32.76) > 1.e-6):
            raise ValueError("Expected 32.760 kg 78dog with 16 unlimited hinges")
        self.sim = ManagerBasedRlEnv(cfg=cfg, device=device)
        if level is not None:
            terrain = self.sim.scene.terrain
            terrain.terrain_types.copy_(torch.arange(num_envs, device=device) % 5)
            terrain.terrain_levels.fill_(level)
            terrain.env_origins.copy_(terrain.terrain_origins[level, terrain.terrain_types])
        fields = ("base_ang_vel", "projected_gravity", "command", "joint_pos", "joint_vel",
                  "wheel_vel", "actions", "base_lin_vel", "foot_contact", "height_scan")
        dims = self.task.observation_term_dims + (3, 4, 273)
        if course == "rc2027":
            fields += ("ceiling_scan",)
            dims += (21,)
        obs = self.sim.observation_manager
        if (tuple(obs.active_terms["critic"]) != fields or
                tuple(obs.group_obs_term_dim["critic"]) != tuple((d,) for d in dims) or
                tuple(cfg.actions) != ("leg_joint_pos", "wheel_joint_vel") or
                abs(self.sim.step_dt - self.task.dt) > 1.e-7):
            self.close()
            raise ValueError("78dog observation, action or timing contract changed")
        self.terms = [self.sim.action_manager.get_term(key) for key in cfg.actions]
        self.version = torch.zeros(num_envs, dtype=torch.long, device=device)
        self.current = None
        print(f"SuperMimic 78dog | {course} | 32.760 kg | 50 Hz | 10x53 + 294 -> 12+4 | {num_envs} envs")

    def _state(self, obs, memory, previous=None):
        ground = obs[:, 60:333]
        ceiling = obs[:, 333:] if self.course == "rc2027" else obs.new_ones((self.num_envs, 21))
        term = self.sim.cfg.rewards["self_collision"]
        self.substeps = term.func(self.sim, **term.params)
        hit = (self.substeps > 0).float().unsqueeze(-1)
        pos = self.sim.scene["robot"].data.root_link_pos_w
        z = pos[:, 2:3] - self.sim.scene.env_origins[:, 2:3]
        p = torch.cat((obs[:, :6], obs[:, 9:37], obs[:, 53:56] / 2, z, ground,
                       ceiling, obs[:, 56:60], hit), -1)
        delay = torch.stack([t._active_delays for t in self.terms], -1).float()
        if hasattr(self.task, "measured_context"):
            delay = self.task.measured_context(self.sim, self.course, delay, previous)
        return TaskState(p, memory, obs[:, 6:9], delay)

    def reset(self):
        obs = self.sim.reset()[0]["critic"]
        self.version.zero_()
        self.current = self._state(obs, obs.new_zeros(self.num_envs, 64))
        return self.current

    def step(self, action):
        obs, sim_reward, term, trunc, _ = self.sim.step(action)
        term, trunc = term.clone(), trunc.clone()
        goal = torch.zeros_like(term)
        if self.course == "rc2027":
            goal = self.sim.termination_manager.get_term("goal_reached").clone()
            trunc |= goal
            term &= ~goal
        self.goal_fraction = goal.float().mean()
        memory = torch.cat((action, self.current.memory[:, :48]), -1)
        final = self._state(obs["critic"], memory, self.current)
        self.contact_fraction = final.physical[:, -1].mean()
        # MjLab reuses its reward buffer. Preserve the actual pre-reset transition.
        reward = (sim_reward.clone() if self.strict_rewards else
                  self.task.reward(self.current, action, final, term.float()))
        done_ids = (term | trunc).nonzero().flatten()
        following = final
        version = self.version.clone()
        if done_ids.numel():
            reset_obs = self.sim.reset(env_ids=done_ids)[0]["critic"]
            reset = self._state(reset_obs, torch.zeros_like(memory))
            following = final.detached_clone()
            following.data[done_ids] = reset.data[done_ids]
            self.version[done_ids] += 1
        self.current = following
        return EnvStep(final, following, reward, term, trunc, version)

    def close(self):
        self.sim.close()
