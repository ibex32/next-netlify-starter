// Everything you can see. Reads from the engine, never changes it.
import * as T from 'three';
import { v3, lerp } from './geom.js';
import { BLADE } from './tuning.js';
export const ME = '#4dffc3', THEM = '#ff4a26';
const Y = v3(0, 1, 0), q = new T.Quaternion(), d = v3(), A = v3(), B = v3();
export const scene = new T.Scene();
const std = (color, rough = .7, metal = 0, o = {}) => new T.MeshStandardMaterial({ color, roughness: rough, metalness: metal, ...o });
const add = (g, m, p = scene, x = 0, y = 0, z = 0) => { const o = new T.Mesh(g, m); o.position.set(x, y, z); p.add(o); return o; };
export function canvasTex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'), t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return { t, draw: (...a) => { x.clearRect(0, 0, w, h); draw(x, ...a); t.needsUpdate = true; } }; }
export const FONT = '"Avenir Next","Segoe UI",Roboto,system-ui,sans-serif';

export function room() {
  scene.background = new T.Color('#3a4247'); scene.fog = new T.Fog('#3a4247', 5, 16);
  scene.add(new T.HemisphereLight('#c9d6dc', '#5a6166', 2.3)); const key = new T.DirectionalLight('#fff4e2', 2.2); key.position.set(-3, 6, 2); scene.add(key);
  const fl = canvasTex(1024, 1024, x => {
    x.fillStyle = '#565d61'; x.fillRect(0, 0, 1024, 1024);
    for (let i = 0; i < 16; i++) { const v = 78 + Math.random() * 18 | 0; x.fillStyle = `rgb(${v},${v + 5},${v + 8})`; x.fillRect(i % 4 * 256 + 2, (i / 4 | 0) * 256 + 2, 252, 252); }
    for (let i = 0; i < 16000; i++) { x.fillStyle = Math.random() < .5 ? '#ffffff0a' : '#00000012'; x.fillRect(Math.random() * 1024, Math.random() * 1024, 1 + Math.random() * 3, 1 + Math.random() * 3); }
  }); fl.draw(); fl.t.wrapS = fl.t.wrapT = T.RepeatWrapping; fl.t.repeat.set(4, 4);
  add(new T.PlaneGeometry(14, 14), std('#fff', .45, .1, { map: fl.t }), scene, 0, 0, -2).rotation.x = -Math.PI / 2;
  const wall = canvasTex(1024, 512, x => {
    const g = x.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, '#7b858a'); g.addColorStop(.6, '#5d666b'); g.addColorStop(1, '#3b4246'); x.fillStyle = g; x.fillRect(0, 0, 1024, 512);
    x.fillStyle = '#23292d'; for (let i = 0; i < 8; i++) x.fillRect(i * 128, 0, 3, 512); x.fillRect(0, 170, 1024, 3); x.fillRect(0, 400, 1024, 3);
    x.fillStyle = '#ffffff14'; for (let i = 0; i < 8; i++) x.fillRect(i * 128 + 3, 0, 1, 512);
  }); wall.draw(); const wm = std('#fff', .85, 0, { map: wall.t });
  for (const [x, z, r] of [[0, -9, 0], [-7, -2, Math.PI / 2], [7, -2, -Math.PI / 2], [0, 5, Math.PI]]) add(new T.PlaneGeometry(14, 5), wm, scene, x, 2.5, z).rotation.y = r;
  add(new T.PlaneGeometry(14, 14), std('#5b6469', 1), scene, 0, 5, -2).rotation.x = Math.PI / 2;
  const strip = new T.MeshBasicMaterial({ color: '#dfe9ec', fog: false });
  for (const x of [-3.2, 3.2]) add(new T.BoxGeometry(.22, .04, 11), strip, scene, x, 4.96, -2);
  for (const s of [-1, 1]) for (const z of [-7.5, -4.5, -1.5]) { add(new T.BoxGeometry(.5, 5, .5), std('#6a7378', .8), scene, s * 5.6, 2.5, z); add(new T.BoxGeometry(.04, 3.2, .06), strip, scene, s * 5.33, 2.2, z); }
  const ring = new T.MeshBasicMaterial({ color: '#c9d3d6', transparent: true, opacity: .5 });
  add(new T.RingGeometry(1.18, 1.21, 64), ring, scene, 0, .006, 0).rotation.x = -Math.PI / 2; add(new T.PlaneGeometry(.9, .025), ring, scene, 0, .006, -2.15).rotation.x = -Math.PI / 2;
}

const glowMat = (c, o) => new T.MeshBasicMaterial({ color: c, transparent: true, opacity: o, blending: T.AdditiveBlending, depthWrite: false, fog: false });
export class Blade {
  constructor(color, light = true) {
    this.tint = []; this.g = new T.Group(); this.beam = new T.Group(); this.g.add(this.beam); scene.add(this.g); this.k = 0; const L = BLADE.len;
    add(new T.CylinderGeometry(.018, .02, .24, 14), std('#aeb7ba', .3, .85), this.g, 0, -.02, 0); add(new T.CylinderGeometry(.0215, .0215, .11, 10), std('#22282b', .9), this.g, 0, -.04, 0); add(new T.CylinderGeometry(.027, .02, .025, 14), std('#737d81', .3, .9), this.g, 0, .092, 0);
    this.beam.position.y = BLADE.gap; const cap = r => new T.CapsuleGeometry(r, L - r * 2, 4, 10);
    add(cap(.011), new T.MeshBasicMaterial({ color: '#fff', fog: false }), this.beam, 0, L / 2, 0); [[.018, .75], [.03, .28], [.052, .1]].forEach(([r, o]) => this.tint.push(add(cap(r), glowMat(color, o), this.beam, 0, L / 2, 0).material));
    if (light) { this.light = new T.PointLight(color, 1.6, 3.2, 1.6); this.light.position.y = .55; this.g.add(this.light); }
    // trail
    this.n = 12; this.pts = Array.from({ length: this.n }, () => [v3(), v3()]); this.fresh = true; const geo = new T.BufferGeometry(), idx = [];
    this.pos = new Float32Array(this.n * 6); const col = this.col = new Float32Array(this.n * 6);
    for (let i = 0; i < this.n; i++) { if (i) idx.push(i * 2 - 2, i * 2 - 1, i * 2, i * 2, i * 2 - 1, i * 2 + 1); }
    geo.setAttribute('position', new T.BufferAttribute(this.pos, 3)); geo.setAttribute('color', new T.BufferAttribute(col, 3)); geo.setIndex(idx);
    this.trail = new T.Mesh(geo, new T.MeshBasicMaterial({ vertexColors: true, transparent: true, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide, fog: false })); this.trail.frustumCulled = false; scene.add(this.trail);
    this.speed = 0; this.tip = v3(); this.color(color);
  }
  color(hex) {
    const c = new T.Color(hex); for (const m of this.tint) m.color.copy(c); this.light?.color.copy(c);
    for (let i = 0; i < this.n; i++) for (const j of [0, 1]) { const m = (1 - i / (this.n - 1)) ** 2 * .5 * (j ? 1 : .35); this.col.set([c.r * m, c.g * m, c.b * m], (i * 2 + j) * 3); } this.trail.geometry.attributes.color.needsUpdate = true;
  }
  draw(pose, on, dt) {
    this.g.position.copy(pose.hilt); this.g.quaternion.setFromUnitVectors(Y, pose.dir);
    this.k = lerp(this.k, on ? 1 : 0, 1 - Math.exp(-dt * (on ? 18 : 40))); this.beam.scale.set(1, Math.max(this.k, .001), 1); this.beam.visible = this.k > .02;
    if (this.light) this.light.intensity = this.k * (1.5 + Math.random() * .2);
    pose.tip(A); pose.base(B).lerp(A, .35); if (this.fresh) { for (const p of this.pts) { p[0].copy(B); p[1].copy(A); } this.tip.copy(A); this.fresh = false; }
    this.speed = lerp(this.speed, A.distanceTo(this.tip) / dt, .5); this.tip.copy(A);
    const last = this.pts.pop(); last[0].copy(B); last[1].copy(A); this.pts.unshift(last);
    this.pts.forEach((p, i) => { p[0].toArray(this.pos, i * 6); p[1].toArray(this.pos, i * 6 + 3); }); this.trail.geometry.attributes.position.needsUpdate = true; this.trail.visible = this.k > .5;
  }
}
export function ghost(color, o) { const g = new T.Group(), L = BLADE.len + BLADE.gap; add(new T.CylinderGeometry(.02, .02, L, 10), glowMat(color, o), g, 0, L / 2, 0); add(new T.CylinderGeometry(.006, .006, L, 8), glowMat('#fff', o), g, 0, L / 2, 0); g.visible = false; scene.add(g); return g; }
export const place = (g, pose) => { g.position.copy(pose.hilt); g.quaternion.setFromUnitVectors(Y, pose.dir); };

export class Man {
  constructor() {
    const g = this.g = new T.Group(); scene.add(g); const suit = this.suit = std('#33393d', .75), plate = this.plate = std('#8b9599', .45, .35), dark = std('#1d2124', .6), glow = this.glow = new T.MeshBasicMaterial({ color: THEM });
    this.flash = [suit, plate].map(m => (m.emissive = new T.Color('#ff7a50'), m.emissiveIntensity = 0, m));
    const limb = (r1, r2, len, m) => { const o = new T.Group(); add(new T.CylinderGeometry(r2, r1, len, 12), m, o); add(new T.SphereGeometry(r1, 12, 8), m, o, 0, -len / 2, 0); add(new T.SphereGeometry(r2, 12, 8), m, o, 0, len / 2, 0); g.add(o); return o; };
    this.limbs = [['shL', 'elL', limb(.056, .046, .31, suit)], ['shR', 'elR', limb(.056, .046, .31, suit)], ['elL', 'haL', limb(.05, .036, .30, plate)], ['elR', 'haR', limb(.05, .036, .30, plate)],
      ['hipL', 'knL', limb(.085, .06, .46, suit)], ['hipR', 'knR', limb(.085, .06, .46, suit)], ['knL', 'ftL', limb(.062, .042, .46, plate)], ['knR', 'ftR', limb(.062, .042, .46, plate)]];
    this.hands = ['haL', 'haR'].map(k => [k, add(new T.SphereGeometry(.045, 12, 10), dark, g)]);
    this.feet = ['ftL', 'ftR'].map(k => { const o = new T.Group(); add(new T.CapsuleGeometry(.045, .15, 4, 10), dark, o, 0, -.02, .05).rotation.x = Math.PI / 2; g.add(o); return [k, o]; });
    // torso: a turned profile, flattened front to back, hung from the chest
    const t = this.torso = new T.Group(); g.add(t); const prof = [[.0, -.36], [.13, -.35], [.145, -.24], [.13, -.12], [.165, .02], [.18, .1], [.14, .19], [.06, .22], [0, .22]].map(p => new T.Vector2(...p));
    add(new T.LatheGeometry(prof, 24), suit, t).scale.set(1.12, 1, .74);
    const chest = add(new T.SphereGeometry(.17, 20, 14, 0, Math.PI * 2, 0, Math.PI * .62), plate, t, 0, .01, .035); chest.scale.set(1.08, 1.05, .68);
    for (const s of [-1, 1]) add(new T.SphereGeometry(.078, 14, 10), plate, t, s * .19, .1, 0).scale.set(1, .85, 1);
    add(new T.BoxGeometry(.03, .12, .012), glow, t, 0, .04, .148);
    this.pelvis = add(new T.SphereGeometry(.15, 16, 12), dark, g); this.pelvis.scale.set(1.05, .72, .8);
    const h = this.head = new T.Group(); g.add(h); add(new T.CylinderGeometry(.045, .055, .14, 12), dark, h, 0, -.12, -.01);
    add(new T.SphereGeometry(.112, 22, 18), plate, h).scale.set(.92, 1.15, 1.04); add(new T.SphereGeometry(.108, 22, 12, 0, Math.PI, 1.15, .62), dark, h, 0, .01, .012).scale.set(.95, 1.1, 1.08); add(new T.BoxGeometry(.13, .012, .01), glow, h, 0, .015, .123);
    this.crest = add(new T.BoxGeometry(.016, .05, .2), plate, h, 0, .118, -.02); this.wings = [-1, 1].map(s => { const o = add(new T.BoxGeometry(.012, .13, .12), plate, h, s * .125, -.05, -.03); o.rotation.set(0, -s * .35, s * .45); return o; });
    const sh = canvasTex(128, 128, x => { const r = x.createRadialGradient(64, 64, 4, 64, 64, 64); r.addColorStop(0, '#000c'); r.addColorStop(1, '#0000'); x.fillStyle = r; x.fillRect(0, 0, 128, 128); }); sh.draw();
    this.shade = add(new T.PlaneGeometry(1, 1.1), new T.MeshBasicMaterial({ map: sh.t, transparent: true, depthWrite: false }), g); this.shade.rotation.x = -Math.PI / 2; this.hurt = 0;
  }
  look(w) { this.suit.color.set(w.suit); this.plate.color.set(w.plate); this.glow.color.set(w.blade); this.crest.visible = !!w.crest; for (const o of this.wings) o.visible = !!w.wings; this.torso.scale.set(w.slim ? .88 : 1, 1, w.slim ? .9 : 1); }
  draw(b, f, head, dt) {
    for (const [a, c, o] of this.limbs) { o.position.copy(b[a]).add(b[c]).multiplyScalar(.5); o.quaternion.setFromUnitVectors(Y, d.subVectors(b[c], b[a]).normalize()); }
    for (const [k, o] of this.hands) o.position.copy(b[k]); for (const [k, o] of this.feet) { o.position.copy(b[k]); const ft = b.feet[k === 'ftL' ? 'L' : 'R']; o.rotation.set(ft.t < 1 ? Math.sin(ft.t * Math.PI) * .35 : 0, ft.yaw, 0, 'YXZ'); }
    this.torso.position.copy(b.chest); this.torso.rotation.set(b.pitch, b.yaw, b.roll, 'YXZ'); this.pelvis.position.copy(b.pelvis); this.pelvis.rotation.set(b.pitch * .4, b.hipYaw, b.roll * .4, 'YXZ');
    this.head.position.copy(b.head); if (f.fall > .05) this.head.rotation.set(b.pitch, b.yaw, b.roll, 'YXZ'); else this.head.lookAt(head); this.shade.position.set(b.pelvis.x, .008, b.pelvis.z);
    this.hurt = Math.max(0, this.hurt - dt * 3); for (const m of this.flash) m.emissiveIntensity = this.hurt;
  }
}

export class Sparks {
  constructor(n = 90) { this.n = n; this.p = new Float32Array(n * 3).fill(-9); this.c = new Float32Array(n * 3); this.v = Array.from({ length: n }, () => v3()); this.life = new Float32Array(n); this.i = 0; const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(this.p, 3)); g.setAttribute('color', new T.BufferAttribute(this.c, 3));
    const s = canvasTex(32, 32, x => { const r = x.createRadialGradient(16, 16, 1, 16, 16, 16); r.addColorStop(0, '#fff'); r.addColorStop(1, '#0000'); x.fillStyle = r; x.fillRect(0, 0, 32, 32); }); s.draw();
    this.m = new T.Points(g, new T.PointsMaterial({ size: .035, map: s.t, vertexColors: true, transparent: true, blending: T.AdditiveBlending, depthWrite: false })); this.m.frustumCulled = false; scene.add(this.m);
    this.flash = new T.Sprite(new T.SpriteMaterial({ map: s.t, transparent: true, blending: T.AdditiveBlending, depthWrite: false, color: '#fff1d8' })); scene.add(this.flash); this.k = 0; this.col = new T.Color(); }
  burst(at, color, count = 24, power = 1) { this.col.set(color); for (let j = 0; j < count; j++) { const i = this.i = (this.i + 1) % this.n; at.toArray(this.p, i * 3); this.v[i].set(Math.random() - .5, Math.random() - .3, Math.random() - .5).normalize().multiplyScalar(power * (1 + Math.random() * 3)); this.life[i] = .25 + Math.random() * .3; } this.flash.position.copy(at); this.k = power; }
  step(dt) { for (let i = 0; i < this.n; i++) { const L = this.life[i] = Math.max(0, this.life[i] - dt), v = this.v[i]; v.y -= 7 * dt; if (L) { this.p[i * 3] += v.x * dt; this.p[i * 3 + 1] += v.y * dt; this.p[i * 3 + 2] += v.z * dt; } const f = Math.min(1, L * 4); this.c.set([lerp(1, this.col.r, .5) * f, lerp(1, this.col.g, .5) * f, lerp(1, this.col.b, .5) * f], i * 3); }
    this.m.geometry.attributes.position.needsUpdate = this.m.geometry.attributes.color.needsUpdate = true; this.k = Math.max(0, this.k - dt * 7); this.flash.scale.setScalar(.05 + this.k * .5); this.flash.visible = this.k > 0; }
}
