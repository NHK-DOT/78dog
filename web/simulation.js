const clamp = (x, lo, hi) => Math.min(hi, Math.max(lo, x));
const tau = 2 * Math.PI;

function motorTorque(request, speed, [speeds, torques], brake) {
  let limit = brake;
  if (request * speed >= 0) {
    const s = Math.abs(speed);
    let i = 0;
    while (i < speeds.length && s > speeds[i]) i++;
    if (!i) limit = torques[0];
    else if (i === speeds.length) limit = torques[i - 1];
    else limit = torques[i - 1] + (torques[i] - torques[i - 1]) * (s - speeds[i - 1]) / (speeds[i] - speeds[i - 1]);
  }
  return clamp(request, -limit, limit);
}

export class Robot {
  constructor(mj, model, c) {
    this.mj = mj;
    this.m = model;
    this.c = c;
    this.d = new mj.MjData(model);
    this.reset();
  }

  reset() {
    this.mj.mj_resetData(this.m, this.d);
    this.d.qpos.set(this.c.home_qpos);
    this.mj.mj_forward(this.m, this.d);
    this.command = [0, 0, 0, 0];
    this.offsets = new Float64Array(12);
    this.heading = null;
    this.gait = 0;
    this.jumping = false;
    this.phase = '站立';
    this.message = '';
    this.messageUntil = 0;
    this.takeoff = this.landing = this.unsupportedSince = null;
  }

  // The JS bindings return a vector of contact copies. Release both levels.
  contactMask() {
    const list = this.d.contact;
    let mask = 0;
    for (let i = 0; i < list.size(); i++) {
      const contact = list.get(i);
      const a = contact.geom1, b = contact.geom2;
      if (contact.efc_address >= 0 && (a === this.c.ground || b === this.c.ground)) {
        const wheel = this.c.wheel_geoms.indexOf(a === this.c.ground ? b : a);
        if (wheel >= 0) mask |= 1 << wheel;
      }
      contact.delete();
    }
    list.delete();
    return mask;
  }

  motion() {
    const r = this.d.xmat, v = this.d.qvel, i = 9 * this.c.chassis;
    return {
      forward: r[i+1]*v[0] + r[i+4]*v[1] + r[i+7]*v[2],
      left: -(r[i]*v[0] + r[i+3]*v[1] + r[i+6]*v[2]),
      yaw: v[5], pitch: Math.asin(clamp(r[i+7], -1, 1))
    };
  }

  requestJump(target) {
    if (this.jumping) return;
    const actual = this.motion();
    if (target[1] || target[2] || this.command[1] || this.command[2] ||
        Math.abs(actual.left) > .035 || Math.abs(actual.yaw) > .09) {
      this.message = '横移或转向中，跳跃已锁止';
    } else if (Math.abs(target[3]) > .018 || Math.abs(this.command[3]) > .018 || this.contactMask() !== 15) {
      this.message = '请回正俯仰，等待四轮着地';
    } else {
      this.start = this.d.time - this.c.crouch;
      this.takeoff = this.landing = this.unsupportedSince = null;
      this.pushed = false;
      this.command.fill(0, 1);
      this.offsets.fill(0);
      this.jumping = true;
      this.message = '';
    }
    this.messageUntil = this.d.time + 1.5;
    return this.jumping;
  }

  step(target) {
    const {mj, m, d, c} = this;
    for (let i = 0; i < (this.jumping ? 1 : 4); i++) {
      const delta = c.slew[i] * c.dt;
      this.command[i] += clamp(target[i] - this.command[i], -delta, delta);
    }
    if (this.jumping) {
      mj.mj_step1(m, d);
      this.jumpTorques();
      mj.mj_step2(m, d);
      if (this.landing !== null && this.phase === '站立') this.jumping = false;
    } else {
      this.driveTorques();
      mj.mj_step(m, d);
    }
  }

  driveTorques() {
    const {c, d} = this, [forward, left, turn, pitch] = this.command;
    const active = Math.min(1, Math.max(Math.abs(left)/.05, Math.abs(turn)/.18));
    const mat = d.xmat, base = 9*c.chassis;
    const heading = Math.atan2(-mat[base+1], mat[base+4]);
    if (this.heading === null || active < .02) this.heading = heading;
    this.heading += turn*c.dt;
    const error = this.heading-heading;
    const yaw = turn + active*clamp(1.8*Math.atan2(Math.sin(error),Math.cos(error)), -.25, .25);
    this.gait = (this.gait + c.dt/c.gait_period) % 1;
    const q = d.qpos, vel = d.qvel, force = d.qfrc_applied;
    for (let k = 0; k < 4; k++) {
      const phase = (this.gait + (k === 1 || k === 2 ? .5 : 0)) % 1;
      const travel = (phase < .5 ? .25-phase : phase-.75) * c.gait_period;
      const sine = Math.sin(tau*phase);
      const dx = (-left-yaw*c.feet[k][1])*travel;
      const dz = active*(.056*(phase >= .5 ? sine*sine : 0)-.040) - pitch*c.feet[k][1] - .30*Math.abs(pitch);
      for (let j = 0; j < 3; j++) {
        const i = c.leg_index[k][j], dof = c.leg_dofs[i], inv = c.inverse_jac[k][j];
        const offset = inv[0]*dx + inv[2]*dz;
        const desired = c.leg_targets[i] + offset;
        const target = c.leg_limits[i] ? clamp(desired, ...c.leg_limits[i]) : desired;
        const torque = c.stance_torque[i] + 360*(target-q[c.leg_positions[i]]) - 9*vel[dof]
          + 8*(offset-this.offsets[i])/c.dt + active*sine*c.home_load[i];
        force[dof] = motorTorque(torque, vel[dof], c.drive, c.brake);
        this.offsets[i] = offset;
      }
      const dof = c.wheel_dofs[k], speed = vel[dof];
      force[dof] = motorTorque(.75*((forward+yaw*c.feet[k][0])/c.radius[k]-speed), speed, c.hub, c.hub_peak);
    }
    this.phase = this.command.some(Boolean) ? '行驶' : '站立';
  }

  jumpTorques() {
    const {c, d} = this, t = d.time-this.start, mask = this.contactMask();
    if (t >= c.push && this.takeoff === null) {
      if (mask) { this.pushed = true; this.unsupportedSince = null; }
      else if (this.pushed) {
        this.unsupportedSince ??= t;
        if (t-this.unsupportedSince >= .004-1e-10) this.takeoff = this.unsupportedSince;
      }
    } else if (this.takeoff !== null && this.landing === null && mask) this.landing = t;

    let from = c.leg_targets, to = c.crouched, elapsed = t-c.crouch, duration = c.push-c.crouch;
    let kp = 300, kd = 12;
    if (t < c.push) this.phase = '下蹲';
    else if (this.landing !== null) {
      elapsed = t-this.landing-c.land;
      from = c.landing_pose; to = c.leg_targets; duration = c.recover;
      if (elapsed < 0) { this.phase = '落地'; kp = 65; kd = 5; }
      else this.phase = elapsed < duration ? '复位' : '站立';
    } else {
      this.phase = this.takeoff === null ? '蹬地' : '腾空';
      if (t < c.push+c.push_time || this.takeoff === null) {
        kp = 440; kd = 13; from = c.crouched; to = c.extended; elapsed = t-c.push; duration = c.push_time;
      } else {
        from = c.extended; to = c.flight_pose; elapsed = t-Math.max(this.takeoff,c.push+c.push_time); duration = .12;
      }
    }
    const u = clamp(elapsed/duration,0,1), blend = u**3*(10+u*(-15+6*u)), rate = 30*u*u*(1-u)**2/duration;
    const x = d.xpos, anchor = d.xanchor, axis = d.xaxis, bias = d.qfrc_bias;
    const q = d.qpos, v = d.qvel, force = d.qfrc_applied;
    for (let k = 0; k < 4; k++) {
      const wheel = 3*c.wheel_bodies[k];
      for (const i of c.leg_index[k]) {
        const dof = c.leg_dofs[i], a = 3*c.leg_joints[i], delta = to[i]-from[i];
        // Vertical component of the hinge's point Jacobian at the wheel centre.
        const jz = axis[a]*(x[wheel+1]-anchor[a+1]) - axis[a+1]*(x[wheel]-anchor[a]);
        const load = mask & (1 << k) ? c.wheel_load*jz : 0;
        const torque = bias[dof]-load + kp*(from[i]+delta*blend-q[c.leg_positions[i]]) + kd*(delta*rate-v[dof]);
        force[dof] = motorTorque(torque,v[dof],c.drive,c.brake);
      }
      const dof = c.wheel_dofs[k];
      force[dof] = motorTorque(.7*(this.command[0]/c.radius[k]-v[dof]), v[dof], c.hub, c.hub_peak);
    }
  }
}
