// The style. Swap this file to teach a different one.
// x is the player's right, y is up. `cut` is the way the blade travels across the player's view.
import { Pose, v3 } from './geom.js';
export const LINES = [
  { id: 'highL', name: 'High left',  cut: [.72, -.69], at: [-.13, -.24] },
  { id: 'highR', name: 'High right', cut: [-.72, -.69], at: [.13, -.24] },
  { id: 'midL',  name: 'Mid left',   cut: [1, -.12],   at: [-.14, -.52] },
  { id: 'midR',  name: 'Mid right',  cut: [-1, -.12],  at: [.14, -.52] },
  { id: 'over',  name: 'Overhead',   cut: [.04, -1],   at: [0, .02] },
  { id: 'thrust',name: 'Thrust',     cut: null,        at: [0, -.42] }
];
// Guards as [hilt x,y,z], [blade x,y,z] measured from the eyes. GUARDS[i] stops LINES[i].
const G = [
  [[-.24, -.50, -.42], [-.20, 1, -.28]],
  [[.24, -.50, -.42], [.20, 1, -.28]],
  [[-.27, -.78, -.42], [-.10, 1, -.22]],
  [[.27, -.78, -.42], [.10, 1, -.22]],
  [[.40, .06, -.36], [-1, .24, -.16]],
  [[.16, -.74, -.42], [-.66, 1, -.22]]
];
export const READY = [[.24, -.66, -.38], [.10, .85, -.5]];
const make = ([h, d], head, flip, out = new Pose()) => {
  const k = flip ? -1 : 1;
  out.hilt.set(head.x + h[0] * k, head.y + h[1], head.z + h[2] * k);
  out.dir.set(d[0] * k, d[1], d[2] * k).normalize(); return out;
};
export const guard = (i, head, out) => make(G[i], head, false, out);
export const ready = (head, out) => make(READY, head, false, out);
export const theirGuard = (i, head, out) => make(G[i], head, true, out);   // same guards, facing the player
// Where the opponent holds the sword between attacks. Each one leaves something uncovered; spotting which is the game.
export const WARDS = [[[.10, -.62, -.40], [-.08, .8, -.6]], [[.24, -.30, -.16], [.20, 1, .35]], [[-.22, -.30, -.18], [-.25, 1, .3]], [[.06, -.72, -.30], [.1, -.55, -.85]]];
export const ward = (i, head, out) => make(WARDS[i], head, true, out);
// After line i, where the blade's own momentum can take it next.
export const FLOWS = [[1, 3, 5, 4], [0, 2, 5, 4], [3, 1, 4], [2, 0, 4], [2, 3, 5], [4, 0, 1]];
export const MIRROR = [1, 0, 3, 2, 4, 5];     // the player's left is the opponent's right
