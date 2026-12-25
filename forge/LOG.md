# Forge log

**24 December 2026, first night.** Built the forge. Made: field car (master and headset), eight houses, nine trees, two wall sections, gatehouse. Fetched: ferns, grasses, nettles, trunks, stump, boulders, branches, barrel, bucket, lantern, doors, then the scans list. Lessons: pictures beat labels; separate dice for decisions; a part's grade matters. Next shift: the caravan wagon.

The unattended run did 49 jobs with no failures, and ten were then rejected by eye. The checks measure shape, not taste. The broken-roots scans are red earth and want recolouring to peat before use.

**24 December, night.** Matt agreed to nightly shifts, three a night. The whole shift was tested from a clean copy: set-up, search, a house, its picture, a scan, the index and the tests. The forest comes first: needles, then leaves.

**24 December, late.** Matt said the village was too uniform, and he was right: `variety.py` found 8 of the 10 forest houses were clones. They all shared one plan, one roof and one moss pattern. Every house has been replaced with a planned family of 20: thatch, slate and shingle, wings, lean-tos, dormers, porches, props, and settled walls. New: `matter.py` (brings in and recolours surfaces), `variety.py`, `yard.py` (log piles, fences, carts, wells, washing lines, troughs). The trees and rocks passed the clone test.

**24 December, second shift (three recipes, 17 assets).** The forest is alive. Made: dark firs `tree-fir-a` to `e`; oaks in summer and autumn leaf, `tree-oak-green-a` to `c` and `tree-oak-brown-a` to `c` (same letter, same tree, so one spot can change season: never put a green and a brown of the same letter in one scene); hanging moss `moss-hanging-a` to `c`, and bare oaks draped in it, `tree-oak-bearded-a` to `c`. New materials: fir bark, fir needles, green and brown oak leaves, hanging moss (`recipes/leaves.py`).

Turned down along the way: first needle sheet (packed so tight the boughs looked like flat leaves), first two moss sheets (bottle brushes, then icicles), first far versions (the fir lost its trunk, the oak had metre-wide leaves). No finished asset was rejected.

For the next shift:
- Leaves are cut-out sprays: `s.spray(...)` in `structure.py`, four to a sheet. `beard=1` hangs moss on any tree, `leaf=` and `full=` leaf an oak, `bare=` lifts a fir's skirt. `moss.curtain()` hangs moss on anything, so use it on `root-arch` and `willow-pollard`. A recipe with `SOFT=True` has no hit shape.
- Seeds did not repeat before tonight: Blender seeds its noise from the clock. Fixed in `structure.py`. The older bare trees, walls and gatehouse are fine as files, but building one again gives a different one, so do not rebuild them to change a detail.
- Look at the far version too, not only the near one. The shelf picture never shows it. Look in the real viewer (`world.js`) as well: the icicles only showed there, and the cause was shine, not colour.
- The shelf pictures show the moss darker than a scene does, because the camera is on its shaded side.
- `village.html` was left alone. It still has only bare trees: swapping some `tree-mast` for `tree-fir` near the path is the obvious next thing, if Matt wants it. Not tried on a real graphics card yet.
- Next in the queue: `root-arch`.
**24 December, last thing.** Matt asked for natural ground, centralised tools and a loop on realism. Made `forge.py` (one front door), `land.js`, `settle.js`, smoke, rooms behind windows, `stills.py`, `REALISM.md`. The village is rebuilt on a hill with 39 houses.

**25 December 2026, first shift (three recipes, 21 assets).** Made: oaks grown into arches over a path, `root-arch-a` to `g`; pollarded willows, `willow-pollard-a` to `d`, `f`, `g`; fen plants, `reed-bed-a` to `h` (a, d, h tall reeds; b, e reedmace; c, f, g sedge tussocks). New matter: willow bark, willow leaves, reeds, reedmace and sedge, the last three in summer and winter dress. Lanes in `world.js` now have ruts, water and trodden dents.

Turned down: `willow-pollard-e` (two lumps on top like ears: a toy). Changed after looking: arch crowns like pom-poms, willow knuckles like potatoes on sticks, side shoots like thorns, reed plumes that looked like broad leaves from ten metres, a tussock in a plant pot, footprints like a biscuit cutter. A bolder version of the square's cobbles was tried and undone: worse than what was there.

For the next shift:
- `forge/trial.html` is new. It stands anything on real ground in the real viewer: `put=id:x:z:turn:size`, `view=`, `wood=1`, `pond=1`. Most faults above only showed there.
- Every arch can be walked through: at least 2.7 m of headroom. `root-arch-a`, `b`, `e` and `g` are over 2.3 m wide between the legs at body height, `c` and `d` about 1.9 m. The path runs through along z.
- `tree.py` now lends its parts: `fuse()` melts limbs into one skin, `twigs()`, `bearded()`. Checked: `tree-oak-bearded-a` rebuilds exactly the same.
- `recipes/leaves.py` has `blade()` for drawing any long leaf.
- Reeds cost about 1,500 triangles or fewer a clump, so plant them thickly. They start 0.3 m below the ground, so they can stand in shallow water. Turn neighbours much the same way: the wind has them all over to one side.
- `variety.py alike` cannot judge soft things (no hit shape), so the reeds were compared by eye.
- Not tried on a real graphics card: the lanes' new relief adds work for every pixel of road.
- Next in the queue: `caravan-wagon`.
