import { Vector3 } from 'three';
import { BLADE } from './tuning.js';
export const v3 = (x = 0, y = 0, z = 0) => new Vector3(x, y, z);
export const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };

// Shortest distance between segments p1q1 and p2q2. s and t are how far along each segment it falls.
const d1 = v3(), d2 = v3(), r = v3(), c1 = v3(), c2 = v3();
export function segSeg(p1, q1, p2, q2, out) {
  d1.subVectors(q1, p1); d2.subVectors(q2, p2); r.subVectors(p1, p2);
  const a = d1.dot(d1), e = d2.dot(d2), f = d2.dot(r), c = d1.dot(r), b = d1.dot(d2), den = a * e - b * b;
  let s = 0, t = 0;
  if (a < 1e-9) t = e < 1e-9 ? 0 : clamp(f / e, 0, 1);
  else if (e < 1e-9) s = clamp(-c / a, 0, 1);
  else {
    s = den > 1e-9 ? clamp((b * f - c * e) / den, 0, 1) : 0;
    t = (b * s + f) / e;
    if (t < 0) { t = 0; s = clamp(-c / a, 0, 1); } else if (t > 1) { t = 1; s = clamp((b - c) / a, 0, 1); }
  }
  c1.copy(p1).addScaledVector(d1, s); c2.copy(p2).addScaledVector(d2, t);
  out.s = s; out.t = t; out.d = c1.distanceTo(c2); (out.at ??= v3()).copy(c1).add(c2).multiplyScalar(.5);
  return out;
}

// A sword is a hilt position and the direction the blade points.
export class Pose {
  constructor(hilt = v3(), dir = v3(0, 1, 0)) { this.hilt = hilt; this.dir = dir; }
  copy(p) { this.hilt.copy(p.hilt); this.dir.copy(p.dir); return this; }
  clone() { return new Pose(this.hilt.clone(), this.dir.clone()); }
  base(o) { return o.copy(this.hilt).addScaledVector(this.dir, BLADE.gap); }
  tip(o) { return o.copy(this.hilt).addScaledVector(this.dir, BLADE.gap + BLADE.len); }
  mix(a, b, t) { this.hilt.lerpVectors(a.hilt, b.hilt, t); slerpDir(a.dir, b.dir, t, this.dir); return this; }
}
const ax = v3(), alt = v3();
export function slerpDir(a, b, t, out) {
  const ang = Math.acos(clamp(a.dot(b), -1, 1));
  if (ang < 1e-4) return out.copy(b);
  ax.crossVectors(a, b);
  if (ax.lengthSq() < 1e-8) ax.crossVectors(a, Math.abs(a.y) < .9 ? alt.set(0, 1, 0) : alt.set(1, 0, 0));
  const from = a === out ? a.clone() : a;
  return out.copy(from).applyAxisAngle(ax.normalize(), ang * t);
}
