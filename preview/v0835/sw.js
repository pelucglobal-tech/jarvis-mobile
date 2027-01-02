"use strict";
const CACHE_NAME = "regi-mobile-v0.8.101";
const CACHE_PREFIX = "regi-mobile-";
const CORE = [
  "./",
  "./index.html",
  "./index.html?source=pwa",
  "./peluc-emblem.webp.b64",
  "./regi-production-pipeline.js",
  "./regi-backup-transaction.js",
  "./regi-operations-status.js",
  "./regi-org-catalog-v1.json",
  "./regi-cloud-import.js",
  "./regi-brain.js",
  "./regi-talk.js",
  "./regi-browser-command.js",
  "./regi-research-request.js",
  "./icon-192.png",
  "./icon-512.png",
  "./regi-hq-directory.js",
  "./regi-hq-loader.js",
  "./regi-hq-tower-v2.webp",
  "./regi-hq-static-tower.webp",
  "./regi-hq-static-campus.webp",
  "./vendor/three-regi-0.187.0.js",
  "./regi-subtask-review.js",
  "./regi-task-queue.js",
  "./regi-task-planner.js",
  "./regi-job-engine.js",
  "./regi-job-task-bridge.js",
  "./regi-job-task-ui.js",
  "./regi-org-catalog.js",
  "./regi-cloud-jobs-client.js",
  "./regi-cloud-jobs-ui.js",
  "./regi-voice-conversation.js",
  "./manifest.webmanifest",
  "./icon.svg",
  "./regi-cloud-sync-snapshot.js",
  "./regi-cloud-sync-client.js",
  "./regi-cloud-sync-workflow.js",
  "./regi-cloud-sync-preview.js",
  "./regi-cloud-sync-ui.js",
  "./regi-agent-team-client.js",
  "./regi-department-command-center.js",
  "./regi-local-department-round.js",
  "./regi-department-registry-v1.json",
  "./regi-tower-3d.js"
];
const CORE_URLS = new Set(CORE.map(path => new URL(path, self.registration.scope).href));

self.addEventListener("install", event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => cache.addAll(CORE.map(path => new Request(new URL(path, self.registration.scope), {
        credentials: "omit", redirect: "error", cache: "reload"
      }))))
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
  // Only install-time public static resources are eligible for offline fallback.
  // Never persist arbitrary same-origin GETs, query strings, authenticated or
  // partial responses, or overwrite the public precache at runtime.
  if (request.method !== "GET" || !CORE_URLS.has(request.url)
      || request.headers.has("authorization") || request.headers.has("range")) return;
  event.respondWith(
    fetch(request).catch(async () => {
      const cache = await caches.open(CACHE_NAME);
      const cached = await cache.match(request);
      if (cached) return cached;
      if (request.mode === "navigate") return cache.match("./index.html");
      throw new Error("REGI offline resource unavailable");
    })
  );
});
