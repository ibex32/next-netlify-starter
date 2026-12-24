# One shift at the forge

For a fresh session working with nobody watching. Read `GUIDE.md` first. One shift makes **one to three new recipes**, looks hard at each, and pushes. Two good assets beat five poor ones. Stop after about 90 minutes.

1. **Set up** (tested from a clean copy: under a minute). Clone branch `kit`, then `pip install bpy fastembed opencv-python-headless numpy` (Python 3.13). Set `KIT_DL` and `KIT_SCANS` to empty folders of your own outside the clone, each path ending in `/`.
2. **Claim the top recipe** in `forge/queue.json` whose state is `waiting`: set it to `taken` with a `since` time, then commit and push that alone, so a shift that overlaps yours takes the next one. A `taken` recipe more than three hours old was abandoned, so you may take it.
3. **Read its *why*:** it carries canon. If canon is unclear, search the second brain if you have it, and never invent lore. Mark anything invented as PROPOSED in the card. Never use the 1940s things (field car, Stand To's pieces) for Aschehafen.
4. **Look before making.** Write its needs as a list of plain phrases and run `python3 forge/find.py --plan needs.json`. Use what we have, then fetch, then make. Only take CC0 sources and credit them in `CREDITS.md`. Check colour and age with `--look`: labels lie.
5. **Write the recipe** in `forge/assets/`, in the manner of `house.py` or `tree.py`. Decisions come from `s.p` and must be asked in the same order in every version. Decoration comes from `s.r`. Add its kind to `forge/says.json`.
6. **Build, then look:** `python3 forge/structure.py <recipe> <id> <seed>`, `python3 forge/picture.py <id>`, and open the picture. Ask: would a carpenter believe it? Does it stand on something? Is it worn where hands and weather go? Fix and look again, up to three times.
7. **Pass or fail.** Hit shape: 95% within 70 mm for buildings, 40 mm for objects. Under 140,000 triangles on a PC. If it isn't good, set the state to `needs a look` and say why. Never pass something you haven't looked at.
8. **Variants and scans.** Once a recipe is good, add three to five variants of it (new seeds and options) to `variants` in the queue. Add a free outside item to `scans` only if a waiting recipe or scene needs it. `python3 forge/night.py --minutes 30` then builds them by itself. Look at every result on one sheet: it checks shape, not taste, and on the first night it passed a jug with printed tulips. Wrong century, wrong place: put it in `forge/rejects.json` with the reason and delete it.
9. **Finish:** `python3 forge/cards.py`, `python3 forge/find.py --build ours`, `node test/solid.test.mjs`. If a test fails, fix it or leave that asset out. Mark the queue. Add a dated line to `forge/LOG.md`: what was made, what failed, what the next shift should know.
10. **Push to `kit` only.** Pull with rebase first. If `index/`, `assets.json` or `cards/` clash, keep theirs and run the two build commands again. If `queue.json` or `LOG.md` clash, keep both sides. Never force a push.

**When nothing is waiting:** try the `needs a look` ones once each. If those are done too, make nothing, say so in `LOG.md`, and turn off your own scheduled task if you have one. Matt adds more when a story or game needs them.

**Stay inside the kit:** no other branch, no other repository, no other site, nothing published anywhere else, no messages to anyone. If you can't push, stop and say so. Don't look for a way round.
