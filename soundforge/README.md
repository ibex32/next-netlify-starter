# The sound forge

Makes sounds for a thing from real CC0 recordings, and keeps every stage so a fault can be heard where it began.

1. Write a brief in `events/`: what the thing must be able to say, how loud at 1 m, what each sound cannot do without (`CORE`), and which titles count as the real thing (`REAL`).
2. `python3 calibrate.py` first: is the critic fair? Real recordings should pass, ruined ones must not.
3. `python3 loop.py <names> --rounds 3`: searches, cuts, shapes, joins, judges, mends. Stop when scores stop rising.
4. `python3 look.py out.png <names>` and read every ingredient's title. The machine is fooled by both ears and words.
5. `python3 scene.py`, then `python3 export.py <folder>` for the listening page.
6. Matt listens. His verdict beats the critic's.

Needs: `pip install torch transformers librosa soundfile scipy matplotlib` and ffmpeg. Recordings and models are fetched when first wanted. Working files go in `/tmp/soundforge` (`SF_TMP`). Plans that made it are in `plans/`, finished takes in `sounds/gatehouse/`.

State: Matt has chosen, blind, the two chains, the gate opening and shutting, and the patrol, 25 December 2026 (`ears.json`). He called the bar fake; it is being remade. The other four pass the critic but he has not judged them. Creaks that hold a steady note sound like cellos: leave them out. That the dead are silent at the gate is PROPOSED, not canon.

**His ears outrank the critic.** It preferred the chain he did not, and marked down the one he called excellent. Judge a sound in its moment: one chain suited a gate opening, the other a gate closing.

**Matt's bass rule:** bass makes a blow real, and it has to hang on. Measure with `remix.linger()`: aim for the low end of a landing, slam or boot to take 150 ms or more to fall 10 dB. Not for chains or creaks. Still being tested.

**Footsteps:** keep one real walk in its own rhythm. Reshuffled or evenly spaced steps lost.

Three ways to make a sound: `remix.py` (one or two excellent recordings, lowered and joined; the one he chose), `loop.py` (searched, layered and judged), `synth.py` (experimental: built from physics, or real clinks moved by physics; not yet good enough).

Free only: CC0, or CC BY with the credit in `CREDITS.md`. In `index/shelf.json`, `"lic":"by"` marks those that need one.

Learned on the gatehouse, 25 December 2026:
- Start from one excellent recording and make each layer earn its place. Stacking first made most sounds worse.
- Record sixteen takes, keep the few that are clean and differ.
- Two judges that disagree are worth more than one that is sure. One loved a groan the other called music.
- Test the critic before believing it. The first version rejected every real gate.
- If the search says something is missing, look again by title. It passed over a 750 kg chain hoist.
- FSD50K (Zenodo 4060432) holds 19,873 CC0 clips with a licence each. BigSoundBank asks machines not to fetch its audio, so we do not.
