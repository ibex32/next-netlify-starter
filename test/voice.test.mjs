import { level, turn, card, voices } from '../voice.js'; import fs from 'node:fs'; import assert from 'node:assert';
const D = JSON.parse(fs.readFileSync(new URL('../sounds/voices.json', import.meta.url))), P = JSON.parse(fs.readFileSync(new URL('../props.json', import.meta.url)));
for (const id in P) { const c = card(D, id); assert(c && Object.keys(c.does).length, `${id} is silent: run python3 soundforge/voices.py`); for (const k of Object.values(c.does)) for (const f of D.sounds[k].files) assert(fs.existsSync(new URL('../sounds/' + f, import.meta.url)), f + ' is not there'); }
for (const id in D.assets) for (const k of Object.values(D.assets[id].does)) assert(!D.sounds[k].era || /^(ww2-|field-car)/.test(id), `${id} uses ${k}, a 1940s sound`);
for (let i = 0, l; i < 300; i++) { const n = turn(3, l); assert(n !== l && n >= 0 && n < 3); l = n; } assert.equal(turn(1, 0), 0);
assert(level(100, 1) <= 1 && level(100) > level(60) && level(60) > level(50) && level(50, .6) > .02 && level(70, 1) > level(70, .1)); assert.equal(card({ assets: { 'jug-a': 1 } }, 'jug-z'), 1);
// a pretend browser, to be sure it plays, stops and complains properly
const N = () => ({ connect() { }, gain: { value: 0, setValueAtTime() { }, linearRampToValueAtTime() { }, cancelScheduledValues() { }, setTargetAtTime() { } }, playbackRate: {}, positionX: {}, positionY: {}, positionZ: {}, start() { this.on = 1; }, stop() { this.on = 0; } }), ac = { currentTime: 0, createBufferSource: N, createGain: N, createPanner: N, decodeAudioData: async () => ({ duration: 2 }) };
globalThis.fetch = async () => ({ ok: true, json: async () => D, arrayBuffer: async () => 0 }); const V = await voices({ url: f => f, wake: () => ac }), h = await V.say('jug-a', 'drop', { at: { x: 1, y: 0, z: 2 } }); assert(h.id && h.file); h.stop(); await assert.rejects(() => V.say('jug-a', 'sing'), /does not sing/);
console.log(`voice: all ${Object.keys(P).length} assets speak`);
