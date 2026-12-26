// Grows a village along its lanes the way villages grow: one house at a time, wherever the last one left room, none of them quite in line.
//   const homes = await settle(world, land, { bag: ['house-forest-a', ...], R, inside: (x, z) => true, lanes: [0, 1], skip: (x, z) => false })
export async function footprint(w, id) { const { P } = await w.asset(id), b = [9, -9, 9, -9]; for (const { matter, g } of P.hit) { const p = g.attributes.position.array; for (let i = 0; i < p.length; i += 3) if (p[i + 1] > .1 && p[i + 1] < 2.3) { b[0] = Math.min(b[0], p[i]); b[1] = Math.max(b[1], p[i]); b[2] = Math.min(b[2], p[i + 2]); b[3] = Math.max(b[3], p[i + 2]); } } return b; }
export const corners = (h, m = 0) => { const c = Math.cos(h.turn), s = Math.sin(h.turn), [a, b, d, e] = h.box; return [[a - m, d - m], [b + m, d - m], [b + m, e + m], [a - m, e + m]].map(([x, z]) => [h.x + x * c + z * s, h.z - x * s + z * c]); };
export const clash = (p, q) => { for (const P of [p, q]) for (let i = 0; i < 4; i++) { const a = P[i], b = P[(i + 1) % 4], n = [b[1] - a[1], a[0] - b[0]], f = r => r.map(v => v[0] * n[0] + v[1] * n[1]), u = f(p), v = f(q); if (Math.max(...u) < Math.min(...v) || Math.max(...v) < Math.min(...u)) return false; } return true; };
/** where each house's door lets you out, and the nearest place on a lane: a path worn between them. Call after settle, before world.ground. Returns [{ x, z, to }] and sets h.out on each house */
export async function doorways(w, land, homes, { w: half = .36 } = {}) {
  const out = []; for (const h of homes) { const { A } = await w.asset(h.id), d = A.doors?.[0]; if (!d) continue; const c = Math.cos(h.turn), s = Math.sin(h.turn), x = h.x + d[0] * c + d[2] * s, z = h.z - d[0] * s + d[2] * c; let b = null, bd = 16; land.lanes.forEach(l => l.S.forEach(p => { const k = Math.hypot(p[0] - x, p[1] - z); if (k < bd) { bd = k; b = p; } })); h.out = [x, z]; h.ahead = [s, c];
    if (b) { const mid = [x + s * Math.min(1.1, bd * .4), z + c * Math.min(1.1, bd * .4)]; land.tread({ pts: [[x - s * .5, z - c * .5], mid, b], w: half }); } out.push({ x, z, to: b, home: h }); }
  return out;
}
export async function settle(w, land, { bag, R, inside = () => true, skip = () => false, lanes, room = 1, homes = [], sideways = .34 }) {
  const boxes = {}; for (const id of new Set(bag)) boxes[id] = await footprint(w, id); let deck = []; const deal = () => { if (!deck.length) { deck = [...bag]; for (let i = deck.length - 1; i > 0; i--) { const j = Math.floor(R() * (i + 1)); [deck[i], deck[j]] = [deck[j], deck[i]]; } } return deck.shift(); };
  for (const j of lanes ?? land.lanes.keys()) { const l = land.lanes[j]; for (const side of [1, -1]) { let s = 1 + R() * 4; while (s < l.S.length - 2) {
    const i = Math.floor(s), [x0, z0] = l.S[i], [x1, z1] = l.S[i + 1], L = Math.hypot(x1 - x0, z1 - z0), n = [(z1 - z0) / L * side, -(x1 - x0) / L * side], L_ = 0; let put = false; for (let go = 0; go < 7 && !put; go++) { const id = deal(), b = boxes[id], face = Math.atan2(-n[0], -n[1]), quarter = R() < sideways ? (R() < .5 ? 1 : -1) * Math.PI / 2 : 0, turn = face + quarter + (R() - .5) * .34, deep = quarter ? Math.max(-b[0], b[1]) : b[3], back = l.w + .7 + deep + (R() < .25 ? 1.5 + R() * 3.5 : R() * 1.1);
    const h = { id, x: x0 + n[0] * back, z: z0 + n[1] * back, turn, box: b, lane: j }, c = corners(h, .16 * room), ok = c.every(q => inside(...q) && !skip(...q) && !(land.lane(...q, 1.9)) ) && !land.lane(h.x, h.z, 2.5) && homes.every(o => !clash(c, corners(o, .16 * room)));
    if (ok) { put = true; homes.push(h); s += Math.max(2, (quarter ? b[3] - b[2] : b[1] - b[0]) / 1.2 * .8 + R() * 1.1 * room); } else deck.push(id); }
    if (!put) s += .8;
  } } }
  for (const h of homes) h.y = (h.pad = land.terrace({ eaves: true, ...h })).y; return homes;
}

/** Holds up the banks beside the lanes: dry-stone walls where people live, raw earth with a turf edge elsewhere, and a few steps. Call it after settle and before world.ground; place what it returns.
    const held = banks(land, { R, walls: ['bank-wall-a', ...], lips: ['bank-lip-a', ...], steps: ['bank-steps-a'], homes, inside, skip, reach: 110 })   -> [{ id, x, y, z, turn, roll }] */
export function banks(land, { R, walls, lips, steps = [], homes = [], inside = () => true, skip = () => false, reach = 110, least = .42, tall = 1.5 }) {
  const H = land.height, boxes = homes.map(h => corners(h, .1)), put = [];
  land.lanes.forEach((l, j) => { for (const side of [1, -1]) { let run = []; const close = () => { if (run.length > 1) { const mean = run.reduce((s, q) => s + q.top - q.low, 0) / run.length, wall = inside(run[0].x, run[0].z) && mean > .5, at = wall && steps.length && run.length > 3 ? 1 + Math.floor(R() * (run.length - 2)) : -1; let last = null; run.forEach((q, i) => { const list = i === at ? steps : wall ? walls : lips; let id; do id = list[Math.floor(R() * list.length)]; while (list.length > 1 && id === last); last = id; const end = i === 0 || i === run.length - 1; put.push({ ...q, id, steps: i === at, top: q.top - (end ? .10 : 0) }); }); } run = []; };
    const S = l.S; let i = 0, t = 0; while (i < S.length - 1) { const [x0, z0] = S[i], [x1, z1] = S[i + 1], L = Math.hypot(x1 - x0, z1 - z0), n = [(z1 - z0) / L * side, -(x1 - x0) / L * side], x = x0 + (x1 - x0) * t / L, z = z0 + (z1 - z0) * t / L, d = l.w + .55, P = k => [x + n[0] * k, z + n[1] * k], c = P(d), turn = Math.atan2(-n[0], -n[1]);
      const low = H(...P(d - .55)), top = Math.min(low + 1.25, H(...P(d + 1.5)) + .04), e = [Math.cos(turn), -Math.sin(turn)], q = { x: c[0], z: c[1], turn, low, top }, near = [-.9, .9].some(k => land.lanes.some((_, m) => { if (m === j) return false; const o = land.lane(c[0] + e[0] * k, c[1] + e[1] * k, 3.2, m); return o && o.d < o.w + 1.1; })), box = corners({ x: c[0], z: c[1], turn, box: [-1, 1, -1.3, .25] }, 0);
      if (top - low > least && !near && Math.hypot(...c) < reach && !skip(...c) && !boxes.some(b => clash(b, box)) && !put.some(p => Math.hypot(p.x - c[0], p.z - c[1]) < 1.7)) run.push(q); else close();
      t += 1.94; while (i < S.length - 1) { const M = Math.hypot(S[i + 1][0] - S[i][0], S[i + 1][1] - S[i][1]); if (t < M) break; t -= M; i++; } } close(); } });
  for (const [i, q] of put.entries()) { const a = put[i - 1], b = put[i + 1], near = p => p && Math.hypot(p.x - q.x, p.z - q.z) < 2.6; const e = [Math.cos(q.turn), -Math.sin(q.turn)], along = p => (p.x - q.x) * e[0] + (p.z - q.z) * e[1], g = [a, b].filter(near); q.roll = g.length ? Math.max(-.16, Math.min(.16, g.reduce((s, p) => s + Math.atan2(p.top - q.top, along(p)) * (along(p) < 0 ? 0 : 1) + (along(p) < 0 ? Math.atan2(q.top - p.top, -along(p)) : 0), 0) / g.length)) : 0; q.y = q.top - tall - .02; }
  for (const q of put) land.cut({ x: q.x, z: q.z, turn: q.turn, low: q.low, top: q.top, ...(q.steps ? { w: 1.8, ramp: 2.25, back: 3.2, rise: tall } : {}) });
  return put;
}
