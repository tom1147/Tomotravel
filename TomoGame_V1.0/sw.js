// Tomo Game V2.0. Only the game shell and playable art are required offline.
const CACHE = 'tomo-game-v2.0.0';
const CORE = [
    './index.html', './style.css?v=2.0.0', './manifest.json',
    './assets/v2/icon192.png', './assets/v2/icon512.png',
    './js/vendor/matter.min.js',
    ...['objects','orbs','round','board','game'].map(file => './js/'+file+'.js?v=2.0.0'),
    './assets/v2/nunito.woff2', './assets/v2/logo.webp',
    './assets/v2/island.webp', './assets/v2/lagoon.webp','./assets/v2/bomb2.webp',
    './assets/v2/haa.webp', './assets/v2/aya.webp', './assets/v2/tomoend.webp',
    ...Array.from({length:12}, (_,i) => './assets/v2/tama'+(i+1)+'.webp')
];

self.addEventListener('install', event => {
    event.waitUntil((async () => {
        const cache = await caches.open(CACHE);
        await cache.addAll(CORE.map(file => new Request(file, {cache:'reload'})));
        await self.skipWaiting();
    })());
});

self.addEventListener('activate', event => {
    event.waitUntil((async () => {
        const names = await caches.keys();
        await Promise.all(names
            .filter(name => name.startsWith('tomo-game-') && name !== CACHE)
            .map(name => caches.delete(name)));
        await self.clients.claim();
    })());
});

self.addEventListener('fetch', event => {
    const req = event.request;
    const url = new URL(req.url);
    if (req.method !== 'GET' || !req.url.startsWith(self.registration.scope)) return;
    const home = req.mode === 'navigate' &&
        [self.registration.scope, new URL('index.html',self.registration.scope).href].includes(url.origin+url.pathname);
    const key = home ? './index.html' : req;
    if (!home && !CORE.some(path => new URL(path,self.registration.scope).href === req.url)) return;
    event.respondWith((async () => {
        const cache = await caches.open(CACHE);
        try {
            const response = await fetch(req,{cache:'no-cache'});
            if (response.ok) return response;
            return await cache.match(key) || response;
        } catch {
            return await cache.match(key) || Response.error();
        }
    })());
});
