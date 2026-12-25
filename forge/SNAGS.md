# Snags in the forge itself

Matt, 25 December 2026: use only the forge, and flag anything that gets in the way, so the process gets better. Add to this whenever the forge slows you down, misleads you or lets something poor through. Say what happened, what it cost, and what would fix it. Tick it when it is fixed.

## Fixed

- [x] **Nothing measured a surface.** Only shape was checked, so plastic-looking things passed. Now `floor.py`.
- [x] **A good surface could still arrive blurred.** The floor looked at the shelf, not at what a game was given. Stand To's stone, plaster and slate went out at 4 to 6 mm to a dot against a limit of 2. Now `forge.py pack` measures what it packs and says so.
- [x] **The touch check failed good things.** It measured the hidden backs of stones inside a wall, 200 mm from anything you could touch. It now tests only what a hand could reach.
- [x] **Anything thin and bendy counted as solid.** Loose straw now bends out of the way, like twigs.
- [x] **No field wall, no midden.** Both were made by hand inside the game as a result. Now `drystone.py` and `midden.py`.
- [x] **The clone checker crashed** on any piece without a picture. It now says which one.

## Open

- [ ] **Two versions of every surface.** A game with one shared sheet needs its own copy of each surface and its own colours (`games/standto/tint.json`), so what you approve on the shelf is not quite what ships. Want one sheet the forge makes itself, from its own materials.
- [ ] **Versions can disagree.** A recipe that rolls its dice a different number of times in the light version puts things in different places. The rule is written down, but nothing tests it. Want a check that lays the versions over each other.
- [ ] **The shelf picture flatters.** It is always the PC version. The field wall looked perfect there and had wide black joints in the headset version. Want the picture to show headset beside PC, from arm's length.
- [ ] **`headset` pieces have no agreed budget.** A pigsty came out at 38,000 triangles and nothing objected. The check only looks at PC.
- [ ] **No check for daylight.** Corners let light through and a roof had no underside. Only looking caught it. Want rays fired at a piece from outside to find gaps.
- [ ] **Footings.** Pieces assume flat ground, so a building on a slope shows its underside. Want every building to carry half a metre of footing, or a way to ask how steep the ground is.
- [ ] **Old recipes use the old ways.** `ardennes.py` still wraps wall pictures round blocks (`rag`, `slates`), against the Depth rule: the barn and the farmhouse. Nothing lists which recipes break the rule.
- [ ] **Bark is one flat scan.** No relief for trunks at arm's length in a game, and no birch, beech or cut log ends.
- [ ] **`again.py` does not know about games.** Change a recipe and the game's copy goes stale without a word.
