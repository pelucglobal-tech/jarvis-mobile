"use strict";
const CACHE_NAME = "regi-mobile-v0.8.52";
const CACHE_PREFIX = "regi-mobile-";
const CORE = [
  "./",
  "./index.html",
  "./manifest.webmanifest",
  "./icon.svg",
  "./regi-cloud-sync-snapshot.js",
  "./regi-cloud-sync-client.js",
  "./regi-cloud-sync-workflow.js",
  "./regi-cloud-sync-preview.js",
  "./regi-cloud-sync-ui.js",
  "./regi-agent-team-client.js",
  "./regi-department-command-center.js",
  "./regi-tower-3d.js"
];

self.addEventListener("install", event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => cache.addAll(CORE))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys
        .filter(key => key.startsWith(CACHE_PREFIX) && key !== CACHE_NAME)
        .map(key => caches.delete(key))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", event => {
  const request = event.request;
  if (request.method !== "GET" || new URL(request.url).origin !== self.location.origin) return;
  event.respondWith(
    fetch(request).then(response => {
      if (response.ok) {
        const copy = response.clone();
        event.waitUntil(caches.open(CACHE_NAME).then(cache => cache.put(request, copy)));
      }
      return response;
    }).catch(async () => {
      const cached = await caches.match(request);
      if (cached) return cached;
      if (request.mode === "navigate") return caches.match("./index.html");
      throw new Error("REGI offline resource unavailable");
    })
  );
});
