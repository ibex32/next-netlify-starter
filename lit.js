// The top layer: a room whose light was worked out beforehand by forge/light.py. No shadows are drawn while you look, and the flames still move.
//   const L = await openLit(THREE, kit, world, props, 'lit/house/'); scene.add(L.group); L.probe(renderer, scene); each frame: L.step(seconds)
export async function openLit(T, kit, w, props, base) {
  const I = await fetch(kit.url(base + 'lit.json')).then(r => { if (!r.ok) throw new Error(base + ': ' + r.status); return r.json(); }), G = new T.Group(), pic = n => { const t = new T.TextureLoader().load(kit.url(base + n + '.webp')); t.flipY = false; t.generateMipmaps = false; t.minFilter = T.LinearFilter; return t; };
  const lit = { lmV: { value: pic('v') }, lmF: { value: pic('fire') }, lmC: { value: pic('candle') }, lmS: { value: pic('still') }, lmK: { value: new T.Vector3(1, 1, 1) }, lmP: { value: .2 } }, geo = await kit.glb(base + 'scene.glb');
  for (const [k, g] of Object.entries(geo)) { const [id, m, pale = 1] = I.skins[k], A = id ? { ...props[id], id } : { kind: 'structure' }, x = new T.Mesh(g, w.skin(A, m, lit)); x.castShadow = x.receiveShadow = false; x.material.color.setScalar(pale); x.userData.matter = id ? props[id].matter : m.split('/')[0]; G.add(x); }
  /** each flame breathes on its own, and its bounced light with it. n: which of the world's point lights they are */
  const S = I.scale, flick = (t, i) => 1 + (i ? .045 * Math.sin(t * 7.3 + i * 5) * Math.sin(t * 2.1 + i) + .02 * Math.sin(t * 19 + i * 3) : .10 * Math.sin(t * 9.1) * Math.sin(t * 3.7) + .06 * Math.sin(t * 5.3 + 1) + .03 * Math.sin(t * 17));
  const step = (t, lamps) => { const f = flick(t, 0), c = I.lamps.length > 1 ? (flick(t, 1) + flick(t, 2)) / 2 : 1; lit.lmK.value.set(S.fire * f, S.candle * c, S.still); lamps.forEach((l, i) => { const L = I.lamps[i]; if (!L) { l.intensity = 0; return; } l.position.set(...L.p); l.distance = 0; l.decay = 2; l.color.setRGB(...L.c); l.intensity = flick(t, i); }); };
  /** what shiny things see: the room itself, taken once from the middle of it */
  const probe = (renderer, scene, at = [0, 1.25, 0]) => { const rt = new T.WebGLCubeRenderTarget(128, { type: T.HalfFloatType }), c = new T.CubeCamera(.05, 30, rt); c.position.set(...at); const was = scene.environment; scene.environment = null; lit.lmP.value = 1e4; c.update(renderer, scene); const pm = new T.PMREMGenerator(renderer), e = pm.fromCubemap(rt.texture); scene.environment = was; pm.dispose(); rt.dispose(); lit.lmP.value = I.mean || .25; return e.texture; };
  return { group: G, info: I, step, probe, lit };
}
