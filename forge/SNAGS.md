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

## Open

- [ ] **Two versions of every surface.** A game with one shared sheet needs its own copy of each surface and its own colours (`games/standto/tint.json`), so what you approve on the shelf is not quite what ships. Want one sheet the forge makes itself, from its own materials.
- [ ] **Versions can disagree.** A recipe that rolls its dice a different number of times in the light version puts things in different places. The rule is written down, but nothing tests it. Want a check that lays the versions over each other.
- [ ] **`headset` pieces have no agreed budget.** The barn, farmhouse and pigsty are 43,000 to 48,000 triangles each in the headset version and nothing objected. Stand To gets by with a plainer version beyond 17 m, which the forge does not make: it goes straight from headset to far.
- [ ] **Footings.** Pieces assume flat ground, so a building on a slope shows its underside. Want every building to carry half a metre of footing, or a way to ask how steep the ground is.
- [ ] **Old recipes use the old ways.** The barn and farmhouse now have laid stone and single slates (`facing.py`). The village (`ww2-village`) and the privy still do not. Nothing lists which recipes break the Depth rule.
- [ ] **Bark is one flat scan.** No relief for trunks at arm's length in a game, and no birch, beech or cut log ends.
- [ ] **`again.py` does not know about games.** Change a recipe and the game's copy goes stale without a word.

- [ ] **Packed games are fat.** Stand To's pieces come to 17 MB because every corner of every stone is stored three times over. `fast.mjs` already packs the shelf to a fifth: `pack.py` should use it.
