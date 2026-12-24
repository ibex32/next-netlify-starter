// Watches how you defend, works out why the blows that land get through, and sets a drill for the worst of it. No graphics, no browser.
import { Pose, clamp } from './geom.js';
import { LINES, guard } from './lines.js';
const g = new Pose(), G = new Pose(), HOW = ['stopped', 'late', 'wrong', 'fooled', 'open'];
const cost = (pose, head, i) => { guard(i, head, g); return pose.hilt.distanceTo(g.hilt) + .35 * Math.acos(clamp(pose.dir.dot(g.dir), -1, 1)); };
const NEAR = .42;          // closer than this counts as being in the guard
export class Watch {
  constructor(lines) { this.can = lines; this.notes = []; this.wait = null; this.t = 0; this.shown = null; this.chances = 0; this.taken = 0; this.weak = 0; this.strong = 0; }
  where(input) { let best = -1, c = NEAR; for (const i of this.can) { const k = cost(input.pose, input.head, i); if (k < c) { c = k; best = i; } } return best; }
  // One note per blow: [line, how, ms late, guard you were in, follow-up?, feint?]
  step(dt, d, input) {
    const { f } = d; this.t += dt; if (f.feinting) this.shown = f.line;
    if (this.wait) { const w = this.wait; w.t += dt; const there = cost(input.pose, input.head, w.line) < NEAR; if (there || w.t > .45) { w.note[1] = there ? 1 : w.note[1]; w.note[2] = there ? Math.max(10, Math.round(w.t * 1000)) : 0; this.wait = null; } }
    for (const e of d.events) {
      if (e.type === 'tell') this.link = e.link ? 1 : 0;
      if (e.type === 'parry') { this.notes.push([e.line, 0, e.ms, e.line, this.link, this.shown === null ? 0 : 1]); if (e.strong) this.strong++; else this.weak++; if (e.strong && !e.more) this.chances++; this.shown = null; }
      if (e.type === 'hurt') { const at = this.where(input), bait = this.shown !== null && at === this.shown, n = [e.line, bait ? 3 : at < 0 || at === e.line ? 4 : 2, 0, at, this.link, this.shown === null ? 0 : 1]; this.notes.push(n); if (!bait) this.wait = { line: e.line, note: n, t: 0 }; this.shown = null; }
      if (e.type === 'score' && e.riposte) this.taken = Math.min(this.chances, this.taken + 1);
      if (e.type === 'miss') this.shown = null;
    }
  }
  sum() { return { notes: this.notes, chances: this.chances, taken: this.taken, weak: this.weak, strong: this.strong }; }
}
const mid = a => [...a].sort((x, y) => x - y)[a.length >> 1];
// Once you have fixed something, everything seen of it up to then is forgotten.
export function forget(rounds) {
  const out = []; for (const r of rounds) {
    out.push({ ...r }); const f = r.fixed; if (!f) continue;
    for (const o of out) { if (f.kind === 'line') o.notes = o.notes.filter(n => n[0] !== f.line); if (f.kind === 'combo') o.notes = o.notes.filter(n => !n[4]); if (f.kind === 'feint') o.notes = o.notes.filter(n => !n[5]); if (f.kind === 'weak') o.weak = o.strong = 0; if (f.kind === 'riposte') o.chances = o.taken = 0; }
  } return out;
}
// What is costing you most, worst first. Takes the summaries of recent rounds, newest last.
export function advise(rounds, most = 90) {
  rounds = forget(rounds);
  const notes = rounds.flatMap(r => r.notes).slice(-most), out = [], fails = a => a.filter(n => n[1]).length; if (notes.length < 12) return out;
  const first = notes.filter(n => !n[4] && !n[5]), link = notes.filter(n => n[4]), bait = notes.filter(n => n[5]), rate = a => a.length ? fails(a) / a.length : 0;
  const chain = link.length >= 5 && fails(link) >= 3 && rate(link) > rate(first) * 1.4 + .05;                     // if it is the follow-ups that beat you, don't blame the line
  LINES.forEach((L, i) => {
    const all = notes.filter(n => n[0] === i && !(chain && n[4])), bad = all.filter(n => n[1]); if (all.length < 3 || bad.length < 2 || bad.length / all.length < .25) return;
    const by = HOW.map((_, h) => bad.filter(n => n[1] === h)), h = by.reduce((b, a, k) => k && a.length > by[b].length ? k : b, 1), name = L.name.toLowerCase(); if (h === 3) return;                       // feints get their own entry
    const went = {}; for (const n of by[2]) went[n[3]] = (went[n[3]] ?? 0) + 1; const to = Object.keys(went).sort((a, b) => went[b] - went[a])[0];
    out.push({ kind: 'line', line: i, cost: bad.length, how: HOW[h], title: `${L.name}: ${all.length - bad.length} of ${all.length} stopped`,
      why: h === 1 ? `You get there about ${mid(by[1].map(n => n[2]))} ms late.` : h === 2 ? `You go to ${LINES[to].name.toLowerCase()} instead.` : 'You are between guards when it lands.',
      fix: h === 1 ? 'Move when his shoulders turn, not when the blade does.' : h === 2 ? `Watch where his hands load. For ${name}, ${i > 5 ? 'they drop below his belt' : i === 5 ? 'they draw back to his hip' : i === 4 ? 'they rise over his head' : `they go to your ${i % 2 ? 'right' : 'left'}${i > 1 ? ', at chest height' : ', above the shoulder'}`}.` : 'Come back to the middle after every block.' });
  });
  if (chain) out.push({ kind: 'combo', cost: fails(link) * .95, how: 'combo', title: `Follow-ups: ${link.length - fails(link)} of ${link.length} stopped`, why: 'The first blow is fine. The next one gets you.', fix: 'Block and move on. Don’t admire it.' });
  if (bait.length >= 4 && fails(bait) >= 2 && rate(bait) > rate(first) * 1.4 + .05) out.push({ kind: 'feint', cost: fails(bait) * 1.2, how: 'feint', title: `Feints: ${bait.length - fails(bait)} of ${bait.length} stopped`, why: 'You go for the first thing he shows you.', fix: 'Wait for his hips. A feint never turns them.' });
  const weak = rounds.reduce((s, r) => s + r.weak, 0), strong = rounds.reduce((s, r) => s + r.strong, 0), ch = rounds.reduce((s, r) => s + r.chances, 0), took = rounds.reduce((s, r) => s + r.taken, 0);
  if (weak >= 4 && weak / (weak + strong) > .25) out.push({ kind: 'weak', cost: Math.min(6, weak * .6), how: 'weak', title: `Weak blocks: ${weak} of ${weak + strong}`, why: 'You catch his blade near your tip, so he recovers at once.', fix: 'Push your hands towards the cut, not the tip.' });
  if (ch >= 4 && took / ch < .5) out.push({ kind: 'riposte', cost: Math.min(1.9, (ch - took) * .35), how: 'riposte', title: `Openings: hit back in ${took} of ${ch}`, why: 'He staggers after a good block and you let him off.', fix: 'Block, then cut straight from where the blade is.' });
  return out.sort((a, b) => b.cost - a.cost);
}
// Did this blow count towards the thing being drilled? true, false, or null if it was something else.
export function counts(plan, e, d) {
  if (plan.kind === 'riposte') return e.type === 'score' && e.riposte ? true : e.type === 'hurt' || (e.type === 'tell' && d.owed) ? false : null;
  if (e.type !== 'parry' && e.type !== 'hurt') return null; const ok = e.type === 'parry';
  if (plan.kind === 'line') return e.line === plan.line ? ok : null;
  if (plan.kind === 'combo') return ok ? (e.more ? null : true) : false;
  if (plan.kind === 'feint') return d.baited ? ok : null;
  return ok && e.strong;                               // weak blocks
}
