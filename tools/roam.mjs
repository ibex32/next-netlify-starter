// A bird's-eye strip of each fighter roaming, plus what the player sees: node tools/roam.mjs
import { createRequire } from 'node:module'; import fs from 'node:fs'; import path from 'node:path';
const { chromium } = createRequire('/opt/npm-tools/node_modules/')('playwright'), root = path.resolve(import.meta.dirname, '..');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: 420, height: 420 } }); p.on('pageerror', e => console.log('error', e.message)); fs.mkdirSync(root + '/shots', { recursive: true });
await p.route('**/*', r => { const u = new URL(r.request().url()), f = u.host.includes('jsdelivr') ? root + '/node_modules/three/build/' + path.basename(u.pathname) : root + (u.pathname === '/' ? '/index.html' : u.pathname); fs.existsSync(f) ? r.fulfill({ contentType: f.endsWith('js') ? 'text/javascript' : 'text/html', body: fs.readFileSync(f) }) : r.abort(); });
await p.goto('http://localhost/'); await p.waitForFunction(() => window.riposte); await p.evaluate(() => riposte.renderer.setAnimationLoop(null));
let n = 0; for (const who of ['falk', 'ren', 'orin']) {
  const s = await p.evaluate(who => { const r = riposte, out = []; r.choose(who); r.start('drill'); const d = r.duel; d.theirs = () => { }; const cam = r.camera, keep = cam.position.clone(), rot = cam.rotation.clone(), rig = cam.parent;
    for (let i = 0; i < 10; i++) { for (let k = 0; k < 50 && r.duel; k++) r.frame(1 / 72); if (!r.duel) break; if (i % 2) { r.render(); } else { const y = rig.rotation.y; rig.rotation.y = 0; cam.position.set(0, 4.7, 1.6); cam.lookAt(0, 0, -.5); r.render(); cam.position.copy(keep); cam.rotation.copy(rot); rig.rotation.y = y; } out.push([r.duel.frame.yaw, r.renderer.domElement.toDataURL('image/jpeg', .8)]); } return out; }, who);
  s.forEach((x, i) => fs.writeFileSync(`${root}/shots/roam-${n}-${i}.jpg`, Buffer.from(x[1].split(',')[1], 'base64'))); console.log(who, s.map(x => (x[0] * 57.3).toFixed(0)).join(' ')); n++; await p.evaluate(() => riposte.showMenu()); }
await b.close();
