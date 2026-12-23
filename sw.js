/* AIDODO PRO (pro.aidodo.kr) — 홈 화면 앱(PWA) 서비스 워커
   화면(shell)은 캐시에서 먼저 열고, 페이지 이동은 네트워크를 먼저 시도합니다. */
const CACHE = 'aidodo-pro-v48-20261223clean';
const SHELL = [
  '/',
  '/index.html',
  '/assets/site.css?v=20261221sales',
  '/assets/p6-cases.css?v=20261222p6',
  '/assets/i18n.js?v=20261223clean',
  '/cases/',
  '/cases/index.html',
  '/ax-free-diagnosis/',
  '/ax-free-diagnosis/index.html',
  '/assets/ax-free.css?v=20261222b3',
  '/assets/p6s-1.css?v=20261222p6',
  '/assets/p6s-2.css?v=20261222p6',
  '/assets/p6s-3.css?v=20261222p6',
  '/assets/p6s-4.css?v=20261222p6',
  '/assets/p6s-5.css?v=20261222p6',
  '/assets/p6s-6.css?v=20261222p6',
  '/assets/pro-clean.css?v=20261223clean',
  '/assets/p6j-1.js?v=20261222p6',
  '/assets/p6j-2.js?v=20261222p6',
  '/assets/p6j-3.js?v=20261222p6',
  '/assets/p6j-4.js?v=20261222p6',
  '/assets/p6j-5.js?v=20261222p6',
  '/assets/p6j-6.js?v=20261222p6',
  '/assets/p6j-7.js?v=20261222p6',
  '/assets/p6j-8.js?v=20261222p6',
  '/assets/p6j-9.js?v=20261222p6',
  '/assets/p6j-10.js?v=20261222p6',
  '/assets/p6j-11.js?v=20261222p6',
  '/assets/p6j-12.js?v=20261222p6',
  '/assets/p6j-13.js?v=20261222p6',
  '/assets/aidodo-brand.js?v=20261221b',
  '/assets/aidodo-logo-mark.png',
  '/assets/aidodo-logo-full.png',
  '/manifest.webmanifest',
  '/assets/icons/icon-192.png',
  '/assets/icons/icon-512.png'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE).then((cache) =>
      Promise.all(SHELL.map((url) =>
        cache.add(new Request(url, { cache: 'reload' })).catch(() => null)
      ))
    ).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;

  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  // 페이지 이동: 네트워크 우선, 오프라인이면 저장된 첫 화면
  if (req.mode === 'navigate') {
    event.respondWith(
      fetch(req).then((res) => {
        const copy = res.clone();
        caches.open(CACHE).then((c) => c.put('/index.html', copy)).catch(() => {});
        return res;
      }).catch(() => caches.match('/index.html'))
    );
    return;
  }

  // 정적 자원: 캐시 우선
  event.respondWith(
    caches.match(req).then((hit) => hit || fetch(req).then((res) => {
      if (res && res.status === 200) {
        const copy = res.clone();
        caches.open(CACHE).then((c) => c.put(req, copy)).catch(() => {});
      }
      return res;
    }).catch(() => hit))
  );
});
