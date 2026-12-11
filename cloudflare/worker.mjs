const allowed = new Set(['all.m3u', 'ott.m3u', 'highlight.m3u', 'dasfootball.m3u', 'xoilac.m3u', 'footonsat.m3u']);
const privateHeaders = { 'Cache-Control': 'private, no-store', 'Referrer-Policy': 'no-referrer', 'X-Content-Type-Options': 'nosniff' };
export default {
  async fetch(request, env) {
    if (!['GET', 'HEAD'].includes(request.method)) return new Response('Method not allowed', { status: 405, headers: privateHeaders });
    // Fail closed until the owner configures a Worker secret.
    if (!env.PLAYLIST_KEY || env.PLAYLIST_KEY.length < 24) return new Response('Not configured', { status: 503, headers: privateHeaders });
    const url = new URL(request.url);
    const supplied = url.searchParams.get('key') || '';
    if (supplied !== env.PLAYLIST_KEY) return new Response('Unauthorized', { status: 401, headers: privateHeaders });
    const name = url.pathname.slice(1);
    if (!allowed.has(name)) return new Response('Not found', { status: 404, headers: privateHeaders });
    url.search = '';
    const asset = await env.ASSETS.fetch(new Request(url, { method: request.method }));
    const headers = new Headers(asset.headers);
    for (const [key, value] of Object.entries(privateHeaders)) headers.set(key, value);
    headers.set('Content-Type', 'application/vnd.apple.mpegurl; charset=utf-8');
    return new Response(request.method === 'HEAD' ? null : asset.body, { status: asset.status, headers });
  }
};
