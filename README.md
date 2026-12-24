# Riposte: a VR sword duelling trainer

Open `index.html` over HTTPS in the Quest browser and press Enter VR. No build step.

| File | Job |
|---|---|
| `src/tuning.js` | Speeds, timings, distances, scoring rules. Change these first. |
| `src/opponents.js` | The ladder: one skill table, then five fighters with their guards, attacks, combinations and counters. |
| `src/coach.js` | Notes why each blow landed, picks your most costly fault, and sets the drill for it. |
| `src/roam.js` | Where he is in the room: circling, chasing, giving ground. The duel is worked out as if he were straight ahead. |
| `src/steps.js` | Footwork averaged from motion capture. |
| `src/lines.js` | The eight lines you defend and the guard that stops each. |
| `src/fighter.js` | How an opponent thinks and moves: wind-up, feint, strike, recover, parry, stagger, and how the body carries it. |
| `src/engine.js` | The duel: blade collision, parry strength, cut scoring, adaptive speed. |
| `src/body.js`, `src/geom.js` | Feet, hips, trunk, joints and hit zones; segment and sword maths. |
| `src/view.js`, `src/audio.js`, `src/main.js` | Drawing, sound, controls and menus. |

The engine has no graphics or browser code, so fights can be simulated: `npm install`, then `npm test`.
`tools/film.mjs` films his movement frame by frame. `tools/browser.mjs` takes screenshots and runs an emulated Quest 2.

## Rules
- Blades cannot pass through each other. After a clash your blade scores again only once it is back with your hand.
- Push half a metre through a block and your blade shorts out for 0.45 s.
- A Duel is first to five rounds. One clean hit ends a round, and the next starts about a second later with no menu.
- His cuts come from the shoulder. The blade stays within about 110 degrees of the forearm, as far as a wrist goes, and carries on through after a cut.
- In a Duel one clean hit kills, either way. A cut has to travel at him or be made with the arms out; sweeping between guards does not count.
- He looks after himself: he covers up, springs back after a block, backs away from your point, and at the higher ranks drops his own attack to save his skin. After a strong block you have a fraction of a second before he can cover.
- Block with the lower 72% of the blade for a strong parry, which leaves him open. The outer part gives a weak one.
- A cut must travel 55 cm and land at 3 m/s. Thrusts need 22 cm at 1.2 m/s.
- Five fighters in order: Falk (longsword), Hale (sabre), Ren (kendo), Nova (sport saber), Orin (all four). Each is faster and smarter on every measure; `test/ladder.test.js` enforces it.
- Speed moves only inside a fighter's own band, and the bands never overlap.
- He circles you inside an arc that widens by rank (25 to 105 degrees either side), so you never turn a full circle. In Learn he stays put.
- Low left and low right are leg cuts and rising cuts. Block them with the point at the floor. The headset cannot see your legs, so they are placed from your head.
- Coach: starts at 75% of his speed, speeds up as you get it right, and passes you after five in a row at his full speed.
- Every fighter has three named combinations, two counters and feints. Only a strong block on the last blow of a combination leaves him open.
- Perfect counter: meet his cut in its last 150 ms with a cut of your own. You go straight through.

## Credit
Motion capture data from the ACCAD Open Motion Project, The Ohio State University (CC BY 3.0), via github.com/fr4j4/pixel-series-mocap. Reduced here to average step timing and shape.
