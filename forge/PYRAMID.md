# The pyramid

How everything in the forge is made. This page is the only description of it: where another page seems to differ, this one is right. Matt, 24 and 25 December 2026.

This page is how things are **made**. `CONTRACT.md` is who makes which, what they hand on, and the dials every material answers to. Read both.

Each layer is made only from the ones beneath it. Work from the bottom up. When something looks wrong, mend it in the **lowest** layer that is wrong, then build what stands on it again.

| | Layer | What it is | Where it lives | How a recipe gets it |
|---|---|---|---|---|
| 7 | **Light** | light worked out beforehand over a finished scene | `light.py`, `airlight.py`, `lit.js` | `forge.py light`, `forge.py airlight` |
| 6 | **Scene** | assets put together into a place | `world.js`, `settle.js`, `dress.js` | see `GUIDE.md` |
| 5 | **Asset** | one finished thing | `forge/assets/`, `things/` | `forge.py make` |
| 4 | **Part** | a piece that goes into more than one thing: a wheel, a window, a dry wall, a barrel | `forge/bench/` | `from forge.bench.wright import wheel` |
| 3 | **Form** | one lump of real stuff with its depth: a hewn beam, a laid stone, a slab, fallen cloth | `form.py`, `soft.py` | `s.beam`, `s.masonry`, `s.slab`, `s.flags`, `s.cloth`, `s.lathe` |
| 2 | **Finish** | what has happened to a surface: moss, damp, soot, grime, tone, flaking paint | `structure.py`, `bench/finish.py`, `coat.py` | `moss=`, `damp=`, `rnd=`, `soot()`; `grime()` is laid on every building by itself |
| 1 | **Matter** | a scanned surface, its depth, its paleness and its sounds | `materials/`, `kit.json` | its name: `'timber/oak'` |

## The rules

1. **An asset recipe only arranges.** It decides what kind of thing this is, how big, what it is made of and what has happened to it. The making is done by forms and parts.
2. **Never your own version of something shared.** Look first: `python3 forge.py parts wheel`. If the part is not good enough, improve the part, so that everything gets better.
3. **One recipe never borrows from another.** What two recipes need goes on the bench.
4. **If nothing on the bench does the job, make the part first**, then the asset. Put it in `forge/bench/` with `@part(...)` above it, and one example of it in `forge/bench/samples.py`. `python3 forge.py pyramid --try` builds every part on its own, so one that leans on something its first recipe did is caught. Every part has a `job`. A second part for a job that is taken needs a reason, written down.
5. **Every asset says what it is made of.** The builder writes it into `asset.json` and the card by itself: `uses` (matter, finish, form, part) and `shared`, how much of what somebody made came from forms and parts.

## What a recipe can set

Parts obey these if the recipe sets them, and have sensible defaults if it does not: `s.wood`, `s.board`, `s.cover` (surfaces), `s.mo` (moss, 0 to 1), `s.bald` and `s.patch` (how much has gone, or been mended), `s.fine` (it will be seen at arm's length).

## The check

`python3 forge.py pyramid` checks all this, and `forge.py check` fails on anything new that breaks it. Old faults are listed in `forge/pyramid.json` under `owed`. Pay one off whenever you can. Never add to it, and never lower `shared_least`.

`not_parts` in the same file holds names that look like a copy and are not, each with its reason.

## Which stonework

| For | Use |
|---|---|
| A mortared wall, a house foot, a hearth | form: `s.masonry` |
| A field wall, a sty, a bank | part: `stone-wall-dry` |
| Stones on a wall that is already there, with plaster round them | part: `stone-facing` |
| Corners, sills and lintels | parts: `quoins`, `opening-surround`, `stone-squared` |

Matt has not yet said which of these looks right, so do not restyle them and do not add another. When he chooses, the change is made there once and everything above is built again.

## Three things that do not follow it, and why

- **Scans** (`bring.py`) arrive finished, as assets. Use them for what grows, or for small things seen now and then. Never as a way round making a part.
- **The field car** has an older bench of its own (`parts.py`, `finish.py`, `shape.py`), for a path-traced master. Do not build anything new on it.
- **The tank and the jeep** (`ww2-sherman`, `ww2-jeep`) were modelled inside Stand To and brought in whole. Do not do this again: model in the forge, and let the game pack from it.

## When a low layer changes

`python3 forge/again.py --uses part/wheel-spoked` builds again everything that uses it. Then take their pictures again (`python3 forge/picture.py <id> ...`), because the shelf, the look search and the clone check all judge by picture.
