// The opponent: a small state machine that produces an honest sword path. No graphics in here.
import { Pose, v3, clamp, lerp, smooth } from './geom.js';
import { TIME, DIST, SPEED, CUT } from './tuning.js';
import { LINES, theirGuard, ward, WARDS, MIRROR } from './lines.js';

const EYES = 1.62, HILT = .55;       // eye height, and how far in front of the body the hands reach
const spin = v3(), was = v3();
export class Fighter {
  constructor(rand = Math.random) {
    this.rand = rand; this.speed = SPEED.start; this.floor = CUT.floor; this.loose = 1;      // loose: how much one attack differs from the next
    this.pose = new Pose(); this.want = new Pose(); this.from = new Pose(); this.last = new Pose();
    this.root = v3(0, 0, -DIST.guard); this.eyes = v3(); this.target = v3(); this.contact = new Pose(); this.axis = v3(); this.cut = v3();
    this.vel = v3(); this.omega = v3(); this.carryV = v3(); this.carryW = v3();               // momentum, carried from one movement into the next
    this.state = 'ready'; this.t = 0; this.clock = rand() * 9; this.line = 0; this.queue = []; this.blow = 0; this.landed = false; this.ward = 0; this.varied = false;
    this.twist = 0; this.hip = 0; this.lean = 0; this.sway = 0; this.home = DIST.guard; this.foot = { x: 0, z: 0, t: 0 }; this.way = this.vary();
    this.setEyes(); ward(this.ward, this.eyes, this.pose); this.want.copy(this.pose); this.last.copy(this.pose); this.rootFrom = this.root.z; this.rootX = 0; this.grab();
  }
  setEyes() { this.eyes.set(this.root.x, EYES - Math.abs(this.lean) * .1, this.root.z + this.lean * .16); }
  go(state) {
    if (state === 'recover' || state === 'stagger') { this.ward = this.varied ? this.rand() * WARDS.length | 0 : 0; this.queue.length = 0; }
    this.state = state; this.t = 0; this.rootFrom = this.root.z; this.rootX = this.root.x; this.grab(); this.carryV.copy(this.vel); this.carryW.copy(this.omega);
  }
  grab() { this.from.copy(this.pose); this.fx = this.from.hilt.x - this.root.x + this.rootX; this.fz = this.from.hilt.z - this.root.z + this.rootFrom; }
  blend(w, k) {                                    // ease from the last movement, carried along with the body so the hands keep hold
    this.from.hilt.x = this.fx + this.root.x - this.rootX; this.from.hilt.z = this.fz + this.root.z - this.rootFrom; w.mix(this.from, w, k);
  }
  dur(k) { return TIME[k] / (k === 'strike' || k === 'follow' ? Math.max(this.speed, this.floor) : this.speed); }
  get attacking() { return this.state === 'strike' || this.state === 'follow'; }
  get open() { return this.state === 'open' || this.state === 'recover' || this.state === 'stagger'; }
  vary() {                                         // no two attacks alike: tempo, size of wind-up, exact line, a hesitation now and then
    const r = () => (this.rand() * 2 - 1) * this.loose;
    return { tempo: 1 + r() * .22, coil: r() * .3, hand: r() * .06, x: r() * .025, y: r() * .025, tilt: r() * .14, hold: this.loose && this.rand() < .15 ? .08 + this.rand() * .12 : 0 };
  }

  begin(line, scale) { this.line = line; this.scale = scale; this.landed = false; this.feinting = false; this.blow++; this.way = this.vary(); if (scale < 1) this.way.hold = 0; this.go('tell'); }
  attack(line, quick = false, queue = []) { this.queue = [...queue]; this.begin(line, quick ? .65 : 1); }
  feint(show, real) { this.queue = []; this.begin(show, 1); this.real = real; this.feinting = true; }
  link() { this.begin(this.queue.shift(), TIME.link); }
  parry(line) { this.guardLine = line; this.go('parry'); }
  parried(strong) { this.strong = strong; this.go('recoil'); }
  hit() { this.go('stagger'); }

  // Work out where the blade meets the target, and lock it in. After this a step back makes the cut miss.
  aim(head) {
    const L = LINES[this.line], v = this.way, j = L.cut ? 1 : .4;
    this.target.set(head.x + L.at[0] + v.x * j, head.y + L.at[1] + v.y * j, head.z);
    this.rootTo = clamp(head.z - DIST.contact, -this.home, -this.home + DIST.lunge);
    const c = this.contact, k = lerp(this.root.x, this.target.x, L.cut ? .5 : .95);
    c.hilt.set(k - (L.cut ? L.cut[0] * .06 : 0), clamp(this.target.y - (L.id === 'over' ? .02 : .06), .85, 1.6), this.rootTo + HILT);
    c.dir.subVectors(this.target, c.hilt).normalize();
    if (L.cut) {
      const co = Math.cos(v.tilt), si = Math.sin(v.tilt); this.cut.set(L.cut[0] * co - L.cut[1] * si, L.cut[0] * si + L.cut[1] * co, 0);
      this.cut.addScaledVector(c.dir, -this.cut.dot(c.dir)).normalize(); this.axis.crossVectors(c.dir, this.cut).normalize();
    }
  }
  // The blade at an angle before (negative) or after contact, with the root at z.
  swing(theta, hands, z, out) {
    const L = LINES[this.line], v = this.way;
    if (!L.cut) {                                   // thrust: hands draw back to the hip, then drive along the line
      out.hilt.copy(this.contact.hilt); out.hilt.z = z + lerp(.12, HILT + .14, hands); out.hilt.x += (-.16 + v.hand) * (1 - hands); out.hilt.y -= (.12 + v.hand) * (1 - hands);
      out.dir.subVectors(this.target, out.hilt); out.dir.z = Math.max(out.dir.z, .5); out.dir.normalize(); return out;
    }
    const arc = Math.sin(Math.PI * clamp(hands, 0, 1)) * .07;                    // the hands travel on a curve, not a rail
    out.hilt.set(lerp(this.root.x - L.cut[0] * (.24 + v.hand), this.contact.hilt.x, hands), lerp(1.36 + v.hand - L.cut[1] * .3, this.contact.hilt.y, hands) + arc * .5, z + lerp(.24, HILT, hands) + arc * .4);
    if (theta > 0) out.hilt.addScaledVector(this.cut, .22 * theta);
    out.dir.copy(this.contact.dir).applyAxisAngle(this.axis, theta); return out;
  }
  // Whatever the sword was doing when the last movement ended, it keeps doing for a moment.
  carry(w) {
    const k = this.t * Math.exp(-this.t * 10); w.hilt.addScaledVector(this.carryV, k);
    const a = this.carryW.length(); if (a > .2) w.dir.applyAxisAngle(spin.copy(this.carryW).divideScalar(a), clamp(a * k, 0, .8)).normalize();
  }
  walk(dt, head) {                                  // never quite still: in and out of range, round to one side, up on the toes
    const f = this.foot; if ((f.t -= dt) <= 0) { f.t = .45 + this.rand() * .8; f.x = (this.rand() * 2 - 1) * .28 * this.loose; f.z = (this.rand() * 2 - 1) * .24 * this.loose; }
    const e = 1 - Math.exp(-dt * 4);
    this.root.z = lerp(this.root.z, clamp(head.z - DIST.guard, -this.home - .35, -this.home + .35) + f.z, e); this.root.x = lerp(this.root.x, clamp(head.x, -.4, .4) + f.x, e * .8);
  }

  step(dt, head) {
    // measure the momentum of the sword as it really moved, clashes included
    const e0 = .5; this.vel.lerp(was.subVectors(this.pose.hilt, this.last.hilt).divideScalar(dt), e0); this.omega.lerp(spin.crossVectors(this.last.dir, this.pose.dir).divideScalar(dt), e0); this.last.copy(this.pose);
    this.t += dt; this.clock += dt; const T = this.t, w = this.want, c = this.clock;
    let twist = 0, lean = 0, hip = null, rate = 14;
    const L = LINES[this.line], side = L.cut ? -L.cut[0] : -.6;
    switch (this.state) {
      case 'ready': {
        this.walk(dt, head); this.setEyes(); ward(this.ward, this.eyes, w); const a = .02 * this.loose;
        w.hilt.x += Math.sin(c * 1.9) * a; w.hilt.y += Math.sin(c * 2.7) * a * .8; w.dir.x += Math.sin(c * 2.3 + 1) * a * 3; w.dir.z += Math.cos(c * 1.7) * a * 3; w.dir.normalize();
        this.blend(w, smooth(T / .4)); this.carry(w); twist = Math.sin(c * 1.3) * .12; lean = Math.sin(c * 2.1) * .06; break;
      }
      case 'tell': {                                 // the feet and hips load first, the shoulders follow, the blade goes last
        const d = this.dur('tell') * this.scale * this.way.tempo, k = clamp(T / d, 0, 1), up = smooth(k * 1.06), late = Math.max(0, T - d);
        this.aim(head); const first = this.scale === 1;
        this.root.z = lerp(this.rootFrom, this.rootTo, (first ? .3 * smooth(k) - .1 * Math.sin(k * Math.PI) : .25 * k) + late * .5); this.setEyes();
        this.swing(-(2 + this.way.coil + .3 * k + late * 1.2), -.12 * k - late * .3, this.root.z, w); this.blend(w, up); this.carry(w);
        hip = side * smooth(k * 2.4) * .8; twist = side * smooth(k * 1.7) * 1.1; lean = -.3 * smooth(k * 1.5);
        if (T >= d + this.way.hold) this.go(this.feinting ? 'feint' : 'strike'); break;
      }
      case 'feint': {                                // start one line, throw another
        const d = this.dur('feint'), k = clamp(T / d, 0, 1);
        if (k > .35 && this.feinting) { this.line = this.real; this.feinting = false; this.grab(); this.carryV.copy(this.vel); this.carryW.copy(this.omega); }
        this.aim(head); this.root.z = lerp(this.rootFrom, this.rootTo, .2 * k); this.setEyes();
        if (this.feinting) { this.swing(-1.4, .35, this.root.z, w); this.blend(w, smooth(k / .35)); hip = -side * .4; twist = side * .3; }
        else { this.swing(-2.15, 0, this.root.z, w); this.blend(w, smooth((k - .35) / .65)); hip = twist = side * smooth((k - .35) / .4); }
        if (k >= 1) this.go('strike'); break;
      }
      case 'strike': {                               // hips turn, hands lead, the blade lags and then whips through
        const k = clamp(T / this.dur('strike'), 0, 1), h = 1 - (1 - k) ** 2, start = -(2.3 + this.way.coil);
        const whip = k < .18 ? -.25 * Math.sin(k / .18 * Math.PI) * .18 : ((k - .18) / .82) ** 1.7;
        this.root.z = lerp(this.rootFrom, this.rootTo, smooth(k * 1.15)); this.setEyes();
        this.swing(start * (1 - whip), L.cut ? h : k ** 1.6, this.root.z, w); this.blend(w, smooth(k / .3));
        hip = side * (.8 - 2 * Math.min(1, k * 1.7)); twist = side * (1.1 - 2.2 * k); lean = -.3 + 1.4 * smooth(k * 1.2); rate = 24;
        if (k >= 1) this.go('follow'); break;
      }
      case 'follow': {
        const k = clamp(T / this.dur('follow'), 0, 1);
        this.swing(1.2 * (1 - (1 - k) ** 2), 1, this.root.z, w); hip = -side; twist = -side * 1.2; lean = 1; rate = 24;
        if (k >= 1) { if (this.queue.length && !this.landed) this.link(); else this.go('recover'); } break;
      }
      case 'recoil': {                               // knocked back the way it came
        const more = this.queue.length, k = clamp(T / (this.dur('recoil') * (more ? .55 : 1)), 0, 1);
        this.swing(more ? -.9 : -1.25, more ? .6 : .4, this.root.z, w); this.blend(w, 1 - (1 - k) ** 3); twist = side * .6 * k; hip = side * .3; lean = more ? .5 : 1 - 1.7 * k;
        if (k >= 1) { if (more) this.link(); else this.go('open'); } break;
      }
      case 'open': {                                 // off balance: this is the player's moment
        w.copy(this.from); w.hilt.y -= .1 * smooth(T * 3); w.hilt.x += side * .06 * Math.sin(T * 5); this.carry(w); twist = side * .8; hip = side * .5; lean = -.75 + .3 * Math.sin(T * 6);
        if (T >= this.dur(this.strong ? 'openStrong' : 'openWeak')) this.go('recover'); break;
      }
      case 'recover': case 'stagger': {
        const k = clamp(T / this.dur(this.state), 0, 1), out = this.state === 'stagger' ? smooth(k * 1.6) : smooth(k);
        this.root.z = lerp(this.rootFrom, clamp(head.z, -.3, .3) - this.home, out); this.setEyes(); ward(this.ward, this.eyes, w);
        this.blend(w, smooth(k)); this.carry(w); lean = this.state === 'stagger' ? -Math.sin(k * Math.PI) * 1.4 : .5 * (1 - k); twist = this.state === 'stagger' ? Math.sin(k * 7) * .4 * (1 - k) : 0;
        if (k >= 1) this.go('ready'); break;
      }
      case 'parry': {
        const d = this.dur('parry'), k = clamp(T / d, 0, 1);
        this.setEyes(); theirGuard(this.guardLine, this.eyes, w); this.blend(w, smooth(k)); twist = (MIRROR[this.guardLine] % 2 ? .5 : -.5) * smooth(k * 2); lean = -.3; rate = 22;
        if (T > d + .32) this.go('ready'); break;
      }
    }
    const e = r => 1 - Math.exp(-dt * r); this.hip = lerp(this.hip, hip ?? twist * .5, e(rate * 1.5)); this.twist = lerp(this.twist, twist, e(rate)); this.lean = lerp(this.lean, lean, e(rate * .8));
  }
}
