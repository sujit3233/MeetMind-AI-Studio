// Retire the previous MeetMind offline shell without touching user storage.
self.addEventListener('install',event=>event.waitUntil(self.skipWaiting()));
self.addEventListener('activate',event=>event.waitUntil((async()=>{for(const key of await caches.keys())if(key.startsWith('meetmind-shell-'))await caches.delete(key);await self.registration.unregister();})()));
