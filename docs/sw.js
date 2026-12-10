/* Hors ligne : tout est mis en cache à l'installation ; chaque nouvelle version publiée
   remplace l'ancienne dès que l'app est rouverte avec du réseau. */
const VERSION = "b7c4744a742b";
const FILES = ["./", "icons/icon-180.png", "icons/icon-192.png", "icons/icon-512.png", "index.html", "manifest.webmanifest", "runtime.js", "vendor/PREACT-LICENSE", "vendor/fonts.css", "vendor/fonts/Archivo-italic-100-900.woff2", "vendor/fonts/Archivo-normal-100-900.woff2", "vendor/fonts/IBMPlexMono-normal-400.woff2", "vendor/fonts/IBMPlexMono-normal-500.woff2", "vendor/preact.min.js"];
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
        const copy = r.clone();
        caches.open(CACHE).then((c) => c.put("./", copy));
        return r;
      }).catch(() => caches.match("./"))
    );
    return;
  }
  e.respondWith(caches.match(e.request).then((r) => r || fetch(e.request)));
});
