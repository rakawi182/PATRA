/* PATRA — service worker
   Prefix cache unik: 'patra-'. Service worker ini HANYA membuat, membaca, dan menghapus
   cache berawalan PATRA_PREFIX, jadi tidak menyentuh cache aplikasi lain
   (Pawitra, COP30, dst.) yang berada di domain github.io yang sama.

   Cara rilis:
   - Hanya index.html yang berubah  -> cukup unggah; versi baru diambil diam-diam di latar
     belakang saat aplikasi dibuka (permintaan bersyarat ETag, murah bila tidak berubah)
     dan dipakai pada pembukaan berikutnya.
   - Menambah/mengganti berkas lain, atau ingin muncul tulisan "New version ready":
     naikkan nomor di VERSION (mis. v1 -> v2). */
const PATRA_PREFIX = 'patra-';
const VERSION = PATRA_PREFIX + 'v1';
const PAGE = './index.html';
const ASSETS = [
  './manifest.webmanifest',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/icon-maskable-512.png',
  './icons/apple-touch-icon.png',
  './icons/favicon-32.png',
  './icons/favicon.svg'
];

self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const cache = await caches.open(VERSION);
    // index.html (±14 MB) wajib: bila gagal, instalasi diulang pada kunjungan berikutnya.
    await cache.add(new Request(PAGE, { cache: 'reload' }));
    // ikon/manifest: satu yang 404 tidak boleh menggagalkan instalasi.
    await Promise.all(ASSETS.map(u => cache.add(new Request(u, { cache: 'reload' })).catch(() => {})));
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(
      keys.filter(k => k.startsWith(PATRA_PREFIX) && k !== VERSION).map(k => caches.delete(k))
    );
    await self.clients.claim();
  })());
});

// Ambil versi terbaru index.html tanpa mengunduh ulang 14 MB bila tidak berubah.
async function revalidate(cache, cached) {
  const headers = new Headers();
  if (cached) {
    const etag = cached.headers.get('etag');
    const lm = cached.headers.get('last-modified');
    if (etag) headers.set('If-None-Match', etag);
    else if (lm) headers.set('If-Modified-Since', lm);
  }
  const res = await fetch(PAGE, { headers, cache: 'no-store' });
  if (res.status === 304) return;              // tidak berubah
  if (res.ok) await cache.put(PAGE, res);      // berubah: simpan untuk pembukaan berikutnya
}

async function appPage(event) {
  const cache = await caches.open(VERSION);
  const cached = await cache.match(PAGE);
  if (cached) {
    event.waitUntil(revalidate(cache, cached).catch(() => {}));   // offline/gagal: abaikan
    return cached;
  }
  try {
    const res = await fetch(PAGE);
    if (res.ok) event.waitUntil(cache.put(PAGE, res.clone()).catch(() => {}));
    return res;
  } catch (_) {
    return new Response('Offline, dan aplikasi belum tersimpan. Buka sekali saat online.',
      { status: 503, headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
  }
}

self.addEventListener('fetch', event => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  const isPage = req.mode === 'navigate' || url.pathname.endsWith('/') || url.pathname.endsWith('/index.html');
  if (isPage) {
    event.respondWith(appPage(event));
    return;
  }

  // Ikon, manifest, dll.: cache dulu (hanya di cache milik sendiri), lalu jaringan.
  event.respondWith((async () => {
    const cache = await caches.open(VERSION);
    const hit = await cache.match(req);
    if (hit) return hit;
    try {
      const res = await fetch(req);
      if (res.ok) event.waitUntil(cache.put(req, res.clone()).catch(() => {}));
      return res;
    } catch (_) {
      return Response.error();
    }
  })());
});
