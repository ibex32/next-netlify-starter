# The Crossroads: overnight build (Matt, 23 Dec 23:17: "go deep on design, realism, immersion; replace the current campaign; reskin and redo navigation if needed; comprehensive roadmap and execute")

## His feedback this answers
1. Enemy shoots through terrain, we can't shoot back -> ONE RULE FOR BULLETS (same ray for both sides)
2. Enemy not advancing, mission unwinnable -> squads that manoeuvre for the junction, stuck detection, attack breaks on morale
3. Voices robotic -> Kokoro voices (~/dl/voice/kok). Quiet lines matter most. Matt has NOT yet said if the audition passes.
4. Squad identical -> 5 men known by sight (build, headgear, scarf, beard, coat), others are voices in far holes
5. Trench too well made -> scraped foxholes, frozen dirt, logs, no shelf/board
6. Wave simulator -> defend a crossroads, 360 degrees, attacks by road and through woods
7. Terrain flat -> low rise above the junction, real slopes, dead ground
8. Trees cartoony -> bare trunks + thin dark pines, many, painted treelines behind
9. Squad static, pouring fire -> move between holes, duck, save ammo, drag wounded
10. Summary board breaks illusion -> nothing floating mid-fight; pouches, shouts, men tell you things

## Shape
- `/` = The Crossroads (cross.html). `/arcade` = Stand To as it was at commit 6aee1e8 minus campaign entry. `/watch` keeps working for arcade.
- cross.html is generated: `python3 cx/build.py` = kept core from index.html (cx/core/*.js) + new code (cx/*.js).

## Stages (tick when TESTED, note commit)
- [x] S0 split: core extracted, page boots with guns/hands in an empty snowfield
- [x] S1 the place: height field, rise, junction, 4 roads, wall/barn/shrine/signpost, forest near+mid+painted, foxholes, sky, snow, light by time of day
- [x] S2 bullets: single ray function (terrain, trunks, walls, men) for everyone; penetration none; impacts per material
- [x] S3 enemy: squads, cover nodes, bounding, suppress, flank, retreat, take junction; stuck watchdog
- [x] S4 you: foxhole stance, rest gun on rim, move hole to hole, ammo in pouches, wounds, death -> become another man
- [x] S5 men: five characters, looks, holes, moves, ammo, drag wounded, talk
- [x] S6 voices: script, Kokoro generation, processing, spatial playback, priority queue
- [x] S7 day one: pre-dawn, tree-burst barrage, fog probe, lull, main attack + car, dusk, night challenge, dawn
- [x] S8 honest bot + headset tests + performance; ship; Worker route; old campaign removed from arcade
- [x] S9 days two and three with their own set pieces
- [ ] S10 polish: breath, frost, footprints, letters, music-free sound bed, menus/reskin
## Rules
- Never touch main of next-netlify-starter, other Workers, Safe Hands. No digits in art/ names.
- Test bot must aim and fire real rounds. Never use kill() in a balance test.
## Log

- 23 Dec 23:58: day one SHIPPED live at / (commit 95aa0d4), old game at /arcade. Built from cx/*.js by `python3 cx/build.py`; check with cx/chk.sh. Honest bot: bot.js + `Q=1 node pl.mjs pre 1200 1` (phase, seconds, difficulty 0-2). Headset test vx.mjs, voices vo.mjs, line-up lu.mjs, land photos vw.mjs (needs `build.py view`).
- NEXT: days two and three (S9), then S10: hands-on polish, triangle/perf check in headset, watch page for the new game, night darkness, more bodies/sound.

- 24 Dec 00:50: days two and three live, watch mode for the campaign live (/watch switches by itself, /hill is the campaign's own view). Full three-day bot runs: `node full.mjs 1` (add BOT='{"sig":0.016,"react":1.9}' for a clumsy player), with speech: fullv.mjs. Regular: 1 to 7 of 8 men dead by the end; about one run in four needs the last day again.
- Open: human verdict on voices (shouts weakest), real headset frame rate, men dragging each other (doc runs to them instead), frost/letters polish.
