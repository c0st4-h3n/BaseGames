// Copia o Rhubarb Lip Sync (pacote lip-sync-engine, MIT) para public/fala, só
// com o que o modo fonético usa: o modelo de som e o de sequência de fonemas.
// O dicionário e o modelo de palavras do inglês (32 MB) ficam de fora.
import { copyFileSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const app = join(dirname(fileURLToPath(import.meta.url)), '..');
const from = join(app, 'node_modules/lip-sync-engine');
const to = join(app, 'public/fala');
mkdirSync(to, { recursive: true });

const js = readFileSync(join(from, 'dist/wasm/lip-sync-engine.js'), 'utf8');
const data = readFileSync(join(from, 'dist/wasm/lip-sync-engine.data'));
const skip = /cmudict|en-us\.lm\.bin|README/;
const list = /\{filename:"([^"]+)",start:(\d+),end:(\d+)\}/g;
const kept = [];
const parts = [];
let at = 0;
for (const [, name, a, b] of js.matchAll(list)) {
  if (skip.test(name)) continue;
  const piece = data.subarray(Number(a), Number(b));
  kept.push(`{filename:"${name}",start:${at},end:${at + piece.length}}`);
  parts.push(piece);
  at += piece.length;
}
const files = /files:\[\{filename:[^\]]*\]/;
const size = /remote_package_size:(\d+|[\de.]+)/;
if (kept.length < 7 || !files.test(js) || !size.test(js)) throw new Error('O lip-sync-engine mudou de formato: confira scripts/gen-lipsync.mjs');
writeFileSync(join(to, 'rhubarb.js'), js.replace(files, `files:[${kept.join(',')}]`).replace(size, `remote_package_size:${at}`));
writeFileSync(join(to, 'rhubarb.data'), Buffer.concat(parts));
copyFileSync(join(from, 'dist/wasm/lip-sync-engine.wasm'), join(to, 'rhubarb.wasm'));
copyFileSync(join(from, 'dist/worker.js'), join(to, 'worker.js'));
copyFileSync(join(from, 'LICENSE'), join(to, 'LICENSE.txt'));
console.log(`Rhubarb: ${kept.length} arquivos, ${(at / 1e6).toFixed(1)} MB`);
