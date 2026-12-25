/* Hors ligne : tout est mis en cache à l'installation ; chaque nouvelle version publiée
   remplace l'ancienne dès que l'app est rouverte avec du réseau. */
const VERSION = "__VERSION__";
const FILES = __FILES__;
const CACHE = "pushpull-" + VERSION;

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET") return;
  const url = new URL(e.request.url);
  if (url.origin !== location.origin) return;
  if (e.request.mode === "navigate") {
    e.respondWith(
      fetch(e.request).then((r) => {
        // Seule la page de l'app remplace la copie hors ligne, jamais une autre page du site.
        const root = new URL("./", self.registration.scope).pathname;
        if (r.ok && (url.pathname === root || url.pathname === root + "index.html")) {
          const copy = r.clone();
          caches.open(CACHE).then((c) => c.put("./", copy));
        }
        return r;
      }).catch(() => caches.match("./"))
    );
    return;
  }
  e.respondWith(caches.match(e.request).then((r) => r || fetch(e.request)));
});
