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
- [x] **The pyramid was not written down, or enforced.** The guide told it three ways, the shift page never mentioned parts, and the only parts were for a 1940s car. So every recipe made its own: five wheels, four slate roofs, six ways to lay stone. Now `PYRAMID.md`, a bench of 51 shared parts (`bench/`), a card on every asset saying what it is made of, and `forge.py pyramid`, which fails anything new that goes its own way.
- [x] **Nothing listed which recipes use the old ways.** `forge/pyramid.json` does, under `owed`.

- [x] **Stills of the village left things out.** They were taken before the close-up pieces had arrived, so carts, stools and barrels were missing and shifts judged an emptier village than Matt sees. `stills.py` now waits. It is slower: about a minute and a half for each view.
- [x] **Every thatched roof had a slot along its ridge.** The two sides stopped 40 cm short of each other. Mended in `bench/roof.py`. Village houses and the well are rebuilt; `home-a`, `home-f` and `home-g` are not, because their light is worked out beforehand. Rebuild them with their light.
- [x] **`relief.py` with no names spoiled every surface a little.** It saved all 65 pictures again each time. It now does only those with no depth yet; `all` does the lot.
- [x] **The clone check crashed on soft things** (straw, grass), which have no touch shape. It now uses the headset shape.

## Open

- [ ] **Two woven fences.** `hurdle` is on the bench now, but `yard.py` still weaves its own (`_wattle`). Move it over when the fences are next rebuilt.
- [ ] **Scans do not say how big the real thing is.** The nettles are 8 cm wide. The card should carry the size the plant grows to.
- [ ] **Two versions of every surface.** A game with one shared sheet needs its own copy of each surface and its own colours (`games/standto/tint.json`), so what you approve on the shelf is not quite what ships. Want one sheet the forge makes itself, from its own materials.
- [ ] **Versions can disagree.** A recipe that rolls its dice a different number of times in the light version puts things in different places. The rule is written down, but nothing tests it. Want a check that lays the versions over each other.
- [ ] **Footings.** Pieces assume flat ground, so a building on a slope shows its underside. Want every building to carry half a metre of footing, or a way to ask how steep the ground is.
- [ ] **Old recipes use the old ways.** The barn and farmhouse now have laid stone and single slates. The village (`ww2-village`) and the privy still do not. `forge/pyramid.json` lists all the old debts: the pyres are the biggest.
- [ ] **Bark is one flat scan.** No relief for trunks at arm's length in a game, and no birch, beech or cut log ends.
- [ ] **`again.py` does not know about games.** Change a recipe and the game's copy goes stale without a word.
- [ ] **The shelf picture does not show dirt.** It draws the surface but not the wear painted on it, so a grimy barn still looks clean there. The anvil page does show it.
- [ ] **The sheet for a game is still made by hand.** `games/standto/sheet.py` picks each surface and its strength one by one.
- [ ] **Nothing says how a piece meets the ground.** The game had to add its own dark patch under each thing. Pieces should carry one.
- [x] **Dry stone on a slope shows snow through its lowest joint.** The headset version has wide gaps between courses, and sloping ground passes through one. The footing course wants to be one solid band. Fixed: a solid footing band in `bench/stone.py`.
- [ ] **Trimming to the limit can spoil a piece.** The pigsty's yard walls turned into stacks of blocks and every number still passed. Look at the comparison picture after any trim.
- [ ] **The form layer mostly vanishes in the headset version.** On a PC a house has laid stones; in the headset it has a photograph of stones on a flat wall. Of 273 built things, 221 use no form at all there. Want a lighter version of each form instead of none, and a budget to go with it.
- [ ] **Shelf pictures go stale.** On 25 December, 226 were older than the thing they show, and the shelf, the look search and the clone check all judge by picture. `again.py` should take the picture again itself.
- [ ] **Nothing is ever marked passed.** The state exists and no asset has it, so nobody can tell what Matt has approved.
- [ ] **A gap can pass the daylight check.** `wall-field-a` has a clear line of sky under its cope stones and scores 0.11 against a limit of 0.22.
- [ ] **Two ways of slating.** `roof()` lays its own (`roof-slates-house`). It should use `slated`, but that changes ten houses and their baked light, so do it when they are next built.
- [ ] **Stand To still wears its own pump, plough, pram, case, chair, churn and milestone** (its `guns/yard.py`), and its own truck. They want making here.
- [x] **Roofs seen from far off were flat sheets.** The far version dropped the slates, so under snow a roof had no rows, and through a scope it looked like card. `slated(..., big=)` lays fewer, bigger slates for distance; the barn, farmhouse, church and village houses use it.
- [ ] **No check looks at the far version.** The comparison picture shows full and headset only. In a shooting game the far one is seen most, and through a scope.
- [ ] **The full village is heavy for a PC.** 238,000 triangles with real slates on eleven houses. No game uses the full one yet; use `only=[...]`, or give it bigger slates.
- [ ] **A recipe can be broken and still pass every check.** The checks look at stored models, not at whether a recipe still builds. On 25 December the privy's recipe was pushed broken for a few minutes after two sessions merged. Rebuild each changed recipe once before saving.
- [ ] **A module and a part share a name.** `forge/bench/stone.py` holds the part `stone`, so `import *` can hand you the file instead of the part. Import it by name, or rename the file.
- [ ] **Plaster goes nearly black in the headset versions of 13 houses.** Shade is kept at the corners of each triangle. A headset wall is one big sheet whose corners all sit in the dark under a timber, so the whole panel goes dark. Measured by area on 25 December: `home-f`, `home-g` and `home-d` keep a fifth to a quarter of the light their PC versions have, `house-forest-b` about a third. Eleven more things lose at least 30% on timber or mud, the beds worst. Fix it once in `structure.py`: work shade out across the panel and give the corners its average, or put a few points inside big panels. See it on the anvil: `anvil.html#house-forest-b?vs=headset&tab=detail`.
- [ ] **The headset version of a house changes colour.** On the same page the slates go from blue-black to brown and the chimney from brown stone to grey. Each version should use matching materials.
- [ ] **A scan in one piece is one material.** The dials turn a barrel's iron hoops silver along with its oak, and cracks run across them. Want a mask of materials on each scan, or the everyday ones built in the forge.
- [ ] **No asset has a family yet** except the new stones. `forge.py contract` counts them.
- [ ] **Moss, mud and snow stand up from grown stones only.** On everything else they are colour and grain, because the shapes come apart at the seams if pushed.
- [x] **A stone could fold in on itself at the corners.** `part/stone` cut some corners deeper than the edges round them, which left a small dark ear. Every dry wall had them. Mended in `bench/stone.py` and the walls built again.
- [x] **Things laid on a slope stood level.** `village.html` worked out the slope for straw, middens and rank grass and `world.js` never read it. `w.place` and `w.clear` now take `lean: [slope along z, slope along x]`.
- [ ] **The clone check cannot judge walls.** Lengths made to join have the same outline by nature, so `bank-wall` scores 0.05 and the new palisade 0.15 when they look quite different. Want it to weigh the picture more for anything made to join.
- [ ] **`again.py` says nothing when it finds nothing.** A name spelt with `_` instead of `-` prints "0 built again. All sound."
- [ ] **Thin closed shells were given false backs.** The step that turns faces outwards misreads anything under about 5 mm thick, and leaves dark squares. `food/fish` is let off by name in `structure.py`; the broken pots happen to pass. Want a proper test for "this is already closed".
- [ ] **The ground is at the limit of 16 pictures.** With `yard` set, the ground uses all the 16 pictures some graphics cards allow at once. Using `yard` together with light kept in the air (`openAir`) would go over. Put two of the ground's pictures on one sheet before doing that.
- [ ] **`forge.py save --help` saves.** It takes `--help` as the message. No harm was done, but it should print help.
- [ ] **Upper floors of five village houses can be seen into from below** (`house-fen-a`, `-e`, `-f`, `house-forest-c`, `-m`; 0.3% to 0.9% against a limit of 0.25%), and `well-b` just over at 0.3%. Already on the owed list in `daylight.json`, but most of what was owed was the thatch, now mended. What is left in the houses is mostly the boards under the first floor.
