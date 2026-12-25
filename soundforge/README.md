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

## In bulk, without a person hearing each one

A person approves **kinds and recipes**, the machine makes and bins, and a person hears **a sample**.

1. Write the kinds in `batches/<name>.py`: what each is, how many, which titles count, how far to lower it.
2. `python3 batch.py <name>` finds real recordings, cuts and lowers them, bins the faulty and the modern, ranks the rest by closeness to other real ones, and ships the best. It says when a kind comes up short; never fill the gap with something worse. Name kinds after it to redo only those.
3. **Read every shipped title.** The first batch shipped a truck as a cart, a Shih Tzu and a bath. Add the word to `never` and redo that kind.
4. `python3 audition.py <name> <folder>` draws ten at random, plus two hidden checks. Do not redraw to get a nicer sample. Two or more failures among the ten hold the batch.
5. `sounds/<name>/sounds.json` carries the batch's `status`. Nothing ships in a finished story or game until that says it passed.

**Better than searching by rule: pick by reading.** `batches/things.py` has a `PICK` list, made by an agent reading every candidate's title first, and `MIX` for what nobody has recorded honestly (spade, broom, hand pump, wicker, rifle bolt), made by laying real parts together and called a remix in its title. Run a big batch in two halves: `PART=0` and `PART=1`, then `batch.py join <name>`.

**Two rules learned on the 168 object sounds:** let a blow ring until it has gone (a tight cut and a long fade were throwing away the low end Matt listens for), and bin anything the second judge takes for a fart, a baby, a zip or a camera.

**Voices.** `python3 voices.py` gives every asset a card: what it does, and which shared sound does it, pitched by size. It prints who is silent and what is still missing. `../voice.js` plays them.

Sounds that carry a scene (the gate, the dead) are always heard by Matt. `../flag.js` is the "that broke it" button for games.

**What predicts Matt's ear** (16 pairs, 25 December 2026, so only a lead): closeness to real recordings 81%, no faults 72%, the critic's overall score 50%. Do not rank by the critic's score. Measure again after each batch.

`field.py` is the second sound-field engine (whole-body sources, measured ears, ground, forest echo). Matt slightly preferred it blind; his test of five distances is still open. Ears: SADIE II, subject D1, University of York, Apache 2.0.
