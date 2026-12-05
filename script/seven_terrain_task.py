"""Seven competition terrains in the 78dog field, with contact and clearance observations."""

from dataclasses import replace
import math

import mujoco
import numpy as np
import torch

from run_rc_course import CourseRobot
from wheel_mimic_task import PHYSICAL_WIDTH, TERMS, RollingRobot, WheelTask


# Same clear-ground starts, navigation corners and exit planes as RC_SIM2SIM.
ROUTES = {
    "ravine": ((-5.98, -0.04), [(-5.98, -1.97), (-3.22, -1.97)], -3.78),
    "stones": ((2.21, 2.), [(6.83, 2.)], 6.325),
    "bridge": ((-3.94, 2.), [(0.05, 2.)], -0.50),
    "gantry": ((-0.05, -1.92), [(2.05, -1.92)], 1.44),
    "wall": ((0.10, 2.), [(1.89, 2.)], 1.24),
    "tires": ((-3.365, -1.83), [(-0.18, -1.83)], -0.75),
    "pit": ((-5.88, -0.09), [(-5.88, 1.88), (-3.82, 1.88)], -4.38),
}
NAMES = tuple(ROUTES)
TERRAIN_TERMS = TERMS + (len(NAMES),)
TOPS = {"platform_02": 0.1, "platform_03": 0.1, "platform_04": 0.1,
        "high_wall_00": 0.3, "platform_08": 0.36, "platform_09": 0.36,
        "stairs_07_01": 0.24, "stairs_07_00": 0.12}
LEG_RANGE = 0.85


class FieldRobot(RollingRobot):
    scene_spec = CourseRobot.scene_spec  # Use the unmodified competition field.

    def __init__(self):
        super().__init__("ramp", parallel_meshes=False)
        m = self.model
        self.names = [m.geom(i).name or "" for i in range(m.ngeom)]
        self.colliders = np.flatnonzero((m.geom_bodyid != 0) & ((m.geom_contype | m.geom_conaffinity) != 0))
        self.beams = np.array([[*self.data.geom_xpos[i], *m.geom_size[i]] for i, name in enumerate(self.names)
                               if name.startswith("limit_frame_beam")])
        self.wheel_ids = {int(geom): k for k, geom in enumerate(self.wheel_geoms)}
        self.force = np.zeros(6)

    def begin(self, name, offset, angle):
        start, points, self.exit_x = ROUTES[name]
        self.route = np.asarray((start, *points), dtype=float)
        self.segments = np.diff(self.route, axis=0)
        self.lengths = np.linalg.norm(self.segments, axis=1)
        self.directions = self.segments / self.lengths[:, None]
        self.segment = 0
        forward = self.directions[0]
        yaw = math.atan2(forward[1], forward[0]) - math.pi/2 + angle
        self.home_qpos[:2] = self.route[0] + offset * np.array([-forward[1], forward[0]])
        self.home_qpos[3:7] = (math.cos(yaw/2), 0, 0, math.sin(yaw/2))
        self.reset()

    def navigation(self, p, speed):
        i = self.segment
        if i+1 < len(self.lengths) and np.linalg.norm(self.route[i+1] - p[:2]) < 0.14:
            i += 1
            self.segment = i
        direction = self.directions[i]
        along = (p[:2] - self.route[i]) @ direction
        lateral = (p[:2] - self.route[i]) @ np.array([-direction[1], direction[0]])
        target = self.route[i] + np.clip(along + 0.48, 0, self.lengths[i]) * direction
        delta = target - p[:2]
        error = math.remainder(math.atan2(delta[1], delta[0]) - p[3], 2*math.pi)
        cmd = np.array([speed * max(0., math.cos(error)), 0., np.clip(1.7*error, -0.75, 0.75)])
        if self.data.time < 0.28:
            cmd[:] = 0
        return cmd, np.sum(self.lengths[:i]) + np.clip(along, 0., self.lengths[i]), abs(lateral)

    def exit_crossed(self):
        ids = self.colliders
        axes = self.data.geom_xmat[ids, :3]
        aabb = self.model.geom_aabb[ids]
        xmin = self.data.geom_xpos[ids, 0] + (axes * aabb[:, :3] - abs(axes) * aabb[:, 3:]).sum(axis=1)
        return xmin.min() > self.exit_x

    def wheel_contacts(self):
        for i, contact in enumerate(self.data.contact):
            a, b = contact.geom
            if a in self.wheel_ids and self.model.geom_bodyid[b] == 0:
                wheel, field, nz = a, b, -contact.frame[2]
            elif b in self.wheel_ids and self.model.geom_bodyid[a] == 0:
                wheel, field, nz = b, a, contact.frame[2]
            else:
                continue
            if contact.efc_address < 0:
                continue
            mujoco.mj_contactForce(self.model, self.data, i, self.force)
            if self.force[0] > 0:
                yield self.wheel_ids[wheel], self.names[field], contact.pos, nz


class TerrainTask(WheelTask):
    def __init__(self, grid, beams):
        super().__init__(grid)
        self.beams = torch.as_tensor(beams, device=grid.device, dtype=torch.float32)
        forward, left = torch.meshgrid(torch.linspace(0, 0.9, 7, device=grid.device),
                                       torch.linspace(-0.24, 0.24, 3, device=grid.device), indexing="xy")
        self.overhead_forward, self.overhead_left = forward.flatten(), left.flatten()
        # Duplicate a straight segment to batch straight and L-shaped routes equally.
        starts, vectors = [], []
        for start, corners, _ in ROUTES.values():
            points = np.asarray((start, *corners))
            indices = [0, len(corners)-1]
            starts.append(points[:-1][indices])
            vectors.append(np.diff(points, axis=0)[indices])
        self.route_starts = grid.new_tensor(np.stack(starts))
        self.route_vectors = grid.new_tensor(np.stack(vectors))
        self.route_lengths_sq = self.route_vectors.square().sum(-1)
        self.spec = replace(self.spec, observation_dim=sum(TERRAIN_TERMS), context_dim=len(NAMES),
                            heightmap_dim=183, privileged_dim=PHYSICAL_WIDTH + 3 + 183 + len(NAMES),
                            semantic_id="78dog_seven_terrain_v1")
        self.model_input_dim += 21 + len(NAMES)

    def actor_heightmap(self, state):
        floor = super().actor_heightmap(state)
        p = state.physical
        c, s = p[:, 3:4].cos(), p[:, 3:4].sin()
        x = p[:, 0:1] + c*self.overhead_forward - s*self.overhead_left
        y = p[:, 1:2] + s*self.overhead_forward + c*self.overhead_left
        # Footprint queries prevent narrow horizontal beams falling between grid samples.
        beam = self.beams
        hit = ((x[..., None] - beam[:, 0]).abs() <= beam[:, 3] + 0.05) & (
            (y[..., None] - beam[:, 1]).abs() <= beam[:, 4] + 0.05)
        bottom = torch.where(hit, beam[:, 2] - beam[:, 5], 1.5).amin(-1)
        return torch.cat((floor, bottom - p[:, 2:3]), -1)

    def observe(self, state, noisy=False):
        return torch.cat((super().observe(state, noisy), state.context), -1)

    def privileged_from_heightmap(self, state, heightmap):
        return torch.cat((super().privileged_from_heightmap(state, heightmap), state.context), -1)

    def model_input_from_heightmap(self, state, action, heightmap):
        return torch.cat((super().model_input_from_heightmap(state, action, heightmap), state.context), -1)

    def reward(self, state, action, predicted, failure):
        reward = super().reward(state, action, predicted, failure)
        p = predicted.physical
        # Distance to the nearest point on this terrain's polyline (including both legs of L routes).
        rel = p[:, None, None, :2] - self.route_starts
        fraction = ((rel*self.route_vectors).sum(-1) / self.route_lengths_sq).clamp(0, 1)
        distances = (rel-fraction[..., None]*self.route_vectors).square().sum(-1).amin(-1)
        cross = (distances*state.context).sum(-1)
        under = (p[:, 0] > 0.26) & (p[:, 0] < 1.75)
        overhead = (p[:, 2] - 0.225).clamp_min(0) * state.context[:, NAMES.index("gantry")] * under
        return reward - 1.6*cross - 2.5*overhead
