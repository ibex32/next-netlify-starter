// The opponent's mind and sword: a small state machine that produces an honest sword path, plus how the body should carry it. No graphics in here.
import { Pose, v3, clamp, lerp, smooth, slerpDir } from './geom.js';
import { TIME, DIST } from './tuning.js';
import { LINES, MIRROR } from './lines.js';
import { OPPONENTS, hold } from './opponents.js';
import { ik, elbow } from './body.js';

const REACH = 1.88;                   // radians: how far a wrist lets the blade stand off the forearm
const EYES = 1.62, HILT = .55;       // eye height, and how far in front of the body the hands reach
const sh = v3(), el = v3(), ha = v3(), po = v3(), fore = v3();
const spinV = v3(), was = v3(), X = v3(1, 0, 0), Y = v3(0, 1, 0);
export class Fighter {
  constructor(rand = Math.random, who = OPPONENTS.falk) {
    this.rand = rand; this.who = who; this.skill = who.skill; this.speed = who.skill.speed; this.slow = 0; this.loose = 1;      // loose: how much one attack differs from the next
    this.pose = new Pose(); this.want = new Pose(); this.from = new Pose(); this.last = new Pose();
    this.home = who.dist; this.root = v3(0, 0, -this.home); this.eyes = v3(); this.target = v3(); this.contact = new Pose(); this.block = new Pose(); this.threat = null; this.axis = v3(); this.cut = v3();
    this.rv = v3(); this.toLand = null; this.drift = v3(); this.back = 0; this.hang = 0; this.passed = true;          // how fast the body is travelling, and when the attacking foot must land
    this.vel = v3(); this.omega = v3(); this.carryV = v3(); this.carryW = v3();               // momentum, carried from one movement into the next
    this.state = 'ready'; this.t = 0; this.clock = rand() * 90; this.move = who.moves[0]; this.queue = []; this.blow = 0; this.landed = false; this.ward = 0; this.varied = false; this.wardT = 1; this.flourish = 0;
    // the body: angles in radians except hip and twist, which are shares of a full turn into the cut
    this.face = 0; this.spin = 0; this.hip = 0; this.twist = 0; this.pitch = who.pitch; this.roll = 0; this.sink = who.sink; this.reachOut = 0; this.lead = who.lead; this.way = this.vary(); this.lineX = 0; this.answer = null; this.met = 0; this.fall = 0; this.wary = 0;
    this.setEyes(); hold(who.wards[0], this.eyes, 0, this.pose); this.want.copy(this.pose); this.last.copy(this.pose); this.rootFrom = this.root.z; this.rootX = 0; this.grab();
  }
  get line() { return this.move.line; }
  setEyes() { this.eyes.set(this.root.x + Math.sin(this.face) * Math.sin(this.pitch) * .5, EYES - (1 - Math.cos(this.pitch)) * .6 - this.sink * .1, this.root.z + Math.sin(this.pitch) * .5); }
  go(state) {
    if (state === 'recover' || state === 'stagger') { this.ward = this.varied ? this.rand() * this.who.wards.length | 0 : 0; this.queue.length = 0; }
    if (state === 'recover' && this.who.lead !== this.lead && (this.who.side > .5 || this.rand() < .7)) this.lead = this.who.lead;   // and usually goes back again
    this.state = state; this.t = 0; this.rootFrom = this.root.z; this.rootX = this.root.x; this.grab(); this.carryV.copy(this.vel); this.carryW.copy(this.omega);
  }
  grab() { this.from.copy(this.pose); this.fx = this.from.hilt.x - this.root.x + this.rootX; this.fz = this.from.hilt.z - this.root.z + this.rootFrom; }
  blend(w, k) {                                    // ease from the last movement, carried along with the body so the hands keep hold
    this.from.hilt.x = this.fx + this.root.x - this.rootX; this.from.hilt.z = this.fz + this.root.z - this.rootFrom; w.mix(this.from, w, k);
  }
  dur(k) {
    const s = this.skill; if (k === 'strike' || k === 'follow') return TIME[k] / (this.slow || s.cut * this.speed / s.speed);
    return TIME[k] * (k === 'tell' ? this.who.windup : 1) / this.speed;
  }
  get attacking() { return this.state === 'strike' || this.state === 'follow'; }
  get helpless() { return ['recoil', 'stagger', 'fall', 'follow', 'strike'].includes(this.state) || (this.state === 'open' && this.t < this.skill.open + (this.perfect ? .35 : 0)); }       // cannot save himself yet
  get open() { return this.state === 'open' || this.state === 'recover' || this.state === 'stagger'; }
  vary() {                                         // no two attacks alike: tempo, size of wind-up, exact line, a hesitation now and then
    const r = () => (this.rand() * 2 - 1) * this.loose;
    return { tempo: 1 + r() * .22, coil: r() * .28, hand: r() * .06, x: r() * .025, y: r() * .025, tilt: r() * .13, hold: this.loose && this.rand() < .15 ? .08 + this.rand() * .12 : 0 };
  }
  noise(rate, seed) { const c = this.clock * rate; return (Math.sin(c + seed) + Math.sin(c * 1.73 + seed * 2.3) * .6 + Math.sin(c * .41 + seed * 4.1) * .5) / 1.6; }

  chooseMove(line) { const m = this.who.moves.filter(m => m.line === line); return m[this.rand() * m.length | 0] ?? this.who.moves[0]; }
  // Travel. Real fighters peak near 2.5 m/s, so nobody here goes faster for long.
  glide(dt, x, z, max = 2.3, push = 15) {
    const d = was.set((x - this.root.x) * 5.5, 0, (z - this.root.z) * 5.5); if (d.length() > max) d.setLength(max); d.sub(this.rv); if (d.length() > push * dt) d.setLength(push * dt); this.rv.add(d); this.root.addScaledVector(this.rv, dt);
  }
  arrive(dt, x, z, left, speed) {                  // be there in `left` seconds, still moving at `speed`
    if (left <= dt * 1.5) { this.rv.set((x - this.root.x) / dt, 0, (z - this.root.z) / dt).clampLength(0, 3); this.root.x = x; this.root.z = z; return; }
    const a = (e, v, end) => (6 * e - (4 * v + 2 * end) * left) / (left * left); this.rv.x += a(x - this.root.x, this.rv.x, 0) * dt; this.rv.z += a(z - this.root.z, this.rv.z, speed) * dt; this.root.addScaledVector(this.rv, dt);
  }
  begin(line, scale, spin = false) { this.move = this.chooseMove(line); this.scale = scale; this.landed = false; this.feinting = false; this.blow++; this.way = this.vary(); if (scale !== 1) this.way.hold = 0; this.turning = spin || (scale === 1 && this.loose > 0 && this.rand() < this.who.spin); this.passed = false; this.flourish = 0; this.go('tell'); }
  attack(line, queue = []) { this.queue = [...queue]; this.begin(line, 1); }
  feint(show, real) { this.queue = []; this.begin(show, 1); this.turning = false; this.real = real; this.feinting = true; }
  link() { const l = this.queue.shift(); this.begin(l, l === 5 ? TIME.point : TIME.link); }
  parry(line, answer = null) { this.guardLine = line; this.answer = answer; this.met = 0; this.threat = null; this.go('parry'); }
  // Put the blade across the path of the cut: at right angles to it, between it and his chest, hilt low.
  cross(cut) {
    const c = this.block, under = cut.hilt.y + cut.dir.y * 1.02 < this.eyes.y - .8, mid = spinV.copy(this.eyes).setY(this.eyes.y - (under ? .85 : .3)), along = clamp(was.subVectors(mid, cut.hilt).dot(cut.dir), .1, 1.02); was.copy(cut.hilt).addScaledVector(cut.dir, along).sub(mid);
    const far = was.length(); was.divideScalar(far || 1); if (was.z < .25) { was.z = .25; was.normalize(); }
    c.dir.crossVectors(cut.dir, was); if (c.dir.lengthSq() < .01) c.dir.set(.2, 1, .2); c.dir.normalize(); if (under ? c.dir.y > 0 : c.dir.y < -.25 || (Math.abs(c.dir.y) <= .25 && c.dir.x < 0)) c.dir.negate();
    c.hilt.copy(mid).addScaledVector(was, clamp(far * .7, .3, .46)).addScaledVector(c.dir, -.42); mid.y = this.eyes.y - .35; was.subVectors(c.hilt, mid); const l = was.length(); if (l > .5) c.hilt.copy(mid).addScaledVector(was, .5 / l); this.low = under;
  }
  slip(answer) { this.answer = answer; this.away = this.rand() < .5 ? -1 : 1; this.queue = []; this.go('slip'); }          // let the cut go by, then answer it
  counter() { const a = this.answer; this.answer = null; this.queue = []; this.answered = a; this.begin(a.line, a.line === 5 ? TIME.point : TIME.link, a.spin); }
  parried(strong, perfect = false) { this.strong = strong; this.perfect = perfect; if (perfect) this.again = 0; if (perfect) { this.queue = []; this.rv.z = -.3; } else if (!this.queue.length) this.rv.z = -.9; this.go('recoil'); }
  die() { this.queue = []; this.rv.set(0, 0, -.7); this.go('fall'); }
  hit() { this.rv.z = -1.8; this.go('stagger'); }

  get wind() { const c = this.cutDir; return Math.min(this.who.coil + this.way.coil, c ? 1.8 + .35 * Math.abs(c[1]) : 2); }          // how far round the blade is loaded: a flat cut cannot start from behind his back
  get cutDir() { return this.move.cut ?? LINES[this.line].cut; }
  // Work out where the blade meets the target, and lock it in. After this a step back makes the cut miss.
  aim(head) {
    const L = LINES[this.line], cut = this.cutDir, at = this.move.at ?? L.at, v = this.way, j = cut ? 1 : .4;
    this.target.set(head.x + at[0] + v.x * j, head.y + at[1] * (this.line > 5 ? head.y / 1.65 : 1) + v.y * j, head.z);
    this.rootTo = clamp(head.z - DIST.contact, -this.home, -this.home + DIST.lunge + .1);
    const off = this.move.step === 'slope' ? .2 : this.move.step === 'side' ? .26 : 0;               // step off the line, to the side the cut comes from
    this.rootToX = clamp(this.lineX - (cut ? Math.sign(cut[0]) * off : 0), head.x - .42, head.x + .42);
    const c = this.contact, k = lerp(this.rootToX, this.target.x, cut ? .5 : .95);
    c.hilt.set(k - (cut ? cut[0] * .06 : 0), clamp(this.target.y - (this.line === 4 ? .02 : .06), this.line > 5 ? .47 * head.y : .85, 1.6), this.rootTo + HILT);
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
    // The arms make the cut. Hands start by the shoulder, over the head or at the hip, so where they load tells you what is coming.
    const arc = Math.sin(Math.PI * clamp(hands, 0, 1)), down = Math.max(0, -cut[1]), h = clamp(hands, -.2, 1);
    out.hilt.set(lerp(this.root.x - cut[0] * (.36 + v.hand), this.contact.hilt.x, h), lerp(1.3 + v.hand + this.who.raise * down * .5 - cut[1] * .42, this.contact.hilt.y, h) + arc * .05 * down, z + lerp(.17 + .05 * down, HILT, h) + arc * .07);
    if (theta > 0) { const t = Math.min(theta, 1.7); out.hilt.addScaledVector(this.cut, .24 * t); out.hilt.z -= .09 * t * t; }      // and carry on through, swinging in towards the body
    out.dir.copy(this.contact.dir).applyAxisAngle(this.axis, theta);
    if (theta < 0 && this.arm(out.hilt)) {                                        // load only as far as the wrist allows, always in the plane of the cut
      const ease = .3 * clamp(1 + theta / .8, 0, 1); let t = theta; for (let i = 0; i < 14 && fore.angleTo(out.dir) > REACH + ease && t < -.1; i++) { t *= .9; out.dir.copy(this.contact.dir).applyAxisAngle(this.axis, t); }
    }
    const low = (.05 - out.hilt.y) / 1.02; if (out.dir.y < low) { const flat = Math.hypot(out.dir.x, out.dir.z) || 1, k = Math.sqrt(1 - low * low) / flat; out.dir.set(out.dir.x * k, low, out.dir.z * k); }          // the tip skims the floor, never enters it
    return out;
  }
  // A wrist only bends so far. The blade can lie along the forearm or stand up off it, but never fold back over it.
  arm(hilt) { const S = sh, b = this.body; if (!b || b.first) return false; S.copy(b.shR).add(this.root).sub(b.at); ik(S, hilt, .31, .30, elbow(hilt, S, -1, this.face + this.spin, po), el, ha); fore.subVectors(hilt, el).normalize(); return true; }
  wrist(w) {
    if (!this.arm(w.hilt)) return; const a = fore.angleTo(w.dir); if (a > REACH) slerpDir(fore, w.dir, REACH / a, w.dir);
  }
  // Whatever the sword was doing when the last movement ended, it keeps doing for a moment.
  carry(w) {
    const k = this.t * Math.exp(-this.t * 9); w.hilt.addScaledVector(this.carryV, k);
    const a = this.carryW.length(); if (a > .2) w.dir.applyAxisAngle(spinV.copy(this.carryW).divideScalar(a), clamp(a * k, 0, .8)).normalize();
  }

  step(dt, head) {
    this.vel.lerp(was.subVectors(this.pose.hilt, this.last.hilt).divideScalar(dt), .5); this.omega.lerp(spinV.crossVectors(this.last.dir, this.pose.dir).divideScalar(dt), .5); this.last.copy(this.pose);
    const pinned = this.pose.dir.angleTo(this.want.dir) > .5;                                       // your blade is holding his back
    const cutting = this.attacking;
    this.t += dt; this.clock += dt; const T = this.t, w = this.want, W = this.who, cad = W.cadence, live = W.sway;
    const low = this.line > 5 && ['tell', 'strike', 'follow'].includes(this.state) ? .7 : 0;               // he gets down to go for the legs
    const cut = this.cutDir, side = cut ? -cut[0] : -.6, down = cut ? Math.max(0, -cut[1]) : .5;
    // resting rhythm: never still. Everything below adds to it.
    let hip = this.noise(2.5 * cad, 1) * .62 * W.hips, twist = this.noise(2.5 * cad, .45) * .5 * W.hips, pitch = W.pitch + this.noise(1.9 * cad, 3) * .07 * live, roll = this.noise(2.2 * cad, 2) * .07 * live, sink = W.sink + this.noise(3.1 * cad, 5) * .14 * live, reachOut = 0, rate = 13;
    const face = Math.atan2(head.x - this.root.x, head.z - this.root.z); this.face = lerp(this.face, face, 1 - Math.exp(-dt * 10)); this.toLand = null;
    const homeX = clamp(head.x, -.4, .4) + this.noise(1.15 * cad, 9) * .24 * live, homeZ = clamp(head.z - W.dist, -this.home - .35, -this.home + .35) - (this.hang = lerp(this.hang, this.back, 1 - Math.exp(-dt * 4))) - this.wary + this.noise(1.7 * cad, 7) * .17 * live;
    switch (this.state) {
      case 'ready': {
        this.glide(dt, homeX, homeZ);                                                        // prowling: in and out of range, round to one side
        if ((this.wardT -= dt) <= 0) { const [a, b] = W.wardEvery; this.wardT = a + this.rand() * (b - a); if (this.varied && T > .4) { this.ward = this.rand() * W.wards.length | 0; this.rootFrom = this.root.z; this.rootX = this.root.x; this.grab(); this.t = 0; this.carryV.copy(this.vel); this.carryW.copy(this.omega); if (this.rand() < W.flourish) this.flourish = .6; if (W.flourish > .3 && this.rand() < .4) this.lead = this.lead === 'L' ? 'R' : 'L'; } }
        this.setEyes(); hold(W.wards[this.ward], this.eyes, this.face, w); w.hilt.x += this.noise(2.1 * cad, 4) * .03; w.hilt.y += this.noise(2.6 * cad, 6) * .025; w.dir.x += this.noise(2.3 * cad, 8) * .1; w.dir.z += this.noise(1.9 * cad, 1.5) * .09; w.dir.normalize();
        this.blend(w, smooth(this.t / .38)); this.carry(w);
        if (this.flourish > 0) { this.flourish = Math.max(0, this.flourish - dt); w.dir.applyAxisAngle(X, Math.PI * 2 * smooth(1 - this.flourish / .6)).normalize(); hip += .5; }
        break;
      }
      case 'tell': {                                 // the feet and hips load first, the shoulders follow, the blade goes last
        const d = Math.max(.21, this.need ?? 0, this.dur('tell') * this.scale * this.way.tempo * (this.turning ? 1.35 : 1)), k = clamp(T / d, 0, 1), up = smooth(k * 1.06), late = Math.max(0, T - d), first = this.scale === 1;
        if (T <= dt * 1.5) this.lineX = this.root.x; this.aim(head); if (T <= dt * 1.5) this.need = Math.hypot(this.rootTo - this.root.z, this.rootToX - this.root.x) / 2.5 - this.dur('strike'); const load = smooth(k * 1.8); this.toLand = d + this.way.hold - T + this.dur('strike');
        if (first && k < W.load) this.glide(dt, this.lineX, this.rootFrom - .06); else this.arrive(dt, this.rootToX, this.rootTo, this.toLand, .7); this.setEyes();
        if (!this.passed && this.toLand < .34 && ['pass', 'slope', 'change'].includes(this.move.step)) { this.passed = true; this.lead = this.lead === 'L' ? 'R' : 'L'; }      // the back foot comes through
        this.swing(-(this.wind - .3 + .3 * k + Math.min(.25, late * 1.2)), -.12 * k - late * .3, this.root.z, w); this.blend(w, up); this.carry(w);
        hip = lerp(hip, side * .95, load); twist = lerp(twist, side * 1.15, smooth(k * 1.4)); pitch = lerp(pitch, W.pitch - .16 * (.4 + W.bend) * down, load); roll = lerp(roll, -side * .22 * (.4 + W.bend), load); sink = lerp(sink, W.sink + .45 * (.3 + W.bend), load);
        if (this.turning) { this.spin = Math.PI * 2 * smooth(k) * -Math.sign(side || 1); was.subVectors(w.hilt, this.root).setY(0).applyAxisAngle(Y, this.spin); w.hilt.x = this.root.x + was.x; w.hilt.z = this.root.z + was.z; w.dir.applyAxisAngle(Y, this.spin); }
        const caught = T >= d + this.way.hold && pinned;                // your blade is in the way of his wind-up: he frees it first, or gives up
        if (caught && T > d + this.way.hold + .22) { this.spin = 0; this.go('recover'); } else if (T >= d + this.way.hold && !caught) { this.spin = 0; this.turning = false; this.go(this.feinting ? 'feint' : 'strike'); } break;
      }
      case 'feint': {                                // start one line, throw another
        const d = this.dur('feint'), k = clamp(T / d, 0, 1);
        if (k > .35 && this.feinting) { this.move = this.chooseMove(this.real); this.feinting = false; this.grab(); this.carryV.copy(this.vel); this.carryW.copy(this.omega); }
        this.aim(head); this.toLand = d - T + this.dur('strike'); this.arrive(dt, this.rootToX, this.rootTo, this.toLand, .7); this.setEyes();
        if (this.feinting) { this.swing(-1.4, .35, this.root.z, w); this.blend(w, smooth(k / .35)); hip = -side * .5; twist = side * .3; }
        else { this.swing(-this.wind, 0, this.root.z, w); this.blend(w, smooth((k - .35) / .65)); hip = twist = side * smooth((k - .35) / .4); }
        sink = W.sink + .3; if (k >= 1) this.go('strike'); break;
      }
      case 'strike': {                               // back leg drives, hips turn, hands lead, the blade lags and then whips through as the foot lands
        const D = this.dur('strike'), k = clamp(T / D, 0, 1), h = smooth(k ** .85), start = -this.wind;
        const whip = k < .16 ? -.03 * Math.sin(k / .16 * Math.PI) : ((k - .16) / .84) ** 1.75; this.toLand = D - T;
        if (k < 1) this.arrive(dt, this.rootToX, this.rootTo, this.toLand, .7); this.setEyes();
        this.swing(start * (1 - whip), cut ? h : k ** 1.6, this.root.z, w); this.blend(w, smooth(k / .35));
        hip = side * (.95 - 2.1 * smooth(k * 1.7)); twist = side * (1.15 - 2.3 * smooth(k * 1.15)); pitch = W.pitch - .1 + (W.bend * (.55 + .45 * down) + .1) * smooth(k * 1.1); roll = side * .3 * W.bend * smooth(k); sink = W.sink + .35 + .5 * W.bend * k; reachOut = smooth(k * 1.2); rate = 30;
        if (k >= 1) this.go('follow'); break;
      }
      case 'follow': {
        const k = clamp(T / this.dur('follow'), 0, 1);
        this.glide(dt, this.root.x, this.root.z, .1, 9); this.swing(cut ? 1.75 * (1 - Math.exp(-T * 9)) : 0, 1, this.root.z, w); this.setEyes(); hip = -side * 1.15; twist = -side * 1.3; pitch = W.pitch + W.bend * (.7 + .55 * down); roll = side * .3 * W.bend; sink = W.sink + .35 + .6 * W.bend; reachOut = 1; rate = 28;
        if (k >= 1) { if (this.queue.length && !this.landed) this.link(); else this.go('recover'); } break;
      }
      case 'recoil': {                               // knocked back the way it came
        const more = this.queue.length, k = clamp(T / (this.dur('recoil') * (more ? .55 : 1)), 0, 1);
        this.glide(dt, this.root.x, this.root.z, .1, 9); this.swing(more ? -.9 : this.perfect ? -1.9 : -1.25, more ? .6 : this.perfect ? .15 : .4, this.root.z, w); this.blend(w, 1 - (1 - k) ** 3); twist = side * .7 * k; hip = side * .4 * k; pitch = more ? W.pitch + .1 : W.pitch - .22 * k; roll = -side * .15 * k; reachOut = 1 - k; rate = 26;
        if (k >= 1) { if (more) this.link(); else if (this.again && !this.perfect) { const l = this.again - 1; this.again = 0; this.begin(l, TIME.press); } else this.go('open'); } break;
      }
      case 'open': {                                 // off balance: this is the player's moment
        w.copy(this.from); w.hilt.y -= .1 * smooth(T * 3); w.hilt.x += side * .06 * Math.sin(T * 5); this.glide(dt, this.rootX, this.rootFrom - .5, 2.2, 16);      // springs back out of reach while he sorts himself out
        this.blend(w, 0); this.carry(w); twist = side * .9 + Math.sin(T * 7) * .2; hip = side * .5 - Math.sin(T * 6) * .35; pitch = -.04 + .14 * Math.sin(T * 6); roll = side * -.16 + .08 * Math.sin(T * 5); sink = W.sink + .3; rate = 18;
        if (T >= (this.strong ? this.skill.open + (this.perfect ? .5 : .1) : this.dur('openWeak'))) this.go('recover'); break;
      }
      case 'recover': case 'stagger': {
        const hurt = this.state === 'stagger', k = clamp(T / this.dur(this.state), 0, 1);
        this.glide(dt, homeX, homeZ, hurt ? 2.6 : 2.3); this.setEyes(); hold(W.wards[this.ward], this.eyes, this.face, w);
        this.blend(w, smooth(k)); this.carry(w); const s = Math.sin(k * Math.PI);
        if (hurt) { pitch = -.35 * s; twist += Math.sin(k * 7) * .8 * (1 - k); hip += Math.cos(k * 6) * .7 * (1 - k); roll = .25 * s * Math.sign(side || 1); sink = W.sink + .6 * s; } else { pitch = lerp(W.pitch + W.bend * .5, pitch, smooth(k * 1.5)); hip = lerp(-side * .6, hip, k); sink += .3 * s; }
        rate = 16; if (k >= 1) this.go('ready'); break;
      }
      case 'parry': {
        const d = this.dur('parry'), k = clamp(T / d, 0, 1), s = MIRROR[this.guardLine] % 2 ? 1 : -1;
        this.glide(dt, this.rootX - s * .08, this.rootFrom - .1); this.setEyes(); if (this.threat) this.cross(this.threat); w.copy(this.block); this.blend(w, smooth(k)); twist = s * .7 * smooth(k * 2); hip = s * .8 * smooth(k * 2.5); pitch = W.pitch - .08; roll = s * .1; sink = W.sink + (this.low ? 1.1 : .4); if (this.low) pitch += .25; rate = 26;
        if (this.met && T > this.met + .07 && this.answer) this.counter(); else if (T > d + .32) this.go('ready'); break;
      }
      case 'fall': {                                 // knees go, then the rest of him
        const k = clamp(T / .5, 0, 1), k2 = clamp((T - .3) / .6, 0, 1); this.fall = smooth(k) * .72 + smooth(k2) * .28; this.glide(dt, this.root.x, this.root.z, .05, 3); this.setEyes();
        w.hilt.set(this.root.x - .3, lerp(this.from.hilt.y, .06, smooth(k * 1.1)), this.root.z + .35 + .25 * k2); w.dir.set(-.75, .03, .65).normalize(); this.blend(w, smooth(k)); pitch = -.12 * k + 1.5 * smooth(k2); roll = .3 * k2; twist = .3 * k; hip = 0; sink = W.sink; rate = 14; break;
      }
      case 'slip': {
        const d = TIME.slip, k = clamp(T / d, 0, 1); this.glide(dt, this.rootX + this.away * .24, this.rootFrom - .42, 2.6, 26); this.setEyes(); hold(W.wards[0], this.eyes, this.face, w); w.hilt.z -= .1; this.blend(w, smooth(k * 1.3)); this.carry(w);
        hip = this.away * .8 * smooth(k * 2); twist = this.away * .6 * smooth(k * 2); pitch = W.pitch - .2 * Math.sin(k * Math.PI); roll = -this.away * .22 * Math.sin(k * Math.PI); sink = W.sink + .35; rate = 24;
        if (k >= 1) this.counter(); break;
      }
    }
    if (['ready', 'parry', 'recover', 'slip', 'open'].includes(this.state)) { was.copy(this.eyes); was.y -= .32; const l = spinV.subVectors(w.hilt, was).length(); if (l > .6) w.hilt.copy(was).addScaledVector(spinV, .6 / l); }      // arms are only so long
    if (this.state !== 'strike') this.wrist(w);
    if (!cutting) { const a = Math.acos(clamp(this.pose.dir.dot(w.dir), -1, 1)), most = 34 * dt; if (a > most) slerpDir(this.pose.dir, w.dir, most / a, w.dir); const h = this.pose.hilt.distanceTo(w.hilt), far = 11 * dt; if (h > far) w.hilt.lerpVectors(this.pose.hilt, w.hilt, far / h); }   // and hands only so quick
    if (!cutting && this.arm(w.hilt)) { const l = spinV.subVectors(w.hilt, sh).length(); if (l > .7) w.hilt.copy(sh).addScaledVector(spinV, .7 / l); }                  // his hand never leaves the sword
    sink += low; pitch += low * .3;
    const e = r => 1 - Math.exp(-dt * r); this.hip = lerp(this.hip, hip, e(rate * 1.4)); this.twist = lerp(this.twist, twist, e(rate)); this.pitch = lerp(this.pitch, pitch, e(rate * .9)); this.roll = lerp(this.roll, roll, e(rate * .8)); this.sink = lerp(this.sink, sink, e(rate)); this.reachOut = lerp(this.reachOut, reachOut, e(rate));
  }
}
