// One duel. Feed it the player's head and hand every frame; it returns what happened. No graphics, no browser.
import { Pose, v3, segSeg, clamp } from './geom.js';
import { BLADE, RULES, SPEED, TIME } from './tuning.js';
import { LINES, guard } from './lines.js';
import { Fighter } from './fighter.js';
import { Body } from './body.js';
import { Watch, counts } from './coach.js';
import { Roam } from './roam.js';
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
  constructor({ mode = 'drill', opp = 'falk', history = null, rand = Math.random, roam = false, at = null, plan = null, to = RULES.duelTo } = {}) {
    this.mode = mode; this.rand = rand; this.who = typeof opp === 'string' ? OPPONENTS[opp] : opp; this.can = [...new Set(this.who.moves.map(m => m.line))].sort(); this.f = new Fighter(rand, this.who); this.body = new Body();
    this.skill = this.who.skill; this.f.varied = mode !== 'learn'; if (mode === 'learn') { this.f.loose = 0; this.f.slow = SPEED.learnCut; this.f.speed = SPEED.learn; } this.blow = 0; this.combo = null;
    this.eye = new Watch(this.can); this.plan = mode === 'coach' ? plan : null; this.run = 0; this.bestRun = 0; this.owed = false; this.baited = false; if (this.plan) this.f.speed = this.skill.speed * .75;
    this.lessons = [...this.can.map(l => [l]), ...this.who.combos.map(c => c.lines)]; this.lesson = 0;      // learn: each line once, then each combination
    this.frame = new Roam(this.who, rand, at, roam && mode !== 'learn'); this.input = { head: v3(), pose: new Pose() }; this.slack = 0;
    this.me = { pose: new Pose(), want: new Pose(), on: true, live: true, lag: false, short: 0, stroke: new Stroke(), seen: false };
    this.lines = LINES.map(() => ({ n: 0, ok: 0, strong: 0, ms: 0, perfect: 0 })); this.history = history;
    this.score = [0, 0]; this.to = to; this.rounds = []; this.jolt = 0; this.over = 0; this.poke = 0; this.thrown = 0; this.streak = 0; this.best = this.f.speed; this.t = 0; this.next = 1.8; this.touch = 0; this.immune = 0; this.inside = false;
    this.done = false; this.events = []; this.ghost = null; this.threatT = 0; this.short = 0; this.through = 0;
  }
  emit(type, o = {}) { this.events.push({ type, ...o }); }

  pick() {                                        // the lines you miss come up more often
    const w = this.lines.map((l, i) => { const h = this.history?.[i] ?? { n: 0, ok: 0 }, n = l.n * 2 + h.n, ok = l.ok * 2 + h.ok; return !this.can.includes(i) ? 0 : this.who.moves.reduce((s, m) => s + (m.line === i ? m.w ?? 1 : 0), 0) * (.3 + (n - ok + 1) / (n + 2)); });
    let r = this.rand() * w.reduce((x, y) => x + y); for (let i = 0; i < w.length; i++) if (w[i] && (r -= w[i]) <= 0) return i; return this.can[0];
  }
  adapt(ok) {
    if (this.mode === 'learn' || this.mode === 'coach') return;
    if (ok) { if (++this.streak % SPEED.streak === 0) this.f.speed *= SPEED.up; } else { this.streak = 0; this.f.speed *= SPEED.down; }
    this.f.speed = clamp(this.f.speed, this.who.low, this.who.top); this.best = Math.max(this.best, this.f.speed);
  }

  // input is the player's head and hand in the room. Everything inside, and me, f, body and ghost, is seen from this.frame; events are in the room.
  step(dt, room) {
    this.events.length = 0; if (this.done) return this.events;
    const F = this.frame, input = this.input;
    if (F.step(dt, room.head, this.f, this.f.drift)) {                            // whatever is standing in the room stays there
      const s = this.me.stroke; F.keep(this.me.pose.hilt); F.keepDir(this.me.pose.dir); if (!s.fresh) { F.keep(s.last); F.keep(s.start); F.keepDir(s.heading); }
      for (const k of ['L', 'R']) { const ft = this.body.feet[k]; if (this.body.first) break; F.keep(ft.p); F.keep(ft.from); ft.yaw += F.was.yaw - F.yaw; if (ft.yaw0 !== undefined) ft.yaw0 += F.was.yaw - F.yaw; }
    }
    F.into(room.head, input.head); F.poseInto(room.pose, input.pose);
    this.play(dt, input); this.eye.step(dt, this, input); if (this.plan) this.teach(); for (const e of this.events) if (e.at) F.out(e.at); return this.events;
  }
  // The coach's drill: starts slow, speeds up each time you get the weak spot right, and ends at five in a row at his full speed.
  teach() {
    const P = this.plan, S = this.skill.speed, f = this.f; if (this.done) return;
    for (const e of [...this.events]) {
      const r = counts(P, e, this); if (e.type === 'tell' && !e.link) { this.owed = false; } if (e.type === 'parry' && e.strong && !e.more) this.owed = true; if (e.type === 'score') this.owed = false;
      if (r === null) continue; if (r) { if (f.speed >= S * .98) this.run++; f.speed = Math.min(S, f.speed * 1.06); } else { this.run = 0; f.speed = Math.max(S * .6, f.speed * .93); }
      this.bestRun = Math.max(this.bestRun, this.run); this.emit('step', { ok: r, run: this.run }); if (this.run >= 5) { this.fixed = true; return this.finish(); }
    }
  }
  play(dt, input) {
    const { f, me } = this; this.t += dt; this.immune -= dt; this.touch -= dt; this.through -= dt;
    if (this.over > 0) { f.step(dt, input.head); this.body.update(f, dt); f.pose.copy(f.want); this.me.pose.copy(input.pose); this.ghost = null; if ((this.over -= dt) <= 0) { if (Math.max(...this.score) >= this.to) this.finish(); else this.nextRound(); } return this.events; }
    this.direct(dt, input);
    // both blades stick for a moment when they meet
    const before = f.state; f.step(this.jolt > 0 ? dt * .12 : dt, input.head); this.jolt -= dt; this.watch(before); this.body.update(f, dt); this.reach(input, dt); this.sweep(input, dt);
    f.pose.copy(this.oppNow); this.body.update(f, 0);
    return this.events;
  }

  // Straight back into it: a fresh fighter on his mark, no menu.
  nextRound() {
    const pace = this.f.speed; this.f = new Fighter(this.rand, this.who); this.f.varied = true; this.f.speed = pace; this.body = new Body(); this.blow = 0; this.counted = true; this.combo = null; this.killer = null;
    this.next = RULES.breath; this.touch = 0; this.immune = 0; this.through = 0; this.poke = 0; this.threatT = 0; this.judged = false; this.inside = false; this.jolt = 0; this.began = this.t; const m = this.me; m.on = true; m.live = true; m.lag = false; m.short = 0; m.seen = false; m.stroke.fresh = true; this.oppNow?.copy(this.f.pose);
    this.emit('round', { score: [...this.score] });
  }
  watch(before) {                                 // a new blow has begun, or one has been launched
    const { f } = this;
    if (f.blow !== this.blow) { if (this.blow && !this.counted) this.emit('miss', { line: this.was }); this.blow = f.blow; this.thrown++; this.counted = false; this.emit('tell', { line: f.line, answer: f.answered?.name, again: f.scale === TIME.press, name: f.move.name, link: f.scale !== 1, combo: this.combo?.name }); }
    if (f.state === 'strike' && before !== 'strike') this.emit('lunge', { at: f.root.clone(), line: f.line }); this.was = f.line; f.answered = null;
  }
  // Self-preservation. Whatever he is doing, he sees a cut start, takes a moment to react, and judges each cut once. Good feints beat this.
  guardSelf(dt, input) {
    const { f, me } = this, S = this.skill, C = this.who.counters; if (this.mode === 'learn') return false;
    const reach = Math.hypot(input.head.x - f.root.x, input.head.z - f.root.z);
    // he won't stand at the end of your point, and he backs off while your blade is coming at him
    const aimed = me.on && f.state === 'ready' && me.pose.tip(p).distanceTo(q.copy(f.eyes).setY(p.y < f.eyes.y - .3 ? f.eyes.y - .35 : f.eyes.y)) < .62; this.poke = aimed ? this.poke + dt : 0;
    f.wary += ((f.state === 'ready' && (aimed || me.stroke.speed > 3.5) && reach < 2 ? .4 : 0) - f.wary) * Math.min(1, dt * 7);
    if (this.poke > .25 + S.react && f.state === 'ready') { this.poke = 0; if (this.rand() < S.sense) { this.cover(input, this.rand() < S.counter ? C.parry : null); return true; } }
    if (me.stroke.speed < 1.5) { this.judged = false; this.threatT = 0; }
    if (this.judged || f.helpless || f.turning || f.state === 'slip' || f.state === 'parry' || f.state === 'feint') return false;
    if (!(this.threatT > 0 || this.threatened(input))) return false;
    if ((this.threatT += dt) < S.react * (f.state === 'ready' ? .55 : .8)) return false;
    this.judged = true; this.threatT = 0; const busy = f.state === 'tell'; if (busy && this.mode !== 'duel') return false;
    if (busy ? this.rand() > S.sense : this.rand() > S.defend) { if (!busy) this.next = Math.max(this.next, .4); return false; }
    if (busy) { this.counted = true; this.combo = null; f.queue = []; this.emit('abort'); }
    if (f.state !== 'open' && reach > 1.3 && this.rand() < S.counter * C.slips) { this.combo = null; f.slip(C.slip); }
    else this.cover(input, this.rand() < S.counter ? C.parry : null);
    return true;
  }
  cover(input, answer) { this.combo = null; this.fooled = false; this.cutPath = 0; this.f.spin = 0; this.f.turning = false; this.f.parry(this.readCut(input), answer); }
  // Decide what the opponent does next.
  direct(dt, input) {
    const { f, me } = this;
    if (this.guardSelf(dt, input)) return;
    if (f.state === 'parry') {                    // he keeps his blade across yours, until you change direction and he fails to read it
      if (me.stroke.path < this.cutPath - .05 && !f.met) this.fooled ||= this.rand() > this.skill.defend * .6; this.cutPath = me.stroke.path; f.threat = this.fooled || f.met ? null : input.pose;
    }
    if (f.state === 'ready') {
      this.next -= dt; const R = this.frame.on ? this.who.roam : null; f.back = R && this.next > .35 ? R.out : 0;      // hangs back, then comes into range to attack
      const near = !R || Math.hypot(input.head.x - f.root.x, input.head.z - f.root.z) < this.who.dist + .22; if (this.next <= 0 && (near || (this.slack += dt) > 1.5)) {
        this.slack = 0;
        if (this.mode === 'learn' ? this.lesson >= this.lessons.length : (this.mode === 'drill' || this.mode === 'coach') && this.thrown >= (this.plan ? RULES.coach : RULES.drill)) return this.finish();
        const P = this.plan, S = this.skill, line = P?.kind === 'line' && this.rand() < .65 ? P.line : this.pick(), long = this.who.combos.filter(c => c.lines.length <= S.longest);
        if (this.mode === 'learn') { const l = this.lessons[this.lesson++]; this.combo = this.who.combos.find(c => c.lines === l) ?? null; f.attack(l[0], l.slice(1)); }
        else if (this.combo = null, this.baited = false, this.rand() < (P ? P.kind === 'feint' ? .65 : 0 : S.feint)) { const o = this.can.filter(i => i !== line); this.baited = true; f.feint(o[this.rand() * o.length | 0], line); }
        else if (this.rand() < (P ? P.kind === 'combo' ? 1 : 0 : S.combo) && long.length) { this.combo = long[this.rand() * long.length | 0]; f.attack(this.combo.lines[0], this.combo.lines.slice(1)); }
        else f.attack(line);
        const [lo, hi] = TIME.gap; this.next = (lo + this.rand() * (hi - lo)) * this.skill.rest / f.speed;
      }
    }
    this.ghost = (this.mode === 'learn' || (this.plan?.kind === 'line' && f.line === this.plan.line && f.speed < this.skill.speed * .84)) && ['tell', 'strike'].includes(f.state) ? guard(f.line, input.head, this.ghost ?? new Pose()) : null;
  }
  threatened(input) {
    const s = this.me.stroke; if (!this.me.on || s.speed < 2.2 || s.path < .12 || (this.f.state === 'tell' && s.heading.z > -.25 && Math.hypot(this.me.want.hilt.x - input.head.x, this.me.want.hilt.z - input.head.z) < .48)) return false;        // he won't drop an attack just because you moved to a guard
  this.me.pose.tip(p); return p.distanceTo(this.f.eyes) < 1.95;
  }
  readCut() {                                     // which way is it coming in, from the player's side
    const s = this.me.stroke; this.me.pose.tip(p).sub(this.f.eyes);
    if (s.along > .75) return 5; if (p.y < -.8) return s.heading.x < 0 ? 6 : 7;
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
      if (me.on && this.through <= 0) {
        const d = this.gap(me.pose, o), angle = Math.acos(Math.abs(clamp(me.pose.dir.dot(o.dir), -1, 1)));
        if (d < R && d <= prev && angle > RULES.slip) {
          if (!held) me.pose.copy(good); held = true; me.lag = true; me.live = false;
          if (f.attacking && !f.landed) { this.parry(hit.s, hit.at, dt * (1 - i / n)); stopped = true; }
          else {
            if (f.state === 'tell') stopped = true;                                      // he cannot wind up through your blade either
            if (this.touch <= 0) { this.emit('clash', { at: hit.at.clone(), power: clamp(me.stroke.speed / 8, .2, 1), blocked: f.state === 'parry' });
            if (f.state === 'parry') { this.emit('blocked', { answer: f.answer?.name }); f.met = f.t; } }
          }
          if (this.through <= 0) this.touch = .12;
        }
        prev = this.gap(me.pose, o);
      }
      if (f.attacking && !f.landed && !(f.state === 'strike' && f.t < f.dur('strike') * .3)) this.theirs(o, input.head);
      if (me.live && !held) this.mine();
    }
    if (me.lag && me.on && me.pose.tip(p).distanceTo(me.want.tip(q)) > RULES.overpush && held) {
      if (f.state !== 'parry' && f.state !== 'ready') { this.through = .14; me.lag = true; }              // you are leaving a block, not forcing one: slide free
      else {
      me.on = false; me.live = false; me.short = RULES.shortFor; this.short++; this.emit('short', { at: hit.at.clone() }); }
    }
    // an attack that finished without touching anyone
    if (f.state === 'recover' && !this.counted) { this.counted = true; if (!f.landed) { this.emit('miss', { line: f.line }); } }
  }
  gap(m, o) { return segSeg(m.base(a0), m.tip(a1), o.base(b0), o.tip(b1), hit).d; }

  parry(s, at) {
    const { f, me } = this, strong = s < RULES.weakAt, ms = f.state === 'strike' ? Math.round((f.dur('strike') - f.t) * 1000) : 0, L = this.lines[f.line];
    const P = RULES.perfect, st = me.stroke, perfect = strong && f.state === 'strike' && ms <= P.ms && st.speed >= P.speed && st.path >= P.path && st.heading.dot(q.subVectors(f.eyes, me.pose.tip(p)).normalize()) > .1;
    if (perfect) { L.perfect++; this.through = .4; this.touch = 0; this.immune = 0; me.lag = false; me.live = true; }          // your cut carries on through his
    const broke = strong && this.combo && !f.queue.length ? this.combo.name : null; this.counted = true; L.n++; L.ok++; L.ms += Math.max(0, ms); if (strong) L.strong++;
    this.emit('parry', { line: f.line, name: f.move.name, strong, perfect, broke, more: !perfect && f.queue.length > 0, ms: Math.max(0, ms), at: at.clone() }); this.jolt = strong ? RULES.jolt : RULES.jolt * .4; f.again = this.mode === 'duel' && !f.queue.length && this.rand() < this.skill.press ? 1 + this.pick() : 0; f.parried(strong, perfect); this.adapt(true); this.next = Math.max(this.next, strong ? .25 : .05);
  }
  theirs(o, head) {
    const { f } = this; o.base(b0); o.tip(b1);
    const tall = head.y / 1.65; let zone = null; p.copy(head); p.y -= .02; p.z += .07;
    if (segSeg(p, p, b0, b1, near).d < .13 + BLADE.r) zone = 'head';
    else { p.set(head.x, head.y - .3 * tall, head.z + .07); q.set(head.x, head.y - .75 * tall, head.z + .07); if (segSeg(p, q, b0, b1, near).d < .17 + BLADE.r) zone = 'body'; else { p.set(head.x, head.y - .75 * tall, head.z + .07); q.set(head.x, head.y - 1.25 * tall, head.z + .07); if (segSeg(p, q, b0, b1, near).d < .13 + BLADE.r) zone = 'leg'; } }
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
    if (!isThrust && this.through <= 0 && s.heading.z > -RULES.aim && Math.hypot(me.want.hilt.x - this.input.head.x, me.want.hilt.z - this.input.head.z) < RULES.arm) return this.emit('weak', { why: 'Only a brush, reach into the cut', at: near.at.clone() });      // sweeping between guards does not count
    this.immune = .8; this.score[0]++; const riposte = f.open;
    this.emit('score', { zone: z.name, thrust: isThrust, riposte, speed: s.speed, at: near.at.clone() });
    if (!f.attacking) { this.counted = true; f.hit(); } this.next = Math.max(this.next, .5); this.checkWin();
  }
  checkWin() { if (this.mode === 'duel' && !(this.over > 0) && this.score[0] + this.score[1] > this.rounds.length && this.to < 1e6) { const won = this.score[0] > this.rounds.filter(r => r.won).length; this.rounds.push({ won, line: this.f.line, name: this.f.move.name, secs: this.t - (this.began ?? 0) }); this.over = RULES.dying; this.killer = won ? null : { line: this.f.line, name: this.f.move.name }; if (won) this.f.die(); else { this.f.queue = []; } this.emit(won ? 'kill' : 'dead', { line: this.f.line, name: this.f.move.name, score: [...this.score] }); } }
  finish() {
    this.done = true; const n = this.lines.reduce((s, l) => s + l.n, 0), ok = this.lines.reduce((s, l) => s + l.ok, 0), ms = this.lines.reduce((s, l) => s + l.ms, 0);
    this.result = { mode: this.mode, who: this.who.id, perfect: this.lines.reduce((o, l) => o + l.perfect, 0), score: [...this.score], n, ok, strong: this.lines.reduce((s, l) => s + l.strong, 0), ms: ok ? Math.round(ms / ok) : null, best: this.best, speed: this.f.speed, lines: this.lines, short: this.short, time: this.t, rounds: this.rounds, seen: this.eye.sum(), plan: this.plan, fixed: !!this.fixed, bestRun: this.bestRun };
    this.emit('end', this.result);
  }
}
