// Packmap service worker: makes the app open instantly and survive bad signal.
// App files: network first, cached copy as fallback. Libraries and map tiles: cached copy first.
const SHELL = 'packmap-shell-v2';
const LIBS = 'packmap-libs-v1';
const TILES = 'packmap-tiles-v1';
const ART = 'packmap-animals-v2';   // the animal pictures are big and never change: bump this name if they are redrawn
const TILE_LIMIT = 1500;
const NET_WAIT_MS = 3500;   // on a weak signal, open from the cache after this long rather than waiting for the network

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(SHELL).then((c) => c.addAll(['./', 'style.css', 'app.js', 'config.js', 'manifest.webmanifest', 'map-style.json', 'sounds/howl.m4a', 'fonts/gaegu-400.woff2', 'fonts/gaegu-700.woff2', 'fonts/permanent-marker-400.woff2', 'fonts/rubik-scribble-400.woff2', 'fonts/special-elite-400.woff2'])).then(() => self.skipWaiting()));
});
// Drop caches from older versions of this file, so they do not use up the phone's storage.
self.addEventListener('activate', (e) => e.waitUntil(
  caches.keys()
    .then((names) => Promise.all(names.filter((n) => n.startsWith('packmap-') && ![SHELL, LIBS, TILES, ART].includes(n)).map((n) => caches.delete(n))))
    .then(() => self.clients.claim()),
));

// Trimming lists every cached tile, so do it now and then rather than after every new tile.
let tilePuts = 0;
async function trim(cache, limit) {
  const keys = await cache.keys();
  if (keys.length > limit) await Promise.all(keys.slice(0, keys.length - limit).map((k) => cache.delete(k)));
}

async function cacheFirst(e, cacheName, limit) {
  const cache = await caches.open(cacheName);
  const hit = await cache.match(e.request);
  if (hit) return hit;
  const res = await fetch(e.request);
  // Only cache readable responses: browsers count an unreadable (opaque) one as several megabytes of storage.
  if (res.ok) {
    e.waitUntil(cache.put(e.request, res.clone())
      .then(() => { if (limit && ++tilePuts % 50 === 0) return trim(cache, limit); })
      .catch(() => {}));
  }
  return res;
}

async function tellUpdated() {
  for (const c of await self.clients.matchAll({ type: 'window' })) c.postMessage({ type: 'updated' });
}

async function networkFirst(e) {
  const req = e.request;
  const cache = await caches.open(SHELL);
  // Skip the browser's own cache, or an update could take an hour to reach people.
  const net = fetch(req.url, { cache: 'no-cache' }).then((res) => {
    if (res.ok) e.waitUntil(cache.put(req, res.clone()).catch(() => {}));
    return res;
  });
  const slow = new Promise((r) => setTimeout(r, NET_WAIT_MS));
  try {
    const res = await Promise.race([net, slow]);
    if (res) return res;
  } catch { /* offline: use the cache below */ }
  const hit = await cache.match(req, { ignoreSearch: true });
  if (hit) {
    // Let a slow download finish, so the next visit is up to date, and tell the open app if it was a newer version.
    e.waitUntil(net.then((res) => {
      const was = hit.headers.get('etag'), now = res.headers.get('etag');
      if (res.ok && was && now && was !== now) return tellUpdated();
    }).catch(() => {}));
    return hit;
  }
  return net;                           // nothing cached: keep waiting for the network
}

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin === self.location.origin && url.pathname.startsWith('/animals/')) e.respondWith(cacheFirst(e, ART));
  else if (url.origin === self.location.origin) e.respondWith(networkFirst(e));
  else if (url.hostname === 'tile.openstreetmap.org' || url.hostname === 'tiles.openfreemap.org') e.respondWith(cacheFirst(e, TILES, TILE_LIMIT));
  else if (url.hostname === 'unpkg.com' || (url.hostname === 'www.gstatic.com' && url.pathname.startsWith('/firebasejs/'))) e.respondWith(cacheFirst(e, LIBS));
  // Everything else (the live Firebase connection) goes straight to the network.
});
