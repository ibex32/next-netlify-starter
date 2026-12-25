// Your own feet. A body does not slide: it pushes off, falls into each step and settles when it stops. This gives the speed, the small dip of the head,
// and the moment each foot lands, all from one clock, so what you hear is what your eyes just felt. No browser code.
//   const g = gait(); const s = g.step(dt, want)    want: how fast you are asking to go, m/s
//   s.speed  what you actually go now        g.moved(d)  how far you really got (a wall may have stopped you)
//   s.dip, s.sway  metres to add to the eye  s.land  null, or { foot: 'left' | 'right', gain, rate, soft }
// You tune your own footsteps out, so they are quiet: about a sixth of what the kit plays for somebody else's. Hard ground is turned down further.
export const UNDERFOOT = { stone: { gain: .30, dull: 900 }, timber: { gain: .55, dull: 1100 }, mud: { gain: .75, dull: 1600 }, straw: { gain: .5, dull: 1500 }, cloth: { gain: .5, dull: 1200 }, snow: { gain: .8, dull: 2600 } };
export function gait({ quick = 4.2, stop = 4.5, loud = .16, roll = Math.random } = {}) {
  let v = 0, phase = .55, foot = 0, still = 0, dip = 0, sway = 0, amp = 0, last = 9;
  // people take longer steps when they go faster, and more of them
  const length = s => .34 + .27 * Math.min(s, 5) ** .85;
  const hit = (k = 1) => { foot = 1 - foot; last = 0; return { foot: foot ? 'left' : 'right', gain: loud * k * (.55 + .45 * Math.min(v, 4) / 1.4) * (.82 + .36 * roll()), rate: (foot ? 1.03 : .97) * (.94 + .12 * roll()), soft: k < 1 }; };
  return {
    get speed() { return v; },
    /** call after moving, with the distance really covered: steps come from ground, not from wishing */
    moved(d) { let land = null; last += 1e-9; if (d > 1e-5) { phase += d / length(v); if (phase >= 1) { phase -= 1; if (phase > 1) phase = 0; land = hit(); } still = 0; } return land; },
    step(dt, want) { const up = want > v, k = up ? quick : stop; v += Math.max(-k * dt, Math.min(k * dt, want - v)); if (v < .015 && !want) v = 0; last += dt; let land = null;
      if (!v) { still += dt; if (still > .09 && still - dt <= .09 && phase > .22) { land = hit(.5); phase = .55; } else if (still > .3) phase = .55; }      // the back foot comes up beside the other
      amp += (Math.min(1, v / 1.3) - amp) * Math.min(1, dt * 7); const p = phase * 2 * Math.PI;      // the head is lowest just as the foot takes the weight, highest as it passes over it
      dip = -amp * .5 * (1 + Math.cos(p - .35)) * (.012 + .008 * Math.min(v, 4)); sway = amp * .008 * Math.sin((phase + foot) * Math.PI); return { speed: v, dip, sway, land }; },
    reset() { v = 0; phase = .55; still = 1; amp = dip = sway = 0; } };
}
/** What is under a foot, from what the eye can see: first the loose things on the floor, then the floor itself */
export const under = (matter, floor) => { const m = (matter || floor || 'mud').split('/')[0], as = { ground: 'mud', plaster: 'stone', bark: 'timber', moss: 'snow', sand: 'mud', roof: 'timber', iron: 'stone' }; return UNDERFOOT[m] ? m : as[m] || 'mud'; };
