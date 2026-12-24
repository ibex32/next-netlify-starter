// The opponent's joints, worked out from the feet up. Used for both hit zones and drawing.
import { v3, clamp } from './geom.js';
import { STEPS, curve } from './steps.js';
const UP = .31, FORE = .30, THIGH = .46, SHIN = .46, LEG = THIGH + SHIN, ANKLE = .07;
const d = v3(), n = v3(), u = v3(), go = v3(), tmp = v3(), X = v3(1, 0, 0), Y = v3(0, 1, 0), Z = v3(0, 0, 1), pole = v3(), grip = v3();
export function ik(a, target, l1, l2, pole, mid, end) {
  d.subVectors(target, a); let L = clamp(d.length(), .05, (l1 + l2) * .999); d.normalize(); end.copy(a).addScaledVector(d, L);
  const x = (l1 * l1 - l2 * l2 + L * L) / (2 * L), h = Math.sqrt(Math.max(0, l1 * l1 - x * x));
  n.copy(pole).addScaledVector(d, -pole.dot(d)).normalize(); mid.copy(a).addScaledVector(d, x).addScaledVector(n, h);
}
// Elbows hang down and out, and lift outwards as the hands go up.
export const elbow = (hand, sh, s, base, out) => { const up = clamp((hand.y - sh.y + .15) / .5, 0, 1); return out.set(s * (.55 + up * .75), -1 + up * .75, -.25 + up * .45).applyAxisAngle(Y, base); };
const turn = a => Math.atan2(Math.sin(a), Math.cos(a)), want = (ft, base, front, k, W) => base + (front ? 0 : (k === 'L' ? 1 : -1) * (.75 + Math.abs(W.side) * .8));
export class Body {
  constructor() {
    for (const k of ['pelvis', 'chest', 'neck', 'head', 'shL', 'shR', 'elL', 'elR', 'haL', 'haR', 'hipL', 'hipR', 'knL', 'knR', 'ftL', 'ftR']) this[k] = v3();
    this.feet = { L: { p: v3(), from: v3(), t: 1, dur: .2, yaw: 0 }, R: { p: v3(), from: v3(), t: 1, dur: .2, yaw: 0 } };
    this.zones = [
      { name: 'head', a: this.head, b: this.head, r: .125 }, { name: 'body', a: this.pelvis, b: this.chest, r: .17 },
      { name: 'arm', a: this.shR, b: this.elR, r: .055 }, { name: 'arm', a: this.elR, b: this.haR, r: .05 }, { name: 'arm', a: this.shL, b: this.elL, r: .055 },
      ...['L', 'R'].flatMap(s => [{ name: 'leg', a: this['hip' + s], b: this['kn' + s], r: .075 }, { name: 'leg', a: this['kn' + s], b: this['ft' + s], r: .055 }])
    ];
    this.first = true; this.lead = null; this.steps = 0; this.landed = null; this.yaw = 0; this.hipYaw = 0; this.pitch = 0; this.roll = 0;
  }
  reach(sh, hand) { const over = sh.distanceTo(hand) - (UP + FORE) * .995; if (over > 0) sh.addScaledVector(d.subVectors(hand, sh).normalize(), Math.min(over, .17)); }   // a shoulder rolls forward at full stretch
  tilt(v, yaw) { return v.applyAxisAngle(Z, this.roll).applyAxisAngle(X, this.pitch).applyAxisAngle(Y, yaw); }
  walk(f, dt, base) {                              // feet stay planted until the body leaves them behind, then take a captured step
    const W = f.who, len = .19 * W.length, turned = f.lead !== this.lead, fwd = pole.set(Math.sin(base), 0, Math.cos(base)), wide = .12 - Math.abs(W.side) * .06, pace = go.addVectors(f.rv, f.drift).length(); this.lead = f.lead; this.landed = null; this.bob = 0;
    for (const k of ['L', 'R']) {
      const ft = this.feet[k], other = this.feet[k === 'L' ? 'R' : 'L'], front = f.lead === k, closing = f.toLand !== null && f.toLand < .4 && front;
      tmp.set(k === 'L' ? wide : -wide, 0, front ? len + f.reachOut * .2 : -len - f.reachOut * .1).applyAxisAngle(Y, base).add(f.root).setY(0);
      if (this.first) ft.p.copy(tmp);
      if (ft.t >= 1) tmp.addScaledVector(go, closing ? f.toLand * .5 : .2);                                                  // step to where the body is going
      const far = ft.p.distanceTo(tmp), free = other.t >= .92;
      if (ft.t >= 1 && ((closing && far > .08 && !ft.closed) || (far > .13 && free) || (free && Math.abs(turn(ft.yaw - want(ft, base, front, k, W))) > .5) || (turned && far > .1) || (far > .42 && other.t > .5))) {
        d.subVectors(tmp, ft.p); const along = d.dot(fwd) / far, kind = turned && pace < .8 ? 'switch' : Math.abs(along) < .55 ? 'side' : along < 0 ? 'back' : pace > 1.1 || closing ? 'fast' : 'go';
        ft.t = 0; ft.from.copy(ft.p); ft.yaw0 = ft.yaw; ft.go = STEPS[kind]; ft.dur = closing ? Math.max(.17, f.toLand) : ft.go.dur * clamp(.62 + far * .55, .62, 1); ft.size = clamp(far / ft.go.len, .35, 1.3) * (W.glide ? .4 : 1); ft.closed = closing;
      }
      if (f.toLand === null) ft.closed = false;
      if (ft.t < 1) { ft.t = Math.min(1, ft.t + dt / ft.dur); ft.p.lerpVectors(ft.from, tmp, curve(ft.go.prog, ft.t)); ft.p.y = curve(ft.go.lift, ft.t) * ft.size * 1.25; this.bob += curve(ft.go.bob, ft.t) * ft.size; if (ft.t >= 1) { ft.p.y = 0; this.steps++; this.landed = ft; } }
      if (this.first) ft.yaw = want(ft, base, front, k, W); else if (ft.t < 1 || ft.t0 < 1) { const e = curve(ft.go.prog, ft.t); ft.yaw = ft.yaw0 + turn(want(ft, base, front, k, W) - ft.yaw0) * e; } ft.t0 = ft.t;
    }
  }
  update(f, dt) {
    f.body = this; (this.at ??= v3()).copy(f.root);
    const r = f.root, base = f.face + f.spin, hp = base + f.who.side * .85 + f.hip * .62, tw = base + f.who.side + f.twist * .78; this.yaw = tw; this.hipYaw = hp; this.pitch = f.pitch; this.roll = f.roll;
    this.walk(f, dt, base); this.first = false;
    // weight rides between the feet, and the hips drop as far as a long step needs
    const L = this.feet.L, R = this.feet.R; this.pelvis.set(r.x, .955 - f.sink * .12 + this.bob, r.z); if (f.fall) this.pelvis.y += (.17 - this.pelvis.y) * f.fall; tmp.addVectors(L.p, R.p).multiplyScalar(.5); this.pelvis.x += clamp(tmp.x - r.x, -.12, .12) * .5; this.pelvis.z += clamp(tmp.z - r.z, -.16, .16) * .4;
    const hipAt = (o, s) => o.set(s * .1, 0, 0).applyAxisAngle(Z, f.roll * .4).applyAxisAngle(Y, hp).add(this.pelvis);
    for (const [ft, s] of [[L, 1], [R, -1]]) { hipAt(tmp, s); const h = Math.hypot(tmp.x - ft.p.x, tmp.z - ft.p.z), top = Math.sqrt(Math.max(.2, (LEG * .985) ** 2 - h * h)) + ANKLE + ft.p.y; if (tmp.y > top) this.pelvis.y -= Math.min(.42, tmp.y - top); }
    hipAt(this.hipL, 1); hipAt(this.hipR, -1);
    this.tilt(u.set(0, 1, 0), base); this.chest.copy(this.pelvis).addScaledVector(u, .40); this.neck.copy(this.pelvis).addScaledVector(u, .56); this.head.copy(this.neck).addScaledVector(u, .06).add(tmp.set(0, .09, 0)).add(tmp.set(0, 0, .03).applyAxisAngle(Y, base));
    this.tilt(this.shL.set(.19, .07, 0).applyAxisAngle(Y, tw - base), base).add(this.chest); this.tilt(this.shR.set(-.19, .07, 0).applyAxisAngle(Y, tw - base), base).add(this.chest);
    const off = f.who.hands === 1; if (off) grip.set(.2, .1, -.2).applyAxisAngle(Y, hp).add(this.pelvis); else grip.copy(f.pose.hilt).addScaledVector(f.pose.dir, -.1);
    this.reach(this.shR, f.pose.hilt); this.reach(this.shL, grip);
    ik(this.shR, f.pose.hilt, UP, FORE, elbow(f.pose.hilt, this.shR, -1, base, pole), this.elR, this.haR);
    ik(this.shL, grip, UP, FORE, elbow(grip, this.shL, 1, base, pole), this.elL, this.haL);
    ik(this.hipL, tmp.copy(L.p).setY(L.p.y + ANKLE), THIGH, SHIN, pole.set(Math.sin(L.yaw), 0, Math.cos(L.yaw)), this.knL, this.ftL);
    ik(this.hipR, tmp.copy(R.p).setY(R.p.y + ANKLE), THIGH, SHIN, pole.set(Math.sin(R.yaw), 0, Math.cos(R.yaw)), this.knR, this.ftR);
  }
}
