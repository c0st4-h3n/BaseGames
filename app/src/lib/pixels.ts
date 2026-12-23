// Contas de pixels do modo guiado: tirar o fundo de uma foto, achar a boca
// desenhada e completar a pele por baixo dela. Só arrays, sem tela.
import type { Box } from './parts';

export interface Img {
  w: number;
  h: number;
  /** RGBA */
  px: Uint8ClampedArray;
}

const far = (px: Uint8ClampedArray, i: number, r: number, g: number, b: number) => Math.max(Math.abs(px[i] - r), Math.abs(px[i + 1] - g), Math.abs(px[i + 2] - b));

/** Pedaços ligados (8 vizinhos) de uma máscara. `id` 0 é fora. */
function blobs(on: Uint8Array, w: number, h: number): { id: Int32Array; list: { n: number; x0: number; y0: number; x1: number; y1: number }[] } {
  const id = new Int32Array(w * h);
  const list: { n: number; x0: number; y0: number; x1: number; y1: number }[] = [];
  const stack: number[] = [];
  for (let s = 0; s < on.length; s++) {
    if (!on[s] || id[s]) continue;
    const b = { n: 0, x0: w, y0: h, x1: 0, y1: 0 };
    list.push(b);
    id[s] = list.length;
    stack.push(s);
    while (stack.length) {
      const p = stack.pop()!;
      const x = p % w;
      const y = (p - x) / w;
      b.n++;
      b.x0 = Math.min(b.x0, x);
      b.x1 = Math.max(b.x1, x);
      b.y0 = Math.min(b.y0, y);
      b.y1 = Math.max(b.y1, y);
      for (let j = Math.max(0, y - 1); j <= Math.min(h - 1, y + 1); j++)
        for (let i = Math.max(0, x - 1); i <= Math.min(w - 1, x + 1); i++) {
          const q = j * w + i;
          if (on[q] && !id[q]) {
            id[q] = list.length;
            stack.push(q);
          }
        }
    }
  }
  return { id, list };
}

// --- tirar o fundo -------------------------------------------------------------------

/** Diferença entre vizinhos que ainda é o mesmo fundo (a sombra do papel muda devagar)… */
const STEP = 13;
/** …e o quanto o fundo todo pode mudar em relação à borda da foto. */
const DRIFT = 78;

/**
 * Quanto clarear cada ponto para o papel virar branco, mesmo com sombra: um
 * plano por canal, ajustado ao fundo. null: o fundo não é papel claro.
 */
function paper({ w, h, px }: Img, on: Uint8Array): ((c: number, x: number, y: number) => number) | null {
  let [n, sx, sy, sxx, syy, sxy] = [0, 0, 0, 0, 0, 0];
  const s = [0, 1, 2].map(() => [0, 0, 0]);
  const skip = Math.max(1, Math.round(Math.sqrt((w * h) / 40000)));
  for (let y = 0; y < h; y += skip)
    for (let x = 0; x < w; x += skip) {
      const p = y * w + x;
      if (on[p]) continue;
      const u = x / w - 0.5;
      const v = y / h - 0.5;
      n++;
      sx += u;
      sy += v;
      sxx += u * u;
      syy += v * v;
      sxy += u * v;
      for (let c = 0; c < 3; c++) {
        const q = px[p * 4 + c];
        s[c][0] += q;
        s[c][1] += q * u;
        s[c][2] += q * v;
      }
    }
  if (n < 50 || s.some((c) => c[0] / n < 130)) return null;
  const [mx, my] = [sx / n, sy / n];
  const [xx, yy, xy] = [sxx / n - mx * mx + 1e-3, syy / n - my * my + 1e-3, sxy / n - mx * my];
  const det = xx * yy - xy * xy;
  const plane = s.map(([a, bx, by]) => {
    const m = a / n;
    const [cx, cy] = [bx / n - m * mx, by / n - m * my];
    const kx = (cx * yy - cy * xy) / det;
    const ky = (cy * xx - cx * xy) / det;
    return [m - kx * mx - ky * my, kx, ky];
  });
  // Um tico além do branco, para o ruído do papel sumir junto.
  return (c, x, y) => 263 / Math.max(110, plane[c][0] + plane[c][1] * (x / w - 0.5) + plane[c][2] * (y / h - 0.5));
}

/**
 * Tira o fundo claro e liso, entrando pela borda, e devolve só o personagem.
 * null: não achou (fundo bagunçado, foto vazia).
 */
export function cutout(im: Img): Img | null {
  const { w, h, px } = im;
  const n = w * h;
  const edge: number[] = [];
  for (let x = 0; x < w; x++) edge.push(x, (h - 1) * w + x);
  for (let y = 1; y < h - 1; y++) edge.push(y * w, y * w + w - 1);
  const clear = edge.filter((p) => px[p * 4 + 3] < 20).length;
  const on = new Uint8Array(n);
  if (clear > edge.length * 0.25) {
    // A figura já veio recortada.
    for (let p = 0; p < n; p++) on[p] = px[p * 4 + 3] > 40 ? 1 : 0;
  } else {
    on.fill(1);
    const mid = (c: number) => edge.map((p) => px[p * 4 + c]).sort((a, b) => a - b)[edge.length >> 1];
    const [r, g, b] = [mid(0), mid(1), mid(2)];
    const stack: number[] = [];
    for (const p of edge)
      if (on[p] && far(px, p * 4, r, g, b) < DRIFT) {
        on[p] = 0;
        stack.push(p);
      }
    while (stack.length) {
      const p = stack.pop()!;
      const i = p * 4;
      const x = p % w;
      const go = (q: number) => {
        if (!on[q] || far(px, q * 4, px[i], px[i + 1], px[i + 2]) > STEP || far(px, q * 4, r, g, b) > DRIFT) return;
        on[q] = 0;
        stack.push(q);
      };
      if (x > 0) go(p - 1);
      if (x < w - 1) go(p + 1);
      if (p >= w) go(p - w);
      if (p < n - w) go(p + w);
    }
  }
  const { id, list } = blobs(on, w, h);
  if (!list.length) return null;
  const main = list.reduce((a, b) => (b.n > a.n ? b : a));
  // Ciscos do papel saem; o que está junto do corpo (um olho solto, um chapéu) fica.
  const keep = list.map((b) => b === main || (b.n > main.n * 0.004 && b.x1 >= main.x0 && b.x0 <= main.x1 && b.y1 >= main.y0 && b.y0 <= main.y1) || b.n > main.n * 0.15);
  let [x0, y0, x1, y1] = [w, h, 0, 0];
  list.forEach((b, i) => {
    if (!keep[i]) return;
    x0 = Math.min(x0, b.x0);
    y0 = Math.min(y0, b.y0);
    x1 = Math.max(x1, b.x1);
    y1 = Math.max(y1, b.y1);
  });
  const cw = x1 - x0 + 1;
  const ch = y1 - y0 + 1;
  if (main.n < n * 0.002 || ch < h * 0.12 || cw < 8 || (clear <= edge.length * 0.25 && cw * ch > n * 0.985)) return null;
  const out = new Uint8ClampedArray(cw * ch * 4);
  const light = clear > edge.length * 0.25 ? null : paper(im, on);
  for (let y = 0; y < ch; y++)
    for (let x = 0; x < cw; x++) {
      const p = (y + y0) * w + x + x0;
      if (!id[p] || !keep[id[p] - 1]) continue;
      const o = (y * cw + x) * 4;
      out.set(px.subarray(p * 4, p * 4 + 4), o);
      if (light) for (let c = 0; c < 3; c++) out[o + c] *= light(c, x + x0, y + y0);
      // Borda macia: o último pixel antes do fundo.
      if ((x + x0 > 0 && !on[p - 1]) || (x + x0 < w - 1 && !on[p + 1]) || (p >= w && !on[p - w]) || (p < n - w && !on[p + w])) out[o + 3] = Math.min(out[o + 3], 150);
    }
  return { w: cw, h: ch, px: out };
}

// --- a boca ---------------------------------------------------------------------------

export interface FoundMouth {
  /** Em px da imagem. */
  box: Box;
  /** A cor da boca (a linha). */
  color: string;
  /** A pele por cima da boca desenhada: RGBA do retângulo `at`. */
  patch: { x: number; y: number; w: number; h: number; px: Uint8Array };
}

const hex = (r: number, g: number, b: number) => `#${[r, g, b].map((v) => Math.round(v).toString(16).padStart(2, '0')).join('')}`;

/**
 * Procura uma boca desenhada perto de (ax, ay): um pedaço que contrasta com a
 * pele em volta e não encosta no contorno da cabeça. `head`: altura da cabeça.
 */
export function findMouth(im: Img, ax: number, ay: number, head: number, reach = 0.16): FoundMouth | null {
  const x0 = Math.max(0, Math.round(ax - head * 0.42));
  const x1 = Math.min(im.w, Math.round(ax + head * 0.42));
  const y0 = Math.max(0, Math.round(ay - head * 0.2));
  const y1 = Math.min(im.h, Math.round(ay + head * 0.24));
  const w = x1 - x0;
  const h = y1 - y0;
  if (w < 8 || h < 8) return null;
  const at = (x: number, y: number) => ((y + y0) * im.w + x + x0) * 4;
  // A pele: a cor que mais aparece ali.
  const bins = new Map<number, [number, number, number, number]>();
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const i = at(x, y);
      const k = ((im.px[i] >> 4) << 8) | ((im.px[i + 1] >> 4) << 4) | (im.px[i + 2] >> 4);
      const b = bins.get(k) ?? [0, 0, 0, 0];
      b[0]++;
      for (let c = 0; c < 3; c++) b[c + 1] += im.px[i + c];
      bins.set(k, b);
    }
  const top = [...bins.values()].reduce((a, b) => (b[0] > a[0] ? b : a));
  const skin = [top[1] / top[0], top[2] / top[0], top[3] / top[0]];
  const on = new Uint8Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) on[y * w + x] = far(im.px, at(x, y), skin[0], skin[1], skin[2]) > 46 ? 1 : 0;
  const { id, list } = blobs(on, w, h);
  const cx = ax - x0;
  const cy = ay - y0;
  const away = (b: { x0: number; x1: number; y0: number; y1: number }) => Math.hypot(Math.max(b.x0 - cx, 0, cx - b.x1), Math.max(b.y0 - cy, 0, cy - b.y1));
  const ok = list.map((b) => b.x0 > 0 && b.y0 > 0 && b.x1 < w - 1 && b.y1 < h - 1 && b.n > head * head * 0.0003 && b.x1 - b.x0 < head * 0.75);
  let best = -1;
  list.forEach((b, i) => {
    if (ok[i] && away(b) <= head * reach && (best < 0 || away(b) - (b.x1 - b.x0) * 0.3 < away(list[best]) - (list[best].x1 - list[best].x0) * 0.3)) best = i;
  });
  if (best < 0) return null;
  // Lábios e dentes soltos entram junto.
  const pick = new Set([best]);
  const u = { ...list[best] };
  const near = head * 0.045;
  for (let again = true; again; ) {
    again = false;
    list.forEach((b, i) => {
      if (pick.has(i) || !ok[i] || b.x0 > u.x1 + near || b.x1 < u.x0 - near || b.y0 > u.y1 + near || b.y1 < u.y0 - near) return;
      pick.add(i);
      again = true;
      u.x0 = Math.min(u.x0, b.x0);
      u.x1 = Math.max(u.x1, b.x1);
      u.y0 = Math.min(u.y0, b.y0);
      u.y1 = Math.max(u.y1, b.y1);
    });
  }
  let sum = [0, 0, 0, 0];
  // O remendo: a boca, uma folga em volta e o que está dentro dela.
  const pad = Math.max(3, Math.round(head * 0.015));
  const px0 = Math.max(1, u.x0 - pad - 1);
  const py0 = Math.max(1, u.y0 - pad - 1);
  const pw = Math.min(w - 1, u.x1 + pad + 2) - px0;
  const ph = Math.min(h - 1, u.y1 + pad + 2) - py0;
  const hole = new Uint8Array(pw * ph);
  for (let y = u.y0; y <= u.y1; y++)
    for (let x = u.x0; x <= u.x1; x++) {
      const k = id[y * w + x];
      if (!k || !pick.has(k - 1)) continue;
      const i = at(x, y);
      sum = [sum[0] + 1, sum[1] + im.px[i], sum[2] + im.px[i + 1], sum[3] + im.px[i + 2]];
      for (let j = -pad; j <= pad; j++)
        for (let q = -pad; q <= pad; q++) {
          const a = x + q - px0;
          const b = y + j - py0;
          if (q * q + j * j <= pad * pad + 1 && a >= 0 && b >= 0 && a < pw && b < ph) hole[b * pw + a] = 1;
        }
    }
  // Buracos (os dentes numa boca aberta) também são boca.
  const outside = new Uint8Array(pw * ph);
  const stack: number[] = [];
  const enter = (p: number) => {
    if (hole[p] || outside[p]) return;
    outside[p] = 1;
    stack.push(p);
  };
  for (let x = 0; x < pw; x++) enter(x), enter((ph - 1) * pw + x);
  for (let y = 0; y < ph; y++) enter(y * pw), enter(y * pw + pw - 1);
  while (stack.length) {
    const p = stack.pop()!;
    if (p % pw) enter(p - 1);
    if (p % pw < pw - 1) enter(p + 1);
    if (p >= pw) enter(p - pw);
    if (p < pw * (ph - 1)) enter(p + pw);
  }
  for (let p = 0; p < hole.length; p++) if (!outside[p]) hole[p] = 1;
  const px = heal(im, x0 + px0, y0 + py0, pw, ph, hole, skin);
  const c = [sum[1] / sum[0], sum[2] / sum[0], sum[3] / sum[0]];
  const dark = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2] < 120;
  return { box: { x: x0 + u.x0, y: y0 + u.y0, w: u.x1 - u.x0 + 1, h: u.y1 - u.y0 + 1 }, color: dark ? hex(c[0], c[1], c[2]) : '#1a1a1a', patch: { x: x0 + px0, y: y0 + py0, w: pw, h: ph, px } };
}

/** Completa o buraco com as cores da volta, sem emenda. */
function heal(im: Img, x0: number, y0: number, w: number, h: number, hole: Uint8Array, skin: number[]): Uint8Array {
  const v = new Float32Array(w * h * 3);
  for (let p = 0; p < w * h; p++) {
    const i = ((Math.floor(p / w) + y0) * im.w + (p % w) + x0) * 4;
    for (let c = 0; c < 3; c++) v[p * 3 + c] = hole[p] ? skin[c] : im.px[i + c];
  }
  for (let k = 0; k < 80; k++)
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        const p = y * w + x;
        if (!hole[p]) continue;
        for (let c = 0; c < 3; c++) {
          let s = 0;
          let n = 0;
          if (x) (s += v[(p - 1) * 3 + c]), n++;
          if (x < w - 1) (s += v[(p + 1) * 3 + c]), n++;
          if (y) (s += v[(p - w) * 3 + c]), n++;
          if (y < h - 1) (s += v[(p + w) * 3 + c]), n++;
          v[p * 3 + c] = s / n;
        }
      }
  const out = new Uint8Array(w * h * 4);
  for (let p = 0; p < w * h; p++) {
    if (!hole[p]) continue;
    for (let c = 0; c < 3; c++) out[p * 4 + c] = Math.round(v[p * 3 + c]);
    out[p * 4 + 3] = 255;
  }
  return out;
}
