// Film strips of the opponent: node tools/film.mjs
import { createRequire } from 'node:module'; import fs from 'node:fs'; import path from 'node:path';
const { chromium } = createRequire('/opt/npm-tools/node_modules/')('playwright'), root = path.resolve(import.meta.dirname, '..');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: 420, height: 420 } }); p.on('pageerror', e => console.log('error', e.message)); fs.mkdirSync(root + '/shots', { recursive: true });
await p.route('**/*', r => { const u = new URL(r.request().url()), f = u.host.includes('jsdelivr') ? root + '/node_modules/three/build/' + path.basename(u.pathname) : root + (u.pathname === '/' ? '/index.html' : u.pathname); fs.existsSync(f) ? r.fulfill({ contentType: f.endsWith('js') ? 'text/javascript' : 'text/html', body: fs.readFileSync(f) }) : r.abort(); });
await p.goto('http://localhost/'); await p.waitForFunction(() => window.riposte); await p.evaluate(() => riposte.renderer.setAnimationLoop(null));
let n = 0; for (const [who, line, queue] of [['falk', 0, [3]], ['ren', 4, []], ['nova', 1, [2]]]) {
  const shots = await p.evaluate(([who, line, queue]) => { const r = riposte, out = []; r.choose(who); r.start('drill'); const d = r.duel; d.next = 1e9; r.flat.x = 1; r.flat.y = -1; d.theirs = () => {}; const cam = () => { r.camera.position.set(1.9, 1.45, -.35); r.camera.lookAt(-.1, .95, -1.75); };
    for (let i = 0; i < 60; i++) r.frame(1 / 72); cam(); const snap = () => { r.render(); out.push(d.f.state + '|' + r.renderer.domElement.toDataURL('image/jpeg', .8)); };
    for (let i = 0; i < 80; i++) { r.frame(1 / 72); if (i % 10 === 9) snap(); } if (who === 'nova') { d.f.rand = () => .1; } d.f.attack(line, false, queue); d.f.rand = Math.random; for (let i = 0; i < 96; i++) { r.frame(1 / 72); if (i % 6 === 5) snap(); } return out; }, [who, line, queue]);
  shots.forEach((s, i) => fs.writeFileSync(`${root}/shots/film-${n}-${String(i).padStart(2, '0')}.jpg`, Buffer.from(s.split(',')[1], 'base64'))); console.log(who, shots.map(s => s.split('|')[0]).join(' ')); n++; }
await b.close();
