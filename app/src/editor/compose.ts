// Junta as camadas numa imagem só, de baixo para cima, como o painel mostra:
// visibilidade, opacidade, pastas, camada de cor embaixo da linha, recorte na
// camada de baixo e o personagem original.
//
// Uma "unidade" é uma camada mais as recortadas logo acima dela: elas só
// aparecem onde a de baixo tem desenho. Cada camada mostra o desenho do
// quadro `frame` (ou nada, se o quadro está vazio nela).
import { celShown, engineIds, type DrawLayer, type LayerId, type Node, type Stage, type Tree } from '../lib/layers';

export type Ctx = CanvasRenderingContext2D;

export interface Sources {
  /** Canvas com os pixels de uma camada do motor (null se ainda não existe). */
  layer(id: LayerId): HTMLCanvasElement | null;
  ref: CanvasImageSource | null;
  refSize: { w: number; h: number } | null;
  W: number;
  H: number;
  /** Quadro da animação. */
  frame: number;
  /** O que mais decide o desenho do quadro: as poses, a voz, a boca escolhida. */
  stage?: Stage | null;
  /** Como a pose mexe a camada (null: parada). */
  posed?(n: DrawLayer, id: LayerId): Posed | null;
  /** Pula o personagem original (miniatura, exportar). */
  skipRef?: boolean;
}

/** O desenho na pose: inteiro com uma matriz, ou já dobrado num canvas próprio, em (x, y), `k` vezes menor que na folha (o rascunho do arraste). */
export type Posed = { m: number[] } | { cv: HTMLCanvasElement | null; x: number; y: number; k: number };

/** Uma camada do motor pronta para pintar. */
interface Pic {
  cv: HTMLCanvasElement;
  posed: Posed | null;
}

/** Canvases de rascunho do tamanho da folha, reaproveitados. */
export class Scratch {
  private pool: HTMLCanvasElement[] = [];
  private used = 0;
  constructor(
    private W: number,
    private H: number,
  ) {}

  take(): Ctx {
    let c = this.pool[this.used];
    if (!c) {
      c = document.createElement('canvas');
      c.width = this.W;
      c.height = this.H;
      this.pool.push(c);
    }
    this.used++;
    const x = c.getContext('2d')!;
    x.setTransform(1, 0, 0, 1, 0, 0);
    x.globalAlpha = 1;
    x.globalCompositeOperation = 'source-over';
    x.clearRect(0, 0, this.W, this.H);
    return x;
  }

  give(): void {
    this.used--;
  }
}

function pic(n: DrawLayer, id: LayerId, src: Sources): Pic | null {
  const cv = src.layer(id);
  return cv && { cv, posed: src.posed?.(n, id) ?? null };
}

/** A linha da camada no quadro atual. */
function lineOf(n: DrawLayer, src: Sources): Pic | null {
  const c = celShown(n, src.frame, src.stage ?? null);
  return c ? pic(n, c.id, src) : null;
}

/** A cor da camada no quadro atual (null se escondida ou sem cor). */
function colorOf(n: DrawLayer, src: Sources): Pic | null {
  if (!n.color?.visible) return null;
  const c = celShown(n, src.frame, src.stage ?? null);
  return c?.color ? pic(n, c.color, src) : null;
}

/** Pinta a camada no lugar da pose. */
function put(ctx: Ctx, p: Pic): void {
  const q = p.posed;
  if (!q) ctx.drawImage(p.cv, 0, 0);
  else if ('m' in q) {
    ctx.save();
    ctx.transform(q.m[0], q.m[1], q.m[2], q.m[3], q.m[4], q.m[5]);
    ctx.drawImage(p.cv, 0, 0);
    ctx.restore();
  } else if (q.cv) ctx.drawImage(q.cv, q.x * q.k, q.y * q.k, q.cv.width * q.k, q.cv.height * q.k);
}

/** Unidades de uma lista (de cima para baixo), devolvidas de baixo para cima. */
export function units(list: Node[]): Node[][] {
  const out: Node[][] = [];
  for (let i = list.length - 1; i >= 0; i--) {
    const n = list[i];
    if (n.type === 'rig' || n.type === 'face') continue;
    const cur = out[out.length - 1];
    if (n.type === 'layer' && n.clip && cur && cur[0].type === 'layer') cur.push(n);
    else out.push([n]);
  }
  return out;
}

export function composeList(ctx: Ctx, list: Node[], src: Sources, s: Scratch): void {
  for (const u of units(list)) composeUnit(ctx, u, src, s);
}

export function composeUnit(ctx: Ctx, unit: Node[], src: Sources, s: Scratch): void {
  const base = unit[0];
  if (!base.visible) return;
  const clipped = unit.slice(1).filter((n) => n.visible);
  if (base.type !== 'layer' || !clipped.length) return drawNode(ctx, base, src, s);
  const x = s.take();
  drawLayerStack(x, base, src);
  for (const c of clipped) {
    if (c.type !== 'layer') continue;
    const colorCv = colorOf(c, src);
    const line = lineOf(c, src);
    x.globalCompositeOperation = 'source-atop';
    x.globalAlpha = c.opacity;
    if (colorCv) {
      const y = s.take();
      drawLayerStack(y, c, src);
      x.drawImage(y.canvas, 0, 0);
      s.give();
    } else if (line) put(x, line);
  }
  paint(ctx, x.canvas, base.opacity);
  s.give();
}

/** Camada de cor + linha, sem opacidade. */
function drawLayerStack(x: Ctx, n: DrawLayer, src: Sources) {
  const colorCv = colorOf(n, src);
  const line = lineOf(n, src);
  if (colorCv) put(x, colorCv);
  if (line) put(x, line);
}

function paint(ctx: Ctx, img: CanvasImageSource, alpha: number) {
  if (alpha <= 0) return;
  const a = ctx.globalAlpha;
  ctx.globalAlpha = a * alpha;
  ctx.drawImage(img, 0, 0);
  ctx.globalAlpha = a;
}

export function drawNode(ctx: Ctx, n: Node, src: Sources, s: Scratch): void {
  if (!n.visible) return;
  if (n.type === 'layer') {
    const colorCv = colorOf(n, src);
    const line = lineOf(n, src);
    if (colorCv && n.opacity < 1) {
      // Com cor e meio transparente: junta primeiro, senão a cor aparece através da linha.
      const x = s.take();
      drawLayerStack(x, n, src);
      paint(ctx, x.canvas, n.opacity);
      s.give();
      return;
    }
    const a = ctx.globalAlpha;
    ctx.globalAlpha = a * n.opacity;
    if (colorCv) put(ctx, colorCv);
    if (line) put(ctx, line);
    ctx.globalAlpha = a;
    return;
  }
  if (n.type === 'rig' || n.type === 'face') return;
  if (n.type === 'ref') {
    if (src.skipRef || !src.ref || !src.refSize) return;
    const r = containRect(src.refSize.w, src.refSize.h, src.W, src.H);
    const a = ctx.globalAlpha;
    ctx.globalAlpha = a * n.opacity;
    ctx.drawImage(src.ref, r.x, r.y, r.w, r.h);
    ctx.globalAlpha = a;
    return;
  }
  if (n.opacity >= 1) return composeList(ctx, n.children, src, s);
  const x = s.take();
  composeList(x, n.children, src, s);
  paint(ctx, x.canvas, n.opacity);
  s.give();
}

/** A imagem inteira dentro da folha, centralizada, sem cortar. */
export function containRect(iw: number, ih: number, W: number, H: number) {
  const k = Math.min(W / iw, H / ih);
  const w = iw * k;
  const h = ih * k;
  return { x: (W - w) / 2, y: (H - h) / 2, w, h };
}

/** Ids das camadas e de todos os desenhos (de todos os quadros) em uma lista de unidades. */
export function idsOf(us: Node[][]): Set<LayerId> {
  const out = new Set<LayerId>();
  const add = (n: Node) => {
    if (n.type === 'ref' || n.type === 'rig' || n.type === 'face') return;
    out.add(n.id);
    engineIds(n).forEach((id) => out.add(id));
    if (n.type === 'group') n.children.forEach(add);
  };
  us.forEach((u) => u.forEach(add));
  return out;
}

/** Índice da unidade da raiz que contém a camada ou o desenho `id` (-1 se nenhuma). */
export function unitOf(us: Node[][], id: LayerId | null): number {
  if (id === null) return -1;
  return us.findIndex((u) => idsOf([u]).has(id));
}

export function rootUnits(tree: Tree): Node[][] {
  return units(tree);
}
