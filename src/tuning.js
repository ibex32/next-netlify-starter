// Every number worth arguing about lives here. Distances in metres, times in seconds.
export const BLADE = { gap: .10, len: .92, r: .025 };          // hilt centre to emitter, blade length, contact radius
export const SPEED = { start: .5, min: .35, max: 1.2, up: 1.05, down: .94, streak: 2, learn: .35 }; // 1 = real speed

export const TIME = {                                           // all at real speed; the engine divides by current speed
  tell: .35, strike: .23, follow: .14, recover: .42, feint: .3,
  openStrong: .75, openWeak: .12, recoil: .2, parry: .15, react: .2, stagger: .7, gap: [.35, 1.1]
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
  edge: .3,             // the first 30% of the blade does not score
  feintFrom: .8,        // speed at which feints start
  duelTo: 5, drill: 30, learn: 12
};

export const DIST = { guard: 2.15, contact: 1.33, lunge: 1.0, closest: 1.1 };
