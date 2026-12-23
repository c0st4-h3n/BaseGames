// Acha as juntas do esqueleto no desenho (Fase 5). Cada parte vira uma mancha
// pequena (a silhueta preenchida, em blocos de alguns pixels); as juntas saem
// dos pontos de giro das partes, da ponta mais longe de cada membro e do meio
// da mancha no caminho. O que veio de pouca pista fica "Para conferir".
import type { Box, PartId } from './parts';
import { RIGS, TEMPLATE, VIEW_TEMPLATE, type Facing, type JointId, type Pt, type Rest, type RigKind, type View } from './rig';

export interface Mask {
  /** Tamanho em blocos. */
  w: number;
  h: number;
  /** Lado do bloco em px da folha. */
  step: number;
  on: Uint8Array;
}

const ALPHA = 13;

export function emptyMask(W: number, H: number, step: number): Mask {
  const w = Math.ceil(W / step);
  const h = Math.ceil(H / step);
  return { w, h, step, on: new Uint8Array(w * h) };
}

/** Marca os blocos com algum pixel desenhado (RGBA da folha inteira). */
export function addPixels(m: Mask, px: Uint8ClampedArray, W: number, H: number): void {
  for (let y = 0; y < H; y++) {
    const row = Math.floor(y / m.step) * m.w;
    for (let x = 0, i = y * W * 4 + 3; x < W; x++, i += 4) if (px[i] > ALPHA) m.on[row + Math.floor(x / m.step)] = 1;
  }
}

export function addMask(m: Mask, o: Mask): void {
  for (let i = 0; i < m.on.length; i++) if (o.on[i]) m.on[i] = 1;
}

/** Preenche o miolo dos contornos: o que não se alcança pela borda da folha é dentro. */
export function fillInside(m: Mask): Mask {
  const { w, h, on } = m;
  const out = new Uint8Array(w * h);
  const stack: number[] = [];
  const push = (x: number, y: number) => {
    const i = y * w + x;
    if (x < 0 || y < 0 || x >= w || y >= h || on[i] || out[i]) return;
    out[i] = 1;
    stack.push(i);
  };
  for (let x = 0; x < w; x++) {
    push(x, 0);
    push(x, h - 1);
  }
  for (let y = 0; y < h; y++) {
    push(0, y);
    push(w - 1, y);
  }
  while (stack.length) {
    const i = stack.pop()!;
    const x = i % w;
    const y = (i - x) / w;
    push(x - 1, y);
    push(x + 1, y);
    push(x, y - 1);
    push(x, y + 1);
  }
  return { ...m, on: out.map((v) => (v ? 0 : 1)) };
}

export function maskBox(m: Mask): Box | null {
  let x0 = m.w, y0 = m.h, x1 = -1, y1 = -1;
  for (let y = 0; y < m.h; y++) {
    for (let x = 0; x < m.w; x++) {
      if (!m.on[y * m.w + x]) continue;
      x0 = Math.min(x0, x);
      x1 = Math.max(x1, x);
      y0 = Math.min(y0, y);
      y1 = y;
    }
  }
  if (x1 < 0) return null;
  return { x: x0 * m.step, y: y0 * m.step, w: (x1 - x0 + 1) * m.step, h: (y1 - y0 + 1) * m.step };
}

/** Todos os blocos cheios, no meio de cada um. */
function points(m: Mask): Pt[] {
  const out: Pt[] = [];
  for (let i = 0; i < m.on.length; i++) if (m.on[i]) out.push({ x: ((i % m.w) + 0.5) * m.step, y: (Math.floor(i / m.w) + 0.5) * m.step });
  return out;
}

const dist = (a: Pt, b: Pt) => Math.hypot(a.x - b.x, a.y - b.y);
const lerp = (a: Pt, b: Pt, t: number): Pt => ({ x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t });

/** Meio da mancha a uma distância `r` de `o`. Se houver dois pedaços, fica o maior perto do `hint`. */
function ring(ps: Pt[], o: Pt, r: number, band: number, hint: Pt): Pt {
  let near = ps.filter((p) => Math.abs(dist(p, o) - r) <= band);
  if (!near.length) return hint;
  // Fica com o lado do `hint` (a mancha pode voltar perto do ombro).
  const a = Math.atan2(hint.y - o.y, hint.x - o.x);
  const same = near.filter((p) => Math.cos(Math.atan2(p.y - o.y, p.x - o.x) - a) > 0.35);
  if (same.length) near = same;
  return { x: near.reduce((s, p) => s + p.x, 0) / near.length, y: near.reduce((s, p) => s + p.y, 0) / near.length };
}

/** Juntas ao longo de um membro inteiro, do começo até a ponta, nas frações `fr`. */
export function along(m: Mask, from: Pt, fr: number[]): Pt[] {
  const ps = points(m);
  if (!ps.length) return fr.map(() => from);
  let L = 0;
  for (const p of ps) L = Math.max(L, dist(p, from));
  const far = ps.filter((p) => dist(p, from) >= L - m.step * 2);
  const tip = { x: far.reduce((s, p) => s + p.x, 0) / far.length, y: far.reduce((s, p) => s + p.y, 0) / far.length };
  return fr.map((f) => (f >= 1 ? tip : ring(ps, from, L * f, m.step * 1.5, lerp(from, tip, f))));
}

export interface FitInput {
  kind: RigKind;
  /** Mancha (com o miolo) de cada parte que tem camada desenhada. */
  parts: Map<PartId, Mask>;
  /** Pontos de giro: conferidos pela pessoa (`sure`) ou palpites. */
  pivots: Map<PartId, Pt & { sure: boolean }>;
  /** Tamanho da folha. */
  W: number;
  H: number;
  /** Olhos, nariz e boca desenhados em camadas próprias. */
  marks?: { eyes: Box[]; other: Box[] };
  /** Como o personagem foi desenhado, se a pessoa já disse. */
  view?: View;
  face?: Facing;
}

export interface Fit {
  rest: Rest;
  doubts: JointId[];
  view: View;
  face: Facing;
}

/** Trechos cheios de uma linha de blocos: [começo, fim) em blocos. */
function runs(m: Mask, y: number): [number, number][] {
  const out: [number, number][] = [];
  let s = -1;
  for (let x = 0; x <= m.w; x++) {
    const on = x < m.w && y >= 0 && y < m.h && m.on[y * m.w + x] === 1;
    if (on && s < 0) s = x;
    if (!on && s >= 0) {
      // Um risquinho solto não conta como trecho.
      if (x - s >= 2) out.push([s, x]);
      s = -1;
    }
  }
  return out;
}

const SIDES = ['esq', 'dir'] as const;
type Side = (typeof SIDES)[number];

/**
 * Lê o corpo numa mancha só (o tronco com o que ainda está junto): onde
 * estreita para o pescoço, onde as pernas se separam, até onde vão as mãos.
 */
function readBody(m: Mask, has: { head: boolean; arms: boolean; legs: boolean }) {
  const b = maskBox(m)!;
  const s = m.step;
  const r0 = Math.round(b.y / s);
  const rows = Math.round(b.h / s);
  const cx = b.x + b.w / 2;
  const widthAt = (y: number) => runs(m, y).reduce((t, [a, c]) => t + c - a, 0);
  let neckY = b.y;
  let neckX = cx;
  let sureNeck = false;
  if (has.head) {
    // A linha mais estreita abaixo da cabeça, no alto do corpo.
    let best = Infinity;
    let at = r0 + Math.round(rows * 0.25);
    let widest = 0;
    for (let y = r0 + Math.round(rows * 0.06); y < r0 + rows * 0.5; y++) {
      const w = widthAt(y);
      widest = Math.max(widest, w);
      if (y > r0 + rows * 0.12 && w > 0 && w < best) {
        best = w;
        at = y;
      }
    }
    sureNeck = best < widest * 0.6;
    if (!sureNeck) at = r0 + Math.round(rows * 0.28);
    neckY = (at + 0.5) * s;
    const rr = runs(m, at);
    if (rr.length) neckX = ((rr[0][0] + rr[rr.length - 1][1]) / 2) * s;
  }
  const bottom = b.y + b.h;
  let hipY = bottom - b.h * 0.08;
  let sureLegs = false;
  const legRuns: { y: number; x: [number, number] }[] = [];
  if (has.legs) {
    // De baixo para cima, enquanto houver dois trechos (as duas pernas).
    let top = -1;
    for (let y = r0 + rows - 2; y > r0 + rows * 0.35; y--) {
      const rr = runs(m, y).filter(([a, c]) => c - a >= 2);
      if (rr.length < 2) {
        if (top >= 0) break;
        continue;
      }
      // Os dois trechos mais largos, da esquerda para a direita.
      const two = [...rr].sort((p, q) => q[1] - q[0] - (p[1] - p[0])).slice(0, 2).sort((p, q) => p[0] - q[0]);
      legRuns.push({ y: (y + 0.5) * s, x: [((two[0][0] + two[0][1]) / 2) * s, ((two[1][0] + two[1][1]) / 2) * s] });
      top = y;
    }
    sureLegs = legRuns.length > rows * 0.12;
    const body = bottom - neckY;
    // Pernas quase juntas só se separam lá embaixo: o quadril não desce com elas.
    hipY = sureLegs ? Math.min(neckY + body * 0.64, Math.max(neckY + body * 0.3, (top + 0.5) * s - body * 0.03)) : neckY + body * 0.52;
  }
  // Largura de costume do tronco (a do meio das linhas entre o pescoço e o quadril, só o trecho do meio).
  const ws: number[] = [];
  const mids: number[] = [];
  for (let y = Math.round((neckY + (hipY - neckY) * 0.45) / s); y < (neckY + (hipY - neckY) * 0.95) / s; y++) {
    const rr = runs(m, y);
    const c = rr.find(([a, z]) => a * s <= neckX && z * s >= neckX) ?? rr.sort((p, q) => q[1] - q[0] - (p[1] - p[0]))[0];
    if (!c) continue;
    ws.push((c[1] - c[0]) * s);
    mids.push(((c[0] + c[1]) / 2) * s);
  }
  const median = (l: number[], d: number) => (l.length ? [...l].sort((p, q) => p - q)[l.length >> 1] : d);
  const wide = Math.min(median(ws, b.w * 0.5), Math.max(b.w * 0.2, (hipY - neckY) * 1.4));
  const hipX = has.arms ? median(mids, cx) : median(mids, cx);
  return { box: b, neck: { x: neckX, y: neckY }, hip: { x: hipX, y: hipY }, wide, sureNeck, sureLegs, legRuns, bottom };
}

/** Acha as juntas de um bípede (ou voador). */
function fitBiped(input: FitInput, view: View, face: Facing): Fit {
  const { parts, pivots, kind } = input;
  const all = emptyMask(input.W, input.H, 4);
  for (const m of parts.values()) addMask(all, m);
  const C = maskBox(all) ?? { x: input.W * 0.3, y: input.H * 0.1, w: input.W * 0.4, h: input.H * 0.8 };
  const T = TEMPLATE.bipede;
  const k = C.h / 96;
  const tpl = (id: JointId): Pt => ({ x: C.x + C.w / 2 + (T[id].x - 50) * k, y: C.y + (T[id].y - 1) * k });
  const rest: Rest = {};
  const doubt = new Set<JointId>();
  const has = (p: PartId) => parts.has(p);
  const trunk = parts.get('tronco');
  const loose = {
    head: !has('cabeca') && !has('pescoco'),
    arms: SIDES.some((s) => !has(`braco-${s}`)),
    legs: !SIDES.some((s) => has(`coxa-${s}`)),
  };
  const body = trunk && maskBox(trunk) ? readBody(trunk, loose) : null;

  // Coluna: pescoço, quadril, cintura e o alto da cabeça.
  const pv = (p: PartId) => pivots.get(p);
  const headPv = pv('cabeca');
  rest.pescoco = headPv ? { x: headPv.x, y: headPv.y } : body ? body.neck : tpl('pescoco');
  if (!headPv && !(body?.sureNeck ?? false)) doubt.add('pescoco');
  const hips = SIDES.map((s) => pv(`coxa-${s}`)).filter((p): p is Pt & { sure: boolean } => !!p);
  if (body) rest.quadril = { ...body.hip };
  else rest.quadril = tpl('quadril');
  if (hips.length === 2) rest.quadril = { x: (hips[0].x + hips[1].x) / 2, y: Math.min(hips[0].y, hips[1].y) - k * 1.5 };
  else if (hips.length === 1) rest.quadril = { x: rest.quadril.x, y: hips[0].y - k * 1.5 };
  else if (!body || (loose.legs && !body.sureLegs)) doubt.add('quadril');
  if (rest.quadril.y < rest.pescoco.y + k * 6) rest.quadril = { x: rest.quadril.x, y: rest.pescoco.y + Math.max(k * 22, 24) };
  rest.peito = lerp(rest.quadril, rest.pescoco, 0.5);
  const headBox = has('cabeca') ? maskBox(parts.get('cabeca')!) : null;
  rest.topo = headBox ? { x: headBox.x + headBox.w / 2, y: headBox.y } : loose.head && body ? { x: rest.pescoco.x, y: Math.min(body.box.y, rest.pescoco.y - 8) } : { x: rest.pescoco.x, y: rest.pescoco.y - k * 24 };
  if (headBox && rest.topo.y > rest.pescoco.y - 8) rest.topo = { x: rest.pescoco.x, y: rest.pescoco.y - Math.max(headBox.h, 24) };

  const mid = (rest.pescoco.x + rest.quadril.x) / 2;
  const wide = body ? body.wide : k * 24;
  // De que lado da tela está o "esquerdo" do personagem (de costume, à direita).
  const sideOf = (s: Side, p: PartId, q: PartId): number => {
    const a = pv(p);
    const o = pv(q);
    if (a && o) return a.x === o.x ? (s === 'esq' ? 1 : -1) : a.x > o.x ? 1 : -1;
    if (a && Math.abs(a.x - mid) > wide * 0.15) return a.x > mid ? 1 : -1;
    if (o && Math.abs(o.x - mid) > wide * 0.15) return o.x > mid ? -1 : 1;
    return s === 'esq' ? 1 : -1;
  };

  for (const s of SIDES) {
    const o: Side = s === 'esq' ? 'dir' : 'esq';
    // --- braço
    const J = [`ombro-${s}`, `cotovelo-${s}`, `pulso-${s}`, `dedos-${s}`];
    const seg: PartId[] = [`braco-${s}`, `antebraco-${s}`, `mao-${s}`];
    const g = sideOf(s, `braco-${s}`, `braco-${o}`);
    const torsoH = rest.quadril.y - rest.pescoco.y;
    const top = pv(seg[0]);
    const shoulder = top ? { x: top.x, y: top.y } : { x: rest.pescoco.x + (g * wide) / 2 - g * wide * 0.08, y: rest.pescoco.y + torsoH * 0.16 };
    const armLen = torsoH * 1.15;
    if (!seg.some(has)) {
      // O braço ainda está no tronco: procura a mão de cada lado, até um pouco abaixo do quadril.
      let hand: Pt | null = null;
      if (trunk && loose.arms) {
        let best = wide * 0.75;
        for (const p of points(trunk)) {
          if (p.y < rest.pescoco.y - torsoH * 0.6 || p.y > rest.quadril.y + torsoH * 0.2) continue;
          if (p.y < rest.pescoco.y && Math.abs(p.x - rest.pescoco.x) < wide) continue;
          const d = (p.x - mid) * g;
          if (d > best) {
            best = d;
            hand = p;
          }
        }
      }
      doubt.add(J[0]);
      doubt.add(J[1]);
      if (hand) {
        // Um pouco para dentro do desenho (o ponto mais longe está na borda).
        const h = lerp(hand, shoulder, 0.04);
        // Só o que passa do lado do tronco: o braço.
        const ps = points(trunk!).filter((p) => (p.x - mid) * g > wide * 0.5);
        const L = dist(h, shoulder);
        rest[J[0]] = shoulder;
        rest[J[1]] = ring(ps, shoulder, L * 0.45, 6, lerp(shoulder, h, 0.45));
        rest[J[2]] = ring(ps, shoulder, L * 0.82, 6, lerp(shoulder, h, 0.82));
        rest[J[3]] = h;
      } else {
        rest[J[0]] = shoulder;
        rest[J[1]] = { x: shoulder.x + g * armLen * 0.12, y: shoulder.y + armLen * 0.42 };
        rest[J[2]] = { x: shoulder.x + g * armLen * 0.14, y: shoulder.y + armLen * 0.8 };
        rest[J[3]] = { x: shoulder.x + g * armLen * 0.14, y: shoulder.y + armLen };
        doubt.add(J[2]);
      }
    } else chain(J, seg, shoulder, [0.45, 0.82, 1], { x: g * armLen * 0.14, y: armLen });
    if (!top && seg.some(has)) doubt.add(J[0]);

    // --- perna
    const K = [`perna-${s}`, `joelho-${s}`, `tornozelo-${s}`, `ponta-${s}`];
    const leg: PartId[] = [`coxa-${s}`, `canela-${s}`, `pe-${s}`];
    const lg = sideOf(s, `coxa-${s}`, `coxa-${o}`);
    const lp = pv(leg[0]);
    const floor = C.y + C.h;
    const hipPt = lp ? { x: lp.x, y: lp.y } : { x: rest.quadril.x + lg * wide * 0.22, y: rest.quadril.y + k * 1.5 };
    if (!leg.some(has)) {
      const len = Math.max(k * 8, floor - hipPt.y);
      const lr = body?.legRuns ?? [];
      const at = (y: number): number | null => {
        if (!body?.sureLegs) return null;
        const n = lr.reduce((q, r) => (Math.abs(r.y - y) < Math.abs(q.y - y) ? r : q), lr[0]);
        return n.x[lg > 0 ? 1 : 0];
      };
      const ky = hipPt.y + len * 0.48;
      const ay = hipPt.y + len * 0.88;
      const ax = at(ay - len * 0.06) ?? hipPt.x + lg * k;
      rest[K[0]] = body?.sureLegs ? { x: (hipPt.x + (at(hipPt.y) ?? hipPt.x)) / 2, y: hipPt.y } : hipPt;
      rest[K[1]] = { x: at(ky) ?? hipPt.x + lg * k * 0.5, y: ky };
      rest[K[2]] = { x: ax, y: ay };
      rest[K[3]] = { x: ax + lg * len * 0.08, y: floor - len * 0.03 };
      doubt.add(K[1]);
      if (!body?.sureLegs) doubt.add(K[0]);
    } else chain(K, leg, hipPt, [0.46, 0.86, 1], { x: lg * k * 6, y: k * 38 });
    if (!lp && leg.some(has)) doubt.add(K[0]);
  }

  /** Um membro com camada própria: os pontos de giro das partes que existem e, no resto, o meio da mancha. */
  function chain(J: JointId[], seg: PartId[], from: Pt, fr: number[], usual: Pt) {
    rest[J[0]] = from;
    let i = 0;
    while (i < 3) {
      const m = parts.get(seg[i]);
      const start = rest[J[i]];
      // Até a próxima parte com camada própria.
      let e = i + 1;
      while (e < 3 && !parts.get(seg[e])) e++;
      const base = i ? fr[i - 1] : 0;
      const nextPv = e < 3 ? pv(seg[e]) : undefined;
      if (nextPv) {
        // A parte seguinte diz onde esta acaba; as juntas no meio ficam no caminho.
        const end = { x: nextPv.x, y: nextPv.y };
        for (let j = i + 1; j < e; j++) {
          const t = (fr[j - 1] - base) / (fr[e - 1] - base);
          rest[J[j]] = m ? ring(points(m), start, dist(start, end) * t, 6, lerp(start, end, t)) : lerp(start, end, t);
          doubt.add(J[j]);
        }
        rest[J[e]] = end;
      } else {
        const f = Array.from({ length: 3 - i }, (_, n) => (fr[i + n] - base) / (1 - base));
        const at = m ? along(m, start, f) : f.map((t) => ({ x: start.x + usual.x * t * (1 - base), y: start.y + usual.y * t * (1 - base) }));
        at.forEach((p, n) => {
          rest[J[i + 1 + n]] = p;
          // A dobra de um membro inteiro é palpite; a ponta é onde o desenho acaba.
          if (n === 0 && at.length > 1) doubt.add(J[i + 1]);
          if (!m) doubt.add(J[i + 1 + n]);
        });
        break;
      }
      i = e;
    }
  }

  if (kind === 'voador') {
    for (const s of SIDES) {
      const o: Side = s === 'esq' ? 'dir' : 'esq';
      const m = parts.get(`asa-${s}`);
      const p = pv(`asa-${s}`);
      const g = p && pv(`asa-${o}`) ? sideOf(s, `asa-${s}`, `asa-${o}`) : p ? (p.x >= mid ? 1 : -1) : s === 'esq' ? 1 : -1;
      const h = rest.quadril.y - rest.pescoco.y;
      const start = p ? { x: p.x, y: p.y } : { x: rest.pescoco.x + g * wide * 0.35, y: rest.pescoco.y + h * 0.25 };
      rest[`asa-${s}`] = start;
      if (m) [rest[`dobra-${s}`], rest[`pena-${s}`]] = along(m, start, [0.5, 1]);
      else {
        rest[`dobra-${s}`] = { x: start.x + g * h * 0.9, y: start.y - h * 0.45 };
        rest[`pena-${s}`] = { x: start.x + g * h * 1.6, y: start.y };
        doubt.add(`asa-${s}`);
        doubt.add(`pena-${s}`);
      }
      doubt.add(`dobra-${s}`);
    }
  }
  if (view === 'lado') sideways();
  return finish(kind, rest, doubt, input, view, face);

  /**
   * De perfil os dois ombros ficam um atrás do outro, no meio do corpo, e os
   * dois quadris também; os pés apontam para onde ele olha.
   */
  function sideways() {
    const h = rest.quadril.y - rest.pescoco.y;
    const mass = (y: number, wide1: number): number | null => {
      // O meio da perna nesta altura (as duas juntas numa mancha só).
      const rr = runs(all, Math.round(y / all.step)).filter(([a, c]) => Math.abs(((a + c) / 2) * all.step - rest.quadril.x) < wide1);
      return rr.length ? ((rr[0][0] + rr[rr.length - 1][1]) / 2) * all.step : null;
    };
    const floor = C.y + C.h;
    for (const s of SIDES) {
      if (!pv(`braco-${s}`)) {
        const to = { x: rest.pescoco.x, y: rest.pescoco.y + h * 0.16 };
        rest[`ombro-${s}`] = to;
        // Sem mão à vista: o braço está caído na frente do corpo.
        if (doubt.has(`pulso-${s}`)) {
          for (const [j, dx, dy] of [['cotovelo', 0, 0.42], ['pulso', 0.06, 0.8], ['dedos', 0.09, 1]] as const) rest[`${j}-${s}`] = { x: to.x + face * h * dx, y: to.y + h * 1.15 * dy };
        }
      }
      const own = has(`coxa-${s}`) || has(`canela-${s}`) || has(`pe-${s}`);
      if (!pv(`coxa-${s}`)) rest[`perna-${s}`] = { x: rest.quadril.x, y: rest[`perna-${s}`].y };
      if (!own && !body?.sureLegs) {
        const K = rest[`joelho-${s}`];
        const A = rest[`tornozelo-${s}`];
        rest[`joelho-${s}`] = { x: mass(K.y, wide) ?? rest.quadril.x, y: K.y };
        rest[`tornozelo-${s}`] = { x: mass(A.y - C.h * 0.02, wide) ?? rest.quadril.x, y: A.y };
      }
      if (!own) {
        // A ponta do pé: até onde o desenho vai, do lado para onde ele olha.
        const A = rest[`tornozelo-${s}`];
        const len = Math.max(k * 8, floor - rest[`perna-${s}`].y);
        const y = floor - len * 0.05;
        const run = runs(all, Math.round(y / all.step)).map(([a, c]) => [a * all.step, c * all.step]).find(([a, c]) => A.x >= a - k * 3 && A.x <= c + k * 3);
        const edge = run ? (face > 0 ? run[1] : run[0]) - face * k : A.x + face * len * 0.16;
        rest[`ponta-${s}`] = { x: (edge - A.x) * face > len * 0.05 ? edge : A.x + face * len * 0.12, y: floor - len * 0.03 };
      }
    }
  }
}

/** O trecho cheio da coluna `x` que passa por `y` (em blocos): [topo, fim). */
function column(m: Mask, x: number, y: number): [number, number] | null {
  if (x < 0 || x >= m.w || y < 0 || y >= m.h || !m.on[y * m.w + x]) return null;
  let a = y;
  let b = y + 1;
  while (a > 0 && m.on[(a - 1) * m.w + x]) a--;
  while (b < m.h && m.on[b * m.w + x]) b++;
  return [a, b];
}

/**
 * Lê um bicho de lado desenhado inteiro: sobe por cada pata até ela entrar na
 * barriga, põe a coluna perto das costas e acha as pontas da cabeça e do rabo.
 */
function readQuad(m: Mask, out: Rest, legs: Record<string, number>, face: number, floor: number): boolean {
  const rest: Rest = {};
  const S = m.step;
  const px = (b: number) => (b + 0.5) * S;
  const tops: { id: string; belly: number; back: number; x: number }[] = [];
  for (const [ankle, x0] of Object.entries(legs)) {
    let y = Math.round(floor / S);
    let run = runs(m, y).find(([a, b]) => x0 / S >= a - 1 && x0 / S <= b);
    if (!run) return false;
    const wide = run[1] - run[0];
    const path: Pt[] = [];
    while (run && run[1] - run[0] <= wide * 1.9 + 2 && y > 0) {
      const c: number = (run[0] + run[1]) / 2;
      path.push({ x: c * S, y: px(y) });
      y--;
      run = runs(m, y).find(([a, b]) => c >= a && c <= b);
    }
    if (path.length < 6 || !run) return false;
    const top = path[path.length - 1];
    const col = column(m, Math.min(m.w - 1, Math.floor(top.x / S)), y);
    if (!col) return false;
    tops.push({ id: ankle, belly: top.y, back: px(col[0]), x: top.x });
    const [hip, knee, tip] = ankle.startsWith('pulso') ? ['ombro', 'cotovelo', 'dedos'] : ['perna', 'joelho', 'ponta'];
    const s = ankle.slice(-4);
    const at = path[Math.floor(path.length * 0.62)];
    rest[hip + s] = { x: top.x, y: top.y - Math.min(top.y - px(col[0]), path.length * S) * 0.45 };
    rest[knee + s] = at;
    rest[ankle] = path[0];
    // A sola: o bloco mais baixo da pata.
    let low = Math.round(floor / S);
    const cx = Math.floor(x0 / S);
    while (low + 1 < m.h && m.on[(low + 1) * m.w + cx]) low++;
    rest[tip + s] = { x: path[0].x + face * wide * S * 0.3, y: px(low) - S };
  }
  const mean = (list: typeof tops, k: 'belly' | 'back' | 'x') => list.reduce((a, t) => a + t[k], 0) / list.length;
  const F = tops.filter((t) => t.id.startsWith('pulso'));
  const B = tops.filter((t) => t.id.startsWith('tornozelo'));
  const spine = (x: number, belly: number): Pt | null => {
    // Entre as patas a barriga é mais alta: sobe até achar o corpo.
    const c = Math.min(m.w - 1, Math.max(0, Math.floor(x / S)));
    for (let y = Math.floor(belly / S) - 2; y >= 0; y--) {
      const col = column(m, c, y);
      if (col) return { x, y: px(col[0]) + (y * S - px(col[0])) * 0.3 };
    }
    return null;
  };
  const belly = Math.min(mean(F, 'belly'), mean(B, 'belly'));
  const hip = spine(mean(B, 'x'), belly);
  const neck = spine(mean(F, 'x'), belly);
  const mid = spine((mean(B, 'x') + mean(F, 'x')) / 2, belly);
  if (!hip || !neck || !mid) return false;
  rest.quadril = hip;
  rest.pescoco = neck;
  rest.peito = mid;
  const thick = belly - mean(tops, 'back');
  const cut = (from: Pt, dir: number): Mask => {
    const o = emptyMask(m.w * S, m.h * S, S);
    for (let i = 0; i < m.on.length; i++) if (m.on[i] && (px(i % m.w) - from.x) * dir > 0 && px(Math.floor(i / m.w)) < belly) o.on[i] = 1;
    return o;
  };
  const [nape, nose] = along(cut(neck, face), neck, [0.55, 0.95]);
  if (dist(nose, neck) > thick * 0.5) {
    rest.nuca = nape;
    rest.topo = nose;
  }
  const [a, b, c] = along(cut(hip, -face), hip, [0.4, 0.7, 0.97]);
  if (dist(c, hip) > thick * 0.9) {
    rest['rabo-1'] = a;
    rest['rabo-2'] = b;
    rest['rabo-3'] = c;
  }
  Object.assign(out, rest);
  return true;
}

/** Acha as juntas de um bicho de quatro patas, de lado. */
function fitQuad(input: FitInput, view: View, want?: Facing): Fit {
  const { parts, pivots } = input;
  const all = emptyMask(input.W, input.H, 4);
  for (const m of parts.values()) addMask(all, m);
  const C = maskBox(all) ?? { x: input.W * 0.2, y: input.H * 0.2, w: input.W * 0.6, h: input.H * 0.6 };
  const doubt = new Set<JointId>();
  // Para onde ele olha: a cabeça separada diz; senão, o lado com mais desenho no alto.
  const head = parts.get('cabeca');
  const hb = head && maskBox(head);
  let face: Facing = 1;
  if (want) face = want;
  else if (hb) face = hb.x + hb.w / 2 >= C.x + C.w / 2 ? 1 : -1;
  else {
    let sum = 0;
    for (const p of points(all)) if (p.y < C.y + C.h * 0.35) sum += p.x - (C.x + C.w / 2);
    face = sum >= 0 ? 1 : -1;
  }
  const side = view === 'lado';
  const T = VIEW_TEMPLATE.quadrupede[view];
  const rest: Rest = {};
  const [x0, x1, y0, y1] = side ? [4, 94, 18, 96] : [32, 68, view === 'frente' ? 8 : 5, 96];
  for (const j of RIGS.quadrupede.joints) {
    const t = T[j.id];
    const u = Math.min(1, Math.max(0, (t.x - x0) / (x1 - x0)));
    rest[j.id] = { x: !side || face > 0 ? C.x + C.w * u : C.x + C.w * (1 - u), y: C.y + (C.h * (t.y - y0)) / (y1 - y0) };
  }
  // Patas: as manchas de baixo, da frente para trás.
  const cuts = runs(all, Math.round((C.y + C.h * 0.86) / all.step)).map(([a, b]) => ((a + b) / 2) * all.step);
  const front = cuts.length ? (face > 0 ? [...cuts].sort((a, b) => b - a) : [...cuts].sort((a, b) => a - b)) : [];
  const use: Partial<Record<string, number>> = {};
  if (!side) {
    // De frente e de costas: as patas de perto ficam por fora; as de longe, no meio (ou escondidas).
    const [far, close] = view === 'frente' ? ['tornozelo', 'pulso'] : ['pulso', 'tornozelo'];
    const xs = [...cuts].sort((a, b) => b - a);
    if (xs.length >= 2) {
      use[`${close}-esq`] = xs[0];
      use[`${close}-dir`] = xs[xs.length - 1];
      if (xs.length >= 4) [use[`${far}-esq`], use[`${far}-dir`]] = [xs[1], xs[xs.length - 2]];
    }
  } else if (front.length >= 4) [use['pulso-esq'], use['pulso-dir'], use['tornozelo-esq'], use['tornozelo-dir']] = front;
  else if (front.length >= 2) {
    use['pulso-esq'] = use['pulso-dir'] = front[0];
    use['tornozelo-esq'] = use['tornozelo-dir'] = front[front.length - 1];
  }
  // Patas ainda no desenho do corpo: dá para subir por elas.
  const whole = parts.get('tronco');
  const read = side && !!whole && front.length >= 4 && !SIDES.some((s) => parts.has(`braco-${s}`) || parts.has(`coxa-${s}`)) && readQuad(whole, rest, use as Record<string, number>, face, C.y + C.h * 0.86);
  const LIMBS: [JointId[], PartId[]][] = SIDES.flatMap((s): [JointId[], PartId[]][] => [
    [[`ombro-${s}`, `cotovelo-${s}`, `pulso-${s}`, `dedos-${s}`], [`braco-${s}`, `antebraco-${s}`, `mao-${s}`]],
    [[`perna-${s}`, `joelho-${s}`, `tornozelo-${s}`, `ponta-${s}`], [`coxa-${s}`, `canela-${s}`, `pe-${s}`]],
  ]);
  for (const [J, seg] of LIMBS) {
    const m = parts.get(seg[0]);
    const p = pivots.get(seg[0]);
    if (m && p) {
      rest[J[0]] = { x: p.x, y: p.y };
      const mid = parts.get(seg[1]);
      const mp = pivots.get(seg[1]);
      if (mid && mp) {
        rest[J[1]] = { x: mp.x, y: mp.y };
        const end = parts.get(seg[2]);
        const ep = pivots.get(seg[2]);
        if (end && ep) {
          rest[J[2]] = { x: ep.x, y: ep.y };
          [rest[J[3]]] = along(end, rest[J[2]], [1]);
        } else [rest[J[2]], rest[J[3]]] = along(mid, rest[J[1]], [0.75, 1]);
      } else {
        [rest[J[1]], rest[J[2]], rest[J[3]]] = along(m, rest[J[0]], [0.48, 0.86, 1]);
        doubt.add(J[1]);
      }
      continue;
    }
    if (read) {
      doubt.add(J[1]);
      continue;
    }
    const x = use[J[2]];
    if (x !== undefined) {
      const dx = x - rest[J[2]].x;
      rest[J[1]] = { x: rest[J[1]].x + dx * 0.6, y: rest[J[1]].y };
      rest[J[2]] = { x, y: rest[J[2]].y };
      rest[J[3]] = { x: rest[J[3]].x + dx, y: rest[J[3]].y };
      rest[J[0]] = { x: rest[J[0]].x + dx * 0.4, y: rest[J[0]].y };
    }
    doubt.add(J[0]);
    doubt.add(J[1]);
    if (x === undefined || front.length < 4) doubt.add(J[2]);
  }
  const neck = pivots.get('pescoco');
  if (neck && parts.has('pescoco')) rest.pescoco = { x: neck.x, y: neck.y };
  else doubt.add('pescoco');
  const hp = pivots.get('cabeca');
  if (hb && hp) {
    // A nuca é a ponta da cabeça mais perto do corpo; de frente é o alto dela, e de costas o começo.
    if (!side) {
      const [a, b] = view === 'frente' ? [0.15, 0.85] : [0.9, 0.05];
      rest.nuca = { x: hb.x + hb.w / 2, y: hb.y + hb.h * a };
      rest.topo = { x: hb.x + hb.w / 2, y: hb.y + hb.h * b };
    } else {
    rest.nuca = { x: face > 0 ? hb.x + hb.w * 0.2 : hb.x + hb.w * 0.8, y: hb.y + hb.h * 0.6 };
    if (hp.sure) rest.nuca = { x: hp.x, y: hp.y };
    rest.topo = { x: face > 0 ? hb.x + hb.w * 0.95 : hb.x + hb.w * 0.05, y: hb.y + hb.h * 0.6 };
    }
  } else {
    doubt.add('nuca');
    if (!read) doubt.add('topo');
  }
  const tail = parts.get('rabo');
  const tp = pivots.get('rabo');
  if (tail && tp) {
    const [a, b, c] = along(tail, { x: tp.x, y: tp.y }, [0.34, 0.67, 1]);
    rest['rabo-1'] = a;
    rest['rabo-2'] = b;
    rest['rabo-3'] = c;
  } else {
    doubt.add('rabo-1');
    if (!read) doubt.add('rabo-3');
  }
  return finish('quadrupede', rest, doubt, input, view, side ? face : (want ?? 1));
}

/** Juntas dentro da folha, arredondadas e sem duas no mesmo lugar (um osso de tamanho zero não gira). */
function finish(kind: RigKind, rest: Rest, doubt: Set<JointId>, input: FitInput, view: View, face: Facing): Fit {
  const out: Rest = {};
  for (const j of RIGS[kind].joints) {
    const p = rest[j.id];
    const fin = p && Number.isFinite(p.x) && Number.isFinite(p.y) ? p : { x: input.W / 2, y: input.H / 2 };
    out[j.id] = { x: Math.round(Math.min(input.W, Math.max(0, fin.x))), y: Math.round(Math.min(input.H, Math.max(0, fin.y))) };
  }
  for (const b of RIGS[kind].bones) {
    if (dist(out[b.a], out[b.b]) >= 6) continue;
    const up = RIGS[kind].bones.find((x) => x.b === b.a);
    const a = up ? Math.atan2(out[up.b].y - out[up.a].y, out[up.b].x - out[up.a].x) : Math.PI / 2;
    out[b.b] = { x: Math.round(out[b.a].x + Math.cos(a) * 16), y: Math.round(out[b.a].y + Math.sin(a) * 16) };
    doubt.add(b.b);
  }
  return { rest: out, doubts: RIGS[kind].joints.filter((j) => doubt.has(j.id)).map((j) => j.id), view, face };
}

/** A parte em que cada uma se prende, para achar onde elas se encontram. */
const HOLDS: Partial<Record<PartId, PartId[]>> = {
  cabeca: ['pescoco', 'tronco'],
  pescoco: ['tronco'],
  rabo: ['tronco'],
  'asa-esq': ['tronco'],
  'asa-dir': ['tronco'],
  'braco-esq': ['tronco'],
  'braco-dir': ['tronco'],
  'antebraco-esq': ['braco-esq'],
  'antebraco-dir': ['braco-dir'],
  'mao-esq': ['antebraco-esq'],
  'mao-dir': ['antebraco-dir'],
  'coxa-esq': ['tronco'],
  'coxa-dir': ['tronco'],
  'canela-esq': ['coxa-esq'],
  'canela-dir': ['coxa-dir'],
  'pe-esq': ['canela-esq'],
  'pe-dir': ['canela-dir'],
};

/** Quantos blocos cada bloco está longe da mancha (0 dentro dela), até `max`. */
function away(m: Mask, max: number): Uint8Array {
  const d = new Uint8Array(m.on.length).fill(255);
  let front: number[] = [];
  for (let i = 0; i < m.on.length; i++) {
    if (m.on[i]) {
      d[i] = 0;
      front.push(i);
    }
  }
  for (let k = 1; k <= max && front.length; k++) {
    const nextFront: number[] = [];
    for (const i of front) {
      const x = i % m.w;
      for (const j of [x > 0 ? i - 1 : -1, x < m.w - 1 ? i + 1 : -1, i - m.w, i + m.w]) {
        if (j < 0 || j >= d.length || d[j] !== 255) continue;
        d[j] = k;
        nextFront.push(j);
      }
    }
    front = nextFront;
  }
  return d;
}

/**
 * Onde a parte encosta na de cima (ou fica por cima dela): o meio desse
 * encontro, um pouco para dentro da parte. null se estão longe, ou se a parte
 * está quase toda na frente da outra (aí o encontro não diz nada).
 */
export function meet(m: Mask, up: Mask): Pt | null {
  const d = away(up, 12);
  let least = 255;
  let total = 0;
  let inside = 0;
  for (let i = 0; i < m.on.length; i++) {
    if (!m.on[i]) continue;
    total++;
    if (d[i] === 0) inside++;
    least = Math.min(least, d[i]);
  }
  if (least === 255 || inside > total * 0.45) return null;
  const reach = inside > 6 ? 0 : least + 2;
  let n = 0, x = 0, y = 0, cx = 0, cy = 0;
  for (let i = 0; i < m.on.length; i++) {
    if (!m.on[i]) continue;
    const px = ((i % m.w) + 0.5) * m.step;
    const py = (Math.floor(i / m.w) + 0.5) * m.step;
    cx += px;
    cy += py;
    if (d[i] > reach) continue;
    n++;
    x += px;
    y += py;
  }
  return lerp({ x: x / n, y: y / n }, { x: cx / total, y: cy / total }, inside > 6 ? 0.04 : 0.1);
}

export function fitRig(raw: FitInput): Fit {
  // Um palpite pelo retângulo erra em braços tortos: o encontro das duas manchas acerta mais.
  const pivots = new Map(raw.pivots);
  for (const [p, v] of raw.pivots) {
    const m = raw.parts.get(p);
    const up = HOLDS[p]?.map((q) => raw.parts.get(q)).find(Boolean);
    const at = !v.sure && m && up ? meet(m, up) : null;
    if (at) pivots.set(p, { ...at, sure: false });
  }
  const input = { ...raw, pivots };
  const guess = guessView(input);
  const view = raw.view ?? guess.view;
  const face = raw.face ?? guess.face;
  return input.kind === 'quadrupede' ? fitQuad(input, view, raw.face) : fitBiped(input, view, face);
}

/**
 * Palpite de como o personagem foi desenhado. De perfil, os pés e o rosto
 * apontam para o mesmo lado; de frente, cada pé vai para o seu. As costas não
 * dão para adivinhar pela silhueta: aí a pessoa escolhe.
 */
export function guessView(input: FitInput): { view: View; face: Facing } {
  const all = emptyMask(input.W, input.H, 4);
  for (const m of input.parts.values()) addMask(all, m);
  const C = maskBox(all);
  if (!C) return { view: input.kind === 'quadrupede' ? 'lado' : 'frente', face: 1 };
  if (input.kind === 'quadrupede') return { view: C.w >= C.h * 0.85 ? 'lado' : 'frente', face: 1 };
  // Quanto o pé passa do tornozelo, somando os dois lados.
  const mean = (from: number, to: number) => {
    let n = 0;
    let x = 0;
    let rows = 0;
    let parts = 0;
    for (let y = Math.round((C.y + C.h * from) / all.step); y < (C.y + C.h * to) / all.step; y++) {
      const rr = runs(all, y);
      if (!rr.length) continue;
      rows++;
      parts += rr.length;
      for (const [a, b] of rr) {
        n += b - a;
        x += ((a + b) / 2) * (b - a);
      }
    }
    return n ? { x: (x / n) * all.step, w: (n / parts) * all.step, rows } : null;
  };
  const shin = mean(0.84, 0.9);
  const foot = mean(0.95, 1);
  const shift = shin && foot ? (foot.x - shin.x) / Math.max(shin.w, C.h * 0.02) : 0;
  const head = input.parts.get('cabeca');
  const hb = head && maskBox(head);
  const marks = [...(input.marks?.eyes ?? []), ...(input.marks?.other ?? [])];
  let look = 0;
  if (hb && marks.length) look = marks.reduce((s, m) => s + (m.x + m.w / 2 - hb.x - hb.w / 2) / (hb.w / 2), 0) / marks.length;
  const face: Facing = (Math.abs(look) > 0.12 ? look : shift) < 0 ? -1 : 1;
  // Ombros ou quadris bem separados: dá para ver os dois lados do corpo.
  const trunk = input.parts.get('tronco');
  const tb = trunk && maskBox(trunk);
  const apart = (p: 'braco' | 'coxa', k: number) => {
    const a = input.parts.has(`${p}-esq`) && input.pivots.get(`${p}-esq`);
    const b = input.parts.has(`${p}-dir`) && input.pivots.get(`${p}-dir`);
    return !!a && !!b && !!tb && Math.abs(a.x - b.x) > tb.w * k;
  };
  if (apart('braco', 0.5) || apart('coxa', 0.4)) return { view: 'frente', face };
  if (hb && marks.length) return { view: Math.abs(look) > 0.28 ? 'lado' : 'frente', face };
  return { view: Math.abs(shift) > 0.22 ? 'lado' : 'frente', face };
}
