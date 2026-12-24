import { test } from 'node:test'; import assert from 'node:assert/strict';
import { STYLES, FORMS } from '../src/styles.js'; import { OPPONENTS } from '../src/opponents.js'; import { Duel } from '../src/engine.js'; import { Pose, v3 } from '../src/geom.js';
for (const [id, s] of Object.entries(STYLES)) test(id, () => {
  for (const w of s.wards) { const [x, y, z] = w.hilt, d = Math.hypot(x - .19, y + .22, z); assert(d < .62, `${id} ${w.name}: hand ${d.toFixed(2)} m from the shoulder`); assert(Math.hypot(...w.dir) > .5); if (s.weapon.hands === 2) assert(Math.hypot(x + .19, y + .22, z) < .68, `${w.name}: left hand`); }
  for (const a of s.attacks) { assert(s.wards[a.from], a.name); assert(s.steps.includes(a.step), a.name + ' step'); if (a.cut) assert(Math.abs(Math.hypot(...a.cut) - 1) < .02, a.name);
    // the fighter faces the player, so his right is the player's left
    const opp = { ...OPPONENTS.falk, moves: [{ line: a.cut ? 0 : 5, name: a.name, cut: a.cut && [-a.cut[0], a.cut[1]], at: a.cut && a.cut[1] < -.95 ? [0, .02] : [0, -.42], step: 'lunge' }] };
    const d = new Duel({ opp }), head = v3(0, 1.65, 0), pose = new Pose(v3(.9, .6, .5), v3(0, -1, 0)); d.next = 99; let hurt = false; for (let i = 0; i < 20; i++) d.step(1 / 72, { head, pose }); d.f.attack(opp.moves[0].line); for (let i = 0; i < 200; i++) hurt ||= d.step(1 / 72, { head, pose }).some(e => e.type === 'hurt'); assert(hurt, `${id} ${a.name} reaches the player`); }
});
test('forms point at real styles', () => { assert.equal(FORMS.length, 7); for (const f of FORMS) { assert(STYLES[f.base]); if (f.blend) assert(STYLES[f.blend]); } });
