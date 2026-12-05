"""78dog rolling task for the S-Dog PROOF actor and SuperMimic imagination."""

import mujoco
import numpy as np
import torch
import torch.nn.functional as F

from agents.supermimic import AlgorithmSpec, TaskState
from motor_limits import limit_h55, limit_im6014
from run_rc_course import CourseRobot


TERMS = (3, 3, 3, 12, 16, 16)
LEG_SCALE = 0.12  # radians about the 75-degree rolling stance
WHEEL_SCALE = 18.0  # rad/s
CONTROL_DT = 0.02
# x, y, z, heading, body forward/left/up speed, local gyro, local gravity,
# 12 relative leg angles, then 12 leg and 4 wheel velocities.
PHYSICAL_WIDTH = 41


class RollingRobot(CourseRobot):
    def scene_spec(self):
        spec = super().scene_spec()
        # Two independently generated tracks. Reserve the northern one for testing.
        for track, center in enumerate((-0.8, 0.8)):
            random = np.random.default_rng(81 + track)
            for row in range(12):
                for col in range(5):
                    height = random.uniform(0.004, 0.025)
                    spec.worldbody.add_geom(
                        name=f"rough_{track}_{row}_{col}", type=mujoco.mjtGeom.mjGEOM_BOX,
                        size=[0.09, 0.10, height / 2],
                        pos=[-2.65 + row * 0.18, center + (col - 2) * 0.2, height / 2],
                        friction=[0.8, 0.1, 0.1],
                    )
        return spec

    def restart(self, course, offset=0.0, angle=0.0):
        start = {"ramp": (-5.98 + offset, 0.03, np.pi),
                 "flat": (0.0, -0.25 + offset, -np.pi / 2),
                 "rough": (-3.22, -0.8 + offset, -np.pi / 2),
                 "rough_test": (-3.22, 0.8 + offset, -np.pi / 2)}
        x, y, yaw = start[course]
        self.home_qpos[:2] = x, y
        self.home_qpos[3:7] = [np.cos((yaw + angle) / 2), 0, 0, np.sin((yaw + angle) / 2)]
        self.reset()

    def physical(self):
        d = self.data
        rot = d.xmat[self.chassis].reshape(3, 3)
        local = rot.T @ d.qvel[:3]
        heading = np.arctan2(rot[1, 1], rot[0, 1])
        return np.r_[d.qpos[:3], heading, local[1], -local[0], local[2], d.qvel[3:6],
                     -rot[2], d.qpos[self.leg_positions] - self.leg_targets,
                     d.qvel[self.leg_dofs], d.qvel[self.wheel_dofs]].astype(np.float32)

    def motor_step(self, action, *, leg_scale=LEG_SCALE, contact_callback=None):
        d = self.data
        leg_target = np.clip(self.leg_targets + leg_scale * np.clip(action[:12], -1, 1),
                             self.leg_limits[:, 0], self.leg_limits[:, 1])
        wheel_target = WHEEL_SCALE * np.clip(action[12:], -1, 1)
        clipped = 0
        substeps = round(CONTROL_DT / self.model.opt.timestep)
        for _ in range(substeps):
            v = d.qvel[self.leg_dofs]
            leg = self.stance_torque + 360 * (leg_target - d.qpos[self.leg_positions]) - 9 * v
            d.qfrc_applied[self.leg_dofs] = limit_im6014(leg, v)
            w = d.qvel[self.wheel_dofs]
            requested = 1.5 * (wheel_target - w)
            actual = limit_h55(requested, w)
            d.qfrc_applied[self.wheel_dofs] = actual
            clipped += np.count_nonzero(np.abs(requested - actual) > 1e-6)
            mujoco.mj_step(self.model, d)
            if contact_callback is not None:
                contact_callback()
        mujoco.mj_forward(self.model, d)
        return clipped / (4 * substeps)

    def guide(self, command):
        # A kinematic rolling prior to bootstrap exploration; the learned actor
        # has no call to this function at evaluation time.
        forward, _, yaw = command
        wheel = (forward + 2.5 * yaw * self.feet[:, 0]) / self.radius
        return np.r_[np.zeros(12), np.clip(wheel / WHEEL_SCALE, -1, 1)]

    def ground_grid(self, exclude_prefix=""):
        m = self.model
        saved = m.geom_group.copy()
        static = (m.geom_bodyid == 0) & ((m.geom_contype != 0) | (m.geom_conaffinity != 0))
        if exclude_prefix:
            static &= np.array([not (m.geom(i).name or "").startswith(exclude_prefix) for i in range(m.ngeom)])
        m.geom_group[:] = np.where(static, 0, 1)
        mask = np.array([1, 0, 0, 0, 0, 0], dtype=np.uint8)
        direction = np.array([0., 0., -1.])
        hit = np.empty(1, dtype=np.int32)
        grid = np.empty((121, 281), np.float32)
        try:
            for i, y in enumerate(np.linspace(-3, 3, 121)):
                for j, x in enumerate(np.linspace(-7, 7, 281)):
                    distance = mujoco.mj_ray(m, self.data, np.array([x, y, 2.0]),
                                             direction, mask, True, -1, hit)
                    grid[i, j] = 2.0 - distance if distance >= 0 else 0.0
        finally:
            m.geom_group[:] = saved
        return torch.from_numpy(grid)[None, None]


class WheelTask:
    def __init__(self, grid):
        self.grid = grid
        forward, left = torch.meshgrid(torch.arange(18, device=grid.device) * 0.1 - 0.25,
                                       torch.arange(9, device=grid.device) * 0.1 - 0.4, indexing="xy")
        self.forward, self.left = forward.flatten(), left.flatten()
        self.spec = AlgorithmSpec(PHYSICAL_WIDTH, PHYSICAL_WIDTH, 16, sum(TERMS),
                                  PHYSICAL_WIDTH + 3 + 162, 0, 16, 3,
                                  "78dog_rolling_v1", 162)
        self.model_input_dim = PHYSICAL_WIDTH - 4 + 16 + 162

    def actor_heightmap(self, state):
        p = state.physical
        c, s = p[:, 3:4].cos(), p[:, 3:4].sin()
        x = p[:, 0:1] + c * self.forward - s * self.left
        y = p[:, 1:2] + s * self.forward + c * self.left
        points = torch.stack((x / 7, y / 3), dim=-1)[None]
        z = F.grid_sample(self.grid, points, align_corners=True, padding_mode="border")[0, 0]
        return p[:, 2:3] - z - 0.25

    def actor_mask(self, state):
        return torch.ones_like(state.command[:, :1])

    def observe(self, state, noisy=False):
        p = state.physical
        return torch.cat((p[:, 7:10], p[:, 10:13], state.command,
                          p[:, 13:25], p[:, 25:], state.memory), dim=-1)

    def privileged_from_heightmap(self, state, heightmap):
        return torch.cat((state.physical, state.command, heightmap), dim=-1)

    def privileged(self, state):
        return self.privileged_from_heightmap(state, self.actor_heightmap(state))

    def model_input_from_heightmap(self, state, action, heightmap):
        return torch.cat((state.physical[:, 4:], action.clamp(-1, 1), heightmap), dim=-1)

    def model_input(self, state, action):
        return self.model_input_from_heightmap(state, action, self.actor_heightmap(state))

    def model_target(self, state, target):
        delta = target.physical - state.physical
        yaw = state.physical[:, 3]
        dx, dy = delta[:, 0], delta[:, 1]
        return torch.cat(((dx * yaw.cos() + dy * yaw.sin())[:, None],
                          (-dx * yaw.sin() + dy * yaw.cos())[:, None], delta[:, 2:3],
                          torch.atan2(delta[:, 3:4].sin(), delta[:, 3:4].cos()), delta[:, 4:]), -1)

    def integrate(self, state, action, delta):
        yaw = state.physical[:, 3]
        dx, dy = delta[:, 0], delta[:, 1]
        world = torch.cat(((dx * yaw.cos() - dy * yaw.sin())[:, None],
                           (dx * yaw.sin() + dy * yaw.cos())[:, None], delta[:, 2:]), -1)
        return state.physical + world

    def advance(self, state, action, physical):
        return TaskState(physical, action.clamp(-1, 1), state.command, state.context)

    def soft_termination(self, state):
        return torch.sigmoid(30 * (state.physical[:, 12] + 0.8))

    def reward(self, state, action, predicted, failure):
        p = predicted.physical
        velocity = torch.stack((p[:, 4], p[:, 5], p[:, 9]), -1)
        error = (velocity - state.command).square().sum(-1)
        return (-error - 0.02 * (action - state.memory).square().mean(-1)
                - 0.05 * action[:, :12].square().mean(-1) - 2 * failure)
