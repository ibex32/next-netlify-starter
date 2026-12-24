// All sound is synthesised, so there is nothing to download.
let ac, out; const hums = [];
export function wake() {
  try {
    if (!ac) {
      ac = new (window.AudioContext || window.webkitAudioContext)(); out = ac.createDynamicsCompressor(); out.connect(ac.destination);
      for (const base of [92, 71]) {
        const g = ac.createGain(), f = ac.createBiquadFilter(), p = pan(), o = [1, 1.012, 2.02].map((k, i) => { const x = ac.createOscillator(); x.type = i ? 'triangle' : 'sawtooth'; x.frequency.value = base * k; x.connect(f); x.start(); return x; });
        f.type = 'lowpass'; f.frequency.value = 300; g.gain.value = 0; f.connect(g).connect(p).connect(out); hums.push({ g, f, p, o, base });
      }
    }
    ac.resume();
  } catch { }
}
function pan() { const p = ac.createPanner(); p.panningModel = 'HRTF'; p.refDistance = 1; p.rolloffFactor = 1.2; return p; }
const at = (p, v) => { p.positionX.value = v.x; p.positionY.value = v.y; p.positionZ.value = v.z; };
export function ears(pos, fwd) { if (!ac) return; const l = ac.listener; if (!l.positionX) return; l.positionX.value = pos.x; l.positionY.value = pos.y; l.positionZ.value = pos.z; l.forwardX.value = fwd.x; l.forwardY.value = fwd.y; l.forwardZ.value = fwd.z; }
// The hum rises with tip speed, so you hear a cut coming.
export function hum(i, pos, speed, on) {
  if (!ac) return; const h = hums[i], t = ac.currentTime, k = Math.min(1, speed / 14); at(h.p, pos);
  h.g.gain.setTargetAtTime(on ? .05 + k * .32 : 0, t, .03); h.f.frequency.setTargetAtTime(280 + k * 2200, t, .03);
  h.o.forEach((o, n) => o.frequency.setTargetAtTime(h.base * [1, 1.012, 2.02][n] * (1 + k * .55), t, .035));
}
function noise(pos, dur, freq, vol, type = 'bandpass', q = 1) {
  const n = ac.sampleRate * dur | 0, b = ac.createBuffer(1, n, ac.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / n) ** 2;
  const s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain(), p = pan(); at(p, pos); s.buffer = b; f.type = type; f.frequency.value = freq; f.Q.value = q; g.gain.value = vol; s.connect(f).connect(g).connect(p).connect(out); s.start();
}
function tone(pos, a, b, dur, vol, type = 'sine') {
  const o = ac.createOscillator(), g = ac.createGain(), p = pan(), t = ac.currentTime; at(p, pos); o.type = type; o.frequency.setValueAtTime(a, t); o.frequency.exponentialRampToValueAtTime(b, t + dur);
  g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.001, t + dur); o.connect(g).connect(p).connect(out); o.start(); o.stop(t + dur);
}
const S = {
  clash(p, k = 1) { noise(p, .28, 2600, 1.1 * k, 'bandpass', .7); noise(p, .07, 900, 1.4 * k, 'lowpass'); tone(p, 420, 130, .22, .5 * k, 'square'); },
  hurt(p) { noise(p, .3, 700, 1.3, 'lowpass'); tone(p, 160, 45, .4, .9, 'sawtooth'); },
  score(p) { noise(p, .22, 1500, 1, 'bandpass'); tone(p, 520, 1040, .16, .3, 'triangle'); },
  short(p) { tone(p, 900, 40, .4, .6, 'sawtooth'); noise(p, .3, 3800, .5, 'highpass'); },
  ignite(p) { tone(p, 70, 260, .3, .4, 'sawtooth'); noise(p, .25, 1800, .4); },
  breath(p) { noise(p, .16, 1100, .22, 'bandpass', .8); },
  step(p) { noise(p, .09, 220, .5, 'lowpass'); },
  thump(p) { tone(p, 150, 38, .26, 1.3, 'sine'); noise(p, .05, 5200, 1.2, 'highpass'); noise(p, .4, 3400, .35, 'bandpass', 6); },
  down(p) { noise(p, .5, 180, 1.4, 'lowpass'); tone(p, 240, 38, .7, .6, 'sawtooth'); },
  dead(p) { tone(p, 90, 30, 1.6, .9, 'sawtooth'); noise(p, .7, 300, 1.1, 'lowpass'); },
  bell(p) { tone(p, 660, 655, .9, .3); tone(p, 990, 985, .6, .15); }
};
export const play = (name, pos, k) => { if (ac) S[name](pos, k); };
