// 온무빙 PWA — 최소 패스스루 서비스 워커
// 가격·규정이 자주 바뀌므로 어떤 응답도 캐시하지 않고 항상 네트워크에서 직접 받아온다.
self.addEventListener("install", () => {
  self.skipWaiting();
});

self.addEventListener("activate", (event) => {
  event.waitUntil(self.clients.claim());
});
