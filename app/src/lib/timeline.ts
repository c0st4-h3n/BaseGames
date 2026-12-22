// Linha do tempo: cada camada de desenho tem os próprios desenhos (cels), um
// atrás do outro. Um desenho aparece do quadro `at` por `len` quadros; o que
// não tem desenho fica vazio. Todas as operações mexem só na camada escolhida
// e empurram ou puxam os desenhos seguintes dela.
import { faceFrames } from './face';
import { celAt, celShown, find, walk, type Cel, type DrawLayer, type LayerId, type Node, type RigLayer, type Stage, type Tree } from './layers';

export type CellState = 'key' | 'hold' | 'gen' | 'empty';

/** Quantos quadros tem a animação (até o fim do último desenho, da última pose ou da voz). */
export function frameCount(tree: Tree, fps = 12): number {
  let n = 1;
  walk(tree, (x) => {
    if (x.type === 'layer') for (const c of x.cels) n = Math.max(n, c.at + c.len);
    if (x.type === 'rig') for (const k of x.poses) n = Math.max(n, k.at + 1);
    if (x.type === 'face' && x.visible) n = Math.max(n, faceFrames(x, fps));
  });
  return n;
}

/** Estado de cada quadro de uma camada, para a Timeline. Com `stage`, conta o desenho que as poses e a voz seguram na tela até `total`. */
export function cells(n: DrawLayer, count: number, stage: Stage | null = null, total = 0): CellState[] {
  const out: CellState[] = Array(count).fill('empty');
  for (const c of n.cels) {
    for (let f = c.at; f < Math.min(count, c.at + c.len); f++) out[f] = f === c.at ? (c.gen ? 'gen' : 'key') : 'hold';
  }
  if (stage?.hold) for (let f = 0; f < Math.min(count, total); f++) if (out[f] === 'empty' && celShown(n, f, stage)) out[f] = 'hold';
  return out;
}

/** A trilha do esqueleto: poses gravadas, o meio gerado e a última pose segurando. */
export function rigCells(rig: RigLayer, count: number, total: number): CellState[] {
  const ks = rig.poses;
  return Array.from({ length: count }, (_, f): CellState => {
    if (!ks.length || f >= total) return 'empty';
    if (ks.some((k) => k.at === f)) return 'key';
    return f > ks[0].at && f < ks[ks.length - 1].at ? 'gen' : 'hold';
  });
}

/** Camadas de desenho de cima para baixo (as trilhas da Timeline). */
export function tracks(tree: Tree): DrawLayer[] {
  const out: DrawLayer[] = [];
  walk(tree, (x) => x.type === 'layer' && out.push(x));
  return out;
}

function mapLayer(tree: Tree, id: LayerId, fn: (n: DrawLayer) => DrawLayer): Tree {
  const go = (list: Node[]): Node[] =>
    list.map((n) => (n.id === id && n.type === 'layer' ? fn(n) : n.type === 'group' ? { ...n, children: go(n.children) } : n));
  return go(tree);
}

function layerOf(tree: Tree, id: LayerId): DrawLayer | null {
  const f = find(tree, id);
  return f && f.node.type === 'layer' ? f.node : null;
}

/** Empurra (+) ou puxa (−) os desenhos que começam em `from` ou depois. */
function shiftFrom(cels: Cel[], from: number, by: number): Cel[] {
  return cels.map((c) => (c.at >= from ? { ...c, at: c.at + by } : c));
}

export interface FrameEdit {
  tree: Tree;
  /** Quadro para ir depois da mudança. */
  frame: number;
  /** Pixels a copiar no motor [origem, destino] (duplicar). */
  copies: [LayerId, LayerId][];
}

/**
 * Desenho novo, vazio, logo depois do desenho do quadro `f` (ou no próprio `f`
 * se ali estiver vazio). Os seguintes andam um quadro.
 */
export function addCel(tree: Tree, track: LayerId, f: number, id: LayerId): FrameEdit | null {
  const n = layerOf(tree, track);
  if (!n) return null;
  const cover = celAt(n, f);
  const at = cover ? cover.at + cover.len : f;
  const cels = [...shiftFrom(n.cels, at, 1), { at, len: 1, id }].sort((a, b) => a.at - b.at);
  return { tree: mapLayer(tree, track, (x) => ({ ...x, cels })), frame: at, copies: [] };
}

/** Copia o desenho do quadro `f` para logo depois dele. `newId` dá ids novos. */
export function duplicateCel(tree: Tree, track: LayerId, f: number, newId: () => LayerId): FrameEdit | null {
  const n = layerOf(tree, track);
  const cover = n && celAt(n, f);
  if (!n || !cover) return null;
  const at = cover.at + cover.len;
  const copy: Cel = { at, len: cover.len, id: newId() };
  const copies: [LayerId, LayerId][] = [[cover.id, copy.id]];
  if (cover.color) {
    copy.color = newId();
    copies.push([cover.color, copy.color]);
  }
  const cels = [...shiftFrom(n.cels, at, cover.len), copy].sort((a, b) => a.at - b.at);
  return { tree: mapLayer(tree, track, (x) => ({ ...x, cels })), frame: at, copies };
}

/**
 * Tira o quadro `f` da camada: se tem desenho, o desenho inteiro sai (com
 * a exposição); se está vazio, só aquele quadro vazio. Os seguintes voltam.
 */
export function deleteCel(tree: Tree, track: LayerId, f: number): FrameEdit | null {
  const n = layerOf(tree, track);
  if (!n) return null;
  const cover = celAt(n, f);
  if (!cover && !n.cels.some((c) => c.at > f)) return null;
  const from = cover ? cover.at : f;
  const by = cover ? cover.len : 1;
  const cels = shiftFrom(
    n.cels.filter((c) => c !== cover),
    from + 1,
    -by,
  );
  return { tree: mapLayer(tree, track, (x) => ({ ...x, cels })), frame: from, copies: [] };
}

/** Quantos quadros o desenho do quadro `f` fica na tela (exposição), empurrando os seguintes. */
export function setHold(tree: Tree, track: LayerId, f: number, len: number): FrameEdit | null {
  const n = layerOf(tree, track);
  const cover = n && celAt(n, f);
  if (!n || !cover) return null;
  const want = Math.max(1, Math.min(48, Math.round(len)));
  if (want === cover.len) return null;
  const by = want - cover.len;
  const cels = shiftFrom(n.cels, cover.at + cover.len, by).map((c) => (c === cover ? { ...c, len: want } : c));
  return { tree: mapLayer(tree, track, (x) => ({ ...x, cels })), frame: Math.min(f, cover.at + want - 1), copies: [] };
}

/** Os dois desenhos feitos pela pessoa em volta do quadro `f`: o de antes (ou o próprio) e o seguinte; no fim, os dois últimos. */
export function tweenEnds(n: DrawLayer, f: number): { a: Cel; b: Cel } | null {
  const own = n.cels.filter((c) => !c.gen);
  if (own.length < 2) return null;
  let i = 0;
  own.forEach((c, k) => c.at <= f && (i = k));
  i = Math.min(i, own.length - 2);
  return { a: own[i], b: own[i + 1] };
}

/** Quadros livres entre `a` e `b` (segurando, vazios ou já gerados). */
export const roomBetween = (a: Cel, b: Cel): number => b.at - a.at - 1;

export interface TweenEdit extends FrameEdit {
  /** Os desenhos novos, em ordem. */
  made: Cel[];
}

/**
 * Põe `count` desenhos gerados entre `a` e `b`, no lugar dos que já estavam
 * lá. Cabendo no espaço que existe, `b` não sai do quadro dele (os do meio
 * dividem os quadros que sobram); não cabendo, `b` e os seguintes andam.
 */
export function placeTween(tree: Tree, track: LayerId, a: LayerId, b: LayerId, count: number, newId: () => LayerId, note?: Cel['tween']): TweenEdit | null {
  const n = layerOf(tree, track);
  const ca = n?.cels.find((c) => c.id === a);
  const cb = n?.cels.find((c) => c.id === b);
  if (!n || !ca || !cb || cb.at <= ca.at || count < 1) return null;
  const room = roomBetween(ca, cb);
  const push = Math.max(0, count - room);
  // Espaço dividido igual entre o primeiro desenho e os do meio.
  const span = room + push + 1;
  const start = (i: number) => ca.at + Math.round((i * span) / (count + 1));
  const made = Array.from({ length: count }, (_, i): Cel => ({ at: start(i + 1), len: start(i + 2) - start(i + 1), id: newId(), gen: true }));
  const cels = shiftFrom(n.cels.filter((c) => c === ca || c === cb || c.at < ca.at || c.at > cb.at), cb.at, push).map((c) => (c.id === a ? { ...c, len: made[0].at - c.at, tween: note } : c));
  return { tree: mapLayer(tree, track, (x) => ({ ...x, cels: [...cels, ...made].sort((p, q) => p.at - q.at) })), frame: ca.at, copies: [], made };
}

/** Um quadro gerado em que a pessoa mexeu vira desenho dela. */
export function ownCel(tree: Tree, id: LayerId | undefined): Tree {
  let track: LayerId | null = null;
  walk(tree, (x) => {
    if (x.type === 'layer' && x.cels.some((c) => c.gen && (c.id === id || c.color === id))) track = x.id;
  });
  if (track === null || id === undefined) return tree;
  return mapLayer(tree, track, (x) => ({ ...x, cels: x.cels.map(({ gen, ...c }) => (gen && c.id !== id && c.color !== id ? { ...c, gen } : c)) }));
}

/** Desenho novo no quadro vazio `f` (desenhar num quadro vazio cria o desenho ali). */
export function celHere(tree: Tree, track: LayerId, f: number, id: LayerId): Tree | null {
  const n = layerOf(tree, track);
  if (!n || celAt(n, f)) return null;
  const cels = [...n.cels, { at: f, len: 1, id }].sort((a, b) => a.at - b.at);
  return mapLayer(tree, track, (x) => ({ ...x, cels }));
}

/** Dá uma camada de cor ao desenho do quadro `f` (ela nasce quando o balde pinta). */
export function colorHere(tree: Tree, track: LayerId, f: number, id: LayerId): Tree | null {
  const n = layerOf(tree, track);
  const cover = n && celAt(n, f);
  if (!n || !cover || cover.color) return null;
  return mapLayer(tree, track, (x) => ({ ...x, cels: x.cels.map((c) => (c === cover ? { ...c, color: id } : c)) }));
}

/**
 * Desenhos vizinhos para o onion skin: os `before` anteriores e os `after`
 * seguintes ao quadro `f`, do mais perto ao mais longe. Quadros segurando o
 * mesmo desenho não contam (o vizinho é o desenho anterior de verdade).
 */
export function neighbors(n: DrawLayer, f: number, before: number, after: number): { prev: Cel[]; next: Cel[] } {
  const prev = n.cels.filter((c) => c.at + c.len <= f).reverse().slice(0, before);
  const next = n.cels.filter((c) => c.at > f).slice(0, after);
  return { prev, next };
}

/** "0,5 s" */
export function seconds(frames: number, fps: number): string {
  const s = frames / fps;
  return `${(Math.round(s * 10) / 10).toString().replace('.', ',')} s`;
}
