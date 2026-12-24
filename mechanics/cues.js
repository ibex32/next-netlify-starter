// Spoken lines in order, and things that happen at a moment inside a line. No browser code: you give it time and it calls you back.
// script: [[id, gap after it in seconds], ...]   lengths: {id: seconds} (recipes/voice.py writes this)
export function cues(script, lengths, { lead = 1 } = {}) {
  const start = {}, end = {}, ev = []; let t = lead; for (const [id, gap = .6] of script) { start[id] = t; if (!(id in lengths)) throw new Error('no length for line ' + id); t += lengths[id]; end[id] = t; t += gap; }
  let now = 0, i = 0, said = 0, sorted = false;
  const me = { start, end, length: t, get now() { return now; },
    at: (id, off = 0) => start[id] + off, after: (id, off = 0) => end[id] + off,
    on(time, fn) { ev.push([time, fn]); sorted = false; return me; },
    line: () => { for (const [id] of script) if (now >= start[id] && now < end[id]) return id; return null; },
    /** Move time on. Calls say(id) once as each line starts, and every event passed on the way. */
    step(dt, say) { if (!sorted) { const done = ev.slice(0, i), rest = ev.slice(i).sort((a, b) => a[0] - b[0]); ev.length = 0; ev.push(...done, ...rest); sorted = true; } now += dt; while (said < script.length && start[script[said][0]] <= now) say?.(script[said++][0]); while (i < ev.length && ev[i][0] <= now) ev[i++][1](); return now < t; } };
  return me;
}
