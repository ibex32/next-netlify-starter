// How much someone is moving their head, and whether the world has noticed. Feed it the head's quaternion every frame.
// Ordinary looking about is free. Quick movement fills `alarm` from 0 to 1; keeping still empties it.
export function stillness({ free = 1.5, fill = .85, calm = .22, notice = .55 } = {}) {
  let last = null; const s = { speed: 0, alarm: 0, noticed: false,
    step(q, dt, listening = true) { if (dt <= 0) return s; if (last) { const d = Math.min(1, Math.abs(q.x * last[0] + q.y * last[1] + q.z * last[2] + q.w * last[3])); s.speed = 2 * Math.acos(d) / dt; } last = [q.x, q.y, q.z, q.w]; const was = s.noticed; s.alarm = Math.max(0, Math.min(1, s.alarm + (listening && s.speed > free ? Math.min(s.speed - free, 3) * fill * dt : 0) - calm * dt)); s.noticed = s.alarm > notice; s.justNoticed = s.noticed && !was; return s; } };
  return s;
}
