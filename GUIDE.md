# How to use the Ruddler kit

For any chat building a story or a game for Matt. Read this first, then use what is here before making anything new.

## The idea

Four layers, in this order:

1. **Matter.** Timber, stone, iron. Each one has several looks (tarred oak, bare oak) and its own sounds (tap, hit, brush, scrape, footstep). Looks and sounds belong to the matter, not to the object.
2. **Shape.** A thing is a shape whose parts are each given a matter.
3. **Weather.** Wet, snow and ash lie over whatever is underneath. One setting for the whole scene.
4. **Light.** Sky, sun or moon, reflections, fog and exposure, changed together.

A sound comes from two materials meeting, not one. `kit.strike('iron', 'timber', .8, point)` works out both sides.

## Start

```js
import * as THREE from 'https://cdn.jsdelivr.net/npm/three@0.187.0/build/three.module.js';
import { openKit } from './kit/kit.js';
const kit = await openKit(THREE, './kit/');
const rig = kit.light(scene, renderer, 'moon');        // moon candle grey low fog
rig.reach(8);                                          // metres of shadow around the middle
scene.add(await kit.thing('coldfen-boat'));
scene.add(kit.box('stone/granite', 2, .5, 1));         // metres. Also kit.ball(id, radius)
kit.weather({ wet: .6, snow: .3, ash: 0 });            // 0 to 1
const man = await kit.person('Tully'); man.play('jog'); // then man.step(dt) every frame
button.onclick = () => kit.wake();                     // sound needs a touch first
kit.play('timber', 'creak', { at: point, gain: .6 });
kit.ears(camera); rig.step(seconds);                   // every frame
```

- Names are in `kit.json`. A wrong name throws an error that lists the right ones.
- Your own shape: `kit.mesh(kit.uv(geometry, 'timber/bare'), kit.material('timber/bare'))`. `kit.uv` lays the material on at its true size.
- Your own material can take the weather too: `kit.weathered(material)`.
- Built for three.js r180 or later. The only shade is still on r128 and needs moving before it can use the kit.

## Rules

1. **Nothing is made until a story or game needs it.** No stocking up.
2. **Reuse, then recolour, then make.** A new look on an old matter is cheaper than a new matter.
3. **What you make goes back in**, with its recipe in `recipes/`, a line in `kit.json`, and where it came from in `CREDITS.md`. CC0 or made here, unless Matt agrees otherwise.
4. **Everything is in metres**, stands on y = 0, and faces +z.
5. **One material per thing.** The Quest 2 minds the number of separate objects far more than the number of triangles. Aim for under 100 objects drawn and 300,000 triangles in view. Give anything over 1,500 triangles a far version.
6. **Matt judges the sound.** Claude cannot hear. Measure against a recording, then ask him. The catalogue has buttons for this, and he can paste his notes into a chat.
7. **The look:** grounded, worn, heavy. Real sizes, real wear, no cartoon.
8. **Stand To's pieces carry 1944 with them.** The crate says US Army and the cross is a German crucifix dated 1871. Do not put them in Aschehafen as they are.

## Changing things

- Materials: `python3 recipes/materials.py`, after `recipes/oak.py` for the timber looks (it writes PNGs to `sheets/`, which are then saved as WebP).
- The boat: `recipes/boat.py`, using Blender as a Python package (`pip install bpy`).
- Sounds: `sound.js` holds the physical numbers for each matter. `recipes/recordings.py` fetches the real ones.
- Voices: `recipes/voice.py`, with the cast in `kit.json`.
- Check: `node test/sound.test.mjs && node test/mechanics.test.mjs`, then open `index.html` and look.

## Still to come in

Tide and moon shade (The only shade), living faces and guns (Stand To), sword duels (Riposte). Clothes and bodies for Aschehafen do not exist yet.
