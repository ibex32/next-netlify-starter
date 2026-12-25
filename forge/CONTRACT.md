# The contract

How the agents work together. Every agent reads this page, then the page for its own layer. Matt, 25 December 2026: quality in the lower layers bleeds upwards, so the process is locked and shared, everyone knows all the parts, and each keeps to its own.

The machine-read half is `forge/contract.json` (roles, cards, dials) and `forge/families.json` (the family tree). `python3 forge.py contract` checks both, and `check` runs it. Matt has approved the shape of this. The details are a first version: propose changes here, do not work round them.

## Who does what

```
Matt and the narrator          the story, and the lore it leans on
        | brief
scene smith                    ground, buildings, dressing, people, sound, light
        | orders for what is missing        ^ finished cards
asset forge   character crafter   sound forge
        |            |              |
          material forge             what things are made of, and what can happen to them
---------------------------------------------------------------
engine                         runs whatever the cards describe
checker                        did not build it. Passes it, or sends it back
```

| Role | Gives | Owns (nobody else edits these) |
|---|---|---|
| Narrator | brief | `stories/` |
| Scene smith | scene | `scenes/`, `causes.js`, `dress.js`, `homes.js`, `settle.js`, `land.js` |
| Character crafter | character | `people/`, `mechanics/gait.js` |
| Asset forge | asset | `forge/assets/`, `forge/bench/`, `forge/families.json`, `rock.js`, `things/` |
| Sound forge | voice | `soundforge/`, `sounds/`, `sound.js`, `voice.js` |
| Material forge | matter, dials | `materials/`, `forge/matter.py`, `forge/relief.py`, `dials.js` |
| Engine | the running place | `kit.js`, `world.js`, `solid.js`, `lit.js`, `thin.js`, `inside.js`, `tumble.js`, `scene.js`, `fast/` |
| Checker | passed, or sent back | `test/` |

The scene smith works in passes, in this order: ground, buildings, dressing, people, sound, light. A pass becomes an agent of its own only when it plainly needs to.

## Five rules

1. **Cards, not conversation.** Work is handed on as a card in a file. If it is not on the card, the next agent does not know it.
2. **Stay in your layer.** Something wrong below you? Write an order for the lowest layer that is wrong, in `forge/SNAGS.md`. Do not mend it where you stand.
3. **Nothing goes up unchecked.** A card moves `new`, `checked` (the machine), `passed` (Matt, or the checker where he has said so). Sent back means back to the lowest layer that is wrong.
4. **Say it once.** Oak's weight is on oak. Everything made of oak reads it from there.
5. **A change below rebuilds what stands on it**: `forge/again.py --uses`.

## The cards

`contract.json` lists what each must hold.

- **Matter:** look, depth, paleness, weight, grip, sounds, and which dials it answers to.
- **Asset:** its family, what it is made of (**each material kept apart**), size, versions, touch shape, how it meets the ground, what moves or breaks, voice, which world it belongs to.
- **Character:** the same, with a body, how it moves, and `wears`: a list of assets, so clothes are made once.
- **Voice:** sounds by material and action, how loud, how far they carry.
- **Scene:** lines of things with places to stand, the path through it, hour, weather, sound sources, and what it all costs to draw.
- **Brief:** place, hour, weather, who, what has just happened, what must be noticed, what can be touched, the path, and the lore it leans on. **It never names an asset.** Never invent lore: mark it PROPOSED.

Metres. Y is up. The front faces +z. The origin is the middle of the footprint at ground level. Weights in kilograms.

It must look best on a PC. It must also run on a phone, which is where Matt tests, and on the headset.

## The dials

What can happen to a surface, named once, meaning the same everywhere: 0 is none, 1 is as far as it goes. `darker or lighter` and `colder or warmer` rest half way. They are deliberately more than any one scene needs.

- `contract.json` says which materials answer to which: stone does not rust, iron grows no lichen here.
- **Age is a master dial.** It turns others, each as that material really ages: oak silvers and splits, iron rusts, cloth fades.
- **Dials reach past the look.** `feel` says what each does to grip, weight and sound. Moss is quiet, ice is treacherous, rot is light.
- Dials belong to the **thing standing there**, never to the asset. One barrel on file, a thousand different barrels.
- `dials.js` lays them over any material live. `dials.html` is where to try them.

Known limit: a scan that came as one piece (the barrel, the chest) is one material to the dials, so its iron hoops weather like wood. Things built in the forge keep their materials apart and are right. New assets must.

## Causes set the dials

**The scene smith never sprinkles.** It says what happened, where and how long ago, and the dials follow (`causes.js`). So soot is on the side that faced the fire, everything under one line was under the flood, and the whole place agrees with itself.

- `contract.json` lists the causes: a fire, a flood, nobody here, people walking, the damp side, rain, snow, a hard frost, blood spilt, a fight. Each has a shape (round a spot, below a level, along a path, from one side, everywhere), what it does, how it grows and how fast it goes.
- **Time is part of it.** Every thing says how many years old it is (`made`), and each of its materials ages at its own pace. What is newer than the fire was never burnt. Soot washes off in years, scorching never does.
- **When nobody has been there for fifty years**, `made` means how old things were when they left.
- Under a roof (`under: 1`) it does not rain, snow or grow moss.
- Set a dial by hand only on the few things the story needs noticed: `barrel#4 blood=.7`.
- Six causes at once, at most.
- Anything can say why it looks as it does: `scene.why(thing)`. If a reason sounds wrong, the cause is wrong.

## A scene file

`scenes/lane-corner.json` is the worked example, `causes.html` runs it, and `scene.js` is the only code that reads one. The scene smith writes files, never code.

```
things   {"is": "barrel#4", "at": [x, z], "turn": 0.4, "made": 6}
         {"strew": ["rock/gritstone/tumbled"], "n": 260, "along": [[x,z],[x,z]], "wide": 4, "from": .05, "to": .32}
causes   {"is": "fire", "at": [x, y, z], "reach": 3.4, "ago": 0.002}
moments  the same place at other times: extra causes, and which to leave out
```

Things of one shape are drawn in one go and still keep their own dials. Small strewn stones share six shapes of each kind. `test/scene.test.mjs` fails a scene if anything cuts into anything, floats, or names something that does not exist.

## The family tree

A child has everything its parent has and says only what is different.

```
rock
  granite      boulder, block, cobble
  sandstone    shelf, lump
  slate        sheet, shard
  limestone    knob, pavement stone
  gritstone    edge, tumbled
  ironstone    nodule
```

**Mossy is not a child.** It is a condition, and any condition goes on anything. Otherwise mossy slate, mossy sandstone and mossy oak would each need making. So a thing is three choices and a number:

```
rock/sandstone/shelf@mossy#418  moss=.9 size=2.4
what it is           |     |    anything of its own
         what has happened  which one of its kind
```

That line is the whole stone. `family.js` reads it, `rock.js` grows it, and the same line gives the same stone every time. A thousand rocks are a thousand lines in a scene, not a thousand models. When the material forge improves sandstone, every sandstone improves.

To add a kind: add a line to `families.json` under its nearest parent, with only what differs. To add a material below it first: `forge.py matter`, then `forge/relief.py`, then its paleness, weight and grip.

## What is owed

`python3 forge.py contract` counts these. They are not failures yet.

- Every asset made before today needs a family.
- Nothing has ever been marked `passed`.
- Real physics lives in `tumble.js` and only the anvil uses it. Scenes need it.
- `stories/` has no briefs yet. `scenes/lane-corner.json` is a trial, not a story.
- `village.html`, `street.html` and `inside.html` do not read scene files or feel causes yet.
- Scenes have no footsteps, sound sources or baked light of their own yet.
- Grown stones have no small versions for far off yet, and no touch shape file: their own surface is their touch shape.
