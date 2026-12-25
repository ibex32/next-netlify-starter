// The fitter. The set designer says roughly where things go; this makes them really fit: every piece is tried, triangle by triangle, against the room and everything
// already in it. It slides out of walls, comes down until it rests, goes up to its hook, and if there is no place for it, it is not there at all.
//   const out = fit(set, props, world)      world: solid(), holding the shape of every piece under its id (world.shape(id, parts))
//   out.items are the ones that stay, moved to where they fit. out.gone says what was left out, and why
import { solid } from './solid.js';
/** Where a piece stands, as a matrix. The one place that says what tip, lie and lean mean */
export function pose(it, box) {
  const k = it.size || 1, c = Math.cos(it.turn), s = Math.sin(it.turn); let a = 0, x = it.x, y = it.y, z = it.z;
  if (it.tip) { a = -Math.PI / 2; y = it.y + box[5] * k + .005; } if (it.lie) { a = Math.PI / 2; const m = (box[1] + box[4]) / 2 * k; x -= s * m; z -= c * m; y = it.y + box[5] * k + .001; } if (it.lean) a -= .13;
  const e = Math.cos(a), f = Math.sin(a); return [c * k, 0, -s * k, 0, s * f * k, e * k, c * f * k, 0, s * e * k, -f * k, c * e * k, 0, x, y, z, 1];
}
const wide = (m, b) => { const w = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; for (let i = 0; i < 8; i++) { const p = [b[i & 1 ? 3 : 0], b[i & 2 ? 4 : 1], b[i & 4 ? 5 : 2]]; for (let a = 0; a < 3; a++) { const v = m[a] * p[0] + m[4 + a] * p[1] + m[8 + a] * p[2] + m[12 + a]; w[a] = Math.min(w[a], v); w[a + 3] = Math.max(w[a + 3], v); } } return w; };
const NOW = { front: [0, -1], back: [0, 1], left: [1, 0], right: [-1, 0] };
export function fit(set, props, world, fixed = []) {
  const R = props[set.room].room, room = { id: set.room, m: [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1], w: [-1e3, -1e3, -1e3, 1e3, 1e3, 1e3] }, done = new Map(), bars = fixed.map(f => ({ id: f.id, m: f.m, w: wide(f.m, f.box) })), gone = [], keep = [], soft = { earth: .010, flags: .003, boards: .001 }[R.floor] || 0;
  const kids = i => set.items.map((q, j) => q.at === i ? j : -1).filter(j => j >= 0);
  const drop = (i, why) => { gone.push({ id: set.items[i].id, why }); done.set(i, null); };
  set.items.forEach((was, i) => {
    const it = { ...was }, box = props[it.id].box, up = it.at === undefined ? undefined : done.get(it.at); if (up === null) { drop(i, 'what it stood on has gone'); return; }
    if (up) { it.x += up.dx; it.y += up.dy; it.z += up.dz; }
    if (it.flat) { keep.push(it); done.set(i, { it, dx: 0, dy: 0, dz: 0, flat: 1 }); return; }
    const m = pose(it, box), w = wide(m, box), R0 = .42, near = [room, ...bars, ...[...done.values()].filter(q => q && !q.flat && q.w[0] < w[3] + R0 && q.w[3] > w[0] - R0 && q.w[2] < w[5] + R0 && q.w[5] > w[2] - R0 && q.w[1] < w[4] + .1 && q.w[4] > w[1] - .1)], ask = near.map(q => ({ q, f: world.pair(it.id, m, q.id, q.m) }));
    const base = up ? ask.filter(a => a.q === up) : ask.filter(a => a.q === room), cut = (x, y, z, L = ask, lift = 0) => L.some(a => a.f(x, y + (base.includes(a) ? lift : 0), z));
    // down until it rests on something. From a little above, so it can never start inside
    const rest = (x, z, L, from = .05, to = -.09) => { let y = from; if (cut(x, y, z, L)) return null; while (y > to && !cut(x, y - .006, z, L)) y -= .006; if (y <= to) return null; let a = y - .006, b = y; for (let k = 0; k < 5; k++) { const c = (a + b) / 2; if (cut(x, c, z, L)) a = c; else b = c; } return b; };
    const hung = it.hung, high = it.high, floor = !up && !it.on && !hung && !high, n = it.wall ? NOW[it.wall] : null, lift = hung || high ? 0 : .016;
    // which way to give: away from its wall first, then anywhere, a little at a time
    const dirs = []; for (let k = 0; k < 16; k++) { const a = k / 16 * 6.28318; dirs.push([Math.cos(a), Math.sin(a)]); } const inside = (x, z) => { if (!up) return true; const T = (props[up.it.id].tops || []).map(t => t), q = up.it, c = Math.cos(q.turn), s = Math.sin(q.turn), X = it.x + x - q.x, Z = it.z + z - q.z, lx = X * c - Z * s, lz = X * s + Z * c, e = it.drape ? .09 : .01; return !T.length || T.some(t => lx > t[0] - e && lx < t[1] + e && lz > t[2] - e && lz < t[3] + e); };
    let at = null; const ys = hung ? [0, -.03, -.06, -.10, -.15] : [0]; look: for (const y of ys) { if (!cut(0, y, 0, ask, lift)) { at = [0, y, 0]; break; }
      if (n) for (let d = .008; d < .24; d += .008) if (!cut(n[0] * d, y, n[1] * d, ask, lift)) { at = [n[0] * d, y, n[1] * d]; break look; }
      for (let d = .012; d < (up ? .30 : .40); d *= 1.22) for (const [a, b] of dirs) if (inside(a * d, b * d) && !cut(a * d, y, b * d, ask, lift)) { at = [a * d, y, b * d]; break look; } }
    if (!at) { if (/^(table|bed)/.test(it.id)) at = [0, 0, 0]; else { drop(i, 'no room for it'); return; } }
    // against the wall means against the wall: close the gap, and leave a finger's width behind heavy things
    if (n && !it.lean) { const slack = high ? .001 : .012; let d = 0; while (d < .14 && !cut(at[0] - n[0] * (d + .006 + slack), at[1], at[2] - n[1] * (d + .006 + slack), ask, lift)) d += .006; if (d < .14) { at[0] -= n[0] * d; at[2] -= n[1] * d; } else if (high) { drop(i, 'no wall behind it'); return; } }
    if (!hung && !high) { let y = rest(at[0], at[2], base); if (y === null) { if (up) { drop(i, 'nothing under it'); return; } y = 0; } at[1] = y - (floor ? soft : 0);
      // coming down can bring it against a neighbour. Then it has to give a little more
      const all = (x, h, z) => ask.some(a => a.f(x, h + (base.includes(a) ? y - at[1] + .0005 : 0), z)); if (all(...at)) { let ok = false; for (let d = .006; d < .12 && !ok; d *= 1.3) for (const [a, b] of dirs) { const x = at[0] + a * d, z = at[2] + b * d; if (!inside(x, z)) continue; const h = rest(x, z, base); if (h === null) continue; const q = [x, h - (floor ? soft : 0), z]; y = h; at[1] = q[1]; if (!all(...q)) { at = q; ok = true; break; } } if (!ok && !/^(table|bed)/.test(it.id)) { drop(i, 'no room for it'); return; } } }
    it.x += at[0]; it.y += at[1]; it.z += at[2]; const M = pose(it, box); done.set(i, { it, id: it.id, m: M, w: wide(M, box), dx: it.x - was.x, dy: it.y - was.y, dz: it.z - was.z }); keep.push(it);
  });
  const ix = new Map(); set.items.forEach((q, i) => { const d = done.get(i); if (d) ix.set(i, keep.indexOf(d.it)); }); for (const q of keep) if (q.at !== undefined) q.at = ix.get(q.at);
  return { ...set, items: keep, gone };
}
/** Every pair that cuts, and how far one would have to move to be free, in millimetres. An honest second opinion: it shares nothing with the search above */
export function clashes(set, props, world, { over = 4 } = {}) {
  const P = [{ id: set.room, m: [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1], w: [-1e3, -1e3, -1e3, 1e3, 1e3, 1e3], room: 1 }, ...set.items.filter(q => !q.flat).map(q => { const m = pose(q, props[q.id].box); return { id: q.id, m, w: wide(m, props[q.id].box), it: q }; })], D = [[0, 1, 0], [0, -1, 0]], L = []; for (let k = 0; k < 12; k++) { const a = k / 12 * 6.28318; D.push([Math.cos(a), 0, Math.sin(a)]); }
  const soft = props[set.room].room.floor === 'earth' ? 11 : 4;
  for (let i = 1; i < P.length; i++) for (let j = 0; j < i; j++) { const a = P[i], b = P[j]; if ([0, 1, 2].some(x => a.w[x] > b.w[x + 3] || a.w[x + 3] < b.w[x])) continue; const f = world.pair(a.id, a.m, b.id, b.m); if (!f()) continue; let mm = 400; for (const d of D) for (let s = 1; s < mm; s += s < 12 ? 1 : 4) if (!f(d[0] * s / 1000, d[1] * s / 1000, d[2] * s / 1000)) { mm = s; break; } if (mm > (b.room && !a.it.on ? Math.max(over, soft) : over)) L.push({ a: a.id, b: b.id, mm }); }
  return L;
}
