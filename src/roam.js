// Where the fighter is in the room. The duel itself is worked out as if he were straight ahead of the player; this frame turns and shifts
// that view, so he can circle, chase and give ground while his sword work stays exactly the same.
import { v3, clamp } from './geom.js';
const Y = v3(0, 1, 0);
export class Frame {
  constructor(x = 0, z = 0, yaw = 0) { this.x = x; this.z = z; this.yaw = yaw; }
  copy(f) { this.x = f.x; this.z = f.z; this.yaw = f.yaw; return this; }
  // points and directions, room to duel and back
  into(p, o = p) { o.copy(p); o.x -= this.x; o.z -= this.z; return o.applyAxisAngle(Y, -this.yaw); }
  out(p, o = p) { o.copy(p).applyAxisAngle(Y, this.yaw); o.x += this.x; o.z += this.z; return o; }
  poseInto(p, o) { this.into(p.hilt, o.hilt); o.dir.copy(p.dir).applyAxisAngle(Y, -this.yaw); return o; }
  poseOut(p, o) { this.out(p.hilt, o.hilt); o.dir.copy(p.dir).applyAxisAngle(Y, this.yaw); return o; }
}
const FREE = { ready: 1, recover: 1, tell: .7, follow: .3, recoil: .4, stagger: .5, open: .15 }, toward = (a, b, most) => a + clamp(b - a, -most, most);
export class Roam extends Frame {
  constructor(who, rand, at, on) {
    super(at?.x, at?.z, at?.yaw); this.who = who; this.rand = rand; this.on = on; this.side = 0; this.push = 0; this.way = rand() < .5 ? -1 : 1; this.turnIn = .6; this.rest = 0; this.wasX = null; this.lateral = 0; this.was = new Frame();
  }
  // head: the player's head in the room. drift: filled with his own speed over the floor, as the duel sees it. Returns true if the frame moved.
  step(dt, head, f, drift) {
    drift.set(0, 0, 0); if (!this.on) return false;
    const S = this.who.skill, M = this.who.roam, free = FREE[f.state] ?? 0, r = -f.root.z, c = Math.cos(this.yaw), s = Math.sin(this.yaw), dx = head.x - this.x, dz = head.z - this.z, ex = c * dx - s * dz, ez = s * dx + c * dz; this.was.copy(this);
    if (this.wasX) { const vx = (head.x - this.wasX.x) / dt, vz = (head.z - this.wasX.z) / dt; this.lateral += (clamp(c * vx - s * vz, -3, 3) - this.lateral) * Math.min(1, dt * 5); } (this.wasX ??= v3()).copy(head);
    // circling: pick a way round, change it now and then, stop to think, and at the higher ranks step across to cut you off
    if ((this.turnIn -= dt) <= 0) { const [a, b] = M.every; this.turnIn = a + this.rand() * (b - a); this.rest = this.rand() < M.pause ? 1 : 0; if (this.rand() < .55) this.way *= -1; }
    let want = this.rest ? 0 : this.way * S.circle; if (Math.abs(this.lateral) > .35) want += Math.sign(this.lateral) * S.circle * M.hunt;
    const edge = S.arc * Math.PI / 180; if (this.yaw > edge) { want = Math.max(.4, S.circle); this.way = 1; } else if (this.yaw < -edge) { want = -Math.max(.4, S.circle); this.way = -1; }
    this.side = toward(this.side, clamp(want, -1.5, 1.5) * free, dt * (free ? 5 : 11));
    // chasing and giving ground: he keeps his distance as you come and go
    const dead = e => Math.abs(e) < .1 ? 0 : e - Math.sign(e) * .1, chase = clamp(dead(ez) * 4, -M.yield * S.chase, S.chase);
    this.push = toward(this.push, chase * (f.state === 'tell' ? 0 : free), dt * (free ? 7 : 14));
    const vx = clamp(dead(ex) * 5, -3, 3) * (f.state === 'strike' ? 0 : free), w = clamp((vx - this.side) / Math.max(1, r), -2.4, 2.4), slide = vx - w * r;
    this.x += (c * vx + s * this.push) * dt; this.z += (-s * vx + c * this.push) * dt; this.yaw += w * dt; drift.set(slide, 0, this.push);
    return vx || w || this.push;
  }
  // Something standing still in the room, before and after the frame moved.
  keep(p) { this.was.out(p); return this.into(p); }
  keepDir(d) { return d.applyAxisAngle(Y, this.was.yaw - this.yaw); }
}
