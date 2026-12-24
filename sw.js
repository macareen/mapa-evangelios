// Network first, so a new version shows at once; the saved copy is for reading without signal.
const C = 'mapa-2', F = ['./', 'index.html', 'style.css', 'app.js', 'data.js', 'lineas.js', 'mosaico.js', 'tierra.webp', 'tierra-hoy.webp', 'tierra-mundo.webp', 'tierra-mundo-hoy.webp', 'teselas.webp', 'franja.svg', 'franja-v.svg', 'fuente-500.woff2', 'fuente-800.woff2', 'manifest.webmanifest', 'icono-mapa-192.png'];
addEventListener('install', (e) => { skipWaiting(); e.waitUntil(caches.open(C).then((c) => c.addAll(F.map((f) => new Request(f, { cache: 'reload' }))))); });
addEventListener('activate', (e) => e.waitUntil(caches.keys().then((k) => Promise.all(k.filter((n) => n !== C).map((n) => caches.delete(n)))).then(() => clients.claim())));
// 'no-cache' asks the server each time, so files from two versions never mix. If the signal is too weak to answer
// in three seconds, the saved copy opens. From then on, for a short while, everything comes from the saved copy at
// once: otherwise each group of files would wait again, and the page could mix saved files with new ones.
let sinSenal = 0;
addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  const copia = () => caches.match(e.request, { ignoreSearch: true });
  const red = fetch(e.request, { cache: 'no-cache' }).then((r) => { if (r.ok) { const k = r.clone(); e.waitUntil(caches.open(C).then((c) => c.put(e.request, k))); } return r; });
  e.waitUntil(red.catch(() => {}));
  const espera = !navigator.onLine || Date.now() < sinSenal ? 0 : 3000;
  const guardada = () => { sinSenal = Date.now() + 15000; return copia().then((c) => c || red); };
  e.respondWith(Promise.race([red, new Promise((r) => setTimeout(r, espera))]).then((r) => r || guardada(), guardada));
});
