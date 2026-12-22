// A malha que faz uma parte inteira dobrar (Fase 5): quadradinhos por cima do
// desenho, e quanto cada canto obedece a cada osso. A distância até o osso é
// andada POR DENTRO do desenho: a mão perto da perna não gruda nela, porque o
// caminho até lá dá a volta pelo ombro.
import { ROOT, apply, boneSegments, segDist, type BoneId, type Mat, type Pt, type Rest, type RigKind } from './rig';
import type { Mask } from './rigfit';

export interface Skin {
  bones: BoneId[];
  /** Cantos no desenho, [x, y, …]. */
  xy: Float32Array;
  /** Peso de cada osso em cada canto, na ordem de `bones`. */
  w: Float32Array;
  /** Triângulos (índices dos cantos). */
  tris: Uint32Array;
  cell: number;
}

const SMOOTH = 8;

/** Fila de prioridade mínima (o caminho mais curto por dentro do desenho). */
class Heap {
  private k: number[] = [];
  private v: number[] = [];
  get size() {
    return this.k.length;
  }
  push(key: number, val: number) {
    let i = this.k.length;
    this.k.push(key);
    this.v.push(val);
    while (i > 0) {
      const p = (i - 1) >> 1;
      if (this.k[p] <= key) break;
      this.k[i] = this.k[p];
      this.v[i] = this.v[p];
      i = p;
    }
    this.k[i] = key;
    this.v[i] = val;
  }
  pop(): [number, number] {
    const top: [number, number] = [this.k[0], this.v[0]];
    const key = this.k.pop()!;
    const val = this.v.pop()!;
    const n = this.k.length;
    if (n) {
      let i = 0;
      for (;;) {
        let c = i * 2 + 1;
        if (c >= n) break;
        if (c + 1 < n && this.k[c + 1] < this.k[c]) c++;
        if (this.k[c] >= key) break;
        this.k[i] = this.k[c];
        this.v[i] = this.v[c];
        i = c;
      }
      this.k[i] = key;
      this.v[i] = val;
    }
    return top;
  }
}

/** Monta a malha da mancha `m` (com o miolo preenchido) para os ossos dados. */
export function buildSkin(m: Mask, kind: RigKind, rest: Rest, bones: BoneId[]): Skin | null {
  let count = 0;
  for (const v of m.on) count += v;
  if (!count) return null;
  // Quadradinhos maiores em desenhos maiores: uns 900 no máximo.
  const per = Math.min(7, Math.max(3, Math.round(Math.sqrt(count / 900))));
  const cell = per * m.step;
  const cw = Math.ceil(m.w / per);
  const ch = Math.ceil(m.h / per);
  const full = new Uint8Array(cw * ch);
  for (let y = 0; y < m.h; y++) for (let x = 0; x < m.w; x++) if (m.on[y * m.w + x]) full[Math.floor(y / per) * cw + Math.floor(x / per)] = 1;

  const index = new Int32Array((cw + 1) * (ch + 1)).fill(-1);
  const xy: number[] = [];
  const tris: number[] = [];
  const corner = (x: number, y: number) => {
    const i = y * (cw + 1) + x;
    if (index[i] < 0) {
      index[i] = xy.length / 2;
      xy.push(x * cell, y * cell);
    }
    return index[i];
  };
  const links: [number, number][] = [];
  for (let y = 0; y < ch; y++) {
    for (let x = 0; x < cw; x++) {
      if (!full[y * cw + x]) continue;
      const a = corner(x, y);
      const b = corner(x + 1, y);
      const c = corner(x + 1, y + 1);
      const d = corner(x, y + 1);
      tris.push(a, b, c, a, c, d);
      links.push([a, b], [b, c], [c, d], [d, a], [a, c], [b, d]);
    }
  }
  const n = xy.length / 2;
  const next: number[][] = Array.from({ length: n }, () => []);
  for (const [a, b] of links) {
    next[a].push(b);
    next[b].push(a);
  }
  const at = (i: number): Pt => ({ x: xy[i * 2], y: xy[i * 2 + 1] });

  // Distância de cada canto até cada osso, por dentro do desenho.
  const owner = new Int32Array(n).fill(-1);
  const best = new Float64Array(n).fill(Infinity);
  bones.forEach((id, bi) => {
    const segs = id === ROOT ? boneSegments(kind, rest, ROOT) : boneSegments(kind, rest, id);
    if (!segs.length) return;
    const d = new Float64Array(n).fill(Infinity);
    const heap = new Heap();
    let nearest = -1;
    let nd = Infinity;
    for (let i = 0; i < n; i++) {
      const p = at(i);
      let e = Infinity;
      for (const [a, b] of segs) e = Math.min(e, segDist(p, a, b));
      if (e < nd) {
        nd = e;
        nearest = i;
      }
      if (e <= cell * 0.75) {
        d[i] = e;
        heap.push(e, i);
      }
    }
    // Osso fora do desenho: entra pelo canto mais perto.
    if (!heap.size && nearest >= 0) {
      d[nearest] = nd;
      heap.push(nd, nearest);
    }
    while (heap.size) {
      const [k, i] = heap.pop();
      if (k > d[i]) continue;
      for (const j of next[i]) {
        const nk = k + Math.hypot(xy[i * 2] - xy[j * 2], xy[i * 2 + 1] - xy[j * 2 + 1]);
        if (nk < d[j]) {
          d[j] = nk;
          heap.push(nk, j);
        }
      }
    }
    for (let i = 0; i < n; i++) {
      if (d[i] < best[i]) {
        best[i] = d[i];
        owner[i] = bi;
      }
    }
  });
  // Pedaço solto (sem caminho até nenhum osso): vai com o osso mais perto em linha reta.
  for (let i = 0; i < n; i++) {
    if (owner[i] >= 0) continue;
    let e = Infinity;
    bones.forEach((id, bi) => {
      for (const [a, b] of boneSegments(kind, rest, id)) {
        const k = segDist(at(i), a, b);
        if (k < e) {
          e = k;
          owner[i] = bi;
        }
      }
    });
    if (owner[i] < 0) owner[i] = 0;
  }

  // Cada canto começa de um osso só; espalhar com os vizinhos deixa a dobra macia.
  const B = bones.length;
  let w = new Float32Array(n * B);
  for (let i = 0; i < n; i++) w[i * B + owner[i]] = 1;
  for (let k = 0; k < SMOOTH; k++) {
    const o = new Float32Array(n * B);
    for (let i = 0; i < n; i++) {
      const ns = next[i];
      const s = 1 / (ns.length + 2);
      for (let b = 0; b < B; b++) {
        let v = w[i * B + b] * 2;
        for (const j of ns) v += w[j * B + b];
        o[i * B + b] = v * s;
      }
    }
    w = o;
  }
  return { bones, xy: Float32Array.from(xy), w, tris: Uint32Array.from(tris), cell };
}

/** Os cantos da malha na pose: [x, y, …]. */
export function bend(s: Skin, mats: Record<BoneId, Mat>): Float32Array {
  const B = s.bones.length;
  const n = s.xy.length / 2;
  const out = new Float32Array(n * 2);
  const ms = s.bones.map((b) => mats[b] ?? mats[ROOT]);
  for (let i = 0; i < n; i++) {
    const p = { x: s.xy[i * 2], y: s.xy[i * 2 + 1] };
    let x = 0;
    let y = 0;
    let sum = 0;
    for (let b = 0; b < B; b++) {
      const w = s.w[i * B + b];
      if (w < 1e-4) continue;
      sum += w;
      const q = apply(ms[b], p);
      x += q.x * w;
      y += q.y * w;
    }
    out[i * 2] = x / sum;
    out[i * 2 + 1] = y / sum;
  }
  return out;
}

/** Os ossos estão todos no mesmo movimento? Então a parte vai inteira, sem malha. */
export function sameMats(ms: Mat[]): boolean {
  const a = ms[0];
  return ms.every((m) => m.every((v, i) => Math.abs(v - a[i]) < (i < 4 ? 1e-4 : 0.05)));
}
