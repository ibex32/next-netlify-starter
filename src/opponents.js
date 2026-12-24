// The ladder: five fighters, each faster and smarter than the last on every measure. test/ladder.test.js enforces that.
import { v3 } from './geom.js';
export const RANKS = [
  // speed: wind-ups and pace, 1 = real. cut: the swing itself. defend: chance of reading your cut. react: seconds before moving to stop it.
  // counter: chance of turning a defence into an attack. combo: chance of a combination, longest: its most blows. feint: chance of a false start.
  // open: seconds after a strong final block before he can cover himself. sense: chance of dropping his own attack to save his skin. press: chance of coming straight back at you after you stop him. rest: how long between attacks, 1 = normal.
  // circle: metres a second round you. chase: metres a second after you. arc: how far round he will go, in degrees either side of the front.
  { speed: 1.00, cut: 1.05, defend: .62, react: .15, counter: .42, combo: .45, longest: 2, feint: .12, open: .12, press: .20, sense: .25, rest: .85, circle: .45, chase: 1.2, arc: 25 },
  { speed: 1.09, cut: 1.13, defend: .71, react: .125, counter: .54, combo: .55, longest: 3, feint: .19, open: .09, press: .32, sense: .40, rest: .72, circle: .60, chase: 1.5, arc: 40 },
  { speed: 1.18, cut: 1.21, defend: .80, react: .10, counter: .65, combo: .65, longest: 3, feint: .26, open: .06, press: .44, sense: .54, rest: .60, circle: .75, chase: 1.8, arc: 55 },
  { speed: 1.28, cut: 1.30, defend: .88, react: .075, counter: .76, combo: .75, longest: 4, feint: .33, open: .035, press: .56, sense: .68, rest: .50, circle: .95, chase: 2.0, arc: 80 },
  { speed: 1.40, cut: 1.40, defend: .95, react: .05, counter: .86, combo: .85, longest: 4, feint: .40, open: .015, press: .68, sense: .82, rest: .40, circle: 1.15, chase: 2.3, arc: 105 }
];
// Guards: metres from the eyes, x to the fighter's right, y up, z forwards. Cuts are as the PLAYER sees them: [right, up].
// Lines: 0 high left, 1 high right, 2 mid left, 3 mid right, 4 overhead, 5 thrust, 6 low left, 7 low right.
const w = (hilt, dir) => ({ hilt, dir }), m = (line, name, step, o = {}) => ({ line, name, step, ...o });
// roam: how he uses the floor. every: seconds between changes of mind. pause: chance of standing his ground. hunt: steps across to cut you off.
// yield: how readily he gives ground. out: how far he hangs back between attacks.
const LIST = [
  { id: 'falk', name: 'Falk', style: 'Longsword', about: 'Big committed cuts, stepping off your line', blade: '#ff4a26', plate: '#8b9599', suit: '#33393d', crest: true,
    hands: 2, lead: 'L', side: -.2, length: 1.6, sink: .45, pitch: .1, bend: .5, dist: 2.2, coil: 2.05, raise: 0, load: .1, hips: 1, sway: 1, cadence: 1, windup: 1, roam: { every: [1.6, 3], pause: .35, hunt: 0, yield: .4, out: .1 }, wardEvery: [.9, 1.9], flourish: 0, spin: 0,
    wards: [w([.20, -.26, .14], [.12, 1, -.3]), w([.24, -.02, .22], [-.22, -.12, 1]), w([.16, -.70, .24], [-.12, .5, 1]), w([.02, -.68, .32], [0, -.5, 1])],
    moves: [m(0, 'Wrath cut', 'slope'), m(1, 'Wrath cut', 'slope'), m(2, 'Cross cut', 'slope', { cut: [1, .04], at: [-.13, -.34] }), m(3, 'Cross cut', 'slope', { cut: [-1, .04], at: [.13, -.34] }), m(4, 'Parting cut', 'pass'), m(5, 'Thrust', 'pass'), m(6, 'Rising cut', 'slope', { cut: [.75, .66], at: [-.1, -.86] }), m(7, 'Rising cut', 'slope', { cut: [-.75, .66], at: [.1, -.86] }), m(6, 'Leg cut', 'slope'), m(7, 'Leg cut', 'slope')],
    combos: [{ name: 'Rise and part', lines: [6, 4] }, { name: 'Rebound', lines: [3, 2] }, { name: 'Wrath and point', lines: [0, 5] }],
    counters: { parry: { name: 'winds in and thrusts', line: 5 }, slip: { name: 'steps off and cuts across', line: 3 }, slips: .2 } },
  { id: 'hale', name: 'Hale', style: 'Sabre', about: 'Side-on, quick cuts from long range', blade: '#4aa3ff', plate: '#b9a36a', suit: '#27344a', plume: true,
    hands: 1, lead: 'R', side: .75, length: 1.7, sink: .4, pitch: .04, bend: .42, dist: 2.25, coil: 1.8, raise: .02, load: .1, hips: .7, sway: 1.1, cadence: 1.2, windup: 1, roam: { every: [.7, 1.5], pause: .15, hunt: 0, yield: 1, out: .4 }, wardEvery: [.9, 1.8], flourish: .12, spin: 0,
    wards: [w([.12, -.46, .40], [-.05, .95, .3]), w([.26, -.44, .40], [.2, .95, .3]), w([.24, .02, .40], [-.8, -.55, .3]), w([.26, .08, .36], [-1, .06, .1])],
    moves: [m(0, 'Cut one', 'lunge', { cut: [.7, -.71] }), m(1, 'Cut two', 'lunge', { cut: [-.7, -.71] }), m(2, 'Cut five', 'lunge', { cut: [1, 0], at: [-.14, -.46] }), m(3, 'Cut six', 'lunge', { cut: [-1, 0], at: [.14, -.46] }), m(4, 'Head cut', 'lunge'), m(5, 'Point', 'lunge', { at: [0, -.4] }), m(6, 'Cut three', 'lunge', { cut: [.75, .66], at: [-.1, -.86] }), m(7, 'Cut four', 'lunge', { cut: [-.75, .66], at: [.1, -.86] }), m(6, 'Leg cut', 'lunge'), m(7, 'Leg cut', 'lunge')],
    combos: [{ name: 'One, two', lines: [0, 1] }, { name: 'Cut to point', lines: [1, 5] }, { name: 'Leg, flank, head', lines: [7, 2, 4] }],
    counters: { parry: { name: 'ripostes to the head', line: 4 }, slip: { name: 'slips back and cuts', line: 1 }, slips: .5 } },
  { id: 'ren', name: 'Ren', style: 'Kendo', about: 'Patient, then everything at once', blade: '#b06bff', plate: '#7d8bb5', suit: '#2b3142', wings: true,
    hands: 2, lead: 'R', side: 0, length: 1.25, sink: .14, pitch: .02, bend: .22, dist: 2.1, coil: 1.8, raise: .16, load: .22, hips: .5, sway: .75, cadence: 1.4, windup: .88, roam: { every: [1.5, 2.6], pause: .3, hunt: .3, yield: .6, out: .45 }, wardEvery: [1.4, 2.8], flourish: 0, spin: 0,
    wards: [w([.02, -.60, .36], [0, .42, 1]), w([.02, -.66, .30], [0, -.42, 1]), w([.04, .10, .14], [0, .8, -.6]), w([.20, -.30, .14], [.08, 1, -.25])],
    moves: [m(0, 'Diagonal', 'stamp', { cut: [.66, -.75], at: [-.13, -.31] }), m(1, 'Diagonal', 'stamp', { cut: [-.66, -.75], at: [.13, -.31] }), m(2, 'Body', 'stamp', { cut: [.93, -.36] }), m(3, 'Body', 'stamp', { cut: [-.93, -.36] }), m(4, 'Head', 'stamp', { w: 2 }), m(5, 'Throat thrust', 'stamp', { at: [0, -.36] }), m(6, 'Shin cut', 'stamp'), m(7, 'Shin cut', 'stamp')],
    combos: [{ name: 'Head, body', lines: [4, 3] }, { name: 'Shin, diagonal', lines: [6, 1] }, { name: 'Head, head, throat', lines: [4, 4, 5] }],
    counters: { parry: { name: 'brushes it up and cuts the head', line: 4 }, slip: { name: 'slips past and cuts the body', line: 2 }, slips: .45 } },
  { id: 'nova', name: 'Nova', style: 'Sport saber', about: 'Never stops moving, spins into cuts', blade: '#ffb52e', plate: '#c9ced1', suit: '#4a2f3a', slim: true,
    hands: 2, lead: 'R', side: .25, length: 1.35, sink: .3, pitch: .12, bend: .42, dist: 2.2, coil: 2.15, raise: .04, load: .05, hips: 1.25, sway: 1.4, cadence: 1.3, windup: .86, roam: { every: [1.2, 3], pause: 0, hunt: .4, yield: 1, out: .2 }, wardEvery: [.7, 1.5], flourish: .5, spin: .22,
    wards: [w([.26, -.54, .36], [.08, 1, .35]), w([-.10, -.52, .38], [-.08, 1, .35]), w([.26, -.22, .36], [.1, -1, .4]), w([.22, .04, .32], [-1, .1, .25])],
    moves: [m(0, 'High cut', 'change'), m(1, 'High cut', 'change'), m(2, 'Flat cut', 'side'), m(3, 'Flat cut', 'side'), m(4, 'Head cut', 'lunge'), m(5, 'Point', 'lunge'), m(6, 'Low sweep', 'side'), m(7, 'Low sweep', 'side'), m(6, 'Rising cut', 'change', { cut: [.75, .66], at: [-.1, -.86] }), m(7, 'Rising cut', 'change', { cut: [-.75, .66], at: [.1, -.86] })],
    combos: [{ name: 'Halo', lines: [0, 1, 0] }, { name: 'Figure of eight', lines: [2, 3, 1] }, { name: 'Storm', lines: [1, 6, 3, 4] }],
    counters: { parry: { name: 'spins out and cuts flat', line: 2, spin: true }, slip: { name: 'sways back and cuts high', line: 0 }, slips: .4 } },
  { id: 'orin', name: 'Orin', style: 'Master', about: 'All four styles, and no habits', blade: '#eef2ff', plate: '#ddd8ca', suit: '#23272c', crest: true, wings: true,
    hands: 2, lead: 'L', side: 0, length: 1.45, sink: .3, pitch: .06, bend: .46, dist: 2.2, coil: 2.0, raise: .08, load: .1, hips: 1, sway: 1.1, cadence: 1.2, windup: .95, roam: { every: [.7, 2], pause: .12, hunt: 1, yield: .8, out: .3 }, wardEvery: [.6, 1.6], flourish: .2, spin: .1,
    wards: [w([.20, -.26, .14], [.12, 1, -.3]), w([.02, -.60, .36], [0, .42, 1]), w([.24, -.02, .22], [-.22, -.12, 1]), w([.22, .04, .32], [-1, .1, .25]), w([.02, -.68, .32], [0, -.5, 1])],
    moves: [m(0, 'Wrath cut', 'slope'), m(0, 'High cut', 'change'), m(1, 'Wrath cut', 'slope'), m(1, 'Diagonal', 'stamp', { cut: [-.66, -.75], at: [.13, -.31] }), m(2, 'Cross cut', 'slope', { cut: [1, .04], at: [-.13, -.34] }), m(2, 'Flat cut', 'side'), m(3, 'Body', 'stamp', { cut: [-.93, -.36] }), m(3, 'Flat cut', 'side'), m(4, 'Head', 'stamp'), m(4, 'Parting cut', 'pass'), m(5, 'Point', 'lunge'), m(5, 'Throat thrust', 'stamp', { at: [0, -.36] }), m(6, 'Leg cut', 'slope'), m(7, 'Low sweep', 'side'), m(6, 'Rising cut', 'change', { cut: [.75, .66], at: [-.1, -.86] }), m(7, 'Rising cut', 'slope', { cut: [-.75, .66], at: [.1, -.86] })],
    combos: [{ name: 'The gate', lines: [0, 7, 2, 4] }, { name: 'The mirror', lines: [1, 0, 3, 2] }, { name: 'Last word', lines: [4, 3, 5] }],
    counters: { parry: { name: 'turns it over and thrusts', line: 5 }, slip: { name: 'is gone, and cuts the head', line: 4 }, slips: .45 } }
];
export const OPPONENTS = Object.fromEntries(LIST.map((o, i) => [o.id, { ...o, rank: i + 1, skill: RANKS[i], low: RANKS[i].speed * .97, top: (RANKS[i].speed + (RANKS[i + 1]?.speed ?? RANKS[i].speed * 1.1)) / 2 }]));
// Place a guard on a fighter who stands at `eyes` and faces the player at angle `face`.
const Y = v3(0, 1, 0);
export function hold(g, eyes, face, out) {
  out.hilt.set(-g.hilt[0], g.hilt[1], g.hilt[2]).applyAxisAngle(Y, face).add(eyes); out.dir.set(-g.dir[0], g.dir[1], g.dir[2]).normalize().applyAxisAngle(Y, face); return out;
}
