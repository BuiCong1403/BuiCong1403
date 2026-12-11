import { mkdir, readFile, writeFile } from 'node:fs/promises';
const files = ['all.m3u', 'ott.m3u', 'highlight.m3u', 'dasfootball.m3u', 'xoilac.m3u', 'footonsat.m3u'];
await mkdir(new URL('./dist/', import.meta.url), { recursive: true });
for (const file of files) {
  const text = await readFile(new URL('../' + file, import.meta.url), 'utf8');
  if (!text.trimStart().startsWith('#EXTM3U')) throw new Error('Invalid playlist: ' + file);
  await writeFile(new URL('./dist/' + file, import.meta.url), text);
}
console.log('Prepared ' + files.length + ' playlist assets.');
