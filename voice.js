// Every asset's own voice. sounds/voices.json (made by soundforge/voices.py) says what each asset does and which recording does it.
//   const V = await voices(kit);  V.of('jug-a')            -> ['tap', 'drop', 'break']
//   V.say('jug-a', 'drop', { at: point, force: .6 })        one sound, never the same take twice running
//   const f = await V.say('cauldron-a', 'bubble', { at });  f.stop()     things that go on: fire, broth, wind, water
//   const end = V.live(object, 'fire-pit')                  whatever it does by itself, following the object. Call end() when it goes.
const ON_ITS_OWN = ['burn', 'bubble', 'sway', 'water'];
/** How loud a thing of so many dB at a metre should play: real life squeezed, or a whisper vanishes and a gate deafens. */
export const level = (db, force = .6) => Math.min(1, Math.pow(10, (db - 92) / 20 * .55)) * (.35 + .65 * Math.max(0, Math.min(1, force)));
/** The next take: any but the one just heard. */
export const turn = (n, last, r = Math.random()) => n < 2 ? 0 : last == null ? Math.floor(r * n) : (last + 1 + Math.floor(r * (n - 1))) % n;
/** The card for an asset. A family member the list has not met yet borrows the voice of its sisters. */
export const card = (D, id) => D.assets[id] || D.assets[Object.keys(D.assets).find(k => k.replace(/-[a-z]$/, '') === id.replace(/-[a-z]$/, ''))];
export async function voices(kit) {
  const D = await fetch(kit.url('sounds/voices.json')).then(r => r.json()), last = {}, bufs = {};
  const buf = f => bufs[f] ??= fetch(kit.url('sounds/' + f)).then(r => { if (!r.ok) throw new Error('no sound file ' + f); return r.arrayBuffer(); }).then(b => kit.wake().decodeAudioData(b)).catch(e => { delete bufs[f]; throw e; });
  const of = id => Object.keys(card(D, id)?.does || {}), sound = (id, a) => { const c = card(D, id), k = c?.does[a]; if (!k) throw new Error(`${id} does not ${a}. It can: ${of(id).join(', ') || 'nothing yet'}`); return { k, S: D.sounds[k], rate: c.rate }; };
  const say = async (id, a, o = {}) => {
    const { k, S, rate } = sound(id, a), ac = kit.wake(), i = last[k] = turn(S.files.length, last[k]), b = await buf(S.files[i]), s = ac.createBufferSource(), g = ac.createGain(); s.buffer = b; s.loop = o.loop ?? !!S.loop;
    s.playbackRate.value = (S.loop ? 1 : rate) * (o.rate || 1) * (1 + (Math.random() - .5) * .06); const v = level(S.db, o.force) * (o.gain ?? 1); g.gain.value = v; let p = null; s.connect(g);
    if (s.loop) { g.gain.setValueAtTime(0, ac.currentTime); g.gain.linearRampToValueAtTime(v, ac.currentTime + .6); s.loopStart = 0; s.loopEnd = b.duration; }
    if (o.at) { p = ac.createPanner(); p.panningModel = o.flat ? 'equalpower' : 'HRTF'; p.distanceModel = 'inverse'; p.refDistance = 1.5; p.rolloffFactor = 1; move(p, o.at); g.connect(p); p.connect(ac.destination); } else g.connect(ac.destination);
    s.start(0, s.loop ? Math.random() * b.duration : 0); o.heard?.(k + '-' + (i + 1));
    return { id: k + '-' + (i + 1), file: S.files[i], judged: S.matt, move: q => p && move(p, q), stop: (t = .4) => { try { g.gain.cancelScheduledValues(ac.currentTime); g.gain.setTargetAtTime(0, ac.currentTime, t / 4); s.stop(ac.currentTime + t); } catch { } } };
  };
  const move = (p, q) => { p.positionX.value = q.x; p.positionY.value = q.y; p.positionZ.value = q.z; };
  const live = (obj, id, o = {}) => { let on = true, P = []; const at = obj.getWorldPosition(obj.position.clone()); for (const a of of(id)) if (ON_ITS_OWN.includes(a) && D.sounds[card(D, id).does[a]].loop) say(id, a, { ...o, at }).then(h => on ? P.push(h) : h.stop()); return () => { on = false; P.forEach(h => h.stop()); }; };
  const warm = id => Promise.all(of(id).flatMap(a => sound(id, a).S.files.map(buf)));
  return { data: D, of, say, live, warm, missing: id => card(D, id)?.missing || [] };
}
