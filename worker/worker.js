// Serves one pinned commit of the `stories` branch at stories.ruddler.uk. To release, change PIN.
const PIN = '__COMMIT__', SRC = `https://raw.githubusercontent.com/ibex32/next-netlify-starter/${PIN}`;
const TYPES = { html: 'text/html; charset=utf-8', js: 'text/javascript; charset=utf-8', json: 'application/json; charset=utf-8', svg: 'image/svg+xml', mp3: 'audio/mpeg', webp: 'image/webp', jpg: 'image/jpeg', png: 'image/png', glb: 'model/gltf-binary' };
export default {
  async fetch(request) {
    if (request.method !== 'GET' && request.method !== 'HEAD') return new Response('Not allowed', { status: 405 });
    const url = new URL(request.url); let path = url.pathname;
    if (!/^\/[a-z0-9\-._\/]*$/i.test(path) || path.includes('..') || /^\/(worker|tools)\//.test(path)) return new Response('Not found', { status: 404 });
    const last = path.split('/').pop();
    if (last && !last.includes('.')) return Response.redirect(url.origin + path + '/', 301);
    if (path.endsWith('/')) path += 'index.html';
    const type = TYPES[path.split('.').pop().toLowerCase()];
    if (!type) return new Response('Not found', { status: 404 });
    const r = await fetch(SRC + path, { cf: { cacheEverything: true, cacheTtlByStatus: { '200-299': 31536000, '400-599': 5 } } });
    if (!r.ok) return new Response('Not found', { status: r.status === 404 ? 404 : 502 });
    return new Response(request.method === 'HEAD' ? null : r.body, { headers: { 'content-type': type, 'cache-control': /html|json/.test(type) ? 'no-cache' : 'public, max-age=86400', 'x-content-type-options': 'nosniff', 'referrer-policy': 'no-referrer', 'permissions-policy': 'xr-spatial-tracking=(self), accelerometer=(self), gyroscope=(self), magnetometer=(self), camera=(), microphone=(), geolocation=()' } });
  }
};
