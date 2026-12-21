// Câmera da folha: zoom, mover e girar com dois dedos.
// A vista leva um ponto da folha para a tela: tela = R(rot)·escala·folha + (tx, ty).

export interface View {
  tx: number;
  ty: number;
  scale: number;
  /** Radianos. */
  rot: number;
}

export interface Pt {
  x: number;
  y: number;
}

export const MIN_SCALE = 0.05;
export const MAX_SCALE = 16;
const SNAP = (6 * Math.PI) / 180;

export function toScreen(v: View, p: Pt): Pt {
  const c = Math.cos(v.rot) * v.scale;
  const s = Math.sin(v.rot) * v.scale;
  return { x: c * p.x - s * p.y + v.tx, y: s * p.x + c * p.y + v.ty };
}

export function toSheet(v: View, p: Pt): Pt {
  const x = p.x - v.tx;
  const y = p.y - v.ty;
  const c = Math.cos(-v.rot) / v.scale;
  const s = Math.sin(-v.rot) / v.scale;
  return { x: c * x - s * y, y: s * x + c * y };
}

/** Folha inteira centralizada na área, com margem. */
export function fit(sheetW: number, sheetH: number, areaW: number, areaH: number, margin = 24): View {
  const scale = Math.max(MIN_SCALE, Math.min((areaW - margin * 2) / sheetW, (areaH - margin * 2) / sheetH));
  return { scale, rot: 0, tx: (areaW - sheetW * scale) / 2, ty: (areaH - sheetH * scale) / 2 };
}

/**
 * Gesto de dois dedos: os dedos começaram em a0, b0 com a vista v0 e agora
 * estão em a1, b1. Devolve a vista que mantém a folha "presa" aos dedos.
 */
export function pinch(v0: View, a0: Pt, b0: Pt, a1: Pt, b1: Pt): View {
  const d0 = Math.hypot(b0.x - a0.x, b0.y - a0.y);
  const d1 = Math.hypot(b1.x - a1.x, b1.y - a1.y);
  let ds = d0 > 1 ? d1 / d0 : 1;
  const scale = clamp(v0.scale * ds, MIN_SCALE, MAX_SCALE);
  ds = scale / v0.scale;
  const dr = d0 > 1 && d1 > 1 ? Math.atan2(b1.y - a1.y, b1.x - a1.x) - Math.atan2(b0.y - a0.y, b0.x - a0.x) : 0;
  // Gira e escala em volta do meio dos dedos.
  const m0 = { x: (a0.x + b0.x) / 2, y: (a0.y + b0.y) / 2 };
  const m1 = { x: (a1.x + b1.x) / 2, y: (a1.y + b1.y) / 2 };
  const c = Math.cos(dr) * ds;
  const s = Math.sin(dr) * ds;
  const ox = v0.tx - m0.x;
  const oy = v0.ty - m0.y;
  return { scale, rot: v0.rot + dr, tx: m1.x + c * ox - s * oy, ty: m1.y + s * ox + c * oy };
}

/** Arrastar com um dedo. */
export function pan(v: View, dx: number, dy: number): View {
  return { ...v, tx: v.tx + dx, ty: v.ty + dy };
}

/** Zoom em volta de um ponto da tela (roda do mouse, botões). */
export function zoomAt(v: View, p: Pt, factor: number): View {
  return pinch(v, p, { x: p.x + 100, y: p.y }, p, { x: p.x + 100 * factor, y: p.y });
}

/** Ao soltar: se a folha ficou quase reta (a menos de 6° de 0°, 90°…), endireita em volta de `pivot`. */
export function snapRotation(v: View, pivot: Pt): View {
  const quarter = Math.PI / 2;
  const target = Math.round(v.rot / quarter) * quarter;
  const diff = target - v.rot;
  if (Math.abs(diff) > SNAP || diff === 0) return v;
  const c = Math.cos(diff);
  const s = Math.sin(diff);
  const ox = v.tx - pivot.x;
  const oy = v.ty - pivot.y;
  return { scale: v.scale, rot: normalize(target), tx: pivot.x + c * ox - s * oy, ty: pivot.y + s * ox + c * oy };
}

export function normalize(rot: number): number {
  const t = Math.PI * 2;
  let r = rot % t;
  if (r > Math.PI) r -= t;
  if (r < -Math.PI) r += t;
  return Math.abs(r) < 1e-9 ? 0 : r;
}

function clamp(v: number, lo: number, hi: number): number {
  return Math.min(hi, Math.max(lo, v));
}

/* Toques rápidos com vários dedos: dois desfazem, três refazem. */

export interface TapTracker {
  start: number;
  fingers: Map<number, { x0: number; y0: number; moved: number }>;
  max: number;
  ended: number;
}

export const TAP_MAX_MS = 320;
export const TAP_MAX_MOVE = 14;

export function tapStart(t: TapTracker | null, id: number, p: Pt, now: number): TapTracker {
  const tr = t ?? { start: now, fingers: new Map(), max: 0, ended: 0 };
  tr.fingers.set(id, { x0: p.x, y0: p.y, moved: 0 });
  tr.max = Math.max(tr.max, tr.fingers.size);
  return tr;
}

export function tapMove(t: TapTracker | null, id: number, p: Pt): void {
  const f = t?.fingers.get(id);
  if (f) f.moved = Math.max(f.moved, Math.hypot(p.x - f.x0, p.y - f.y0));
}

/**
 * Um dedo saiu. Quando o último sai, diz se foi um toque de 2 ou 3 dedos.
 * Devolve 2, 3 ou 0 (não foi toque), e se o gesto acabou.
 */
export function tapEnd(t: TapTracker, id: number, now: number, active: number): { fingers: 0 | 2 | 3; done: boolean } {
  const f = t.fingers.get(id);
  if (f && f.moved > TAP_MAX_MOVE) t.max = -99; // mexeu: não é toque
  t.ended++;
  if (active > 0) return { fingers: 0, done: false };
  const quick = now - t.start <= TAP_MAX_MS;
  const n = t.max === 2 || t.max === 3 ? t.max : 0;
  return { fingers: quick ? (n as 0 | 2 | 3) : 0, done: true };
}
