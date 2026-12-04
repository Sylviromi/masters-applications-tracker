// One-time kill switch: removes this service worker and its caches entirely.
// The cache-first v1/v2 workers were stuck serving stale builds forever, so
// offline support isn't worth the staleness risk for a deadline tracker.
self.addEventListener("install", () => self.skipWaiting());

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.map((k) => caches.delete(k))))
      .then(() => self.registration.unregister())
      .then(() => self.clients.matchAll())
      .then((clients) => clients.forEach((c) => c.navigate(c.url)))
  );
});
