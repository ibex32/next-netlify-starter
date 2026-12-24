import { cues } from '../mechanics/cues.js'; import { stillness } from '../mechanics/stillness.js';
let bad = 0; const ok = (c, m) => { if (!c) { bad++; console.log('FAIL', m); } };
const c = cues([['a', .5], ['b', 1]], { a: 2, b: 3 }, { lead: 1 }), log = []; c.on(c.at('b', .5), () => log.push('mid b')).on(c.after('a'), () => log.push('end a')); let more = true, n = 0; while (more && n++ < 1e4) more = c.step(1 / 60, id => log.push(id));
ok(log.join() === 'a,end a,b,mid b', log.join()); ok(Math.abs(c.length - 7.5) < 1e-9, 'length ' + c.length); let threw = 0; try { cues([['x']], {}); } catch { threw = 1; } ok(threw, 'a missing line should say so');
const q = a => ({ x: 0, y: Math.sin(a / 2), z: 0, w: Math.cos(a / 2) }), run = v => { const s = stillness(); let a = 0; for (let i = 0; i < 120; i++) { a += v / 60; s.step(q(a), 1 / 60); } return s; }; ok(!run(.8).noticed, 'slow looking should be free'); ok(run(4).noticed, 'whipping round should be noticed'); const s = run(4); for (let i = 0; i < 400; i++) s.step(q(8), 1 / 60); ok(s.alarm === 0, 'it should calm down');
console.log(bad ? bad + ' failed' : 'mechanics: all passed'); process.exit(bad ? 1 : 0);
