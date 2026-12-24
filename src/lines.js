// The style. Swap this file to teach a different one.
// x is the player's right, y is up. `cut` is the way the blade travels across the player's view.
import { Pose, v3 } from './geom.js';
export const LINES = [
  { id: 'highL', name: 'High left',  cut: [.72, -.69], at: [-.13, -.24] },
  { id: 'highR', name: 'High right', cut: [-.72, -.69], at: [.13, -.24] },
  { id: 'midL',  name: 'Mid left',   cut: [1, -.12],   at: [-.14, -.52] },
  { id: 'midR',  name: 'Mid right',  cut: [-1, -.12],  at: [.14, -.52] },
  { id: 'over',  name: 'Overhead',   cut: [.04, -1],   at: [0, .02] },
  { id: 'thrust',name: 'Thrust',     cut: null,        at: [0, -.42] },
  { id: 'lowL',  name: 'Low left',   cut: [.95, -.31], at: [-.12, -1] },
  { id: 'lowR',  name: 'Low right',  cut: [-.95, -.31], at: [.12, -1] }
];
// Guards as [hilt x,y,z], [blade x,y,z] measured from the eyes. GUARDS[i] stops LINES[i].
const G = [
  [[-.24, -.50, -.42], [-.20, 1, -.28]],
  [[.24, -.50, -.42], [.20, 1, -.28]],
  [[-.27, -.78, -.42], [-.10, 1, -.22]],
  [[.27, -.78, -.42], [.10, 1, -.22]],
  [[.40, .06, -.36], [-1, .24, -.16]],
  [[.16, -.74, -.42], [-.66, 1, -.22]],
  [[-.27, -.62, -.42], [-.10, -1, -.26]],
  [[.27, -.62, -.42], [.10, -1, -.26]]
];
export const READY = [[.24, -.66, -.38], [.10, .85, -.5]];
const make = ([h, d], head, flip, out = new Pose()) => {
  const k = flip ? -1 : 1;
  out.hilt.set(head.x + h[0] * k, head.y + h[1], head.z + h[2] * k);
  out.dir.set(d[0] * k, d[1], d[2] * k).normalize(); return out;
};
export const guard = (i, head, out) => { const g = make(G[i], head, false, out); if (i > 5) g.hilt.y = head.y + G[i][0][1] * head.y / 1.65; return g; };      // low guards sit at the waist, whatever your height
export const ready = (head, out) => make(READY, head, false, out);
export const MIRROR = [1, 0, 3, 2, 4, 5, 7, 6];     // the player's left is the opponent's right
