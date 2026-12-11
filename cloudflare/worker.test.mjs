import assert from 'node:assert/strict';
import worker from './worker.mjs';
let calls = 0;
const env = { PLAYLIST_KEY: 'test-only-key-with-32-characters!!', ASSETS: { fetch: async req => { calls++; assert.equal(new URL(req.url).search, ''); return new Response('#EXTM3U\n'); } } };
for (const [path, status] of [['/all.m3u',401], ['/all.m3u?key=wrong',401], ['/worker.mjs?key='+env.PLAYLIST_KEY,404], ['/all.m3u?key='+env.PLAYLIST_KEY,200]]) {
  const response = await worker.fetch(new Request('https://example.com'+path),env);
  assert.equal(response.status,status);
  assert.match(response.headers.get('Cache-Control'),/no-store/);
}
assert.equal(calls,1);
assert.equal((await worker.fetch(new Request('https://example.com/all.m3u'), {})).status,503);
console.log('Worker authentication and allowlist tests passed.');
