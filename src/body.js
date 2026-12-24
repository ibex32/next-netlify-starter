// The opponent's joints, worked out from the root and the sword. Used for both hit zones and drawing.
import { v3, clamp } from './geom.js';
const UP = .31, FORE = .30, THIGH = .46, SHIN = .46;
const d = v3(), n = v3();
export function ik(a, target, l1, l2, pole, mid, end) {
  d.subVectors(target, a); let L = clamp(d.length(), .05, (l1 + l2) * .999); d.normalize(); end.copy(a).addScaledVector(d, L);
  const x = (l1 * l1 - l2 * l2 + L * L) / (2 * L), h = Math.sqrt(Math.max(0, l1 * l1 - x * x));
  n.copy(pole).addScaledVector(d, -pole.dot(d)).normalize(); mid.copy(a).addScaledVector(d, x).addScaledVector(n, h);
}
const Y = v3(0, 1, 0), poleL = v3(.6, -1, -.2), poleR = v3(-.6, -1, -.2), knee = v3(0, 0, 1), tmp = v3();
export class Body {
  constructor() {
    for (const k of ['pelvis', 'chest', 'neck', 'head', 'shL', 'shR', 'elL', 'elR', 'haL', 'haR', 'hipL', 'hipR', 'knL', 'knR', 'ftL', 'ftR']) this[k] = v3();
    this.feet = [{ p: v3(.15, 0, 0), from: v3(), t: 1, off: [.15, -.24] }, { p: v3(-.13, 0, 0), from: v3(), t: 1, off: [-.13, .24] }];
    this.zones = [
      { name: 'head', a: this.head, b: this.head, r: .125 }, { name: 'body', a: this.pelvis, b: this.chest, r: .17 },
      { name: 'arm', a: this.shR, b: this.elR, r: .055 }, { name: 'arm', a: this.elR, b: this.haR, r: .05 }, { name: 'arm', a: this.shL, b: this.elL, r: .055 }
    ];
    this.first = true;
  }
  reach(sh, hand) { const over = sh.distanceTo(hand) - (UP + FORE) * .995; if (over > 0) sh.addScaledVector(d.subVectors(hand, sh).normalize(), Math.min(over, .15)); }   // a shoulder rolls forward at full stretch
  update(f, dt) {
    const r = f.root, tw = f.twist * .62, hp = f.hip * .5, ln = f.lean, breath = Math.sin(f.clock * 2.7) * .008, deep = Math.max(0, ln) * .07;
    this.pelvis.set(r.x - f.hip * .035, .92 - Math.abs(ln) * .03 - deep + breath * .5, r.z);
    this.chest.set(r.x + f.twist * .035, 1.32 - Math.abs(ln) * .03 - deep + breath, r.z + ln * .12);
    this.neck.set(this.chest.x, this.chest.y + .16, this.chest.z + ln * .03); this.head.copy(this.neck).add(tmp.set(0, .15, .02 + ln * .02));
    // his left is +x. The twist turns the shoulders into the cut before the blade moves.
    this.shL.set(.19, .08, 0).applyAxisAngle(Y, tw).add(this.chest); this.shR.set(-.19, .08, 0).applyAxisAngle(Y, tw).add(this.chest);
    this.reach(this.shR, f.pose.hilt); this.reach(this.shL, tmp.copy(f.pose.hilt).addScaledVector(f.pose.dir, -.1));
    ik(this.shR, f.pose.hilt, UP, FORE, poleR, this.elR, this.haR);
    ik(this.shL, tmp.copy(f.pose.hilt).addScaledVector(f.pose.dir, -.1), UP, FORE, poleL, this.elL, this.haL);
    this.hipL.set(.1, 0, 0).applyAxisAngle(Y, hp).add(this.pelvis); this.hipR.set(-.1, 0, 0).applyAxisAngle(Y, hp).add(this.pelvis);
    this.feet.forEach((ft, i) => {
      tmp.set(r.x + ft.off[0], 0, r.z + ft.off[1] + (i ? Math.max(0, ln) * .22 : 0));
      if (this.first) ft.p.copy(tmp);
      if (ft.t >= 1 && ft.p.distanceTo(tmp) > .13 && this.feet[1 - i].t > .45) { ft.t = 0; ft.from.copy(ft.p); }
      if (ft.t < 1) { ft.t = Math.min(1, ft.t + dt / (f.attacking ? .13 : .2)); ft.p.lerpVectors(ft.from, tmp, ft.t); ft.p.y = Math.sin(ft.t * Math.PI) * .07; }
    }); this.first = false;
    ik(this.hipL, tmp.copy(this.feet[0].p).setY(this.feet[0].p.y + .07), THIGH, SHIN, knee, this.knL, this.ftL);
    ik(this.hipR, tmp.copy(this.feet[1].p).setY(this.feet[1].p.y + .07), THIGH, SHIN, knee, this.knR, this.ftR);
  }
}
