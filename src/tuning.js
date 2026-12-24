// Every number worth arguing about lives here. Distances in metres, times in seconds.
export const BLADE = { gap: .10, len: .92, r: .025 };          // hilt centre to emitter, blade length, contact radius
export const SPEED = { up: 1.03, down: .97, streak: 2, learn: .45, learnCut: .55 }; // 1 = real speed
export const TIME = {                                           // all at real speed; the engine divides by the fighter's speed
  tell: .35, strike: .23, follow: .14, recover: .27, feint: .3,
  openWeak: .12, recoil: .15, parry: .085, slip: .34, stagger: .7, gap: [.1, .6], link: .62, press: .8, point: 1.12        // link: a follow-up's wind-up, as a share of a fresh one
};

export const RULES = {
  weakAt: .72,          // contact beyond this fraction of your blade is a weak parry
  slip: .34,            // blades closer to parallel than this (radians) slide past each other
  overpush: .5,         // push this far through a block and your blade shorts out
  shortFor: .45,
  rejoin: .06,          // after a clash your blade scores again once it is back with your hand
  catchUp: 12,          // m/s
  cut: { path: .55, speed: 3 },      // a scoring cut travels this far and lands this fast
  thrust: { path: .22, speed: 1.2 },
  aim: .45, arm: .52,   // a cut has to travel at him, or be made with the arms out
  edge: .3,             // the first 30% of the blade does not score
  perfect: { ms: 150, speed: 3, path: .2 },   // meet his cut this late with a cut of your own, and you go straight through
  duelTo: 5, dying: .75, breath: .55,          // rounds to win, seconds to fall, seconds before the next attack can come
  jolt: .07, drill: 30, coach: 45
};

export const DIST = { guard: 2.15, contact: 1.33, lunge: 1.0, closest: 1.1 };
