# What still looks false

Worked from the top by each shift. Add to it whenever something in a still gives the game away.

- [x] Every house the same. Planned families, checked for clones.
- [x] Flat land. `land.js`: hills, rolls, hummocks, terraces, worn lanes.
- [x] Bare trees. Firs and leafed oaks.
- [x] Windows like stickers. Rooms with depth behind the glass.
- [x] No smoke, nothing left lying about.
- [x] Lanes. Cart ruts with squeezed-up edges and standing water, an older pair that wandered, trodden dents (`land.track`). The square's cobbles were looked at up close and are fine.
- [x] Banks. Dry-stone retaining walls, turf hanging over the edge, roots, and steps cut in (`bank.py`, `land.cut`, `banks()` in `settle.js`). Only banks steeper than about 0.4 m get one: the long gentle slope by the first street view is still plain.
- [x] Yards are thin. Paths worn from door to lane (`doorways()` and `land.tread`), kitchen beds, middens, dropped straw, a wet drip line under the eaves. Done 25 December. Middens are still few, because the village is steep and tight.
- [x] House walls meet the ground on a clean line. Rank grass, docks and dead stalks now stand against every wall and fence that nobody walks along (`verge`). Splash marks come from `grime`. Done 25 December.
- [x] The foot of walls: planks, poles, spare stones, old wheels, ladders, hurdles and broken pots, felt for so they rest on the wall (`wallside`). Done 26 December.
- [x] Yard ground was the forest floor. Now thin worn turf (`ground/turf`, laid by `yard` in `world.ground`), bare earth showing through, and short grass standing off it (`sward`). Done 26 December.
- [x] Mud and earth in moonlight shone white, like snow. Only standing water shines now, and wet mud is darker. Moss is olive, not lawn green. Done 26 December.
- [ ] Nettles, weeds and grass tufts from the shelf are 6 to 29 cm tall, so scattering them at size 1 shows nothing at walking height. Use `verge`, or nettles at size 4 to 5.
- [ ] Some doors come out by a porch post or a steep bank. The lane is clear, but four of 39 doors cannot be reached in a straight line.
- [ ] Fen: reeds, tussocks and willows are planted, a jetty runs out over the mere, and trunks lie in the water. Still wanted: scum at the edge, mist lying in bands.
- [ ] Far hills need a tree line that breaks up, and one or two distant lights.
- [x] The palisade is too regular. Now eight different lengths of round, axe-pointed trunks, some sagging, snapped or boarded over, mossy on the north side. The legs of the wall walk used to stop in the air where the ground fell away; they go deep now. Done 26 December.
- [ ] Forest floor: needle litter under firs, leaf drifts in hollows, saplings, trees that have fallen on each other.
- [ ] Thatch and slate at arm's length.
- [ ] Nobody lives here. No people, animals or undead yet: needs Matt's say on how they look.
- [ ] A bank wall stops dead at its ends. Want it to tumble away into loose stones. `drystone.py` now has the way to do it: `fall`, `stub` and `loose()`.
- [x] Lamp posts are plain square planks with the board joints running across them. Want round, tarred, leaning posts with a proper bracket. Done 25 December: `lamp-post-a`, `lamp-post-b`.
- [ ] Far off, the shingle roofs in shadow go one flat brown.
- [x] Inside: windows want a deep sill with something on it, and a glimpse of the village outside. Done 25 December.
- [ ] Inside: cobwebs, soot above the hearth, worn paths on the floor, crumbs, drips of wax on the table.
- [ ] Inside: walls want one or two hung things that aren't shelves: tools, a coat, a braid of straw.
- [ ] Plank backs, boarded doors and panelling still use the board picture. They want the form layer too.
- [ ] Hearth hoods are one flat side sheet. Want thickness and a hand-smoothed edge.
- [ ] Washing lines, wagon covers and the loom still have drawn folds. Give them `soft.py`.
- [ ] Put `homes.js` into `village.html`, so village houses open too.
- [ ] From the top of the wall walk the ends of each four metres still show as a step in the boards. Want a short ladder and a turn of rail at some of them.
- [ ] Somebody walking the exact middle of three side lanes is stopped by a house corner near where the lane starts. The main lane and the way to the jetty are clear.
- [ ] Washing hangs so low in two yards that it nearly touches the ground.
- [x] The bank by the jetty. Trodden paths, turf, tubs, baskets and two boat sheds. Done 26 December. Fish scales are still missing.
- [ ] The big boat shed on the mere stands empty. The Coldfen boat (`things/coldfen-boat.glb`) is an old single file that `w.place` cannot take, so it needs making again in the forge (see the queue).
- [ ] Big-leaved ferns are the same bright size and shape all over the bank. In December most would be brown and flat.
