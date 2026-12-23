// node game/dev/world-check.mjs — confere que nada sólido bloqueia NPCs, spawns, portais, chegadas e estradas,
// e que tudo é alcançável a pé (inundação numa grade de 0,5 m com raio de corpo 0,5).
import { ZONES } from '../src/shared/data/zones.js';
import { getColliders, getDecor } from '../src/shared/data/decor.js';
let bad = 0;
const fail = (m) => { bad++; console.log('  FALHA', m); };
for (const Z of Object.values(ZONES)) {
  console.time(Z.id); const cols = getColliders(Z.id); console.timeEnd(Z.id);
  const n = {}; for (const d of getDecor(Z.id)) n[d.prop] = (n[d.prop] || 0) + 1;
  console.log(Z.id, 'itens', getDecor(Z.id).length, 'colisores', cols.length, JSON.stringify(n));
  const pts = [['spawn', Z.spawn.x, Z.spawn.z, 0.8], ...Z.npcs.map((p) => [p.npc, p.x, p.z, 0.5]), ...Z.portals.map((p) => [p.id, p.x, p.z, 0.6])];
  for (const o of Object.values(ZONES)) for (const p of o.portals) if (p.to === Z.id) pts.push(['chegada ' + p.id, p.tx, p.tz, 0.8]);
  for (const s of Z.spawns) (s.fixed || [[s.x, s.z]]).forEach((f, i) => pts.push([s.id + i, f[0], f[1], s.monster === 'morvak' ? 3 : s.monster === 'treant' ? 2 : 0.8]));
  for (const [name, x, z, r] of pts) for (const c of cols) if (Math.hypot(c.x - x, c.z - z) < c.r + r) fail(`${name} dentro de sólido ${JSON.stringify(c)}`);
  for (const road of Z.roads) for (let i = 1; i < road.length; i++) { const [ax, az] = road[i - 1], [bx, bz] = road[i], L = Math.hypot(bx - ax, bz - az);
    for (let d = 0; d <= L; d += 0.5) { const x = ax + (bx - ax) * d / L, z = az + (bz - az) * d / L; for (const c of cols) if (Math.hypot(c.x - x, c.z - z) < c.r + 1.6 && !(Z.shrine && Math.hypot(x, z) < 6)) { fail(`estrada em ${x.toFixed(1)},${z.toFixed(1)} por ${JSON.stringify(c)}`); d += 3; break; } } }
  // inundação
  const h = Z.bounds.hx, N = Math.floor(h * 4) + 1, solid = new Uint8Array(N * N), seen = new Uint8Array(N * N);
  for (const c of cols) { const R = c.r + 0.5; for (let i = Math.max(0, Math.floor((c.x - R + h) * 2)); i <= Math.min(N - 1, (c.x + R + h) * 2); i++) for (let j = Math.max(0, Math.floor((c.z - R + h) * 2)); j <= Math.min(N - 1, (c.z + R + h) * 2); j++) if (Math.hypot(i / 2 - h - c.x, j / 2 - h - c.z) < R) solid[j * N + i] = 1; }
  const id = (x, z) => Math.round((z + h) * 2) * N + Math.round((x + h) * 2), q = [id(Z.spawn.x, Z.spawn.z)]; seen[q[0]] = 1;
  while (q.length) { const k = q.pop(), i = k % N, j = (k / N) | 0; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const u = i + a, v = j + b, m = v * N + u; if (u < 0 || v < 0 || u >= N || v >= N || seen[m] || solid[m]) continue; seen[m] = 1; q.push(m); } }
  for (const [name, x, z] of pts) if (!seen[id(x, z)]) fail(name + ' inalcançável');
  let pocket = 0, tot = 0; for (let k = 0; k < N * N; k++) if (!solid[k]) { tot++; if (!seen[k]) pocket++; }
  console.log('  área livre isolada:', (100 * pocket / tot).toFixed(1) + '%');
  for (const s of Z.spawns) if (!s.fixed && s.r > 3) { let b = 0, T = 0; for (let a = 0; a < 6.28; a += 0.1) for (let r = 1; r < s.r; r += 1) { T += r; const x = s.x + Math.cos(a) * r, z = s.z + Math.sin(a) * r; if (cols.some((c) => Math.hypot(c.x - x, c.z - z) < c.r + 0.4)) b += r; } console.log(`  ${s.id}: ${(100 * b / T).toFixed(0)}% do disco ocupado`); }
}
console.log(bad ? `${bad} problemas` : 'tudo certo'); process.exit(bad ? 1 : 0);
