# One shift at the forge

For a fresh session working with nobody watching. Read `PYRAMID.md` first (one page, and it settles every argument), then `GUIDE.md`. One shift makes **one to three new recipes**, looks hard at each, and pushes. Two good assets beat five poor ones. Stop after about 90 minutes.

1. **Set up** (tested from a clean copy: under a minute). Clone branch `kit`, then `./setup.sh`. `python3 forge.py` lists every tool. Set `KIT_DL` and `KIT_SCANS` to empty folders of your own outside the clone, each path ending in `/`.
2. **Claim the top recipe** in `forge/queue.json` whose state is `waiting`: set it to `taken` with a `since` time, then commit and push that alone, so a shift that overlaps yours takes the next one. A `taken` recipe more than three hours old was abandoned, so you may take it.
3. **Read its *why*:** it carries canon. If canon is unclear, search the second brain if you have it, and never invent lore. Mark anything invented as PROPOSED in the card. Never use the 1940s things (field car, Stand To's pieces) for Aschehafen.
4. **Look before making.** Break the thing down by the layers of `PYRAMID.md`: its matter, its finishes, its forms, its parts. Write those as a list of plain phrases and run `python3 forge/find.py --plan needs.json`, then `python3 forge.py parts <word>` for each part. Use what we have, then fetch, then make. Only take CC0 sources and credit them in `CREDITS.md`. Check colour and age with `--look`: labels lie.
5. **Make any missing part first, on the bench** (`forge/bench/`, with `@part(...)`), and look at it on its own. **Then write the recipe** in `forge/assets/`. The recipe only arranges: it calls forms and parts, never imports from another recipe, and never makes its own version of something on the bench. Decisions come from `s.p` and must be asked in the same order in every version. Decoration comes from `s.r`. Add its kind to `forge/says.json`.
6. **Never make clones.** Matt's rule: nothing real is uniform. Give every recipe a `life(dice, **fixed)` that decides, in this order: what kind it is, how big, what it is made of, and what has happened to it since (leaning, mended, half bald, propped up, added to). See `house.py` and `yard.py`. Change the *shape*, not only the colour. Shift all noise by `s.off`, so no two share a pattern, and bend the finished thing with `s.warp`, so nothing is dead straight. Then let `python3 forge/variety.py family <recipe> <name> <how many>` choose lives as unlike each other as it can.
7. **Build, then look:** `python3 forge/structure.py <recipe> <id> <seed>`, `python3 forge.py pyramid <id>` (which layers it used), `python3 forge/picture.py <id>`, open the picture, and look at it on the anvil (`anvil.html#<id>`), touch shape included, in low sun as well as the workshop light, split between PC and headset (`anvil.html#<id>?vs=headset&light=low&tab=detail`), and beside its family. Then `python3 forge.py compare <id>` and look at PC beside headset at arm's length, and `python3 forge.py daylight <id>`. Ask: would a carpenter believe it? Does it stand on something? Is it worn where hands and weather go? Fix and look again, up to three times.
8. **Pass or fail.** `python3 forge.py pyramid` finds nothing new. Hit shape: 95% within 70 mm for buildings, 40 mm for objects. Under 210,000 triangles on a PC. If it isn't good, set the state to `needs a look` and say why. Never pass something you haven't looked at.
9. **Variants and scans.** Once a recipe is good, plan a family of four to eight with `variety.py family`, which puts them in the queue. After they are built, run `python3 forge/variety.py alike <name>`: anything marked CLONE is changed or dropped. Add a free outside item to `scans` only if a waiting recipe or scene needs it. `python3 forge/night.py --minutes 30` then builds them by itself. Look at every result on one sheet: it checks shape, not taste, and on the first night it passed a jug with printed tulips. Wrong century, wrong place: put it in `forge/rejects.json` with the reason and delete it.
10. **Finish:** `python3 forge.py sound voices` (gives it a voice; add a line to `soundforge/voices.py` if it does something new), `python3 forge/cards.py`, `python3 forge/find.py --build ours`, `node test/solid.test.mjs`. If a test fails, fix it or leave that asset out. Mark the queue. Add a dated line to `forge/LOG.md`: what was made, what failed, what the next shift should know.
11. **Push to `kit` only.** Pull with rebase first. If `index/`, `assets.json` or `cards/` clash, keep theirs and run the two build commands again. If `queue.json` or `LOG.md` clash, keep both sides. Never force a push.

**The realism loop.** Matt asked on 24 December for the forge to keep looping on realism. Give a third of each shift to the first unticked line in `forge/REALISM.md`: take stills with `forge.py stills`, look hard at them, fix the most false thing you can see, take them again, and tick it only if it is plainly better. Add anything new you notice.

**When nothing is waiting:** try the `needs a look` ones once each. Then add six to ten ideas to the queue that round out a set we have half of (Matt, 25 December: he wants comprehensive kits, even of things that are never used), and make the best of them. Keep to the world: medieval, grounded, no invented lore.

**Accepted by Matt, 25 December:** boarded wagons, the round pyre, iron corner posts on pyres.

**Stay inside the kit:** no other branch, no other repository, no other site, nothing published anywhere else, no messages to anyone. If you can't push, stop and say so. Don't look for a way round.

**Depth rule (Matt, 25 December).** Nothing is a picture wrapped on a box. Use the form layer (`forge/form.py`) for beams, stones, slabs and daub, and run `forge/relief.py` on every new material. See "Depth" in GUIDE.md.

**Pyramid rule (Matt, 25 December).** He wants enough volume to fill a deep world, and hybrids come from recipes that quietly make their own wheel, wall or roof. So parts come before assets. One new part that ten things will use beats three new assets. Each shift also pays off one line of `owed` in `forge/pyramid.json`.

**Collision rule (Matt, 25 December).** Nothing may cut into anything else. Use `fit` indoors and `w.clear` outdoors, and keep `test/fit.test.mjs` at zero cuts.

**Weigh what you add.** After placing anything new in a page, run `python3 forge.py weigh <page>`. Over budget means fix it before saving, usually with a lighter version further off, not by leaving things out.

**Quality floor (Matt, 25 December).** A tank passed every check we had and still looked like cheap plastic, because we only ever checked shape. Now:

1. **Paint from photographs.** Metal, paint, rust, stone, cloth and mud start from a scan. Noise may decide *where* a thing is worn, never what the wear looks like. `forge/metals.py` and `forge/coat.py` show how.
2. **Pass `python3 forge.py floor thing/<id>`** (or `iron/olive`). It measures blur, light and dark near and far, bumps, spread of gloss, and whether metal is really metal. Never lower a limit in `forge/floor.json` to let something in. `owed` lists old pieces that fall short: mend them, and never add new work to it.
3. **Big things need the close-up layer.** Anything too large for its picture (over 2 mm to the dot, or 3 mm past a metre and a half) carries a mask and `grit`, so there is still something to see at arm's length.
4. **If it exists, look at photographs of it first**, from the front, side and back, and put yours beside them. A Sherman went out angular because nobody did.
5. **Look from arm's length as well as from the shelf camera**, in the light it will be used in.

**Snags (Matt, 25 December).** When the forge itself gets in your way, write it in `forge/SNAGS.md`, and give the top open one a turn when you can.

**Size and sharpness (Matt, 25 December).** A headset version has a limit by size, in `forge/budget.json`; `floor` and `pack` both check it. After any trim, open the comparison picture: numbers pass on a wall that has turned into blocks. A game's shared sheet holds each surface at 1024 or more, squeezed with `thin.stack`. Ship packs with `pack.py --small`. Judge pictures at 1600 dots wide or more. Buildings get dirt from `grime()` in `structure.py`; set `GRIME=0` in a recipe that should be clean.
