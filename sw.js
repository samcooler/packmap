// Packmap service worker: makes the app open instantly and survive bad signal.
// App files: network first, cached copy as fallback. Libraries and map tiles: cached copy first.
const SHELL = 'packmap-shell-v1';
const LIBS = 'packmap-libs-v1';
const TILES = 'packmap-tiles-v1';
const TILE_LIMIT = 1500;

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(SHELL).then((c) => c.addAll(['./', 'style.css', 'app.js', 'config.js', 'manifest.webmanifest', 'map-style.json', 'sounds/howl.m4a'])).then(() => self.skipWaiting()));
});
self.addEventListener('activate', (e) => e.waitUntil(self.clients.claim()));

async function cacheFirst(cacheName, req, limit) {
  const cache = await caches.open(cacheName);
  const hit = await cache.match(req);
  if (hit) return hit;
  const res = await fetch(req);
  if (res.ok || res.type === 'opaque') {
    cache.put(req, res.clone());
    if (limit) cache.keys().then((keys) => { if (keys.length > limit) keys.slice(0, keys.length - limit).forEach((k) => cache.delete(k)); });
  }
  return res;
}

async function networkFirst(req) {
  const cache = await caches.open(SHELL);
  try {
    // Skip the browser's own cache, or an update could take an hour to reach people.
    const res = await fetch(req.url, { cache: 'no-cache' });
    if (res.ok) cache.put(req, res.clone());
    return res;
  } catch (err) {
    const hit = await cache.match(req, { ignoreSearch: true });
    if (hit) return hit;
    throw err;
  }
}

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin === self.location.origin) e.respondWith(networkFirst(req));
  else if (url.hostname === 'tile.openstreetmap.org' || url.hostname === 'tiles.openfreemap.org') e.respondWith(cacheFirst(TILES, req, TILE_LIMIT));
  else if (url.hostname === 'unpkg.com' || (url.hostname === 'www.gstatic.com' && url.pathname.startsWith('/firebasejs/'))) e.respondWith(cacheFirst(LIBS, req));
  // Everything else (the live Firebase connection) goes straight to the network.
});
