# Snags in the forge itself

Matt, 25 December 2026: use only the forge, and flag anything that gets in the way, so the process gets better. Add to this whenever the forge slows you down, misleads you or lets something poor through. Say what happened, what it cost, and what would fix it. Tick it when it is fixed.

## Fixed

- [x] **Nothing measured a surface.** Only shape was checked, so plastic-looking things passed. Now `floor.py`.
- [x] **A good surface could still arrive blurred.** The floor looked at the shelf, not at what a game was given. Stand To's stone, plaster and slate went out at 4 to 6 mm to a dot against a limit of 2. Now `forge.py pack` measures what it packs and says so.
- [x] **The touch check failed good things.** It measured the hidden backs of stones inside a wall, 200 mm from anything you could touch. It now tests only what a hand could reach.
- [x] **Anything thin and bendy counted as solid.** Loose straw now bends out of the way, like twigs.
- [x] **No field wall, no midden.** Both were made by hand inside the game as a result. Now `drystone.py` and `midden.py`.
- [x] **The clone checker crashed** on any piece without a picture. It now says which one.
- [x] **The shelf picture flattered.** It only ever showed the PC version. `forge.py compare` puts headset beside PC, whole and at arm's length. First use: the barn's corner stones were pillows on PC and boxes in the headset, and the new wall stones looked stuck on like tiles.
- [x] **No check for daylight.** `forge.py daylight` looks from 18 sides. First run: 97 of 402 pieces could be seen through. Rifles, a wire reel and a manure heap were partly inside out.
- [x] **Surfaces could face the wrong way.** `right_way()` in `structure.py` now turns every face outwards as a piece is built, and gives thin sheets a back. Older pieces keep their faults until they are rebuilt: `python3 forge/again.py`.
- [x] **Headset pieces had no limit.** `forge/budget.json` sets one by size, `floor` enforces it, and `pack` checks what it ships. The barn, farmhouse and pigsty went from about 33,000 to 48,000 triangles down to under 30,000.
- [x] **Packed games were fat.** `pack.py` now squeezes with `pack_small.mjs`: 17 MB became 7, of which about 1 MB is needed to start.
- [x] **A shared sheet was a sixteenth as detailed as the shelf.** Stand To squeezed 2048 surfaces to 512 to save memory, so buildings looked crisp on the shelf and blurred in the game. `thin.stack()` in `thin.js` holds a whole sheet at 1024 in less memory than 512 took before.
- [x] **Everything came out too clean.** `grime()` in `structure.py` works out where dirt gathers (splashed up from the ground, run down below sills and eaves) and every building gets it.

## Open

- [ ] **Two versions of every surface.** A game with one shared sheet needs its own copy of each surface and its own colours (`games/standto/tint.json`), so what you approve on the shelf is not quite what ships. Want one sheet the forge makes itself, from its own materials.
- [ ] **Versions can disagree.** A recipe that rolls its dice a different number of times in the light version puts things in different places. The rule is written down, but nothing tests it. Want a check that lays the versions over each other.
- [ ] **Footings.** Pieces assume flat ground, so a building on a slope shows its underside. Want every building to carry half a metre of footing, or a way to ask how steep the ground is.
- [ ] **Old recipes use the old ways.** The barn and farmhouse now have laid stone and single slates (`facing.py`). The village (`ww2-village`) and the privy still do not. Nothing lists which recipes break the Depth rule.
- [ ] **Bark is one flat scan.** No relief for trunks at arm's length in a game, and no birch, beech or cut log ends.
- [ ] **`again.py` does not know about games.** Change a recipe and the game's copy goes stale without a word.


- [ ] **The shelf picture does not show dirt.** It draws the surface but not the wear painted on it, so a grimy barn still looks clean there. The anvil page does show it.
- [ ] **The sheet for a game is still made by hand.** `games/standto/sheet.py` picks each surface and its strength one by one.
- [ ] **Nothing says how a piece meets the ground.** The game had to add its own dark patch under each thing. Pieces should carry one.
- [ ] **Dry stone on a slope shows snow through its lowest joint.** The headset version has wide gaps between courses, and sloping ground passes through one. The footing course wants to be one solid band.
- [ ] **Trimming to the limit can spoil a piece.** The pigsty's yard walls turned into stacks of blocks and every number still passed. Look at the comparison picture after any trim.
