// The opponent: a small state machine that produces an honest sword path. No graphics in here.
import { Pose, v3, clamp, lerp, smooth, slerpDir } from './geom.js';
import { TIME, DIST, SPEED, RULES } from './tuning.js';
import { LINES, theirGuard, ward, WARDS, MIRROR } from './lines.js';

const EYES = 1.62, HILT = .55;       // eye height, and how far in front of the body the hands reach
export class Fighter {
  constructor(rand = Math.random) {
    this.rand = rand; this.speed = SPEED.start; this.pose = new Pose(); this.want = new Pose(); this.from = new Pose();
    this.root = v3(0, 0, -DIST.guard); this.eyes = v3(); this.target = v3(); this.contact = new Pose(); this.axis = v3(); this.cut = v3();
    this.state = 'ready'; this.t = 0; this.line = 0; this.landed = false; this.ward = 0; this.varied = false; this.twist = 0; this.lean = 0; this.home = DIST.guard;
    this.setEyes(); ward(this.ward, this.eyes, this.pose); this.want.copy(this.pose);
  }
  setEyes() { this.eyes.set(this.root.x, EYES - this.lean * .12, this.root.z + this.lean * .16); }
  go(state) {
    if (state === 'recover' || state === 'stagger') this.ward = this.varied ? this.rand() * WARDS.length | 0 : 0;
    this.state = state; this.t = 0; this.from.copy(this.pose); this.rootFrom = this.root.z; }
  dur(k) { return TIME[k] / this.speed; }
  get attacking() { return this.state === 'strike' || this.state === 'follow'; }
  get open() { return this.state === 'open' || this.state === 'recover' || this.state === 'stagger'; }

  attack(line, quick = false) { this.line = line; this.quick = quick; this.landed = false; this.feinting = false; this.go('tell'); }
  feint(show, real) { this.line = show; this.real = real; this.quick = false; this.landed = false; this.feinting = true; this.go('tell'); }
  parry(line) { this.guardLine = line; this.go('parry'); }
  parried(strong) { this.strong = strong; this.go('recoil'); }
  hit() { this.go('stagger'); }

  // Work out where the blade meets the target, and lock it in. After this a step back makes the cut miss.
  aim(head) {
    const L = LINES[this.line];
    this.target.set(head.x + L.at[0], head.y + L.at[1], head.z);
    this.rootTo = clamp(head.z - DIST.contact, -this.home, -this.home + DIST.lunge);
    const c = this.contact, k = lerp(this.root.x, this.target.x, L.cut ? .5 : .95);
    c.hilt.set(k - (L.cut ? L.cut[0] * .06 : 0), clamp(this.target.y - (L.id === 'over' ? .02 : .06), .85, 1.6), this.rootTo + HILT);
    c.dir.subVectors(this.target, c.hilt).normalize();
    if (L.cut) { this.cut.set(L.cut[0], L.cut[1], 0); this.cut.addScaledVector(c.dir, -this.cut.dot(c.dir)).normalize(); this.axis.crossVectors(c.dir, this.cut).normalize(); }
  }
  // The blade at an angle before (negative) or after contact, with the root at z.
  swing(theta, hands, z, out) {
    const L = LINES[this.line];
    if (!L.cut) {                                   // thrust: hands draw back to the hip, then drive along the line
      out.hilt.copy(this.contact.hilt); out.hilt.z = z + lerp(.12, HILT + .14, hands); out.hilt.x += -.16 * (1 - hands); out.hilt.y -= .12 * (1 - hands);
      out.dir.subVectors(this.target, out.hilt); out.dir.z = Math.max(out.dir.z, .5); out.dir.normalize(); return out;
    }
    out.hilt.set(lerp(this.root.x - L.cut[0] * .24, this.contact.hilt.x, hands), lerp(1.36 - L.cut[1] * .3, this.contact.hilt.y, hands), z + lerp(.24, HILT, hands));
    if (theta > 0) out.hilt.addScaledVector(this.cut, .22 * theta);
    out.dir.copy(this.contact.dir).applyAxisAngle(this.axis, theta); return out;
  }

  step(dt, head) {
    this.t += dt; const T = this.t, w = this.want;
    let twist = 0, lean = 0;
    const L = LINES[this.line], side = L.cut ? -L.cut[0] : -.5;
    switch (this.state) {
      case 'ready': {
        this.root.z = lerp(this.root.z, clamp(head.z - DIST.guard, -this.home - .35, -this.home + .35), 1 - Math.exp(-dt * 2.5));
        this.root.x = lerp(this.root.x, clamp(head.x, -.4, .4), 1 - Math.exp(-dt * 2));
        this.setEyes(); ward(this.ward, this.eyes, w); w.hilt.y += Math.sin(performance.now() / 700) * .012;
        w.mix(this.from, w, smooth(T / .35)); break;
      }
      case 'tell': {                                 // hips and shoulders load first, the blade follows
        const d = this.dur('tell') * (this.quick ? .65 : 1), k = clamp(T / d, 0, 1);
        this.aim(head); this.root.z = lerp(this.rootFrom, this.rootTo, .25 * smooth(k)); this.setEyes();
        this.swing(-2.15, 0, this.root.z, w); w.mix(this.from, w, smooth(k * 1.15)); twist = side * smooth(k * 1.6); lean = -.25 * k;
        if (k >= 1) { if (this.feinting) this.go('feint'); else { this.go('strike'); } } break;
      }
      case 'feint': {                                // start one line, throw another
        const d = this.dur('feint'), k = clamp(T / d, 0, 1);
        if (k > .35 && this.feinting) { this.line = this.real; this.feinting = false; this.from.copy(this.pose); }
        this.aim(head); this.root.z = lerp(this.rootFrom, this.rootTo, .2 * k); this.setEyes();
        if (this.feinting) { this.swing(-1.5, .3, this.root.z, w); w.mix(this.from, w, smooth(k / .35)); }
        else { this.swing(-2.15, 0, this.root.z, w); w.mix(this.from, w, smooth((k - .35) / .65)); twist = side * smooth((k - .35) / .4); }
        if (k >= 1) this.go('strike'); break;
      }
      case 'strike': {
        const k = clamp(T / this.dur('strike'), 0, 1), h = 1 - (1 - k) ** 2;
        this.root.z = lerp(this.rootFrom, this.rootTo, smooth(k * 1.1)); this.setEyes();
        this.swing(-2.15 * (1 - k ** 1.7), L.cut ? h : k ** 1.5, this.root.z, w); twist = side * (1 - 2 * k); lean = k;
        if (k >= 1) this.go('follow'); break;
      }
      case 'follow': {
        const k = clamp(T / this.dur('follow'), 0, 1);
        this.swing(1.05 * (1 - (1 - k) ** 2), 1, this.root.z, w); twist = -side; lean = 1;
        if (k >= 1) this.go('recover'); break;
      }
      case 'recoil': {                               // knocked back the way it came
        const k = clamp(T / this.dur('recoil'), 0, 1);
        this.swing(-1.15, .45, this.root.z, w); w.mix(this.from, w, 1 - (1 - k) ** 3); twist = side * .5 * k; lean = 1 - k;
        if (k >= 1) this.go('open'); break;
      }
      case 'open': {
        this.want.copy(this.from); twist = side * .5; lean = -.1;
        if (T >= this.dur(this.strong ? 'openStrong' : 'openWeak')) this.go('recover'); break;
      }
      case 'recover': case 'stagger': {
        const k = clamp(T / this.dur(this.state), 0, 1);
        this.root.z = lerp(this.rootFrom, clamp(head.z, -.3, .3) - this.home, smooth(k)); this.setEyes(); ward(this.ward, this.eyes, w);
        w.mix(this.from, w, smooth(k)); lean = this.state === 'stagger' ? -Math.sin(k * Math.PI) * 1.2 : 0;
        if (k >= 1) this.go('ready'); break;
      }
      case 'parry': {
        const d = this.dur('parry'), k = clamp(T / d, 0, 1);
        this.setEyes(); theirGuard(this.guardLine, this.eyes, w); w.mix(this.from, w, smooth(k)); twist = (MIRROR[this.guardLine] % 2 ? .3 : -.3);
        if (T > d + .32) this.go('ready'); break;
      }
    }
    const e = 1 - Math.exp(-dt * 16); this.twist = lerp(this.twist, twist, e); this.lean = lerp(this.lean, lean, e);
  }
}
