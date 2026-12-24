// What each material sounds like, worked out from what it is. No browser code, so it can be tested on its own.
// A thing struck rings at its own pitches (modes) and each dies away at its own speed. What strikes it decides how sharp the blow is.
export const SR = 44100;
const rnd = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
// f: lowest pitch, r: the others as multiples of it, d: how fast it dies (base, extra per kHz), ring: how much of the blow becomes ringing,
// tilt: below zero makes the higher pitches speak louder. thud: weight underneath [Hz, amount, seconds], grit: noise in the blow [centre Hz, amount], rub: what a hand or edge drawn over it hears [Hz, width, roughness per second]
export const MATTER = {
  timber: { f: 185, r: [1, 1.52, 2.31, 2.9, 3.78, 4.9, 6.1, 7.7, 9.6], d: [11, 9], ring: .8, thud: [92, .5], grit: [1500, .16], rub: [1900, .8, 210], groan: [62, 1] },
  stone: { f: 980, r: [1, 1.41, 1.93, 2.62, 3.3, 4.4, 5.7], d: [26, 6], ring: .42, thud: [96, .7, .34], grit: [3600, .42], rub: [3100, .9, 420] },
  iron: { stiff: .4, f: 1180, r: [1, 1.78, 2.76, 3.62, 5.4, 7.13, 8.93, 11.8], d: [2.2, .55], ring: 1, tilt: -.1, thud: [96, .42, .24], grit: [5200, .10], rub: [4300, .7, 700] },
  bone: { stiff: .45, f: 1500, r: [1, 1.62, 2.31, 3.1, 4.2, 5.6], d: [13, 2.5], ring: .9, tilt: -.1, thud: [160, .07], grit: [2600, .16], rub: [2700, .8, 520] },
  cloth: { f: 0, r: [], d: [0, 0], ring: 0, thud: [84, .7], grit: [700, .5], rub: [850, 1.6, 38], soft: 1 },
  rope: { f: 0, r: [], d: [0, 0], ring: 0, thud: [105, .6], grit: [900, .55], rub: [1500, 1.0, 95], soft: 1, groan: [38, .7] },
  mud: { f: 0, r: [], d: [0, 0], ring: 0, thud: [68, .9], grit: [420, .5], rub: [620, 1.1, 24], soft: 1, wet: 1 },
  sand: { f: 0, r: [], d: [0, 0], ring: 0, thud: [76, .6], grit: [2600, .7], rub: [4200, 1.2, 900], soft: 1, grain: [3800, 2600, .0016] },
  snow: { f: 0, r: [], d: [0, 0], ring: 0, thud: [96, 1.1], grit: [1500, .4], rub: [2600, 1.2, 160], soft: 1, grain: [820, 420, .006] },
};
export const WITH = { hand: { t: .0042, hard: .25 }, wood: { t: .0014, hard: .6 }, iron: { t: .00035, hard: 1 }, boot: { t: .0065, hard: .3 } };   // how long the touch lasts, how hard the thing is
const LEVEL = { tap: .4, hit: .9, brush: .26, scrape: .42, step: .5, creak: .36 };
const TAU = Math.PI * 2;
function ring(out, exc, f, t60, g) { if (f > SR * .45) return; const r = Math.exp(-6.91 / (t60 * SR)), a = 2 * r * Math.cos(TAU * f / SR), b = r * r, k = g * Math.sin(TAU * f / SR); let y1 = 0, y2 = 0; for (let i = 0; i < out.length; i++) { const y = k * exc[i] + a * y1 - b * y2; y2 = y1; y1 = y; out[i] += y; } }
function band(x, f, q) { const w = TAU * Math.min(f, SR * .45) / SR, al = Math.sin(w) / (2 * q), a0 = 1 + al, b0 = al / a0, a1 = -2 * Math.cos(w) / a0, a2 = (1 - al) / a0, y = new Float32Array(x.length); let x1 = 0, x2 = 0, y1 = 0, y2 = 0; for (let i = 0; i < x.length; i++) { const v = b0 * (x[i] - x2) - a1 * y1 - a2 * y2; x2 = x1; x1 = x[i]; y2 = y1; y1 = v; y[i] = v; } return y; }
function blow(exc, at, t, v, R) { const n = Math.max(2, t * SR | 0), i0 = at * SR | 0; for (let i = 0; i < n && i0 + i < exc.length; i++) exc[i0 + i] += v * (.5 - .5 * Math.cos(TAU * i / n)) * (1 + (R() - .5) * .25) * 24 / n; }
/** One sound. matter: a name in MATTER. action: tap hit brush scrape step creak. by: what touches it. seed: another number, another take. size: 1 is about a plank; bigger is lower. */
export function make(matter, action, { by = 'hand', seed = 1, size = 1 } = {}) {
  const M = MATTER[matter], R = rnd(seed * 7919 + matter.length * 131 + action.length * 17 + matter.charCodeAt(1)), W = WITH[action === 'step' ? 'boot' : by], jit = k => 1 + (R() - .5) * 2 * k;
  const long = M.ring ? Math.min(2.2, 2.4 / M.d[0]) : .25, dur = { tap: .16 + long, hit: .3 + long * 1.15, brush: .75, scrape: .85 + long * .4, step: .42 + long * .5, creak: 1.0 }[action], n = dur * SR | 0, out = new Float32Array(n), exc = new Float32Array(n), noise = () => { const x = new Float32Array(n); for (let i = 0; i < n; i++) x[i] = R() * 2 - 1; return x; };
  const add = (x, g, env) => { for (let i = 0; i < n; i++) out[i] += x[i] * g * env(i / SR); }, fall = (t0, tt) => t => t < t0 ? 0 : Math.exp(-(t - t0) * 6.91 / tt) * Math.min(1, (t - t0) / .0008), hump = (a, b) => t => t < a || t > b ? 0 : Math.max(0, Math.sin(Math.PI * (t - a) / (b - a))) ** .8;
  const modes = (g, live = 1) => { for (const r of M.r) { const f = M.f * r * jit(.05) / Math.sqrt(size); ring(out, exc, f, live / (M.d[0] + M.d[1] * f / 1000), g * jit(.35) / Math.pow(r, M.tilt ?? .35)); } };
  const grains = (a, b, per, g) => { if (!M.grain) return; const [f, sp, t] = M.grain, x = new Float32Array(n); for (let q = a; q < b;) { const k = q * SR | 0, L = t * SR * jit(.6) | 0, v = R() ** 2, ff = Math.max(300, f + (R() - .5) * 2 * sp), h = hump(a, b)(q); for (let i = 0; i < L * 3 && k + i < n; i++) x[k + i] += v * h * Math.exp(-i / L) * Math.sin(TAU * ff * i / SR + R() * .6); q += per * (.2 + 1.6 * R()); } add(x, g, () => 1); };
  const bubbles = (a, b, c, g) => { if (!M.wet) return; for (let q = 0; q < c; q++) { const t0 = a + (b - a) * R(), f0 = 170 + 420 * R(), L = .02 + .05 * R(), v = .3 + .7 * R(); let p = 0; for (let i = t0 * SR | 0, j = 0; i < n && j < L * 5 * SR; i++, j++) { const t = j / SR; p += TAU * f0 * (1 + 1.6 * t / L * .5) / SR; out[i] += g * v * Math.sin(p) * Math.exp(-t / L) * Math.min(1, t / .002); } } };
  if (action === 'tap' || action === 'hit') {
    const F = action === 'hit' ? 1 : .32, t = W.t * (M.soft ? 2.2 : M.stiff || 1) * (action === 'hit' ? 1.25 : 1); blow(exc, 0, t, F, R); if (M.ring) modes(M.ring);
    add(band(noise(), M.grit[0] * (M.soft ? .7 : .45 + .75 * W.hard) * jit(.1), M.soft && !M.grain ? 1.1 : .7), M.grit[1] * F * (M.soft ? .6 : .7 + W.hard) * (action === 'hit' ? 1.5 : 1), fall(0, .02 + .05 * F + (M.soft ? .05 : 0)));
    const th = new Float32Array(n); let p = 0; for (let i = 0; i < n; i++) { p += TAU * M.thud[0] * (1 + .7 * Math.exp(-i / SR / .02)) / SR; th[i] = Math.sin(p); } add(th, M.thud[1] * F * (action === 'hit' ? 1.15 : .55) * (1.2 - .5 * W.hard), fall(0, action === 'hit' ? M.thud[2] || .20 : .09));
    grains(.004, action === 'hit' ? .16 : .06, .0011, .5 * F); bubbles(.02, .16, action === 'hit' ? 7 : 2, .3 * F);
    if (action === 'hit' && (matter === 'stone' || matter === 'bone')) for (let i = 0; i < 5; i++) { const e2 = new Float32Array(n); blow(e2, .05 + .2 * R(), .0004, .06 * R(), R); for (const r of M.r.slice(2)) ring(out, e2, M.f * r * jit(.3) * 1.6, .03, .5); }   // chips fall
  } else if (action === 'brush' || action === 'scrape') {
    const sc = action === 'scrape', [f, wd, per] = M.rub, e = hump(0, sc ? .85 : .72), nz = band(noise(), f * (sc ? 1 + .35 * W.hard : .72) * jit(.08), 1 / wd), x = new Float32Array(n); let gate = 0, tg = 1;
    for (let i = 0; i < n; i++) { if (R() < per / SR) tg = .15 + 1.4 * R() ** 1.6; gate += (tg - gate) * .012; x[i] = nz[i] * gate; } add(x, sc ? .9 : .8, e);
    if (sc || M.ring) { for (let q = .01; q < (sc ? .82 : .68);) { blow(exc, q, W.t * (sc ? .9 : 1.6), (sc ? .10 : .012) * e(q) * (.3 + R()), R); q += (sc ? 1.3 : 2) / per * (.3 + 1.5 * R()); } if (M.ring) modes(M.ring * (sc ? .55 : .5), .6); }
    grains(.02, sc ? .82 : .7, sc ? .0008 : .0016, sc ? .55 : .35); bubbles(.05, .7, sc ? 9 : 3, .16);
  } else if (action === 'step') {
    for (const [t0, v] of [[0, 1], [.105 * jit(.12), .55]]) { blow(exc, t0, W.t, .4 * v, R); const th = new Float32Array(n); let p = 0; for (let i = t0 * SR | 0; i < n; i++) { p += TAU * (M.thud[0] * .8) * (1 + .5 * Math.exp(-(i / SR - t0) / .02)) / SR; th[i] = Math.sin(p); } add(th, .55 * M.thud[1] * v, fall(t0, .13)); add(band(noise(), M.grit[0] * .7, .8), M.grit[1] * .8 * v, fall(t0, M.soft ? .10 : .035)); }
    if (M.ring) modes(M.ring * .9, .7); grains(.0, .26, .0012, .55); bubbles(.03, .3, 8, .3);
  } else if (action === 'creak') {   // it sticks, slips, sticks
    const [f0, g] = M.groan || [50, .3]; let q = .02, v = f0 * jit(.2); const up = R() < .5 ? 1.7 : .6; while (q < .9) { blow(exc, q, .0009, .3 * hump(0, .95)(q) * (.6 + .6 * R()), R); q += 1 / (v * (1 + (up - 1) * q) * (1 + .5 * Math.sin(q * 9))) * jit(.10); }
    for (const [f, k] of M.ring ? [[640, .5], [1120, 1], [1850, 1], [2700, .7]] : [[330, .7], [620, 1], [1050, .5]]) ring(out, exc, f * jit(.12), .03, k * g);
  }
  let pk = 1e-6; for (let i = 0; i < n; i++) { out[i] = Math.tanh(out[i] * 1.0); } let dc = 0; for (let i = 0; i < n; i++) { dc += (out[i] - dc) * .0012; out[i] -= dc; pk = Math.max(pk, Math.abs(out[i])); }
  const g = LEVEL[action] * jit(.06) / pk, L = SR * .02 | 0; for (let i = 0; i < n; i++) out[i] *= g * Math.min(1, (n - 1 - i) / L); return out;
}
/** Two things touch: the harder one sharpens the blow, both of them sound. Returns what to play and how loud. force 0..1 */
export function strike(a, b, force = .5) { const hard = { timber: .6, stone: 1, iron: 1, bone: .7, cloth: .1, rope: .2, mud: .05, sand: .1, snow: .05 }, by = m => hard[m] > .85 ? 'iron' : hard[m] > .45 ? 'wood' : 'hand', act = force > .45 ? 'hit' : 'tap', soft = Math.min(hard[a], hard[b]); return [{ matter: a, action: act, by: by(b), gain: force * (.35 + .65 * (hard[a] >= hard[b] ? .8 : 1)) }, { matter: b, action: act, by: by(a), gain: force * (.35 + .65 * (hard[b] > hard[a] ? .8 : 1)) * (soft < .15 ? .7 : 1) }]; }
