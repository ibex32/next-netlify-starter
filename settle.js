// Grows a village along its lanes the way villages grow: one house at a time, wherever the last one left room, none of them quite in line.
//   const homes = await settle(world, land, { bag: ['house-forest-a', ...], R, inside: (x, z) => true, lanes: [0, 1], skip: (x, z) => false })
export async function footprint(w, id) { const { P } = await w.asset(id), b = [9, -9, 9, -9]; for (const { matter, g } of P.hit) { const p = g.attributes.position.array; for (let i = 0; i < p.length; i += 3) if (p[i + 1] > .1 && p[i + 1] < 2.3) { b[0] = Math.min(b[0], p[i]); b[1] = Math.max(b[1], p[i]); b[2] = Math.min(b[2], p[i + 2]); b[3] = Math.max(b[3], p[i + 2]); } } return b; }
export const corners = (h, m = 0) => { const c = Math.cos(h.turn), s = Math.sin(h.turn), [a, b, d, e] = h.box; return [[a - m, d - m], [b + m, d - m], [b + m, e + m], [a - m, e + m]].map(([x, z]) => [h.x + x * c + z * s, h.z - x * s + z * c]); };
export const clash = (p, q) => { for (const P of [p, q]) for (let i = 0; i < 4; i++) { const a = P[i], b = P[(i + 1) % 4], n = [b[1] - a[1], a[0] - b[0]], f = r => r.map(v => v[0] * n[0] + v[1] * n[1]), u = f(p), v = f(q); if (Math.max(...u) < Math.min(...v) || Math.max(...v) < Math.min(...u)) return false; } return true; };
export async function settle(w, land, { bag, R, inside = () => true, skip = () => false, lanes, room = 1, homes = [] }) {
  const boxes = {}; for (const id of new Set(bag)) boxes[id] = await footprint(w, id); let deck = []; const deal = () => { if (!deck.length) { deck = [...bag]; for (let i = deck.length - 1; i > 0; i--) { const j = Math.floor(R() * (i + 1)); [deck[i], deck[j]] = [deck[j], deck[i]]; } } return deck.shift(); };
  for (const j of lanes ?? land.lanes.keys()) { const l = land.lanes[j]; for (const side of [1, -1]) { let s = 1 + R() * 4; while (s < l.S.length - 2) {
    const i = Math.floor(s), [x0, z0] = l.S[i], [x1, z1] = l.S[i + 1], L = Math.hypot(x1 - x0, z1 - z0), n = [(z1 - z0) / L * side, -(x1 - x0) / L * side], L_ = 0; let put = false; for (let go = 0; go < 7 && !put; go++) { const id = deal(), b = boxes[id], face = Math.atan2(-n[0], -n[1]), quarter = R() < .34 ? (R() < .5 ? 1 : -1) * Math.PI / 2 : 0, turn = face + quarter + (R() - .5) * .34, deep = quarter ? Math.max(-b[0], b[1]) : b[3], back = l.w + .7 + deep + (R() < .25 ? 1.5 + R() * 3.5 : R() * 1.1);
    const h = { id, x: x0 + n[0] * back, z: z0 + n[1] * back, turn, box: b, lane: j }, c = corners(h, .16 * room), ok = c.every(q => inside(...q) && !skip(...q) && !(land.lane(...q, 1.9)) ) && !land.lane(h.x, h.z, 2.5) && homes.every(o => !clash(c, corners(o, .16 * room)));
    if (ok) { put = true; homes.push(h); s += Math.max(2, (quarter ? b[3] - b[2] : b[1] - b[0]) / 1.2 * .8 + R() * 1.1 * room); } else deck.push(id); }
    if (!put) s += .8;
  } } }
  for (const h of homes) h.y = (h.pad = land.terrace(h)).y; return homes;
}
