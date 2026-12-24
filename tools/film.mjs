// Film strips of the opponent: node tools/film.mjs
import { createRequire } from 'node:module'; import fs from 'node:fs'; import path from 'node:path';
const { chromium } = createRequire('/opt/npm-tools/node_modules/')('playwright'), root = path.resolve(import.meta.dirname, '..');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: 420, height: 420 } }); p.on('pageerror', e => console.log('error', e.message)); fs.mkdirSync(root + '/shots', { recursive: true });
await p.route('**/*', r => { const u = new URL(r.request().url()), f = u.host.includes('jsdelivr') ? root + '/node_modules/three/build/' + path.basename(u.pathname) : root + (u.pathname === '/' ? '/index.html' : u.pathname); fs.existsSync(f) ? r.fulfill({ contentType: f.endsWith('js') ? 'text/javascript' : 'text/html', body: fs.readFileSync(f) }) : r.abort(); });
await p.goto('http://localhost/'); await p.waitForFunction(() => window.riposte); await p.evaluate(() => riposte.renderer.setAnimationLoop(null));
let n = 0; for (const [line, queue] of [[0, [1, 5]], [3, [2]], [4, []]]) {
  const shots = await p.evaluate(([line, queue]) => { const r = riposte, out = []; r.start('drill'); r.duel.next = 1e9; r.flat.x = 1; r.flat.y = -1; for (let i = 0; i < 90; i++) r.frame(1 / 72); r.camera.position.set(1.7, 1.5, -.2); r.camera.lookAt(-.1, 1.05, -1.7); r.duel.f.attack(line, false, queue); r.duel.theirs = () => {};
    for (let i = 0; i < 16 * 6; i++) { r.frame(1 / 72); if (i % 6 === 5) { r.render(); out.push([r.duel.f.state, r.renderer.domElement.toDataURL('image/jpeg', .8)]); } } return out; }, [line, queue]);
  shots.forEach(([s, u], i) => fs.writeFileSync(`${root}/shots/film-${n}-${String(i).padStart(2, '0')}.jpg`, Buffer.from(u.split(',')[1], 'base64'))); console.log(shots.map(s => s[0]).join(' ')); n++; }
await b.close();
