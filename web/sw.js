// Network first, so a new version shows at once; the saved copy is for reading without signal.
const C = 'mapa-2', F = ['./', 'index.html', 'style.css', 'app.js', 'data.js', 'lineas.js', 'mosaico.js', 'tierra.webp', 'tierra-hoy.webp', 'tierra-mundo.webp', 'tierra-mundo-hoy.webp', 'teselas.webp', 'franja.svg', 'franja-v.svg', 'fuente-500.woff2', 'fuente-800.woff2', 'manifest.webmanifest', 'icono-192.png'];
addEventListener('install', (e) => { skipWaiting(); e.waitUntil(caches.open(C).then((c) => c.addAll(F))); });
addEventListener('activate', (e) => e.waitUntil(caches.keys().then((k) => Promise.all(k.filter((n) => n !== C).map((n) => caches.delete(n)))).then(() => clients.claim())));
addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(fetch(e.request).then((r) => { if (r.ok) { const k = r.clone(); e.waitUntil(caches.open(C).then((c) => c.put(e.request, k))); } return r; }).catch(() => caches.match(e.request, { ignoreSearch: true })));
});
