// O que o modo guiado faz sozinho com o projeto aberto: montar o personagem
// pronto, achar as juntas e a boca, desenhar as bocas da fala e gravar o
// movimento. Nada aqui tem tela.
import { colors } from '../design/tokens';
import { castLayers, castOps, castRest, shapeOps, type Character } from '../lib/characters';
import { layerPixels, type Engine, type Scene } from '../lib/engine';
import type { LookKey } from '../lib/face';
import type { History } from '../lib/history';
import { drawLayer, findFace, findRig, insert, insertNear, remove, rigLayer, update, visibleBottomUp, walk, type DrawLayer, type LayerId, type RigLayer, type Tree } from '../lib/layers';
import { applyMotion, type Motion } from '../lib/motion';
import type { Op } from '../lib/ops';
import type { Box } from '../lib/parts';
import { findMouth, type Img } from '../lib/pixels';
import { poseAt, solve, type Pt, type Rest, type View } from '../lib/rig';
import { sketch } from '../lib/suggest';
import { buildRig } from './buildRig';

export interface Bench {
  engine: Engine;
  scene: Scene;
  hist: History;
}

const LETTERS: LookKey[] = ['A', 'E', 'O', 'U', 'M', 'F', 'L'];
const bodyOnly = (n: DrawLayer) => n.part !== 'boca';

/** As camadas do desenho da pessoa (tudo menos a boca). */
export function drawingLayers(tree: Tree): DrawLayer[] {
  const out: DrawLayer[] = [];
  walk(tree, (n) => n.type === 'layer' && bodyOnly(n) && out.push(n));
  return out;
}
export function withoutMouth(tree: Tree): Tree {
  let t = tree;
  walk(tree, (n) => {
    if (n.type === 'layer' && !bodyOnly(n)) t = remove(t, n.id);
  });
  return t;
}
const celIds = (n: DrawLayer): LayerId[] => n.cels.slice(0, 1).flatMap((c) => (c.color === undefined ? [c.id] : [c.color, c.id]));

/** Muda quando o desenho muda. */
export function keyOf(hist: History): string {
  const all = drawingLayers(hist.tree)
    .flatMap(celIds)
    .map((id) => {
      const ops = hist.opsOf(id);
      return `${id}:${ops.length}:${ops[ops.length - 1]?.seq ?? ''}`;
    })
    .join('|');
  let n = 5381;
  for (let i = 0; i < all.length; i++) n = ((n * 33) ^ all.charCodeAt(i)) >>> 0;
  return n.toString(36);
}

/** O retângulo do desenho (px da folha). */
export function inkBox({ scene, hist }: Bench): Box | null {
  let [x0, y0, x1, y1] = [Infinity, Infinity, -Infinity, -Infinity];
  for (const id of drawingLayers(hist.tree).flatMap(celIds)) {
    const b = scene.has_layer(id) ? scene.layer_bounds(id) : [];
    if (b.length < 4 || !b[2] || !b[3]) continue;
    x0 = Math.min(x0, b[0]);
    y0 = Math.min(y0, b[1]);
    x1 = Math.max(x1, b[0] + b[2]);
    y1 = Math.max(y1, b[1] + b[3]);
  }
  return x1 > x0 ? { x: x0, y: y0, w: x1 - x0, h: y1 - y0 } : null;
}

const topIndex = (tree: Tree) => (tree[0]?.type === 'ref' ? 1 : 0);

/** Acha as juntas no desenho e devolve a árvore com o esqueleto. null: não tem corpo. */
export function findJoints({ engine, scene, hist }: Bench, view?: View): Tree | null {
  let clean = withoutMouth(hist.tree);
  const old = findRig(hist.tree);
  if (old) clean = remove(clean, old.id);
  const built = buildRig(engine, scene, clean, 'bipede', 0, (n) => (n.pivot ? { ...n.pivot, auto: false } : null), view ? { view } : {});
  if (!built) return null;
  let t = hist.tree;
  walk(built.tree, (n) => {
    if (n.type === 'layer' && n.bind) t = update<DrawLayer>(t, n.id, { bind: n.bind });
  });
  const next: RigLayer = { ...rigLayer(old?.id ?? hist.newId(), 'bipede', built.rest, built.doubts, [], built.view, built.face), visible: false };
  return old ? update(t, old.id, next) : insert(t, next, null, topIndex(t));
}

const headOf = (rest: Rest) => Math.max(40, Math.hypot(rest.topo.x - rest.pescoco.x, rest.topo.y - rest.pescoco.y));

/** Um pedaço da folha como a pessoa vê (fundo branco), sem a boca do app. */
function photo({ engine, scene, hist }: Bench, box: Box): { im: Img; x: number; y: number } {
  const W = scene.width();
  const x = Math.max(0, Math.floor(box.x));
  const y = Math.max(0, Math.floor(box.y));
  const w = Math.max(1, Math.min(W, Math.ceil(box.x + box.w)) - x);
  const h = Math.max(1, Math.min(scene.height(), Math.ceil(box.y + box.h)) - y);
  const px = new Uint8ClampedArray(w * h * 4).fill(255);
  for (const id of visibleBottomUp(withoutMouth(hist.tree), 0)) {
    const src = scene.has_layer(id) ? layerPixels(engine, scene, id) : null;
    if (!src) continue;
    for (let j = 0; j < h; j++)
      for (let i = 0; i < w; i++) {
        const s = ((y + j) * W + x + i) * 4;
        const a = src[s + 3] / 255;
        if (!a) continue;
        const d = (j * w + i) * 4;
        for (let c = 0; c < 3; c++) px[d + c] = src[s + c] * a + px[d + c] * (1 - a);
      }
  }
  return { im: { w, h, px }, x, y };
}

const around = (p: Pt, head: number): Box => ({ x: p.x - head * 0.8, y: p.y - head * 0.6, w: head * 1.6, h: head * 1.2 });

/** Onde deve estar a boca: a desenhada, ou o lugar de costume. De costas, nenhuma. */
export function guessMouth(b: Bench, rig: RigLayer): Pt | null {
  if (rig.view === 'costas') return null;
  const { topo, pescoco } = rig.rest;
  const head = headOf(rig.rest);
  const k = 0.27;
  const p = { x: pescoco.x + (topo.x - pescoco.x) * k + (rig.view === 'lado' ? rig.face * head * 0.2 : 0), y: pescoco.y + (topo.y - pescoco.y) * k };
  const { im, x, y } = photo(b, around(p, head));
  const m = findMouth(im, p.x - x, p.y - y, head, 0.2);
  return m ? { x: m.box.x + m.box.w / 2 + x, y: m.box.y + m.box.h / 2 + y } : p;
}

/**
 * As bocas da fala. O desenho da pessoa não muda: cada boca cobre a dela com a
 * cor da pele e desenha por cima. Calado, aparece a que ela desenhou.
 */
export function buildFace(b: Bench, rig: RigLayer, mouth: Pt | null): void {
  const { hist, scene } = b;
  let old: DrawLayer | null = null;
  walk(hist.tree, (n) => {
    if (n.type === 'layer' && !bodyOnly(n)) old ??= n;
  });
  const was = old as DrawLayer | null;
  if (!mouth) {
    if (was) hist.setTreeQuiet(remove(hist.tree, was.id));
    return;
  }
  const head = headOf(rig.rest);
  const { im, x, y } = photo(b, around(mouth, head));
  const found = findMouth(im, mouth.x - x, mouth.y - y, head);
  const side = rig.view === 'lado' ? 0.65 : 1;
  const w = Math.min(head * 0.5, Math.max(head * 0.2, found ? found.box.w : head * 0.34 * side));
  const c = found ? { x: found.box.x + x + found.box.w / 2, y: found.box.y + y + found.box.h / 2 } : mouth;
  const box = { x: c.x - w / 2, y: c.y - w * 0.1, w, h: w * 0.2 };
  const line = Math.min(9, Math.max(4, head * 0.022));
  const seq = hist.nextSeq();
  const W = scene.width();
  const H = scene.height();
  const draw = (k: LookKey | 'base'): Op[] => {
    const s = sketch(k, 'boca', box);
    return s ? shapeOps([...s.fills, ...s.lines.map((pts) => ({ pts, color: found?.color ?? '#1a1a1a', w: line }))], seq, W, H) : [];
  };
  const p = found?.patch;
  const patch: Op[] = p ? [{ kind: 'put', seq, x: p.x + x, y: p.y + y, w: p.w, h: p.h, px: p.px }] : [];
  // Os mesmos desenhos de antes, para não gastar memória a cada ajuste.
  const rest = was?.cels[0]?.id ?? hist.newId();
  const looks = LETTERS.map((key) => ({ key, id: was?.looks?.find((l) => l.key === key)?.id ?? hist.newId() }));
  hist.replace(rest, found ? [] : draw('base'));
  for (const l of looks) hist.replace(l.id, [...patch, ...draw(l.key)]);
  const node = drawLayer(was?.id ?? rest, 'Boca', { part: 'boca', cels: [{ at: 0, len: 1, id: rest }], looks });
  const top = drawingLayers(hist.tree)[0]?.id ?? null;
  hist.setTreeQuiet(was ? update<DrawLayer>(hist.tree, was.id, node) : insertNear(hist.tree, top, node));
}

/** Troca o desenho inteiro por um personagem pronto; a voz fica. */
export function buildCast({ hist }: Bench, who: Character, W: number, H: number): Tree {
  const seq = hist.nextSeq();
  const old = new Map<string, DrawLayer>();
  walk(hist.tree, (n) => n.type === 'layer' && n.part && old.set(n.part, n));
  const layers = castLayers(who).map((l) => {
    const was = old.get(l.part);
    const id = was?.cels[0]?.id ?? hist.newId();
    hist.replace(id, castOps(l.shapes, seq, W, H));
    const looks = l.looks?.map((k) => {
      const lid = was?.looks?.find((x) => x.key === k.key)?.id ?? hist.newId();
      hist.replace(lid, castOps(k.shapes, seq, W, H));
      return { key: k.key, id: lid };
    });
    return drawLayer(was?.id ?? id, l.name, { part: l.part, cels: [{ at: 0, len: 1, id }], ...(looks ? { looks } : {}) });
  });
  const face = findFace(hist.tree);
  const rig: RigLayer = { ...rigLayer(findRig(hist.tree)?.id ?? hist.newId(), 'bipede', castRest(W, H), [], [], 'frente'), visible: false };
  return [...(face ? [face] : []), rig, ...layers];
}

/** Sem voz, o vídeo dura pelo menos isto. */
const MIN_SECS = 3;

/** Grava o movimento desde o começo, com voltas que cubram a fala toda. */
export function setMotion(tree: Tree, m: Motion, fps: number, speech: number): Tree {
  const rig = findRig(tree);
  if (!rig) return tree;
  const extra = m.id === 'acenar' ? (m.intro?.secs ?? 0) + (m.outro?.secs ?? 0) : 0;
  const need = speech ? speech + 0.3 : MIN_SECS;
  const times = m.loop ? Math.max(1, Math.ceil((need - extra) / m.main.secs - 1e-6)) : 1;
  const { keys } = applyMotion([], 0, rig, m, { fps, times, travel: false });
  // O que acontece uma vez só segura a última pose.
  const last = keys[keys.length - 1];
  const end = Math.ceil(need * fps) - 1;
  const poses = m.loop || last.at >= end ? keys : [...keys, { ...last, at: end }];
  return update<RigLayer>(tree, rig.id, { poses });
}

/**
 * O pedaço que o vídeo filma, com o personagem inteiro durante o movimento todo
 * (um pulo passa do alto da folha: em volta é branco). null: a folha já basta.
 */
export function framing(b: Bench, rig: RigLayer, W: number, H: number, tall: boolean): Box | null {
  const ink = inkBox(b);
  const xs = Object.values(rig.rest).map((p) => p.x);
  const ys = Object.values(rig.rest).map((p) => p.y);
  const pad = ink ? { l: Math.max(0, Math.min(...xs) - ink.x), r: Math.max(0, ink.x + ink.w - Math.max(...xs)), t: Math.max(0, Math.min(...ys) - ink.y), b: Math.max(0, ink.y + ink.h - Math.max(...ys)) } : { l: 0, r: 0, t: 0, b: 0 };
  let [x0, y0, x1, y1] = [Infinity, Infinity, -Infinity, -Infinity];
  const end = rig.poses[rig.poses.length - 1]?.at ?? 0;
  for (let f = 0; f <= end; f++) {
    const at = solve(rig.kind, rig.rest, poseAt(rig.poses, f)).at;
    for (const id in at) {
      x0 = Math.min(x0, at[id].x);
      x1 = Math.max(x1, at[id].x);
      y0 = Math.min(y0, at[id].y);
      y1 = Math.max(y1, at[id].y);
    }
  }
  const shape = tall ? 9 / 16 : W / H;
  if (!(x1 > x0)) return tall ? { x: (W - H * shape) / 2, y: 0, w: H * shape, h: H } : null;
  const air = H * 0.03;
  if (!tall && x0 - pad.l > air && x1 + pad.r < W - air && y0 - pad.t > air && y1 + pad.b < H - air) return null;
  const w0 = (x1 - x0 + pad.l + pad.r) * 1.1;
  const h0 = (y1 - y0 + pad.t + pad.b) * 1.1;
  const h = Math.max(H, h0, w0 / shape);
  const w = h * shape;
  // Deitado, o personagem continua onde está na folha, de um lado para o outro.
  const cx = tall || w0 > W ? (x0 - pad.l + x1 + pad.r) / 2 : W / 2;
  return { x: cx - w / 2, y: (y0 - pad.t + y1 + pad.b) / 2 - h / 2, w, h };
}

/** O molde: um corpo clarinho por baixo do desenho, do tamanho dos personagens prontos. */
export function moldPainter(W: number, H: number): (ctx: CanvasRenderingContext2D) => void {
  const thin = new Path2D('M42 -136A42 42 0 1 1 -42 -136A42 42 0 1 1 42 -136ZM-26 -80Q0 -90 26 -80Q30 -40 26 4Q0 12 -26 4Q-30 -40 -26 -80Z');
  const limbs = new Path2D('M-36 -70L-60 -44L-86 -10M36 -70L60 -44L86 -10M-15 14L-20 54L-23 106M15 14L20 54L23 106');
  return (ctx) => {
    ctx.save();
    ctx.globalAlpha = 0.14;
    ctx.strokeStyle = colors.light['reference-ink'];
    ctx.lineCap = ctx.lineJoin = 'round';
    ctx.translate(W / 2, H - 90);
    ctx.scale(2.75, 2.75);
    ctx.translate(0, -111);
    ctx.lineWidth = 5;
    ctx.stroke(thin);
    ctx.lineWidth = 19;
    ctx.stroke(limbs);
    ctx.restore();
  };
}
