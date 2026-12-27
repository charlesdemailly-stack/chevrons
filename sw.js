/* Chevrons hors ligne : tout est gardé sur l'appareil. Une nouvelle version s'installe en arrière-plan et sert au lancement suivant. */
const VERSION = 'chevrons-87fc6892b1', FICHIERS = ["./", "manifest.webmanifest", "police.woff2", "icones/180.png", "icones/192.png", "icones/512.png"];
self.addEventListener('install', e => e.waitUntil(caches.open(VERSION).then(c => c.addAll(FICHIERS.map(f => new Request(f, { cache: 'reload' })))).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('chevrons-') && k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(caches.open(VERSION).then(async c => (await c.match(e.request.mode === 'navigate' ? './' : e.request, { ignoreSearch: true })) || fetch(e.request)));
});
