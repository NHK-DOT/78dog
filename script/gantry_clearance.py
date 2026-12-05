"""Full-envelope clearance and standing recovery on the RC gantry."""

import math
import numpy as np
import mujoco

from motor_limits import limit_h55, limit_im6014
from seven_terrain_task import FieldRobot
from run_rc_course import CourseRobot


class Gantry(FieldRobot):
    def scene_spec(self):
        spec = CourseRobot.scene_spec(self)
        pod = spec.body("机身").add_body(name="sensor_pod", pos=[0, .335, .060])
        pod.add_geom(name="head_envelope", type=mujoco.mjtGeom.mjGEOM_BOX,
                     size=[.080, .070, .090], mass=.50, rgba=[.10, .62, .70, 1.])
        return spec

    def __init__(self):
        super().__init__()
        m = self.model
        self.leg_limits = np.tile([-1.57,1.57], (12,1))
        m.jnt_range[m.dof_jntid[self.leg_dofs]] = self.leg_limits
        self.stand = np.array([0.,.75,-1.5,0.,.75,-1.5,0.,-.75,1.5,0.,-.75,1.5])
        self.frame_ids = {i for i, name in enumerate(self.names) if name.startswith("limit_frame_")}
        self.floor_ids = {self.ground, m.geom("arena").id}
        entry, last = (m.geom(n) for n in ("limit_frame_beam_y1","limit_frame_beam_y0"))
        self.entry, self.exit = entry.pos[0]-entry.size[0], last.pos[0]+last.size[0]
        self.ceiling = min(m.geom(i).pos[2]-m.geom(i).size[2] for i in self.frame_ids if "beam" in self.names[i])
        north, south = m.geom("limit_frame_pillar_1"), m.geom("limit_frame_pillar_3")
        self.side_min, self.side_max = south.pos[1]+south.size[1], north.pos[1]-north.size[1]
        self.centre = (self.side_min+self.side_max)/2
        self.hips = [m.body(n+"髋").id for n in ("左前","右前","左后","右后")]
        # Build a hull of all mesh vertices in each body's own frame once.
        # Axis extrema of its convex hull equal those of the original meshes.
        from scipy.spatial import ConvexHull
        self.hulls = []
        for body in range(1, m.nbody):
            vertices = []
            for g in np.flatnonzero(m.geom_bodyid == body):
                if m.geom_type[g] == mujoco.mjtGeom.mjGEOM_MESH:
                    mid = m.geom_dataid[g]
                    adr, num = m.mesh_vertadr[mid], m.mesh_vertnum[mid]
                    pts = m.mesh_vert[adr:adr+num]
                elif m.geom_type[g] == mujoco.mjtGeom.mjGEOM_BOX:
                    pts = np.array(np.meshgrid(*[[-v,v] for v in m.geom_size[g]])).reshape(3,-1).T
                elif g in self.wheel_ids:
                    continue  # exact cylinder support calculated below
                else:
                    raise ValueError(f"Unsupported robot geom {g}: {m.geom_type[g]}")
                rot = np.empty(9)
                mujoco.mju_quat2Mat(rot, m.geom_quat[g])
                vertices.append(pts @ rot.reshape(3,3).T + m.geom_pos[g])
            if vertices:
                pts = np.vstack(vertices)
                self.hulls.append((body, pts[ConvexHull(pts).vertices]))
        # Resolve world extrema as batched body-space dot products.
        self.hull_ids = [b for b,_ in self.hulls]
        self.boxes = [(b,p.min(0),p.max(0)) for b,p in self.hulls]
        self.centres = np.array([(lo+hi)/2 for _,lo,hi in self.boxes])
        self.radii = np.array([(hi-lo)/2 for _,lo,hi in self.boxes])

    def reset_trial(self, offset=0., yaw=0., start_x=-.12):
        self.home_qpos[self.leg_positions] = self.stand
        self.home_qpos[2] = .47
        self.begin("gantry",offset,yaw)
        self.data.qpos[0] = start_x
        mujoco.mj_forward(self.model,self.data)
        self.target = self.stand.copy()
        self.last_speed = np.zeros(4)

    def envelope(self, exact=False):
        d = self.data
        rot = d.xmat[self.hull_ids].reshape(-1,3,3)
        # The transformed local hull boxes conservatively contain all CAD parts.
        mid = d.xpos[self.hull_ids] + (rot @ self.centres[:,:,None])[:,:,0]
        ext = (abs(rot) @ self.radii[:,:,None])[:,:,0]
        axes = d.geom_xmat[self.wheel_geoms].reshape(-1,3,3)[:,:,2]
        wheel_ext = self.radius[:,None]*np.sqrt(np.maximum(0,1-axes**2))
        wheel_ext += self.model.geom_size[self.wheel_geoms,1:2]*abs(axes)
        centres = d.geom_xpos[self.wheel_geoms]
        lo,hi = (mid-ext).min(0), (mid+ext).max(0)
        if exact:
            # Only bodies whose enclosing box could set an extremum require
            # a hull query. Start with the true cylinder extrema as witnesses.
            lo,hi=(centres-wheel_ext).min(0),(centres+wheel_ext).max(0)
            # Test the extremum of each per-body OBB first, then only the
            # projected vertices for candidates in descending bound order.
            for axis in range(3):
                for sign in (-1,1):
                    bound=sign*mid[:,axis]+ext[:,axis]
                    witness=-lo[axis] if sign<0 else hi[axis]
                    for i in np.argsort(-bound):
                        if bound[i] <= witness:
                            break
                        b,points=self.hulls[i]
                        witness=max(witness,sign*d.xpos[b,axis]+(points @ (sign*rot[i,axis])).max())
                    if sign<0:
                        lo[axis]=-witness
                    else:
                        hi[axis]=witness
        lo = np.minimum(lo,(centres-wheel_ext).min(0))
        hi = np.maximum(hi,(centres+wheel_ext).max(0))
        return lo,hi

    def contacts(self):
        support, touched, grounded = set(), set(), False
        for c in self.data.contact:
            a,b = c.geom
            if c.dist <= 0 and (a in self.frame_ids or b in self.frame_ids):
                touched.add(self.names[a if a in self.frame_ids else b])
            if c.efc_address >= 0 and (a in self.floor_ids or b in self.floor_ids):
                part = b if a in self.floor_ids else a
                if part in self.wheel_ids:
                    if self.data.efc_force[c.efc_address] > 0:
                        support.add(self.wheel_ids[part])
                elif self.model.geom_bodyid[part] != 0:
                    grounded = True
        return support, touched, grounded

    def inside_fold(self):
        # Positive only when all four wheel centres are inward from their own hip.
        d = self.data
        forward = d.xmat[self.chassis].reshape(3,3)[:,1]
        return np.min(((d.xpos[self.hips] - d.xpos[self.wheel_bodies]) @ forward)*[1,1,-1,-1])

    def drive_targets(self, q, w, observer=None):
        m,d = self.model,self.data
        # A physical setpoint slew limit independent of the obstacle or trial phase.
        for _ in range(round(.02/m.opt.timestep)):
            self.target += np.clip(q-self.target,-.48*m.opt.timestep,.48*m.opt.timestep)
            self.last_speed += np.clip(w-self.last_speed,-18*m.opt.timestep,18*m.opt.timestep)
            v = d.qvel[self.leg_dofs]
            force = d.qfrc_bias[self.leg_dofs]+320*(self.target-d.qpos[self.leg_positions])-9*v
            for wheel in self.wheel_support():
                mujoco.mj_jacBody(m,d,self.jac,None,wheel)
                force -= self.wheel_load*self.jac[2,self.leg_dofs]
            d.qfrc_applied[self.leg_dofs] = limit_im6014(force,v)
            wv = d.qvel[self.wheel_dofs]
            d.qfrc_applied[self.wheel_dofs] = limit_h55(.85*(self.last_speed-wv),wv)
            if observer is not None:
                pose = d.qpos[self.leg_positions].copy()
                velocity = d.qvel[:6].copy()
                time = d.time
            mujoco.mj_step(m,d)
            if observer is not None:
                observer(self, time, pose, velocity)
        mujoco.mj_forward(m,d)


class Passage:
    def __init__(self, robot):
        self.min_gap = self.min_side = self.min_fold = math.inf
        self.entry_t = self.exit_t = None
        self.contacts = set()
        self.hit_steps = self.violations = self.inside_steps = self.rest = 0
        lo, hi = robot.envelope(exact=True)
        if hi[0] >= robot.entry:
            raise ValueError("Robot must start completely outside the gantry")

    def __call__(self, robot, t=None, leg_pose=None, velocity=None):
        d=robot.data
        if t is None:
            t, leg_pose, velocity = d.time, d.qpos[robot.leg_positions], d.qvel[:6]
        lo,hi = robot.envelope(exact=True)
        support,hits,_ = robot.contacts()
        self.contacts.update(hits)
        self.hit_steps += bool(hits)
        if hi[0]>=robot.entry and lo[0]<=robot.exit:
            if self.entry_t is None:
                self.entry_t=t
            self.inside_steps+=1
            gap=robot.ceiling-hi[2]
            side=min(lo[1]-robot.side_min,robot.side_max-hi[1])
            self.min_gap=min(self.min_gap,gap)
            self.min_side=min(self.min_side,side)
            self.min_fold=min(self.min_fold,robot.inside_fold())
            self.violations+=int(gap<=0 or side<=0)
        if lo[0]>robot.exit and self.entry_t is not None and self.exit_t is None:
            self.exit_t=t
        standing=(lo[0]>robot.exit and len(support)==4 and np.linalg.norm(velocity[:3])<.02 and
                  np.linalg.norm(velocity[3:6])<.06 and np.max(abs(leg_pose-robot.stand))<.16)
        self.rest=self.rest+1 if standing else 0

    def result(self,robot):
        finite=lambda x: round(x,6) if np.isfinite(x) else None
        clear_exit = (self.exit_t is not None and self.inside_steps > 0 and
                      robot.envelope(exact=True)[0][0] > robot.exit and
                      not self.violations and not self.hit_steps and
                      not np.any(robot.data.warning.number))
        return dict(passed=int(clear_exit and self.rest >= 500), clear_exit=int(clear_exit),
                    entry_s=finite(self.entry_t) if self.entry_t is not None else None,
                    exit_s=finite(self.exit_t) if self.exit_t is not None else None,
                    end_s=round(robot.data.time,4), min_clearance_m=finite(self.min_gap),
                    min_side_m=finite(self.min_side), min_inward_m=finite(self.min_fold),
                    nonpositive_steps=self.violations, frame_contact_steps=self.hit_steps,
                    contacts="|".join(sorted(self.contacts)),rest_s=round(self.rest*robot.model.opt.timestep,4),
                    x=round(robot.data.qpos[0],4))
