import * as T from 'three';
import { Duel } from './engine.js';
import { Pose, v3, segSeg, lerp, clamp } from './geom.js';
import { LINES, guard, ready } from './lines.js';
import { scene, room, Blade, Man, Sparks, ghost, place, canvasTex, FONT, ME, THEM } from './view.js';
import { wake, ears, hum, play } from './audio.js';
import { OPPONENTS } from './opponents.js';
import { Frame } from './roam.js';
import { advise } from './coach.js';

const $ = s => document.querySelector(s), MODES = [['learn', 'Learn', 'Slow, with guides'], ['drill', 'Drill', '30 attacks'], ['coach', 'Coach', 'Fix your weak spot'], ['duel', 'Duel', 'One hit kills, first to 5']];
const KEY = 'riposte-v1'; let save = { angle: 0, hand: 'right', who: 'falk', beaten: [], runs: [] };
try { save = { ...save, ...JSON.parse(localStorage.getItem(KEY)) }; } catch { }
if (save.rules !== 8) { save.rules = 8; save.beaten = []; save.streak = 0; save.bestStreak = 0; }          // beaten under older, gentler rules does not count
const store = () => { try { localStorage.setItem(KEY, JSON.stringify(save)); } catch { } };
const past = () => LINES.map((_, i) => save.runs.filter(r => (r.who ?? 'falk') === save.who).slice(-5).reduce((s, r) => ({ n: s.n + (r.lines[i]?.[0] ?? 0), ok: s.ok + (r.lines[i]?.[1] ?? 0) }), { n: 0, ok: 0 }));

// what the coach would work on next, from your last few rounds against this fighter, or anyone if you are new to him
const advice = () => { const seen = save.runs.filter(r => r.seen && r.mode !== 'learn'), his = seen.filter(r => r.who === save.who).slice(-12); let a = advise(his.map(r => r.seen), 70); if (!a.length && his.reduce((s, r) => s + r.seen.notes.length, 0) < 12) a = advise(seen.slice(-12).map(r => r.seen), 70); return a[0] ?? null; };

const renderer = new T.WebGLRenderer({ canvas: $('#view'), antialias: true }); renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.toneMapping = T.ACESFilmicToneMapping; renderer.xr.enabled = true; renderer.xr.setReferenceSpaceType('local-floor');
const camera = new T.PerspectiveCamera(70, 1, .04, 40), rig = new T.Group(); rig.add(camera); scene.add(rig); room();
const mine = new Blade(ME), theirs = new Blade(THEM), man = new Man(), sparks = new Sparks(), guide = ghost(ME, .3), hand = ghost('#ffffff', .12);
const inVR = () => renderer.xr.isPresenting;

// board behind the opponent
const board = canvasTex(1024, 384, (x, big, msg, sub, tone) => { x.textAlign = 'center'; x.fillStyle = '#eef3f2'; x.font = `700 130px ${FONT}`; x.fillText(big, 512, 125); x.fillStyle = tone ?? '#eef3f2'; x.font = `600 74px ${FONT}`; x.fillText(msg, 512, 238); x.fillStyle = '#c3cdcf'; x.font = `500 50px ${FONT}`; x.fillText(sub, 512, 325); });
const bm = new T.Mesh(new T.PlaneGeometry(4.2, 1.575), new T.MeshBasicMaterial({ map: board.t, transparent: true, fog: false, toneMapped: false })); bm.position.set(0, 2.75, -4.9); bm.scale.setScalar(.78); bm.material.depthTest = false; bm.renderOrder = 5; const boardG = new T.Group(), boardAt = v3(0, 2.75, -4.9); boardG.add(bm); scene.add(boardG);
const base = new Frame();          // which way the player faced when the menu came up
const results = canvasTex(1024, 900, (x, r) => {
  x.fillStyle = '#15191df2'; x.fillRect(0, 0, 1024, 900); x.fillStyle = '#eef3f2'; x.textAlign = 'left'; x.font = `700 68px ${FONT}`; x.fillText(r.title, 48, 92); x.font = `500 38px ${FONT}`; x.fillStyle = '#c3cdcf'; r.lines.forEach((l, i) => x.fillText(l, 48, 155 + i * 50));
  if (r.tip) { x.fillStyle = ME; x.fillText(r.tip.title, 48, 315); x.fillStyle = '#eef3f2'; x.fillText(r.tip.why, 48, 365); let y = 415, s = ''; for (const w of (r.tip.fix + ' ').split(/(?<= )/)) { if (x.measureText(s + w).width > 930) { x.fillText(s, 48, y); y += 46; s = ''; } s += w; } x.fillText(s, 48, y); }
  r.rows?.forEach(([n, ok, all], i) => { const y = 530 + i * 46; x.fillStyle = '#eef3f2'; x.fillText(n, 48, y); x.fillStyle = '#39434a'; x.fillRect(330, y - 27, 500, 28); x.fillStyle = ME; if (all) x.fillRect(330, y - 27, 500 * ok / all, 28); x.fillStyle = '#eef3f2'; x.fillText(all ? `${ok}/${all}` : 'none', 860, y); });
});
// posts: cut one to start
const menu3d = new T.Group(); scene.add(menu3d); const rp = new T.Mesh(new T.PlaneGeometry(2, 1.758), new T.MeshBasicMaterial({ map: results.t, transparent: true, fog: false, toneMapped: false })); rp.position.set(-2.05, 1.6, -1.45); rp.rotation.y = .95; rp.scale.setScalar(.85); menu3d.add(rp);
// who you are about to fight
const plateT = canvasTex(1024, 300, (x, w) => { x.textAlign = 'center'; x.fillStyle = '#fff'; x.font = `700 120px ${FONT}`; x.fillText(`${w.rank}. ${w.name}, ${w.style.toLowerCase()}`, 512, 118); x.font = `500 52px ${FONT}`; x.fillStyle = '#d5dddf'; x.fillText(w.about, 512, 192); x.fillText(save.beaten.includes(w.id) ? 'Beaten. Thumbstick left or right to change' : 'Thumbstick left or right to change', 512, 262); });
const np = new T.Mesh(new T.PlaneGeometry(1.9, .557), new T.MeshBasicMaterial({ map: plateT.t, transparent: true, fog: false, toneMapped: false })); np.position.set(0, 2.35, -3); menu3d.add(np);
function choose(id) {
  save.who = OPPONENTS[id] ? id : 'falk'; const w = OPPONENTS[save.who]; idle = new Duel({ mode: 'duel', opp: w, at: base }); idle.next = 1e9; idle.f.home = 3.1; man.look(w); theirs.color(w.blade); theirs.fresh = true; plateT.draw(w);
  document.querySelectorAll('[data-w]').forEach(b => { b.setAttribute('aria-pressed', b.dataset.w === save.who); const o = OPPONENTS[b.dataset.w]; b.textContent = `${o.rank}. ${o.name}${save.beaten.includes(o.id) ? ' ✓' : ''}`; }); $('#about').textContent = `${w.style}, ${Math.round(w.skill.speed * 100)}% speed. ${w.about}.`;
}
const cycle = d => { const k = Object.keys(OPPONENTS); choose(k[(k.indexOf(save.who) + d + k.length) % k.length]); store(); };
const posts = MODES.map(([id, name, sub], i) => {
  const x = (i - 1.5) * .42, m = new T.Mesh(new T.CylinderGeometry(.035, .035, .62, 14), new T.MeshStandardMaterial({ color: '#e8eeee', emissive: ME, emissiveIntensity: .25, roughness: .5 })); m.position.set(x, 1.05, -.95); menu3d.add(m);
  const t = canvasTex(512, 200, c => { c.textAlign = 'center'; c.fillStyle = '#fff'; c.font = `700 88px ${FONT}`; c.fillText(name, 256, 88); c.font = `500 46px ${FONT}`; c.fillText(sub, 256, 158); }); t.draw();
  const l = new T.Mesh(new T.PlaneGeometry(.39, .152), new T.MeshBasicMaterial({ map: t.t, transparent: true, fog: false, toneMapped: false })); l.position.set(x, 1.47, -.95); menu3d.add(l); return { id, m, a: v3(x, .74, -.95), b: v3(x, 1.36, -.95) };
});

// ---------- game flow ----------
let duel = null, idle = null, paused = false, menuFor = 0, msg = '', sub = '', tone = null, slow = 0;
const UP = v3(0, 1, 0), PA = new Pose(), PB = new Pose(), PC = new Pose();
const head = v3(0, 1.62, 0), pose = new Pose(), fwd = v3(), A = v3(), B = v3(), C = v3(), hit = {}, stroke = { last: v3(), pose: null, mid: new Pose() };
function start(mode) {
  const plan = mode === 'coach' ? advice() : null, first = mode === 'coach' && !plan; if (first) mode = 'drill';
  wake(); duel = new Duel({ plan, mode, opp: save.who, history: past(), roam: true, at: base }); window.riposte.duel = duel; theirs.fresh = true; menu3d.visible = false; $('#menu').hidden = true; $('#quit').hidden = inVR(); flat.cut = 0; red.k = 0; dark.on = false; dark.k = 0;
  if (first) say('First, a drill', 'So the coach can see you'); else if (plan) say(plan.title, plan.fix); else say('Get ready', mode === 'learn' ? 'Match the pale blade' : inVR() ? 'Block low on your blade' : 'Move to block, tap to cut'); play('bell', boardAt);
}
function say(m, s = '', t = null) { msg = m; sub = s; tone = t; paint(); }
function paint() { if (!duel) return board.draw('', '', ''); const d = duel; board.draw(d.plan ? `${d.run} of 5` : d.mode === 'duel' ? `You ${d.score[0]}, ${OPPONENTS[save.who].name} ${d.score[1]}` : `${d.lines.reduce((s, l) => s + l.ok, 0)} of ${d.lines.reduce((s, l) => s + l.n, 0)}`, msg, sub || `Speed ${Math.round(d.f.speed * 100)}%`, tone); }
function showMenu(r, title) {
  if (duel) { if (inVR()) { camera.getWorldDirection(fwd); base.yaw = Math.atan2(-fwd.x, -fwd.z); base.x = clamp(head.x, -.5, .5); base.z = clamp(head.z, -.5, .5); } else base.yaw = 0; menu3d.position.set(base.x, 0, base.z); menu3d.rotation.y = base.yaw; if (idle) idle.frame.copy(base); }
  dark.on = false; duel = null; window.riposte.duel = null; menuFor = 0; menu3d.visible = inVR(); $('#menu').hidden = inVR(); $('#quit').hidden = true; board.draw('', '', '');
  const o = r ? { title: title ?? (r.plan ? (r.fixed ? 'Fixed' : 'Not yet') : r.mode === 'duel' ? `${OPPONENTS[r.who].name} beat you ${r.score[1]} to ${r.score[0]}` : `${r.ok} of ${r.n} blocked`),
    lines: [r.mode === 'duel' ? `${r.score[0]} to ${r.score[1]}, ${Math.round(r.rounds.reduce((s, x) => s + x.secs, 0) / r.rounds.length)} seconds a round` : r.plan ? (r.fixed ? 'Five in a row at his full speed' : `Best run ${r.bestRun} of 5 at his full speed`) : `Top speed ${Math.round(r.best * 100)}% of real`, r.ms === null ? 'No blocks to time' : `Blocks landed ${r.ms} ms ahead of the cut`, r.mode === 'duel' ? `Matches won in a row ${save.streak}, best ${save.bestStreak}` : `${r.strong} strong blocks, ${r.perfect} perfect counters`], tip: advice(), rows: r.lines.map((l, i) => [LINES[i].name, l.ok, l.n]) }
    : { title: 'Riposte', tip: advice(), lines: ['Cut a post to start. Clear 2.5 metres all round.', 'Version 8: human arms, faster rounds, much harder', `Thumbstick up or down: blade angle ${save.angle}°`, 'Trigger: swap sword hand'] };
  results.draw(o); if (r) { $('#title').textContent = o.title; $('#lead').textContent = o.lines.join('. ') + '.'; $('#tip').hidden = !o.tip; if (o.tip) { $('#tip b').textContent = o.tip.title + '. '; $('#tip span').textContent = o.tip.why + ' ' + o.tip.fix; } const L = $('#lines'); L.hidden = false; L.replaceChildren(...o.rows.map(([n, k, a]) => { const e = document.createElement('span'), b = document.createElement('b'); b.textContent = a ? `${k}/${a}` : '–'; e.append(b, n); return e; })); }
}
function on(e) {
  const at = e.at ?? head, L = LINES[e.line]?.name, N = OPPONENTS[save.who].name;
  switch (e.type) {
    case 'tell': if (e.answer) say(`${N} counters`, `He ${e.answer}`, '#ffd36b'); else if (duel.mode === 'learn' && !e.link) say(e.combo ?? e.name, e.combo ? 'A combination: follow the pale blade' : e.line > 5 ? 'Point your blade at the floor' : 'Match the pale blade'); break;
    case 'step': if (e.ok) { if (duel.run) play('score', at); say(duel.run ? 'Good' : 'Good, faster', duel.run ? `${duel.run} of 5 at full speed` : ''); } else say('Again', duel.plan.fix, '#ffd36b'); break;
    case 'parry': play('clash', at, e.strong ? 1.5 : .8); if (e.strong) play('thump', at); sparks.burst(at, '#ffd9a0', e.strong ? 60 : 24, e.strong ? 2.2 : 1); slam(e.strong ? 1 : .5); if (e.perfect) { play('score', at); say('Perfect counter', 'Straight through his cut', ME); break; } if (e.broke) { say(`${N} is open`, `You stopped all of ${e.broke}`, ME); break; } say(e.strong ? (e.more ? 'Blocked' : `${N} is open`) : 'Weak block', e.strong ? `${e.name}, ${e.ms} ms to spare` : 'Catch it lower on your blade', e.strong ? ME : '#ffd36b'); break;
    case 'kill': play('down', at); slam(.8); say('He’s dead', '', ME); break;
    case 'dead': play('dead', head); buzz(1, 450); dark.on = true; say('You are dead', `${e.name}, ${LINES[e.line].name.toLowerCase()}`, '#ff8a6b'); break;
    case 'round': dark.on = false; red.k = 0; theirs.fresh = true; mine.fresh = true; play('ignite', theirs.g.position); say('Fight', ''); break;
    case 'lunge': play('step', at); play('breath', theirs.g.position); break;
    case 'clash': play('clash', at, .4 + e.power * .6); sparks.burst(at, '#ffd9a0', 16, .5 + e.power * .6); if (e.blocked) slam(.7); else buzz(.8, 60); break;
    case 'blocked': say(`${N} blocked it`, 'Pull back, go to another line', '#ffd36b'); break;
    case 'hurt': play('hurt', at); buzz(1, 220); red.k = 1; say(`Hit: ${L}`, `To the ${e.zone}`, '#ff8a6b'); break;
    case 'miss': say('It missed', 'Good distance'); break;
    case 'weak': buzz(.3, 30); say('No score', e.why, '#ffd36b'); break;
    case 'score': play('score', at); sparks.burst(at, ME, 28, 1); man.hurt = 1; buzz(.8, 90); say(e.riposte ? 'Clean riposte' : 'Hit', `${e.thrust ? 'Thrust' : 'Cut'} to the ${e.zone}`, ME); break;
    case 'short': play('short', at); sparks.burst(at, OPPONENTS[save.who].blade, 40, 1.5); buzz(1, 300); say('Blade shorted', 'Don’t push through a block', '#ff8a6b'); break;
    case 'ignite': play('ignite', mine.g.position); break;
    case 'end': play('bell', boardAt); save.runs.push({ t: Date.now(), mode: e.mode, who: e.who, best: e.best, end: e.speed, ms: e.ms, score: e.score, vr: inVR(), lines: e.lines.map(l => [l.n, l.ok, l.strong]), seen: { ...e.seen, fixed: e.fixed ? { kind: e.plan.kind, line: e.plan.line } : undefined } }); for (const r of save.runs.slice(0, -24)) delete r.seen; save.runs = save.runs.slice(-100); { const w = OPPONENTS[e.who], won = e.mode === 'duel' && e.score[0] > e.score[1], next = Object.values(OPPONENTS)[w.rank]; if (e.mode === 'duel') { save.streak = won ? save.streak + 1 : 0; save.bestStreak = Math.max(save.bestStreak, save.streak); } dark.on = false; if (won && !save.beaten.includes(e.who)) save.beaten.push(e.who); store(); showMenu(e, won ? (next ? `You beat ${w.name}. ${next.name} is next` : `You beat ${w.name}, the master`) : null); choose(won && next ? next.id : e.who); store(); } break;
  }
}
// red edge when hit, fixed to the head
const vig = canvasTex(256, 256, x => { const g = x.createRadialGradient(128, 128, 46, 128, 128, 128); g.addColorStop(0, '#ff4a2600'); g.addColorStop(1, '#ff4a26ff'); x.fillStyle = g; x.fillRect(0, 0, 256, 256); }); vig.draw();
const red = { k: 0, m: new T.Mesh(new T.PlaneGeometry(1.3, 1), new T.MeshBasicMaterial({ map: vig.t, transparent: true, opacity: 0, depthTest: false, depthWrite: false, fog: false })) }; red.m.position.z = -.25; red.m.renderOrder = 9; camera.add(red.m);

const dark = { on: false, k: 0, m: new T.Mesh(new T.PlaneGeometry(3, 3), new T.MeshBasicMaterial({ color: '#1a0203', transparent: true, opacity: 0, depthTest: false, depthWrite: false, fog: false })) }; dark.m.position.z = -.24; dark.m.renderOrder = 8; camera.add(dark.m);

// ---------- hands ----------
const src = [0, 1].map(i => { const s = { grip: renderer.xr.getControllerGrip(i), info: null, trig: false }; s.grip.addEventListener('connected', e => s.info = e.data); s.grip.addEventListener('disconnected', () => s.info = null); rig.add(s.grip); return s; });
const sword = () => src.find(s => s.info?.handedness === save.hand) ?? src.find(s => s.info?.gripSpace), tilt = new T.Quaternion(), X = v3(1, 0, 0), wq = new T.Quaternion(); let stick = false;
const pulse = (s, k, ms) => { try { s?.info?.gamepad?.hapticActuators?.[0]?.pulse(k, ms)?.catch?.(() => { }); } catch { } };
// A block has to feel like being hit: both controllers, flat out, in a stutter that the hand reads as a jolt and then a rattle.
const kick = { k: 0, p: 1, s: 1 };
function slam(p) {
  kick.k = 1; kick.p = p; kick.s = Math.random() < .5 ? -1 : 1; const go = (k, ms) => { for (const s of src) pulse(s, Math.min(1, k * (.5 + p * .5)), ms); };
  go(1, 110); [[135, 1, 45], [200, .9, 40], [260, .7, 35], [315, .45, 30]].slice(0, 1 + Math.round(p * 3)).forEach(([t, k, ms]) => setTimeout(() => go(k, ms), t));
}
function buzz(k, ms) { try { sword()?.info?.gamepad?.hapticActuators?.[0]?.pulse(k, ms)?.catch?.(() => { }); } catch { } }
function buttons() {
  for (const s of src) { const g = s.info?.gamepad; if (!g) continue; const t = !!g.buttons[0]?.pressed;
    if (t && !s.trig && !duel && s.info.handedness !== save.hand && s.info.handedness !== 'none') { save.hand = s.info.handedness; mine.fresh = true; store(); buzz(.6, 60); } s.trig = t;
    if (s.info.handedness === save.hand) { const y = g.axes[3] ?? 0; if (!duel && Math.abs(y) > .7 && Math.abs(y) > Math.abs(g.axes[2] ?? 0) && !stick) { save.angle = clamp(save.angle - Math.sign(y) * 5, -60, 60); store(); showMenu(); buzz(.4, 30); } const sx = g.axes[2] ?? 0; if (!duel && Math.abs(sx) > .7 && !stick) { cycle(Math.sign(sx)); buzz(.5, 40); } stick = Math.max(Math.abs(y), Math.abs(sx)) > .4;
      const b = !!(g.buttons[5]?.pressed || g.buttons[4]?.pressed); if (b && duel && !s.b) showMenu(); s.b = b; } }
}
const flat = { x: 0, y: 0, cut: 0, dir: 1, p: new Pose(), a: new Pose(), b: new Pose(), g: LINES.map(() => new Pose()), r: new Pose() }, SPOT = [[-.6, .25], [.6, .25], [-.6, -.45], [.6, -.45], [0, .75], [0, -.45], [-.6, -.95], [.6, -.95]];
function flatHand(dt) {                         // the pointer picks between the six guards; a tap swings from wherever you are
  const pose = flat.p; let w = .35; ready(head, flat.r); A.copy(flat.r.hilt).multiplyScalar(w); B.copy(flat.r.dir).multiplyScalar(w); let sum = w;
  SPOT.forEach(([x, y], i) => { guard(i, head, flat.g[i]); const k = 1 / (.02 + ((flat.x - x) ** 2 + (flat.y - y) ** 2) * 3) ** 2 * .02; A.addScaledVector(flat.g[i].hilt, k); B.addScaledVector(flat.g[i].dir, k); sum += k; });
  flat.a.hilt.copy(A.divideScalar(sum)); flat.a.dir.copy(B).normalize(); const e = 1 - Math.exp(-dt * 26);
  if (flat.cut > 0) { flat.cut -= dt; const s = flat.dir, k = 1 - flat.cut / .42;       // wind up, cut through, return
    if (k < .35) { flat.b.hilt.set(.22 * s, head.y - .15, -.35); flat.b.dir.set(.7 * s, 1, .55).normalize(); pose.mix(pose, flat.b, 1 - Math.exp(-dt * 30)); }
    else { flat.b.hilt.set(-.12 * s, head.y - .4, -.85); flat.b.dir.set(-.55 * s, -.25, -1).normalize(); pose.mix(pose, flat.b, 1 - Math.exp(-dt * 20)); }
  } else pose.mix(pose, flat.a, e);
}
function hands(dt) {
  if (!inVR()) {                                // on a flat screen the view turns to keep him in front
    const y = rig.rotation.y = duel ? duel.frame.yaw : 0; head.set(0, 1.62, flat.cut > 0 ? -.35 : 0); flatHand(dt); pose.copy(flat.p); head.applyAxisAngle(UP, y); pose.hilt.applyAxisAngle(UP, y); pose.dir.applyAxisAngle(UP, y); return;
  }
  camera.getWorldPosition(head); const s = sword(); if (!s?.grip.visible) return;
  s.grip.getWorldPosition(pose.hilt); s.grip.getWorldQuaternion(wq).multiply(tilt.setFromAxisAngle(X, save.angle * Math.PI / 180)); pose.dir.set(0, 0, -1).applyQuaternion(wq).normalize();
}
const pt = e => { flat.x = e.clientX / innerWidth * 2 - 1; flat.y = 1 - e.clientY / innerHeight * 2; };
let down = 0; addEventListener('pointermove', pt); $('#view').addEventListener('pointerdown', e => { wake(); pt(e); down = e.timeStamp; if (e.pointerType === 'mouse') cut(); }); $('#view').addEventListener('pointerup', e => { if (e.pointerType !== 'mouse' && e.timeStamp - down < 180) cut(); });
function cut() { if (duel && flat.cut <= 0) { flat.cut = .42; flat.dir = flat.x < 0 ? -1 : 1; } }

// ---------- session ----------
let centreIn = 0;
function centre() { const e = new T.Euler().setFromQuaternion(camera.quaternion, 'YXZ'); rig.rotation.y = -e.y; rig.position.copy(camera.position).setY(0).applyAxisAngle(v3(0, 1, 0), -e.y).negate(); rig.updateMatrixWorld(true); mine.fresh = true; }
async function enter() {
  wake(); base.copy(new Frame()); menu3d.position.set(0, 0, 0); menu3d.rotation.y = 0; choose(save.who);
  try {
    const s = await navigator.xr.requestSession('immersive-vr', { requiredFeatures: ['local-floor'], optionalFeatures: ['bounded-floor'] });
    s.addEventListener('visibilitychange', () => paused = s.visibilityState !== 'visible'); s.addEventListener('end', () => { paused = false; rig.position.set(0, 0, 0); rig.rotation.y = 0; base.copy(new Frame()); if (idle) idle.frame.copy(base); size(); showMenu(); });
    await renderer.xr.setSession(s); renderer.xr.setFoveation(.5); const hz = s.supportedFrameRates; if (hz?.length) s.updateTargetFrameRate?.(Math.max(...[...hz].filter(h => h <= 90))).catch(() => { });
    renderer.xr.getReferenceSpace()?.addEventListener?.('reset', () => centreIn = .2); centreIn = .4; showMenu();
  } catch (e) { $('#note').textContent = `VR would not open here (${e.name}). In a headset, open this page at its own web address.`; }
}
$('#vr').onclick = enter; $('#quit').onclick = () => showMenu(); document.querySelectorAll('[data-w]').forEach(b => b.onclick = () => { choose(b.dataset.w); store(); }); document.querySelectorAll('[data-m]').forEach(b => b.onclick = () => start(b.dataset.m));
(async () => { let ok = false; try { ok = !!navigator.xr && await navigator.xr.isSessionSupported('immersive-vr'); } catch { } $('#vr').hidden = !ok; $('#note').textContent = ok ? 'Clear 2.5 metres all round, wrist straps on, boundary on.' : 'Flat preview: move the pointer or your finger to block, click or tap to cut. VR needs a headset browser.'; })();
function size() { if (inVR()) return; const a = innerWidth / innerHeight; renderer.setSize(innerWidth, innerHeight, false); camera.aspect = a; camera.position.set(0, 1.66, a < 1 ? .75 : .42); camera.rotation.set(a < 1 ? -.16 : -.08, 0, 0); camera.fov = a < 1 ? 74 : 62; camera.updateProjectionMatrix(); }
addEventListener('resize', size);

// ---------- frame ----------
function frame(dt) {
  if (centreIn > 0 && inVR() && (centreIn -= dt) <= 0) centre();
  hands(dt); if (inVR()) buttons(); const d = duel ?? idle;
  if (!paused) { const ev = [...d.step(dt, { head, pose })]; if (duel) for (const e of ev) on(e); }
  const playing = !!duel, me = d.me, F = d.frame; mine.draw(playing ? F.poseOut(me.pose, PA) : pose, playing ? me.on && !dark.on : true, dt); theirs.draw(F.poseOut(d.f.pose, PB), d.f.state !== 'fall', dt); man.g.position.set(F.x, 0, F.z); man.g.rotation.y = F.yaw; man.g.updateMatrixWorld(true);
  boardG.position.set(F.x, 0, F.z); boardG.rotation.y += Math.atan2(Math.sin(F.yaw - boardG.rotation.y), Math.cos(F.yaw - boardG.rotation.y)) * (1 - Math.exp(-dt * 4)); bm.getWorldPosition(boardAt); man.draw(d.body, d.f, head, dt);
  hand.visible = playing && me.lag && me.on; if (hand.visible) place(hand, pose); guide.visible = !!d.ghost; if (d.ghost) place(guide, F.poseOut(d.ghost, PC));
  if (kick.k > 0) { kick.k = Math.max(0, kick.k - dt / .22); const a = kick.k ** 2 * Math.sin(kick.k * 26) * .16 * kick.p; mine.g.rotateX(a); mine.g.rotateZ(a * .8 * kick.s); mine.g.position.y += a * .12; }
  if (!playing && inVR()) { menuFor += dt; const v = pose.tip(B).distanceTo(stroke.last) / dt, was = stroke.pose ??= pose.clone(); base.poseInto(was, PA); base.poseInto(pose, PB); for (const p of posts) { let near = false; for (let i = 1; i <= 12 && !near; i++) { stroke.mid.mix(PA, PB, i / 12); near = segSeg(stroke.mid.base(A), stroke.mid.tip(B), p.a, p.b, hit).d < .06; } p.m.material.emissiveIntensity = near ? 1 : .25; if (near && v > 1.5 && menuFor > 1) { base.out(hit.at); sparks.burst(hit.at, ME, 30, 1); play('score', hit.at); buzz(1, 90); start(p.id); break; } } }
  pose.tip(stroke.last); stroke.pose?.copy(pose); sparks.step(dt); red.k = Math.max(0, red.k - dt * 2.2); red.m.material.opacity = red.k * .7; red.m.visible = red.k > 0; dark.k = clamp(dark.k + (dark.on ? dt / .5 : -dt * 5), 0, 1); dark.m.material.opacity = dark.k * .88; dark.m.visible = dark.k > 0;
  camera.getWorldDirection(fwd); ears(head, fwd); hum(0, mine.g.position, mine.speed, playing && me.on); hum(1, theirs.g.position, theirs.speed, playing);
}
let last = 0; const loop = now => { const dt = clamp((now - last) / 1000, .001, .05); last = now; frame(dt); renderer.render(scene, camera); };
window.riposte = { start, frame, renderer, scene, camera, flat, pose, head, showMenu, loop, choose, man, get idle() { return idle; }, posts, cut, save, render: () => renderer.render(scene, camera) };
choose(save.who); size(); showMenu(); menu3d.visible = false; renderer.setAnimationLoop(loop);
