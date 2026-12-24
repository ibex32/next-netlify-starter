# Riposte: a VR sword duelling trainer

Open `index.html` over HTTPS in the Quest browser and press Enter VR. No build step.

| File | Job |
|---|---|
| `src/tuning.js` | Speeds, timings, distances, scoring rules. Change these first. |
| `src/lines.js` | The style: six attack lines, the guard for each, the opponent's stances. Swap it to teach another style. |
| `src/fighter.js` | The opponent: wind-up, feint, strike, recover, parry, stagger. |
| `src/engine.js` | The duel: blade collision, parry strength, cut scoring, adaptive speed. |
| `src/body.js`, `src/geom.js` | Joints and hit zones; segment and sword maths. |
| `src/view.js`, `src/audio.js`, `src/main.js` | Drawing, sound, controls and menus. |

The engine has no graphics or browser code, so fights can be simulated: `npm install`, then `npm test`.
`tools/film.mjs` films his movement frame by frame. `tools/browser.mjs` takes screenshots and runs an emulated Quest 2.

## Rules
- Blades cannot pass through each other. After a clash your blade scores again only once it is back with your hand.
- Push half a metre through a block and your blade shorts out for 0.45 s.
- Block with the lower 72% of the blade for a strong parry, which leaves him open. The outer part gives a weak one.
- A cut must travel 55 cm and land at 3 m/s. Thrusts need 22 cm at 1.2 m/s.
- Two blocks in a row: 5% faster. A hit on you: 5% slower. Speed shortens the wind-up; the cut itself never drops below 85% of real speed (55% in Learn).
- He strings up to four cuts together. Only a strong block on the last one leaves him open. Feints begin at 80% speed.
