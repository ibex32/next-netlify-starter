// The three opponents. Each is a real style turned into numbers; see styles.js for the wider library.
// Guards: metres from the eyes, x to the fighter's right, y up, z forwards. Cuts are as the PLAYER sees them: [right, up].
import { v3 } from './geom.js';
const w = (hilt, dir) => ({ hilt, dir });
export const OPPONENTS = {
  falk: {
    id: 'falk', name: 'Falk', style: 'Longsword', line: 'Big committed cuts, stepping off your line', blade: '#ff4a26', plate: '#8b9599', suit: '#33393d', crest: true,
    lead: 'L', length: 1.6, sink: .45, pitch: .1, bend: .48, dist: 2.2, coil: 2.3, raise: 0, push: .3, hips: 1, sway: 1, cadence: 1,
    feel: { windup: 1, recover: .85, chain: 1, gap: 1 }, wardEvery: [.9, 1.9], flourish: 0, spin: 0, feint: 1,
    wards: [w([.20, -.26, .14], [.12, 1, -.3]), w([.24, -.02, .22], [-.22, -.12, 1]), w([.16, -.70, .24], [-.12, .5, 1]), w([.02, -.68, .32], [0, -.5, 1])],
    moves: [{ line: 0, name: 'Wrath cut', step: 'slope' }, { line: 1, name: 'Wrath cut', step: 'slope' }, { line: 2, name: 'Cross cut', cut: [1, .04], at: [-.13, -.34], step: 'slope' }, { line: 3, name: 'Cross cut', cut: [-1, .04], at: [.13, -.34], step: 'slope' }, { line: 4, name: 'Parting cut', step: 'pass' }, { line: 5, name: 'Thrust', step: 'pass' }]
  },
  ren: {
    id: 'ren', name: 'Ren', style: 'Kendo', line: 'Patient, then everything at once', blade: '#b06bff', plate: '#7d8bb5', suit: '#2b3142', wings: true,
    lead: 'R', length: 1.25, sink: .12, pitch: .02, bend: .2, dist: 2.05, coil: 1.75, raise: .16, push: .48, hips: .45, sway: .7, cadence: 1.5,
    feel: { windup: .85, recover: .8, chain: .5, gap: 1.35 }, wardEvery: [1.6, 3.2], flourish: 0, spin: 0, feint: .7,
    wards: [w([.02, -.60, .36], [0, .42, 1]), w([.02, -.60, .36], [0, .42, 1]), w([.04, .10, .14], [0, .8, -.6]), w([.20, -.30, .14], [.08, 1, -.25])],
    moves: [{ line: 4, name: 'Head', step: 'stamp', w: 2 }, { line: 0, name: 'Diagonal', cut: [.66, -.75], at: [-.13, -.31], step: 'stamp' }, { line: 1, name: 'Diagonal', cut: [-.66, -.75], at: [.13, -.31], step: 'stamp' }, { line: 2, name: 'Body', cut: [.93, -.36], step: 'stamp' }, { line: 3, name: 'Body', cut: [-.93, -.36], step: 'stamp' }, { line: 5, name: 'Throat thrust', at: [0, -.36], step: 'stamp' }]
  },
  nova: {
    id: 'nova', name: 'Nova', style: 'Sport saber', line: 'Never stops moving. Spins, flourishes, no thrusts', blade: '#ffb52e', plate: '#c9ced1', suit: '#4a2f3a', slim: true,
    lead: 'R', length: 1.35, sink: .3, pitch: .12, bend: .4, dist: 2.15, coil: 2.75, raise: .04, push: .35, hips: 1.25, sway: 1.5, cadence: 1.35,
    feel: { windup: 1.08, recover: .7, chain: 1.5, gap: .75 }, wardEvery: [.7, 1.5], flourish: .5, spin: .22, feint: 1.2,
    wards: [w([.26, -.54, .36], [.08, 1, .35]), w([-.10, -.52, .38], [-.08, 1, .35]), w([.26, -.22, .36], [.1, -1, .4]), w([.22, .04, .32], [-1, .1, .25])],
    moves: [{ line: 0, name: 'High cut', step: 'change' }, { line: 1, name: 'High cut', step: 'change' }, { line: 2, name: 'Flat cut', step: 'side' }, { line: 3, name: 'Flat cut', step: 'side' }, { line: 4, name: 'Head cut', step: 'lunge' }]
  }
};
// Place a guard on a fighter who stands at `eyes` and faces the player at angle `face`.
const Y = v3(0, 1, 0);
export function hold(g, eyes, face, out) {
  out.hilt.set(-g.hilt[0], g.hilt[1], g.hilt[2]).applyAxisAngle(Y, face).add(eyes); out.dir.set(-g.dir[0], g.dir[1], g.dir[2]).normalize().applyAxisAngle(Y, face); return out;
}
