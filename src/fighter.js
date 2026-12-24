// The opponent's mind and sword: a small state machine that produces an honest sword path, plus how the body should carry it. No graphics in here.
import { Pose, v3, clamp, lerp, smooth, slerpDir } from './geom.js';
import { TIME, DIST, SPEED, CUT } from './tuning.js';
import { LINES, theirGuard, MIRROR } from './lines.js';
import { OPPONENTS, hold } from './opponents.js';

const EYES = 1.62, HILT = .55;       // eye height, and how far in front of the body the hands reach
const spinV = v3(), was = v3(), X = v3(1, 0, 0), Y = v3(0, 1, 0);
export class Fighter {
  constructor(rand = Math.random, who = OPPONENTS.falk) {
    this.rand = rand; this.who = who; this.speed = SPEED.start; this.floor = CUT.floor; this.loose = 1;      // loose: how much one attack differs from the next
    this.pose = new Pose(); this.want = new Pose(); this.from = new Pose(); this.last = new Pose();
    this.home = who.dist; this.root = v3(0, 0, -this.home); this.eyes = v3(); this.target = v3(); this.contact = new Pose(); this.axis = v3(); this.cut = v3();
    this.vel = v3(); this.omega = v3(); this.carryV = v3(); this.carryW = v3();               // momentum, carried from one movement into the next
    this.state = 'ready'; this.t = 0; this.clock = rand() * 90; this.move = who.moves[0]; this.queue = []; this.blow = 0; this.landed = false; this.ward = 0; this.varied = false; this.wardT = 1; this.flourish = 0;
    // the body: angles in radians except hip and twist, which are shares of a full turn into the cut
    this.face = 0; this.spin = 0; this.hip = 0; this.twist = 0; this.pitch = who.pitch; this.roll = 0; this.sink = who.sink; this.reachOut = 0; this.lead = who.lead; this.stepDur = .2; this.way = this.vary();
    this.setEyes(); hold(who.wards[0], this.eyes, 0, this.pose); this.want.copy(this.pose); this.last.copy(this.pose); this.rootFrom = this.root.z; this.rootX = 0; this.grab();
  }
  get line() { return this.move.line; }
  setEyes() { this.eyes.set(this.root.x + Math.sin(this.face) * Math.sin(this.pitch) * .5, EYES - (1 - Math.cos(this.pitch)) * .6 - this.sink * .1, this.root.z + Math.sin(this.pitch) * .5); }
  go(state) {
    if (state === 'recover' || state === 'stagger') { this.ward = this.varied ? this.rand() * this.who.wards.length | 0 : 0; this.queue.length = 0; }
    if (state === 'strike' && ['pass', 'slope', 'change'].includes(this.move.step)) this.lead = this.lead === 'L' ? 'R' : 'L';      // the back foot comes through
    if (state === 'recover' && this.who.lead !== this.lead && (this.who.id === 'ren' || this.rand() < .7)) this.lead = this.who.lead;   // and usually goes back again
    this.state = state; this.t = 0; this.rootFrom = this.root.z; this.rootX = this.root.x; this.grab(); this.carryV.copy(this.vel); this.carryW.copy(this.omega);
  }
  grab() { this.from.copy(this.pose); this.fx = this.from.hilt.x - this.root.x + this.rootX; this.fz = this.from.hilt.z - this.root.z + this.rootFrom; }
  blend(w, k) {                                    // ease from the last movement, carried along with the body so the hands keep hold
    this.from.hilt.x = this.fx + this.root.x - this.rootX; this.from.hilt.z = this.fz + this.root.z - this.rootFrom; w.mix(this.from, w, k);
  }
  dur(k) {
    const f = this.who.feel, m = k === 'tell' ? f.windup : k === 'recover' ? f.recover : 1;
    return TIME[k] * m / (k === 'strike' || k === 'follow' ? Math.max(this.speed, this.floor) : this.speed);
  }
  get attacking() { return this.state === 'strike' || this.state === 'follow'; }
  get open() { return this.state === 'open' || this.state === 'recover' || this.state === 'stagger'; }
  vary() {                                         // no two attacks alike: tempo, size of wind-up, exact line, a hesitation now and then
    const r = () => (this.rand() * 2 - 1) * this.loose;
    return { tempo: 1 + r() * .22, coil: r() * .28, hand: r() * .06, x: r() * .025, y: r() * .025, tilt: r() * .13, hold: this.loose && this.rand() < .15 ? .08 + this.rand() * .12 : 0 };
  }
  noise(rate, seed) { const c = this.clock * rate; return (Math.sin(c + seed) + Math.sin(c * 1.73 + seed * 2.3) * .6 + Math.sin(c * .41 + seed * 4.1) * .5) / 1.6; }

  chooseMove(line) { const m = this.who.moves.filter(m => m.line === line); return m[this.rand() * m.length | 0] ?? this.who.moves[0]; }
  begin(line, scale) { this.move = this.chooseMove(line); this.scale = scale; this.landed = false; this.feinting = false; this.blow++; this.way = this.vary(); if (scale < 1) this.way.hold = 0; this.turning = scale === 1 && this.loose > 0 && this.rand() < this.who.spin; this.flourish = 0; this.go('tell'); }
  attack(line, quick = false, queue = []) { this.queue = [...queue]; this.begin(line, quick ? .65 : 1); }
  feint(show, real) { this.queue = []; this.begin(show, 1); this.turning = false; this.real = real; this.feinting = true; }
  link() { this.begin(this.queue.shift(), TIME.link); }
  parry(line) { this.guardLine = line; this.go('parry'); }
  parried(strong) { this.strong = strong; this.go('recoil'); }
  hit() { this.go('stagger'); }

  get cutDir() { return this.move.cut ?? LINES[this.line].cut; }
  // Work out where the blade meets the target, and lock it in. After this a step back makes the cut miss.
  aim(head) {
    const L = LINES[this.line], cut = this.cutDir, at = this.move.at ?? L.at, v = this.way, j = cut ? 1 : .4;
    this.target.set(head.x + at[0] + v.x * j, head.y + at[1] + v.y * j, head.z);
    this.rootTo = clamp(head.z - DIST.contact, -this.home, -this.home + DIST.lunge + .1);
    const off = this.move.step === 'slope' ? .2 : this.move.step === 'side' ? .26 : 0;               // step off the line, to the side the cut comes from
    this.rootToX = clamp(this.rootX - (cut ? Math.sign(cut[0]) * off : 0), head.x - .42, head.x + .42);
    const c = this.contact, k = lerp(this.rootToX, this.target.x, cut ? .5 : .95);
    c.hilt.set(k - (cut ? cut[0] * .06 : 0), clamp(this.target.y - (this.line === 4 ? .02 : .06), .85, 1.6), this.rootTo + HILT);
    c.dir.subVectors(this.target, c.hilt).normalize();
    if (cut) {
      const co = Math.cos(v.tilt), si = Math.sin(v.tilt); this.cut.set(cut[0] * co - cut[1] * si, cut[0] * si + cut[1] * co, 0);
      this.cut.addScaledVector(c.dir, -this.cut.dot(c.dir)).normalize(); this.axis.crossVectors(c.dir, this.cut).normalize();
    }
  }
  // The blade at an angle before (negative) or after contact, with the root at z.
  swing(theta, hands, z, out) {
    const cut = this.cutDir, v = this.way;
    if (!cut) {                                     // thrust: hands draw back to the hip, then drive along the line
      out.hilt.copy(this.contact.hilt); out.hilt.z = z + lerp(.12, HILT + .14, hands); out.hilt.x += (-.16 + v.hand) * (1 - hands); out.hilt.y -= (.12 + v.hand) * (1 - hands);
      out.dir.subVectors(this.target, out.hilt); out.dir.z = Math.max(out.dir.z, .5); out.dir.normalize(); return out;
    }
    const arc = Math.sin(Math.PI * clamp(hands, 0, 1)) * .07;                    // the hands travel on a curve, not a rail
    out.hilt.set(lerp(this.root.x - cut[0] * (.24 + v.hand), this.contact.hilt.x, hands), lerp(1.36 + v.hand + this.who.raise * Math.max(0, -cut[1]) - cut[1] * .3, this.contact.hilt.y, hands) + arc * .5, z + lerp(.24, HILT, hands) + arc * .4);
    if (theta > 0) out.hilt.addScaledVector(this.cut, .22 * theta);
    out.dir.copy(this.contact.dir).applyAxisAngle(this.axis, theta); return out;
  }
  // Whatever the sword was doing when the last movement ended, it keeps doing for a moment.
  carry(w) {
    const k = this.t * Math.exp(-this.t * 10); w.hilt.addScaledVector(this.carryV, k);
    const a = this.carryW.length(); if (a > .2) w.dir.applyAxisAngle(spinV.copy(this.carryW).divideScalar(a), clamp(a * k, 0, .8)).normalize();
  }

  step(dt, head) {
    this.vel.lerp(was.subVectors(this.pose.hilt, this.last.hilt).divideScalar(dt), .5); this.omega.lerp(spinV.crossVectors(this.last.dir, this.pose.dir).divideScalar(dt), .5); this.last.copy(this.pose);
    this.t += dt; this.clock += dt; const T = this.t, w = this.want, W = this.who, cad = W.cadence, live = W.sway;
    const cut = this.cutDir, side = cut ? -cut[0] : -.6, down = cut ? Math.max(0, -cut[1]) : .5;
    // resting rhythm: never still. Everything below adds to it.
    let hip = this.noise(2.5 * cad, 1) * .62 * W.hips, twist = this.noise(2.5 * cad, .45) * .5 * W.hips, pitch = W.pitch + this.noise(1.9 * cad, 3) * .07 * live, roll = this.noise(2.2 * cad, 2) * .07 * live, sink = W.sink + this.noise(3.1 * cad, 5) * .14 * live, reachOut = 0, rate = 13;
    const face = Math.atan2(head.x - this.root.x, head.z - this.root.z); this.face = lerp(this.face, face, 1 - Math.exp(-dt * 10)); this.stepDur = .2;
    switch (this.state) {
      case 'ready': {
        const e = 1 - Math.exp(-dt * 5);                                                       // prowling: in and out of range, round to one side
        this.root.z = lerp(this.root.z, clamp(head.z - W.dist, -this.home - .35, -this.home + .35) + this.noise(1.7 * cad, 7) * .17 * live, e);
        this.root.x = lerp(this.root.x, clamp(head.x, -.4, .4) + this.noise(1.15 * cad, 9) * .24 * live, e);
        if ((this.wardT -= dt) <= 0) { const [a, b] = W.wardEvery; this.wardT = a + this.rand() * (b - a); if (this.varied && T > .4) { this.ward = this.rand() * W.wards.length | 0; this.rootFrom = this.root.z; this.rootX = this.root.x; this.grab(); this.t = 0; this.carryV.copy(this.vel); this.carryW.copy(this.omega); if (this.rand() < W.flourish) this.flourish = .6; if (W.id === 'nova' && this.rand() < .4) this.lead = this.lead === 'L' ? 'R' : 'L'; } }
        this.setEyes(); hold(W.wards[this.ward], this.eyes, this.face, w); w.hilt.x += this.noise(2.1 * cad, 4) * .03; w.hilt.y += this.noise(2.6 * cad, 6) * .025; w.dir.x += this.noise(2.3 * cad, 8) * .1; w.dir.z += this.noise(1.9 * cad, 1.5) * .09; w.dir.normalize();
        this.blend(w, smooth(this.t / .38)); this.carry(w);
        if (this.flourish > 0) { this.flourish = Math.max(0, this.flourish - dt); w.dir.applyAxisAngle(X, Math.PI * 2 * smooth(1 - this.flourish / .6)).normalize(); hip += .5; }
        break;
      }
      case 'tell': {                                 // the feet and hips load first, the shoulders follow, the blade goes last
        const d = Math.max(.21, this.dur('tell') * this.scale * this.way.tempo * (this.turning ? 1.35 : 1)), k = clamp(T / d, 0, 1), up = smooth(k * 1.06), late = Math.max(0, T - d), first = this.scale === 1;
        this.aim(head); const load = smooth(k * 1.8);
        this.root.z = lerp(this.rootFrom, this.rootTo, (first ? W.push * smooth(k) ** 1.5 - .1 * Math.sin(k * Math.PI) * (1 - W.push) : .3 * k) + late * .5); this.root.x = lerp(this.rootX, this.rootToX, .25 * smooth(k)); this.setEyes();
        this.swing(-(W.coil - .3 + this.way.coil + .3 * k + late * 1.2), -.12 * k - late * .3, this.root.z, w); this.blend(w, up); this.carry(w);
        hip = lerp(hip, side * .95, load); twist = lerp(twist, side * 1.15, smooth(k * 1.4)); pitch = lerp(pitch, W.pitch - .16 * (.4 + W.bend) * down, load); roll = lerp(roll, -side * .22 * (.4 + W.bend), load); sink = lerp(sink, W.sink + .45 * (.3 + W.bend), load);
        if (this.turning) { this.spin = Math.PI * 2 * smooth(k) * -Math.sign(side || 1); was.subVectors(w.hilt, this.root).setY(0).applyAxisAngle(Y, this.spin); w.hilt.x = this.root.x + was.x; w.hilt.z = this.root.z + was.z; w.dir.applyAxisAngle(Y, this.spin); }
        if (T >= d + this.way.hold) { this.spin = 0; this.turning = false; this.go(this.feinting ? 'feint' : 'strike'); } break;
      }
      case 'feint': {                                // start one line, throw another
        const d = this.dur('feint'), k = clamp(T / d, 0, 1);
        if (k > .35 && this.feinting) { this.move = this.chooseMove(this.real); this.feinting = false; this.grab(); this.carryV.copy(this.vel); this.carryW.copy(this.omega); }
        this.aim(head); this.root.z = lerp(this.rootFrom, this.rootTo, .2 * k); this.setEyes();
        if (this.feinting) { this.swing(-1.4, .35, this.root.z, w); this.blend(w, smooth(k / .35)); hip = -side * .5; twist = side * .3; }
        else { this.swing(-W.coil, 0, this.root.z, w); this.blend(w, smooth((k - .35) / .65)); hip = twist = side * smooth((k - .35) / .4); }
        sink = W.sink + .3; if (k >= 1) this.go('strike'); break;
      }
      case 'strike': {                               // back leg drives, hips turn, hands lead, the blade lags and then whips through as the foot lands
        const D = this.dur('strike'), k = clamp(T / D, 0, 1), h = 1 - (1 - k) ** 2, start = -(W.coil + this.way.coil);
        const whip = k < .18 ? -.045 * Math.sin(k / .18 * Math.PI) : ((k - .18) / .82) ** 1.7; this.stepDur = D * .95;
        this.root.z = lerp(this.rootFrom, this.rootTo, smooth(k * 1.12)); this.root.x = lerp(this.rootX, this.rootToX, smooth(k)); this.setEyes();
        this.swing(start * (1 - whip), cut ? h : k ** 1.6, this.root.z, w); this.blend(w, smooth(k / .3));
        hip = side * (.95 - 2.1 * smooth(k * 1.7)); twist = side * (1.15 - 2.3 * smooth(k * 1.15)); pitch = W.pitch - .1 + (W.bend * (.55 + .45 * down) + .1) * smooth(k * 1.1); roll = side * .3 * W.bend * smooth(k); sink = W.sink + .35 + .5 * W.bend * k; reachOut = smooth(k * 1.2); rate = 30;
        if (k >= 1) this.go('follow'); break;
      }
      case 'follow': {
        const k = clamp(T / this.dur('follow'), 0, 1);
        this.swing(1.2 * (1 - (1 - k) ** 2), 1, this.root.z, w); this.setEyes(); hip = -side * 1.15; twist = -side * 1.3; pitch = W.pitch + W.bend * (.7 + .55 * down); roll = side * .3 * W.bend; sink = W.sink + .35 + .6 * W.bend; reachOut = 1; rate = 28;
        if (k >= 1) { if (this.queue.length && !this.landed) this.link(); else this.go('recover'); } break;
      }
      case 'recoil': {                               // knocked back the way it came
        const more = this.queue.length, k = clamp(T / (this.dur('recoil') * (more ? .55 : 1)), 0, 1);
        this.swing(more ? -.9 : -1.25, more ? .6 : .4, this.root.z, w); this.blend(w, 1 - (1 - k) ** 3); twist = side * .7 * k; hip = side * .4 * k; pitch = more ? W.pitch + .1 : W.pitch - .22 * k; roll = -side * .15 * k; reachOut = 1 - k; rate = 26;
        if (k >= 1) { if (more) this.link(); else this.go('open'); } break;
      }
      case 'open': {                                 // off balance: this is the player's moment
        w.copy(this.from); w.hilt.y -= .1 * smooth(T * 3); w.hilt.x += side * .06 * Math.sin(T * 5); this.root.z = this.rootFrom - .06 * smooth(T * 3); this.carry(w); twist = side * .9 + Math.sin(T * 7) * .2; hip = side * .5 - Math.sin(T * 6) * .35; pitch = -.04 + .14 * Math.sin(T * 6); roll = side * -.16 + .08 * Math.sin(T * 5); sink = W.sink + .3; rate = 18;
        if (T >= this.dur(this.strong ? 'openStrong' : 'openWeak')) this.go('recover'); break;
      }
      case 'recover': case 'stagger': {
        const hurt = this.state === 'stagger', k = clamp(T / this.dur(this.state), 0, 1), out = smooth(k * (hurt ? 1.6 : 1.2));
        this.root.z = lerp(this.rootFrom, clamp(head.z, -.3, .3) - this.home, out); this.root.x = lerp(this.rootX, clamp(head.x, -.4, .4) + this.noise(1.15 * cad, 9) * .24 * live, smooth(k)); this.setEyes(); hold(W.wards[this.ward], this.eyes, this.face, w);
        this.blend(w, smooth(k)); this.carry(w); const s = Math.sin(k * Math.PI);
        if (hurt) { pitch = -.35 * s; twist += Math.sin(k * 7) * .8 * (1 - k); hip += Math.cos(k * 6) * .7 * (1 - k); roll = .25 * s * Math.sign(side || 1); sink = W.sink + .6 * s; } else { pitch = lerp(W.pitch + W.bend * .5, pitch, smooth(k * 1.5)); hip = lerp(-side * .6, hip, k); sink += .3 * s; }
        rate = 16; if (k >= 1) this.go('ready'); break;
      }
      case 'parry': {
        const d = this.dur('parry'), k = clamp(T / d, 0, 1), s = MIRROR[this.guardLine] % 2 ? 1 : -1;
        this.root.z = this.rootFrom - .1 * smooth(k); this.root.x = this.rootX - s * .08 * smooth(k); this.setEyes(); theirGuard(this.guardLine, this.eyes, w); this.blend(w, smooth(k)); twist = s * .7 * smooth(k * 2); hip = s * .8 * smooth(k * 2.5); pitch = W.pitch - .08; roll = s * .1; sink = W.sink + .4; rate = 26;
        if (T > d + .32) this.go('ready'); break;
      }
    }
    if (!this.attacking) { const a = Math.acos(clamp(this.pose.dir.dot(w.dir), -1, 1)), most = 34 * dt; if (a > most) slerpDir(this.pose.dir, w.dir, most / a, w.dir); }   // wrists have limits
    const e = r => 1 - Math.exp(-dt * r); this.hip = lerp(this.hip, hip, e(rate * 1.4)); this.twist = lerp(this.twist, twist, e(rate)); this.pitch = lerp(this.pitch, pitch, e(rate * .9)); this.roll = lerp(this.roll, roll, e(rate * .8)); this.sink = lerp(this.sink, sink, e(rate)); this.reachOut = lerp(this.reachOut, reachOut, e(rate));
  }
}
