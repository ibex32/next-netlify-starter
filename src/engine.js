// One duel. Feed it the player's head and hand every frame; it returns what happened. No graphics, no browser.
import { Pose, v3, segSeg, clamp } from './geom.js';
import { BLADE, RULES, SPEED, TIME, CUT } from './tuning.js';
import { LINES, FLOWS, guard } from './lines.js';
import { Fighter } from './fighter.js';
import { Body } from './body.js';
import { OPPONENTS } from './opponents.js';

const a0 = v3(), a1 = v3(), b0 = v3(), b1 = v3(), p = v3(), q = v3(), vel = v3(), hit = {}, near = {};

// Follows the blade tip and knows how far the current stroke has travelled since it last changed direction.
class Stroke {
  constructor() { this.last = v3(); this.start = v3(); this.heading = v3(); this.path = 0; this.speed = 0; this.along = 0; this.fresh = true; }
  step(tip, dir, dt) {
    if (this.fresh) { this.last.copy(tip); this.start.copy(tip); this.fresh = false; return; }
    vel.subVectors(tip, this.last).divideScalar(dt); const s = vel.length(); this.speed = this.speed * .4 + s * .6;
    if (s < .5 || vel.dot(this.heading) < -.2 * s) { this.start.copy(tip); this.path = 0; this.heading.set(0, 0, 0); }
    else this.path = tip.distanceTo(this.start);
    if (s > .01) { this.heading.lerp(vel.divideScalar(s), .35); this.along = vel.dot(dir); }
    this.last.copy(tip);
  }
}

export class Duel {
  constructor({ mode = 'drill', opp = 'falk', history = null, speed = null, rand = Math.random } = {}) {
    this.mode = mode; this.rand = rand; this.who = typeof opp === 'string' ? OPPONENTS[opp] : opp; this.can = [...new Set(this.who.moves.map(m => m.line))].sort(); this.f = new Fighter(rand, this.who); this.body = new Body();
    this.f.varied = mode !== 'learn'; if (mode === 'learn') { this.f.loose = 0; this.f.floor = CUT.learn; }
    this.f.speed = mode === 'learn' ? SPEED.learn : clamp(speed ?? SPEED.start, SPEED.start, SPEED.max); this.blow = 0;
    this.me = { pose: new Pose(), want: new Pose(), on: true, live: true, lag: false, short: 0, stroke: new Stroke(), seen: false };
    this.lines = LINES.map(() => ({ n: 0, ok: 0, strong: 0, ms: 0 })); this.history = history;
    this.score = [0, 0]; this.thrown = 0; this.streak = 0; this.best = this.f.speed; this.t = 0; this.next = 1.8; this.touch = 0; this.immune = 0; this.inside = false;
    this.done = false; this.events = []; this.ghost = null; this.threatT = 0; this.riposte = false; this.short = 0;
  }
  emit(type, o = {}) { this.events.push({ type, ...o }); }

  pick(from = null) {                             // the lines you miss come up more often
    if (this.mode === 'learn') return this.can[this.thrown % this.can.length];
    const w = this.lines.map((l, i) => { const h = this.history?.[i] ?? { n: 0, ok: 0 }, n = l.n * 2 + h.n, ok = l.ok * 2 + h.ok; return !this.can.includes(i) || (from && !from.includes(i)) ? 0 : this.who.moves.reduce((s, m) => s + (m.line === i ? m.w ?? 1 : 0), 0) * (.3 + (n - ok + 1) / (n + 2)); });
    let r = this.rand() * w.reduce((x, y) => x + y); for (let i = 0; i < 6; i++) if (w[i] && (r -= w[i]) <= 0) return i; return this.can.find(i => !from || from.includes(i)) ?? this.can[0];
  }
  combo(first) {                                  // one, two, sometimes three more, each flowing out of the last
    if (this.mode === 'learn') return []; const { f } = this, [a, b] = RULES.combo, p = clamp((a + (b - a) * (f.speed - .6) / .6) * this.who.feel.chain, 0, .9), out = []; let at = first;
    while (out.length < 3 && this.rand() < p * .8 ** out.length) out.push(at = this.pick(FLOWS[at])); return out;
  }
  adapt(ok) {
    if (this.mode === 'learn') return;
    if (ok) { if (++this.streak % SPEED.streak === 0) this.f.speed *= SPEED.up; } else { this.streak = 0; this.f.speed *= SPEED.down; }
    this.f.speed = clamp(this.f.speed, SPEED.min, SPEED.max); this.best = Math.max(this.best, this.f.speed);
  }

  step(dt, input) {
    this.events.length = 0; if (this.done) return this.events;
    const { f, me } = this; this.t += dt; this.immune -= dt; this.touch -= dt;
    this.direct(dt, input);
    const before = f.state; f.step(dt, input.head); this.watch(before); this.body.update(f, dt); this.reach(input, dt); this.sweep(input, dt);
    f.pose.copy(this.oppNow); this.body.update(f, 0);
    return this.events;
  }

  watch(before) {                                 // a new blow has begun, or one has been launched
    const { f } = this;
    if (f.blow !== this.blow) { if (this.blow && !this.counted) this.emit('miss', { line: this.was }); this.blow = f.blow; this.thrown++; this.counted = false; this.emit('tell', { line: f.line, name: f.move.name, link: f.scale < 1 }); }
    if (f.state === 'strike' && before !== 'strike') this.emit('lunge', { at: f.root.clone(), line: f.line }); this.was = f.line;
  }
  // Decide what the opponent does next.
  direct(dt, input) {
    const { f, me } = this;
    if (f.state === 'ready') {
      // He sees the cut start, takes a moment to react, and judges each cut once. Good feints beat this.
      if (me.stroke.speed < 1.5) this.judged = false;
      if (this.mode === 'duel' && !this.judged && (this.threatT > 0 || this.threatened(input))) {
        if ((this.threatT += dt) > TIME.react * .5 / f.speed) {
          this.threatT = 0; this.judged = true;
          if (this.rand() < .35 + .5 * f.speed) f.parry(this.readCut(input)); else this.next = Math.max(this.next, .4);
        }
        return;
      }
      this.threatT = 0; this.next -= dt;
      if (this.next <= 0) {
        const total = this.mode === 'learn' ? this.can.length * 2 : RULES.drill;
        if (this.mode !== 'duel' && this.thrown >= total) return this.finish();
        const line = this.pick();
        if (this.mode !== 'learn' && f.speed >= RULES.feintFrom && this.rand() < .25 * this.who.feint) { const o = this.can.filter(i => i !== line); f.feint(o[this.rand() * o.length | 0], line); }
        else f.attack(line, this.riposte, this.combo(line));
        this.riposte = false;
        const [lo, hi] = TIME.gap; this.next = (lo + this.rand() * (hi - lo)) * this.who.feel.gap / f.speed;
      }
    }
    this.ghost = this.mode === 'learn' && ['tell', 'strike'].includes(f.state) ? guard(f.line, input.head, this.ghost ?? new Pose()) : null;
  }
  threatened(input) {
    const s = this.me.stroke; if (!this.me.on || s.speed < 2.2 || s.path < .12) return false;
this.me.pose.tip(p); return p.distanceTo(this.f.eyes) < 1.45;
  }
  readCut() {                                     // which way is it coming in, from the player's side
    const s = this.me.stroke; this.me.pose.tip(p).sub(this.f.eyes);
    if (s.along > .75) return 5;
    if (p.y > .02 && Math.abs(s.heading.x) < .45) return 4;
    const fromRight = s.heading.x < 0, high = p.y > -.4;          // a cut travelling left came from the player's right
    return fromRight ? (high ? 0 : 2) : (high ? 1 : 3);           // that is the opponent's left
  }

  // Bring the player's blade towards the hand, unless it is catching up after a clash or shorted out.
  reach(input, dt) {
    const { me } = this; me.want.copy(input.pose);
    if (!me.seen) { me.pose.copy(me.want); me.seen = true; }
    me.want.tip(p); me.stroke.step(p, me.want.dir, dt); this.goal ??= new Pose(); this.goal.copy(me.want);
    if (me.short > 0) { me.short -= dt; me.pose.copy(me.want); if (me.short <= 0) { me.on = true; me.live = true; me.lag = false; this.emit('ignite'); } return; }
    if (me.lag) {
      me.pose.tip(q); const gap = p.distanceTo(q);
      if (gap < RULES.rejoin && this.touch <= 0) { me.lag = false; me.live = true; }
      else if (gap > RULES.catchUp * dt) this.goal.mix(me.pose, me.want, RULES.catchUp * dt / gap);
    }
  }

  // Move both blades together in small steps so nothing fast can jump through anything.
  sweep(input, dt) {
    const { f, me } = this, m0 = (this.m0 ??= new Pose()).copy(me.pose), o0 = (this.o0 ??= new Pose()).copy(f.pose), o = (this.oppNow ??= new Pose());
    const travel = m0.tip(a0).distanceTo(this.goal.tip(a1)) + m0.hilt.distanceTo(this.goal.hilt) + o0.tip(b0).distanceTo(f.want.tip(b1)) + o0.hilt.distanceTo(f.want.hilt);
    const n = clamp(Math.ceil(travel / .02), 1, 60), R = BLADE.r * 2; let prev = this.gap(me.pose, f.pose), held = false, stopped = false;
    const good = (this.good ??= new Pose()); o.copy(o0);
    for (let i = 1; i <= n; i++) {
      good.copy(me.pose);
      if (!held) me.pose.mix(m0, this.goal, i / n);
      if (!stopped) o.mix(o0, f.want, i / n);
      if (me.on) {
        const d = this.gap(me.pose, o), angle = Math.acos(Math.abs(clamp(me.pose.dir.dot(o.dir), -1, 1)));
        if (d < R && d <= prev && angle > RULES.slip) {
          if (!held) me.pose.copy(good); held = true; me.lag = true; me.live = false;
          if (f.attacking && !f.landed) { this.parry(hit.s, hit.at, dt * (1 - i / n)); stopped = true; }
          else if (this.touch <= 0) { this.emit('clash', { at: hit.at.clone(), power: clamp(me.stroke.speed / 8, .2, 1), blocked: f.state === 'parry' });
            if (f.state === 'parry') { this.emit('blocked'); this.riposte = this.rand() < .5; this.next = this.riposte ? .05 : this.next; } }
          this.touch = .12;
        }
        prev = this.gap(me.pose, o);
      }
      if (f.attacking && !f.landed && !(f.state === 'strike' && f.t < f.dur('strike') * .3)) this.theirs(o, input.head);
      if (me.live && !held) this.mine();
    }
    if (me.lag && me.on && me.pose.tip(p).distanceTo(me.want.tip(q)) > RULES.overpush && held) {
      me.on = false; me.live = false; me.short = RULES.shortFor; this.short++; this.emit('short', { at: hit.at.clone() });
    }
    // an attack that finished without touching anyone
    if (f.state === 'recover' && !this.counted) { this.counted = true; if (!f.landed) { this.emit('miss', { line: f.line }); } }
  }
  gap(m, o) { return segSeg(m.base(a0), m.tip(a1), o.base(b0), o.tip(b1), hit).d; }

  parry(s, at) {
    const { f } = this, strong = s < RULES.weakAt, ms = f.state === 'strike' ? Math.round((f.dur('strike') - f.t) * 1000) : 0, L = this.lines[f.line];
    this.counted = true; L.n++; L.ok++; L.ms += Math.max(0, ms); if (strong) L.strong++;
    this.emit('parry', { line: f.line, name: f.move.name, strong, more: f.queue.length > 0, ms: Math.max(0, ms), at: at.clone() }); f.parried(strong); this.adapt(true); this.next = Math.max(this.next, strong ? .25 : .05);
  }
  theirs(o, head) {
    const { f } = this; o.base(b0); o.tip(b1);
    let zone = null; p.copy(head); p.y -= .02; p.z += .07;
    if (segSeg(p, p, b0, b1, near).d < .13 + BLADE.r) zone = 'head';
    else { p.set(head.x, head.y - .3, head.z + .07); q.set(head.x, head.y - .75, head.z + .07); if (segSeg(p, q, b0, b1, near).d < .17 + BLADE.r) zone = 'body'; }
    if (!zone) return;
    f.landed = true; this.counted = true; this.lines[f.line].n++; this.score[1]++; this.adapt(false); this.emit('hurt', { line: f.line, name: f.move.name, zone, at: near.at.clone() }); this.checkWin();
  }
  mine() {
    const { me, f } = this; me.pose.base(a0).lerp(me.pose.tip(a1), RULES.edge); let z = null;
    for (const k of this.body.zones) if (segSeg(a0, a1, k.a, k.b, near).d < k.r + BLADE.r) { z = k; break; }
    if (!z) { this.inside = false; return; }
    if (this.inside || this.immune > 0) return; this.inside = true;
    const s = me.stroke, isThrust = s.along > .75, need = isThrust ? RULES.thrust : RULES.cut;
    if (s.path < need.path) return this.emit('weak', { why: isThrust ? 'Short thrust' : 'Too short, swing through', at: near.at.clone() });
    if (s.speed < need.speed) return this.emit('weak', { why: 'Too slow to count', at: near.at.clone() });
    this.immune = .8; this.score[0]++; const riposte = f.open;
    this.emit('score', { zone: z.name, thrust: isThrust, riposte, speed: s.speed, at: near.at.clone() });
    if (!f.attacking) { this.counted = true; f.hit(); } this.next = Math.max(this.next, .5); this.checkWin();
  }
  checkWin() { if (this.mode === 'duel' && Math.max(...this.score) >= RULES.duelTo) this.finish(); }
  finish() {
    this.done = true; const n = this.lines.reduce((s, l) => s + l.n, 0), ok = this.lines.reduce((s, l) => s + l.ok, 0), ms = this.lines.reduce((s, l) => s + l.ms, 0);
    this.result = { mode: this.mode, who: this.who.id, score: [...this.score], n, ok, strong: this.lines.reduce((s, l) => s + l.strong, 0), ms: ok ? Math.round(ms / ok) : null, best: this.best, speed: this.f.speed, lines: this.lines, short: this.short };
    this.emit('end', this.result);
  }
}
