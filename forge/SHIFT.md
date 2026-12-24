# One shift at the forge

For a fresh session working with nobody watching. Read `GUIDE.md` first. One shift makes **one to three new recipes**, looks hard at each, and pushes.

1. **Set up.** Python 3.13: `pip install bpy fastembed opencv-python-headless numpy`. Clone branch `kit`.
2. **Take the top recipe** in `forge/queue.json` whose state is `waiting`. Read its *why*: it carries canon. If canon is unclear, search the second brain for it, and never invent lore. Mark anything invented as PROPOSED in the card.
3. **Look before making.** Write its needs as a list and run `python3 forge/find.py --plan needs.json`. Use what we have, then fetch, then make. Check colour and age with `--look`: labels lie.
4. **Write the recipe** in `forge/assets/`, in the manner of `house.py`. Decisions come from `s.p` and must be asked in the same order in every version. Decoration comes from `s.r`. Add its kind to `forge/says.json`.
5. **Build, then look:** `python3 forge/structure.py <recipe> <id> <seed>`, `python3 forge/picture.py <id>`, and open the picture. Ask: would a carpenter believe it? Does it stand on something? Is it worn where hands and weather go? Fix and look again, up to three times.
6. **Pass or fail.** Hit shape: 95% within 70 mm for buildings, 40 mm for objects. Under 140,000 triangles on a PC. If it isn't good, set the state to `needs a look` and say why. Never pass something you haven't looked at.
7. **Look at every scan** `night.py` brings in, on one sheet. It checks shape, not taste: on the first night it passed a jug with printed tulips. Wrong century, wrong place: put it in `forge/rejects.json` with the reason and delete it.
8. **With time left:** `python3 forge/night.py --minutes 40` works through scans and variants by itself.
9. **Finish:** `python3 forge/cards.py`, `python3 forge/find.py --build ours`, `node test/solid.test.mjs`. Mark the queue. Add a dated line to `forge/LOG.md`: what was made, what failed, what the next shift should know. Commit and push to `kit` only.

Stay inside the kit: no other branch, no other site, nothing published anywhere else.
