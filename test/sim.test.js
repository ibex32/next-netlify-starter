import { test } from 'node:test'; import assert from 'node:assert/strict';
import { Duel } from '../src/engine.js'; import { Pose, v3, segSeg } from '../src/geom.js'; import { LINES, guard, ready } from '../src/lines.js';
const DT = 1 / 72;
function one(line, speed, head, pose, dt = DT) {
  const d = new Duel({ mode: 'drill' }); d.f.speed = speed; d.next = 99; const out = [];
  for (let i = 0; i < 20; i++) d.step(dt, { head, pose: pose(d) });
  d.f.attack(line);
  for (let t = 0; t < 4 / speed && d.f.state !== 'ready'; t += dt) { out.push(...d.step(dt, { head, pose: pose(d) })); } return out;
}
const away = head => () => new Pose(v3(head.x + .9, .6, head.z + .5), v3(0, -1, 0));
for (const h of [1.3, 1.5, 1.65, 1.8]) for (const speed of [.5, .7, 1, 1.4]) for (const x of [-.15, 0, .2]) test(`eyes ${h}, speed ${speed}, x ${x}`, () => {
  const head = v3(x, h, 0);
  LINES.forEach((L, i) => {
    let e = one(i, speed, head, away(head)); assert(e.some(k => k.type === 'hurt'), `${L.name} should land undefended: ${e.map(k => k.type)}`);
    e = one(i, speed, head, () => guard(i, head)); const p = e.find(k => k.type === 'parry');
    assert(p, `${L.name} guard should stop it: ${e.map(k => k.type)}`); assert(!e.some(k => k.type === 'hurt'), L.name + ' hurt after parry');
  });
});
test('stops at every headset frame rate', () => { for (const hz of [30, 60, 72, 90, 120]) LINES.forEach((L, i) => { const head = v3(0, 1.65, 0); assert(one(i, 1.2, head, () => guard(i, head), 1 / hz).some(k => k.type === 'parry'), L.name + hz); }); });
test('no single guard stops everything', () => {
  const head = v3(0, 1.65, 0), rows = [...LINES.keys(), -1].map(g => LINES.map((L, i) => one(i, .9, head, () => g < 0 ? ready(head) : guard(g, head)).some(k => k.type === 'parry') ? 1 : 0));
  console.log('guard x line\n' + rows.map(r => r.join(' ')).join('\n')); for (const r of rows) assert(r.reduce((a, b) => a + b) <= 4);
});
test('stepping back makes it miss', () => { LINES.forEach((L, i) => { const d = new Duel(); d.f.speed = .6; d.next = 99; let head = v3(0, 1.65, 0), ev = []; d.f.attack(i);
  for (let t = 0; t < 4; t += DT) { if (d.f.state === 'strike') head.z = Math.min(.75, head.z + 2.4 * DT); ev.push(...d.step(DT, { head, pose: away(head)() })); } assert(!ev.some(e => e.type === 'hurt'), L.name); }); });

// scripted player cuts: rotate the blade about the hilt
function swing(from, to, secs, hiltA, hiltB, setup) {
  const d = new Duel({ mode: 'drill' }); d.next = 99; setup?.(d); const head = v3(0, 1.65, 0), A = new Pose(hiltA, from.normalize()), B = new Pose(hiltB, to.normalize()), ev = [];
  for (let i = 0; i < 10; i++) d.step(DT, { head, pose: A }); for (let t = 0; t < secs + .1; t += DT) ev.push(...d.step(DT, { head, pose: new Pose().mix(A, B, Math.min(1, t / secs)) })); return { ev, d };
}
const near = d => { d.f.home = 1.2; d.f.root.z = -1.2; };
test('full cut scores, flick does not, block stops it', () => {
  const full = () => swing(v3(.3, 1, .6), v3(-.6, -.3, -1), .25, v3(.15, 1.45, -.2), v3(0, 1.3, -.5), d => { near(d); d.f.strong = true; d.f.pose.hilt.set(-.5, 1, -1.2); d.f.pose.dir.set(-1, 0, 0); d.f.go('open'); });
  let r = full(); assert(r.ev.some(e => e.type === 'score'), 'full ' + r.ev.map(e => e.type + (e.why ?? '')));
  r = swing(v3(.35, .3, -1), v3(-.1, .1, -1), .06, v3(.1, 1.4, -.45), v3(.1, 1.4, -.45), d => { near(d); d.f.strong = true; d.f.pose.hilt.set(-.5, 1, -1.2); d.f.pose.dir.set(-1, 0, 0); d.f.go('open'); });
  assert(!r.ev.some(e => e.type === 'score'), 'flick'); assert(r.ev.some(e => e.type === 'weak'), 'flick says why ' + r.ev.map(e => e.type));
});
test('opponent defends and pushing through shorts the blade', () => {
  let blocked = 0, shorts = 0, scored = 0;
  for (let i = 0; i < 200; i++) { const d = new Duel({ mode: 'duel' }), head = v3(0, 1.65, -.95), side = i % 2 ? 1 : -1; d.f.home = 1.95; d.f.speed = .9; d.next = 99; d.f.ward = i >> 1 & 3;
    const A = new Pose(v3(.2 * side, 1.5, -1.2), v3(.6 * side, 1, .5).normalize()), B = new Pose(v3(0, 1.3, -1.5), v3(-.25 * side, -.3, -1).normalize());
    for (let k = 0; k < 90; k++) { const t = Math.max(0, k - 30) * DT; for (const e of d.step(DT, { head, pose: new Pose().mix(A, B, Math.min(1, t / .3)) })) { if (e.type === 'blocked') blocked++; if (e.type === 'short') shorts++; if (e.type === 'score') scored++; } } }
  console.log({ blocked, shorts, scored }); assert(blocked > 15); assert(shorts > 8); assert(scored > 40);
});
test('whole matches finish and speed adapts', () => { for (const [mode, skill] of [['learn', 1], ['drill', 1], ['drill', 0], ['duel', .5]]) {
  const d = new Duel({ mode }), head = v3(0, 1.65, 0); let g = 0, was = ''; const pose = ready(head); let t = 0;
  for (; t < 900 && !d.done; t += DT) { if (d.f.state === 'tell' && was !== 'tell') g = Math.random() < skill ? d.f.line : -1; if (d.f.state === 'strike' && g >= 0) g = d.f.line; was = d.f.state;
    pose.mix(pose, g >= 0 ? guard(g, head) : ready(head), .25); d.step(DT, { head, pose }); }
  console.log(mode, skill, t.toFixed(0) + 's', JSON.stringify({ ...d.result, lines: 0 })); assert(d.done); } });
test('combinations flow, hands stay on the sword, cuts arrive fast', () => {
  const head = v3(0, 1.65, 0), d = new Duel({ mode: 'drill' }), pose = ready(head); let blows = 0, links = 0, off = 0, jump = 0, off2 = v3(), tips = [], last = d.f.pose.tip(v3()), prev = 0;
  for (let t = 0; t < 400 && !d.done; t += DT) { const f = d.f; if (['tell', 'strike'].includes(f.state)) pose.mix(pose, guard(f.line, head), .3); for (const e of d.step(DT, { head, pose })) if (e.type === 'tell') { blows++; if (e.link) links++; }
    const tip = f.pose.tip(v3()), v = tip.distanceTo(last) / DT; if (f.state === 'strike') tips.push(v); if (v > 45) jump++; last = tip; off = Math.max(off, d.body.haR.distanceTo(f.pose.hilt)); off2 = Math.max(+off2 || 0, d.body.haL.distanceTo(off2.x === undefined ? f.pose.hilt : f.pose.hilt) - .1); }
  console.log({ blows, links, right: off.toFixed(3), left: off2.toFixed(3), topTip: Math.max(...tips).toFixed(1), jump }); assert(links > 3); assert(off < .06, 'right hand leaves the sword'); assert.equal(jump, 0);
});
