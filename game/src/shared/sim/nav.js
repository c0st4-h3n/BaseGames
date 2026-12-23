// Navegação de uma zona: colisão com círculos sólidos (hash espacial) e A* em grade para os bots.
import { clamp, distToSeg } from '../util.js';
import { getColliders } from '../data/decor.js';

const HASH = 8;    // m por célula do hash de colisores
const CELL = 2;    // m por célula da grade de A*
const BOT_R = 0.55;

export function createNav(def, solids = null) { // solids: colisores alternativos (testes)
  const half = def.size / 2;
  const hx = def.bounds?.type === 'rect' ? def.bounds.hx : def.bounds?.r ?? half;
  const hz = def.bounds?.type === 'rect' ? def.bounds.hz : def.bounds?.r ?? half;
  const circleR = def.bounds?.type === 'circle' ? def.bounds.r : 0;
  const cols = solids || getColliders(def.id) || [];
  const hn = Math.ceil(def.size / HASH) + 2;
  const hash = new Array(hn * hn);
  const hc = (v) => clamp(Math.floor((v + half) / HASH) + 1, 0, hn - 1);
  for (const c of cols) {
    if (!(c.r > 0) || !Number.isFinite(c.x + c.z)) continue;
    const e = c.r + 2.6;
    for (let i = hc(c.x - e); i <= hc(c.x + e); i++) for (let j = hc(c.z - e); j <= hc(c.z + e); j++) (hash[i * hn + j] ||= []).push(c);
  }
  const out = { x: 0, z: 0, hit: false };

  /** Empurra o ponto para fora de sólidos e dos limites. Devolve objeto REUTILIZADO {x,z,hit}. */
  function collide(x, z, r) {
    out.hit = false;
    const list = hash[hc(x) * hn + hc(z)];
    if (list) {
      for (let pass = 0; pass < 2; pass++) {
        let any = false;
        for (let i = 0; i < list.length; i++) {
          const c = list[i], dx = x - c.x, dz = z - c.z, m = c.r + r, d2 = dx * dx + dz * dz;
          if (d2 >= m * m - 1e-6) continue;
          const d = Math.sqrt(d2);
          if (d < 1e-4) { x = c.x + m; } else { x = c.x + (dx / d) * m; z = c.z + (dz / d) * m; }
          any = out.hit = true;
        }
        if (!any) break;
      }
    }
    clampBounds(x, z);
    return out;
  }
  function clampBounds(x, z) {
    if (circleR) { const d = Math.hypot(x, z); if (d > circleR) { x *= circleR / d; z *= circleR / d; } }
    out.x = clamp(x, -hx, hx); out.z = clamp(z, -hz, hz);
    return out;
  }
  function solidAt(x, z, r) {
    if (Math.abs(x) > hx || Math.abs(z) > hz) return true;
    const list = hash[hc(x) * hn + hc(z)];
    if (list) for (let i = 0; i < list.length; i++) { const c = list[i], dx = x - c.x, dz = z - c.z, m = c.r + r; if (dx * dx + dz * dz < m * m) return true; }
    return false;
  }

  // --- grade de A* (montada no primeiro uso) ---
  const n = Math.ceil(def.size / CELL);
  let cost = null, g, from, stamp, runId = 0;
  const heapI = [], heapF = [];
  function build() {
    cost = new Float32Array(n * n); g = new Float64Array(n * n); from = new Int32Array(n * n); stamp = new Int32Array(n * n);
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
      const x = i * CELL - half + CELL / 2, z = j * CELL - half + CELL / 2;
      if (solidAt(x, z, BOT_R)) { cost[i * n + j] = 0; continue; }
      let c = 1.7;
      road: for (const line of def.roads || []) for (let k = 1; k < line.length; k++) if (distToSeg(x, z, line[k - 1][0], line[k - 1][1], line[k][0], line[k][1]) < 3) { c = 1; break road; }
      if (c > 1) for (const s of def.spawns || []) if (!s.fixed) { const d = Math.hypot(x - s.x, z - s.z); if (d < s.r + 8) c += 0.8; }
      cost[i * n + j] = c;
    }
  }
  const ci = (v) => clamp(Math.floor((v + half) / CELL), 0, n - 1);
  const cx = (i) => i * CELL - half + CELL / 2;
  function push(i, f) { let k = heapI.length; heapI.push(i); heapF.push(f); while (k > 0) { const p = (k - 1) >> 1; if (heapF[p] <= f) break; heapI[k] = heapI[p]; heapF[k] = heapF[p]; k = p; } heapI[k] = i; heapF[k] = f; }
  function pop() {
    const top = heapI[0], i = heapI.pop(), f = heapF.pop(), len = heapI.length;
    if (len) { let k = 0; for (;;) { let c = 2 * k + 1; if (c >= len) break; if (c + 1 < len && heapF[c + 1] < heapF[c]) c++; if (heapF[c] >= f) break; heapI[k] = heapI[c]; heapF[k] = heapF[c]; k = c; } heapI[k] = i; heapF[k] = f; }
    return top;
  }
  function openCell(x, z) {
    const i0 = ci(x), j0 = ci(z);
    if (cost[i0 * n + j0]) return i0 * n + j0;
    for (let r = 1; r < 6; r++) {
      let best = -1, bd = 1e9;
      for (let i = i0 - r; i <= i0 + r; i++) for (let j = j0 - r; j <= j0 + r; j++) {
        if (i < 0 || j < 0 || i >= n || j >= n || !cost[i * n + j]) continue;
        const d = (cx(i) - x) ** 2 + (cx(j) - z) ** 2; if (d < bd) { bd = d; best = i * n + j; }
      }
      if (best >= 0) return best;
    }
    return -1;
  }
  /** linha reta livre de sólidos? */
  function clear(ax, az, bx, bz, r = BOT_R) {
    const d = Math.hypot(bx - ax, bz - az), k = Math.ceil(d / 0.8);
    for (let i = 1; i <= k; i++) { const t = i / k; if (solidAt(ax + (bx - ax) * t, az + (bz - az) * t, r)) return false; }
    return true;
  }
  /** Caminho [[x,z],...] de a até b (sem o ponto inicial), ou null se não houver. */
  function path(ax, az, bx, bz) {
    if (Math.hypot(bx - ax, bz - az) < 24 && clear(ax, az, bx, bz)) return [[bx, bz]];
    if (!cost) build();
    const s = openCell(ax, az), e = openCell(bx, bz);
    if (s < 0 || e < 0) return null;
    runId++; heapI.length = heapF.length = 0;
    const ei = (e / n) | 0, ej = e % n;
    g[s] = 0; stamp[s] = runId; from[s] = -1; push(s, 0);
    let found = false;
    while (heapI.length) {
      const c = pop(); if (c === e) { found = true; break; }
      const i = (c / n) | 0, j = c % n, gc = g[c];
      for (let di = -1; di <= 1; di++) for (let dj = -1; dj <= 1; dj++) {
        if (!di && !dj) continue;
        const a = i + di, b = j + dj; if (a < 0 || b < 0 || a >= n || b >= n) continue;
        const k = a * n + b, w = cost[k]; if (!w) continue;
        if (di && dj && (!cost[i * n + b] || !cost[a * n + j])) continue;
        const ng = gc + w * (di && dj ? 1.4142 : 1);
        if (stamp[k] === runId && g[k] <= ng) continue;
        stamp[k] = runId; g[k] = ng; from[k] = c;
        push(k, ng + Math.hypot(a - ei, b - ej) * 1.25);
      }
    }
    if (!found) return null;
    const cells = []; for (let c = e; c >= 0; c = from[c]) cells.push(c);
    cells.reverse();
    // suaviza: pula pontos enquanto houver linha livre (até ~14 m, para continuar seguindo a estrada)
    const res = []; let px = ax, pz = az, k = 0;
    while (k < cells.length) {
      let far = k;
      for (let q = Math.min(cells.length - 1, k + 6); q > k; q--) if (clear(px, pz, cx((cells[q] / n) | 0), cx(cells[q] % n))) { far = q; break; }
      px = cx((cells[far] / n) | 0); pz = cx(cells[far] % n); res.push([px, pz]); k = far + 1;
    }
    if (!solidAt(bx, bz, BOT_R * 0.9)) res[res.length - 1] = [bx, bz];
    return res;
  }
  return { collide, clampBounds: (x, z) => { out.hit = false; return clampBounds(x, z); }, solidAt, clear, path, count: cols.length, warm: () => { if (!cost) build(); } };
}
