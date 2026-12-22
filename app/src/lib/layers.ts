// Camadas e pastas de um projeto. A árvore é só a organização (nome, ordem,
// visibilidade…); os pixels de cada camada ficam no motor, com o mesmo id.
// A lista vai de cima para baixo, como o painel mostra: a primeira cobre as outras.
import { faceActive, isLook, lookAt, lookCel, sanitizeFace, type FaceLayer, type FaceNow, type Look, type LookKey } from './face';
import type { Ease, Link } from './inbetween';
import { isPart, type PartId } from './parts';
import { VIEWS, facingOf, isRigKind, jointDef, sanitizeKeys, sanitizeRest, usualView, type Facing, type JointId, type PoseKey, type Rest, type RigKind, type View } from './rig';

export type LayerId = number;

/** Camada de cor embaixo de uma camada de linha. O balde pinta aqui. */
export interface ColorSub {
  id: LayerId;
  visible: boolean;
}

/**
 * Um desenho da camada na linha do tempo: aparece do quadro `at` por `len`
 * quadros (exposição). `id` e `color` são as camadas do motor com os pixels
 * da linha e da cor; a do motor só existe depois que alguém desenha nela.
 */
export interface Cel {
  at: number;
  len: number;
  id: LayerId;
  color?: LayerId;
  /** Não é um desenho da linha do tempo, e sim esta boca ou expressão. */
  look?: LookKey;
  /** Desenhado pelo Animô (intermediário). Mexer nele vira um desenho comum. */
  gen?: boolean;
  /** Os ajustes do meio que sai deste desenho, para refazer depois. */
  tween?: TweenNote;
}

/** Como a pessoa pediu os intermediários entre este desenho e o `to`. */
export interface TweenNote {
  /** Id do desenho seguinte. */
  to: LayerId;
  n: number;
  ease: Ease;
  /** Pares que ela corrigiu. */
  links: Link[];
}

export interface DrawLayer {
  type: 'layer';
  /** Id da trilha (o primeiro desenho usa o mesmo id no motor). */
  id: LayerId;
  name: string;
  visible: boolean;
  locked: boolean;
  /** 0..1 */
  opacity: number;
  /** Recortada na camada de baixo (só aparece onde a de baixo tem desenho). */
  clip: boolean;
  /** A camada tem cor por baixo; `id` é o da trilha de cor (para selecionar). */
  color?: ColorSub;
  /** Desenhos na linha do tempo, em ordem e sem sobrepor. */
  cels: Cel[];
  /** Bocas e expressões: desenhos a mais desta camada, fora da linha do tempo (Fase 6). */
  looks?: Look[];
  /** Que parte do personagem é (Fase 4). */
  part?: PartId;
  /** Ponto de giro conferido pela pessoa, em px da folha. Sem ele, o app calcula um palpite. */
  pivot?: { x: number; y: number };
  /** Com que parte ela anda no esqueleto, se não for a própria (um chapéu com a cabeça); 'solto' não anda. */
  bind?: PartId | 'solto';
}

/** O personagem original: uma imagem de referência, sempre travada. */
export interface RefLayer {
  type: 'ref';
  id: LayerId;
  name: string;
  visible: boolean;
  /** 0.2..0.6 */
  opacity: number;
}

export interface Group {
  type: 'group';
  id: LayerId;
  name: string;
  visible: boolean;
  opacity: number;
  open: boolean;
  children: Node[];
}

/** O esqueleto (Fase 5): no máximo um por projeto. Não tem desenho; mexe as camadas presas nele. */
export interface RigLayer {
  type: 'rig';
  id: LayerId;
  name: string;
  /** Mostrar os ossos também em Desenhar (em Esqueleto e Animar eles sempre aparecem). */
  visible: boolean;
  opacity: number;
  kind: RigKind;
  /** Como o personagem foi desenhado (muda os movimentos prontos). */
  view: View;
  /** De lado, para onde ele olha: 1 direita, −1 esquerda. */
  face: Facing;
  /** Onde as juntas ficam no desenho. */
  rest: Rest;
  /** Juntas para conferir. */
  doubts: JointId[];
  /** Poses gravadas, em ordem de quadro. */
  poses: PoseKey[];
}

export type Node = DrawLayer | RefLayer | Group | RigLayer | FaceLayer;
export type Tree = Node[];

export const REF_MIN = 0.2;
export const REF_MAX = 0.6;

export function drawLayer(id: LayerId, name: string, extra: Partial<DrawLayer> = {}): DrawLayer {
  const cels = extra.cels ?? [{ at: 0, len: 1, id, ...(extra.color ? { color: extra.color.id } : {}) }];
  return { type: 'layer', id, name, visible: true, locked: false, opacity: 1, clip: false, ...extra, cels };
}

/** O desenho que aparece no quadro `f` (ou null: a camada está vazia ali). */
export function celAt(n: DrawLayer, f: number): Cel | null {
  for (const c of n.cels) if (f >= c.at && f < c.at + c.len) return c;
  return null;
}

export function group(id: LayerId, name: string, children: Node[] = []): Group {
  return { type: 'group', id, name, visible: true, opacity: 1, open: true, children };
}

export function refLayer(id: LayerId): RefLayer {
  return { type: 'ref', id, name: 'Personagem original', visible: true, opacity: 0.4 };
}

export function rigLayer(id: LayerId, kind: RigKind, rest: Rest, doubts: JointId[] = [], poses: PoseKey[] = [], view: View = usualView(kind), face: Facing = facingOf(kind, rest)): RigLayer {
  return { type: 'rig', id, name: 'Esqueleto', visible: false, opacity: 1, kind, view, face, rest, doubts, poses };
}

/** O esqueleto do projeto (null se não tem). */
export function findRig(tree: Tree): RigLayer | null {
  for (const n of tree) {
    if (n.type === 'rig') return n;
    if (n.type === 'group') {
      const r = findRig(n.children);
      if (r) return r;
    }
  }
  return null;
}

/** O rosto do projeto: a voz, as bocas e as expressões (null se não tem). */
export function findFace(tree: Tree): FaceLayer | null {
  let r: FaceLayer | null = null;
  walk(tree, (n) => {
    if (n.type === 'face') r ??= n;
  });
  return r;
}

/** O que decide que desenho aparece em cada quadro, além da linha do tempo. */
export interface Stage extends FaceNow {
  /** Os desenhos parados ficam na tela sem precisar segurar quadro a quadro. */
  hold: boolean;
}

export function stageOf(tree: Tree, fps = 12, now: Pick<Stage, 'look' | 'track'> = {}): Stage {
  const f = findFace(tree);
  const face = f?.visible ? f : null;
  return { face, fps, ...now, hold: now.track !== undefined || faceActive(face) || !!findRig(tree)?.poses.length };
}

/** A parte com que a camada anda no esqueleto (undefined: solta). */
export function boundPart(n: DrawLayer): PartId | undefined {
  return n.bind === 'solto' ? undefined : (n.bind ?? n.part);
}

/**
 * O desenho que aparece no quadro `f`. Com poses ou com voz, o desenho fica na
 * tela sem precisar segurar quadro a quadro: o último de uma parte presa, e o
 * único de uma camada solta (o fundo). A boca e os olhos trocam para o desenho
 * que a fala ou a expressão pede.
 */
export function celShown(n: DrawLayer, f: number, s: Stage | null): Cel | null {
  const look = s && lookAt(n, f, s);
  if (look === 'vazio') return null;
  const c = celAt(n, f) ?? (s?.hold ? held(n, f) : null);
  if (!look) return c;
  return c || !n.cels.length ? lookCel(look, c?.at ?? f) : null;
}

function held(n: DrawLayer, f: number): Cel | null {
  if (!boundPart(n) && n.cels.length !== 1) return null;
  let last: Cel | null = null;
  for (const x of n.cels) if (x.at <= f) last = x;
  return last ?? (boundPart(n) ? (n.cels[0] ?? null) : null);
}

/** Desenho novo (vazio) para uma boca ou expressão da camada. */
export function addLook(tree: Tree, track: LayerId, key: LookKey, id: LayerId): Tree {
  return mapTree(tree, (n) => (n.id === track && n.type === 'layer' ? { ...n, looks: [...(n.looks ?? []).filter((l) => l.key !== key), { key, id }] } : n));
}

/** Tira uma boca ou expressão da camada. */
export function dropLook(tree: Tree, track: LayerId, key: LookKey): Tree {
  return mapTree(tree, (n) => (n.id === track && n.type === 'layer' ? { ...n, looks: n.looks?.filter((l) => l.key !== key) } : n));
}

/** Dá uma camada de cor a uma boca ou expressão. */
export function colorLook(tree: Tree, track: LayerId, key: LookKey, id: LayerId): Tree {
  return mapTree(tree, (n) => (n.id === track && n.type === 'layer' ? { ...n, looks: n.looks?.map((l) => (l.key === key ? { ...l, color: id } : l)) } : n));
}

export function defaultTree(): Tree {
  return [drawLayer(1, 'Desenho')];
}

/** Todos os ids usados (camadas, pastas, camadas de cor e desenhos). */
export function allIds(tree: Tree): LayerId[] {
  const out = new Set<LayerId>();
  walk(tree, (n) => {
    out.add(n.id);
    if (n.type !== 'layer') return;
    if (n.color) out.add(n.color.id);
    for (const c of n.cels) {
      out.add(c.id);
      if (c.color) out.add(c.color);
    }
    for (const l of n.looks ?? []) {
      out.add(l.id);
      if (l.color) out.add(l.color);
    }
  });
  return [...out];
}

export function nextId(tree: Tree): LayerId {
  return Math.max(0, ...allIds(tree)) + 1;
}

export function walk(tree: Tree, fn: (n: Node, parent: Group | null) => void, parent: Group | null = null): void {
  for (const n of tree) {
    fn(n, parent);
    if (n.type === 'group') walk(n.children, fn, n);
  }
}

export interface Found {
  node: Node;
  /** A lista onde o nó está (a raiz ou os filhos de uma pasta). */
  list: Node[];
  index: number;
  parent: Group | null;
}

export function find(tree: Tree, id: LayerId, parent: Group | null = null): Found | null {
  for (let i = 0; i < tree.length; i++) {
    const n = tree[i];
    if (n.id === id) return { node: n, list: tree, index: i, parent };
    if (n.type === 'group') {
      const f = find(n.children, id, n);
      if (f) return f;
    }
  }
  return null;
}

/** A camada de linha dona de uma camada de cor. */
export function ownerOfColor(tree: Tree, colorId: LayerId): DrawLayer | null {
  let found: DrawLayer | null = null;
  walk(tree, (n) => {
    if (n.type === 'layer' && n.color?.id === colorId) found = n;
  });
  return found;
}

/** Cópia profunda (a árvore é pequena; facilita o desfazer). */
export function clone(tree: Tree): Tree {
  return structuredClone(tree);
}

function mapTree(tree: Tree, fn: (n: Node) => Node | null): Tree {
  const out: Tree = [];
  for (const n of tree) {
    const m = fn(n);
    if (!m) continue;
    out.push(m.type === 'group' ? { ...m, children: mapTree(m.children, fn) } : m);
  }
  return out;
}

export function update<T extends Node>(tree: Tree, id: LayerId, patch: Partial<T>): Tree {
  return mapTree(tree, (n) => (n.id === id ? ({ ...n, ...patch } as Node) : n));
}

export function setColorVisible(tree: Tree, colorId: LayerId, visible: boolean): Tree {
  return mapTree(tree, (n) => (n.type === 'layer' && n.color?.id === colorId ? { ...n, color: { ...n.color, visible } } : n));
}

export function remove(tree: Tree, id: LayerId): Tree {
  return mapTree(tree, (n) => (n.id === id ? null : n));
}

/** Põe `node` na lista da pasta `parent` (null = raiz) na posição `index`. */
export function insert(tree: Tree, node: Node, parent: LayerId | null, index: number): Tree {
  if (parent === null) {
    const t = [...tree];
    t.splice(clampIndex(index, t.length), 0, node);
    return t;
  }
  return mapTree(tree, (n) => {
    if (n.id !== parent || n.type !== 'group') return n;
    const children = [...n.children];
    children.splice(clampIndex(index, children.length), 0, node);
    return { ...n, children, open: true };
  });
}

/** Camada nova logo acima da selecionada; se a selecionada é pasta, no topo dela. */
export function insertNear(tree: Tree, selected: LayerId | null, node: Node): Tree {
  const f = selected === null ? null : find(tree, selected);
  if (!f) return insert(tree, node, null, 0);
  if (f.node.type === 'group') return insert(tree, node, f.node.id, 0);
  return insert(tree, node, f.parent?.id ?? null, f.index);
}

function clampIndex(i: number, len: number) {
  return Math.max(0, Math.min(len, i));
}

export function isInside(tree: Tree, id: LayerId, ancestor: LayerId): boolean {
  const a = find(tree, ancestor);
  if (!a || a.node.type !== 'group') return false;
  return find(a.node.children, id) !== null;
}

/**
 * Leva o nó para a pasta `parent` (null = raiz), na posição `index` dessa lista
 * como ela está ANTES de tirar o nó. Não deixa uma pasta entrar nela mesma.
 */
export function move(tree: Tree, id: LayerId, parent: LayerId | null, index: number): Tree {
  const f = find(tree, id);
  if (!f) return tree;
  if (parent !== null && (parent === id || isInside(tree, parent, id))) return tree;
  const sameList = (f.parent?.id ?? null) === parent;
  const adj = sameList && f.index < index ? index - 1 : index;
  return insert(remove(tree, id), f.node, parent, adj);
}

/** Sobe (-1) ou desce (+1) dentro da mesma lista. */
export function shift(tree: Tree, id: LayerId, dir: -1 | 1): Tree {
  const f = find(tree, id);
  if (!f) return tree;
  const to = f.index + dir;
  if (to < 0 || to >= f.list.length) return tree;
  return move(tree, id, f.parent?.id ?? null, dir < 0 ? to : to + 1);
}

/** Ids do motor (linha e cor de cada desenho) dentro de um nó. */
export function engineIds(n: Node): LayerId[] {
  if (n.type === 'ref' || n.type === 'rig' || n.type === 'face') return [];
  if (n.type === 'layer') return [...n.cels, ...(n.looks ?? [])].flatMap((c) => (c.color ? [c.id, c.color] : [c.id]));
  return n.children.flatMap(engineIds);
}

/** O esqueleto e o rosto: um só por projeto, não dá para duplicar. */
const single = (n: Node) => n.type === 'rig' || n.type === 'face';

function sanitizeNote(raw: unknown): TweenNote | null {
  const o = raw as Record<string, unknown> | undefined;
  if (!o || typeof o !== 'object' || typeof o.to !== 'number' || typeof o.n !== 'number') return null;
  const id = (v: unknown): v is string | null => v === null || (typeof v === 'string' && v.length < 40);
  const links = Array.isArray(o.links) ? o.links.filter((l): l is Link => Array.isArray(l) && l.length === 2 && id(l[0]) && id(l[1])) : [];
  const ease = (['igual', 'suave', 'acelera', 'freia'] as const).find((e) => e === o.ease) ?? 'igual';
  return { to: o.to, n: Math.min(24, Math.max(1, Math.round(o.n))), ease, links };
}

/**
 * Duplica um nó. Devolve a árvore nova, o id do nó novo e os pares
 * [origem, destino] de camadas do motor para copiar os pixels.
 */
export function duplicate(tree: Tree, id: LayerId, firstId = nextId(tree)): { tree: Tree; id: LayerId; copies: [LayerId, LayerId][]; next: LayerId } | null {
  const f = find(tree, id);
  if (!f || f.node.type === 'ref' || single(f.node)) return null;
  let next = firstId;
  const copies: [LayerId, LayerId][] = [];
  const copy = (n: Node): Node => {
    const nid = next++;
    if (n.type === 'group') return { ...n, id: nid, children: n.children.filter((c) => !single(c)).map(copy) };
    if (n.type !== 'layer') return { ...n, id: nid };
    const color: ColorSub | undefined = n.color ? { ...n.color, id: next++ } : undefined;
    const cels = n.cels.map((c, i) => {
      // O primeiro desenho usa o id da trilha, como numa camada nova.
      const id = i === 0 ? nid : next++;
      copies.push([c.id, id]);
      let cc: LayerId | undefined;
      if (c.color) {
        cc = i === 0 && color ? color.id : next++;
        copies.push([c.color, cc]);
      }
      return { ...c, id, ...(cc ? { color: cc } : { color: undefined }) };
    });
    // Os ajustes do meio apontam para o desenho seguinte: agora é a cópia dele.
    cels.forEach((c) => {
      const i = c.tween ? n.cels.findIndex((x) => x.id === c.tween!.to) : -1;
      if (c.tween) c.tween = i < 0 ? undefined : { ...c.tween, to: cels[i].id };
    });
    const looks = n.looks?.map((l) => {
      const id = next++;
      copies.push([l.id, id]);
      if (!l.color) return { ...l, id };
      const cc = next++;
      copies.push([l.color, cc]);
      return { ...l, id, color: cc };
    });
    return { ...n, id: nid, color, cels: cels.map(({ color: c, ...rest }) => (c ? { ...rest, color: c } : rest)), ...(looks ? { looks } : {}) };
  };
  const dup = copy(f.node);
  dup.name = `${f.node.name} (cópia)`;
  return { tree: insert(tree, dup, f.parent?.id ?? null, f.index), id: dup.id, copies, next };
}

export function hasRef(tree: Tree): RefLayer | null {
  let r: RefLayer | null = null;
  walk(tree, (n) => {
    if (n.type === 'ref') r = n;
  });
  return r;
}

/** A pasta ou alguma acima dela está oculta? */
export function shown(tree: Tree, id: LayerId): boolean {
  const path = pathTo(tree, id);
  return !!path && path.every((n) => n.visible);
}

function pathTo(tree: Tree, id: LayerId): Node[] | null {
  for (const n of tree) {
    if (n.id === id) return [n];
    if (n.type === 'group') {
      const p = pathTo(n.children, id);
      if (p) return [n, ...p];
    }
  }
  return null;
}

/** Camadas do motor visíveis no quadro, de baixo para cima (para o balde "enxergar todas"). */
export function visibleBottomUp(tree: Tree, frame = 0, stage = stageOf(tree)): LayerId[] {
  const out: LayerId[] = [];
  const go = (list: Node[]) => {
    for (let i = list.length - 1; i >= 0; i--) {
      const n = list[i];
      if (!n.visible) continue;
      if (n.type === 'group') go(n.children);
      else if (n.type === 'layer') {
        const c = celShown(n, frame, stage);
        if (!c) continue;
        if (n.color?.visible && c.color) out.push(c.color);
        out.push(c.id);
      }
    }
  };
  go(tree);
  return out;
}

/** Onde o traço e o balde caem quando `selected` está selecionado, no quadro `frame`. */
export interface Target {
  /** Camada do motor que recebe a tinta (null: ainda não existe desenho ali). */
  layer: LayerId | null;
  /** Camada do motor com a linha desse desenho (o balde "esta camada" olha só para ela). */
  line: LayerId | null;
  /** A camada (trilha) dona. */
  track: LayerId;
  /** O desenho do quadro (null: a camada está vazia nesse quadro). */
  cel: Cel | null;
  locked: boolean;
  visible: boolean;
  name: string;
  isColor: boolean;
}

export function targetOf(tree: Tree, selected: LayerId | null, forBucket: boolean, frame = 0, stage = stageOf(tree)): Target | null {
  if (selected === null) return null;
  const owner = ownerOfColor(tree, selected);
  if (owner) {
    const cel = celShown(owner, frame, stage);
    return { layer: cel?.color ?? null, line: cel?.id ?? null, track: owner.id, cel, locked: owner.locked, visible: shown(tree, owner.id) && !!owner.color?.visible, name: `Cor de ${owner.name}`, isColor: true };
  }
  const f = find(tree, selected);
  if (!f || f.node.type !== 'layer') return null;
  const n = f.node;
  const cel = celShown(n, frame, stage);
  // O balde numa camada com cor pinta a cor, sem sujar a linha.
  if (forBucket && n.color) return { layer: cel?.color ?? null, line: cel?.id ?? null, track: n.id, cel, locked: n.locked, visible: shown(tree, n.id) && n.color.visible, name: `Cor de ${n.name}`, isColor: true };
  return { layer: cel?.id ?? null, line: cel?.id ?? null, track: n.id, cel, locked: n.locked, visible: shown(tree, n.id), name: n.name, isColor: false };
}

export function countLayers(n: Node): number {
  if (single(n)) return 0;
  if (n.type !== 'group') return 1;
  return n.children.reduce((s, c) => s + countLayers(c), 0);
}

/** Primeira camada de desenho (para escolher uma ao abrir ou depois de apagar). */
export function firstDrawLayer(tree: Tree): LayerId | null {
  let id: LayerId | null = null;
  walk(tree, (n) => {
    if (id === null && n.type === 'layer') id = n.id;
  });
  return id;
}

/** Aceita só uma árvore bem formada (vinda do banco ou de um arquivo). */
export function sanitizeTree(raw: unknown): Tree | null {
  if (!Array.isArray(raw)) return null;
  const seen = new Set<number>();
  let rigs = 0;
  let faces = 0;
  const okId = (v: unknown): v is number => typeof v === 'number' && Number.isInteger(v) && v > 0 && !seen.has(v) && (seen.add(v), true);
  const num = (v: unknown, d: number, lo: number, hi: number) => (typeof v === 'number' && Number.isFinite(v) ? Math.min(hi, Math.max(lo, v)) : d);
  const str = (v: unknown, d: string) => (typeof v === 'string' && v.trim() ? v.slice(0, 60) : d);
  const go = (list: unknown[]): Node[] | null => {
    const out: Node[] = [];
    for (const r of list) {
      if (!r || typeof r !== 'object') return null;
      const o = r as Record<string, unknown>;
      if (!okId(o.id)) return null;
      const visible = o.visible !== false;
      if (o.type === 'group') {
        const children = go(Array.isArray(o.children) ? o.children : []);
        if (!children) return null;
        out.push({ type: 'group', id: o.id, name: str(o.name, 'Pasta'), visible, opacity: num(o.opacity, 1, 0, 1), open: o.open !== false, children });
      } else if (o.type === 'ref') {
        out.push({ type: 'ref', id: o.id, name: str(o.name, 'Personagem original'), visible, opacity: num(o.opacity, 0.4, REF_MIN, REF_MAX) });
      } else if (o.type === 'rig') {
        // Esqueleto estragado (ou um segundo): o resto do projeto abre sem ele.
        const kind = o.kind;
        const rest = isRigKind(kind) ? sanitizeRest(kind, o.rest) : null;
        if (!isRigKind(kind) || !rest || rigs++) continue;
        const doubts = Array.isArray(o.doubts) ? o.doubts.filter((j): j is string => typeof j === 'string' && !!jointDef(kind, j)) : [];
        out.push({ ...rigLayer(o.id, kind, rest, doubts, sanitizeKeys(kind, o.poses), VIEWS.find((v) => v === o.view), o.face === 1 || o.face === -1 ? o.face : undefined), name: str(o.name, 'Esqueleto'), visible });
      } else if (o.type === 'face') {
        if (!faces++) out.push(sanitizeFace(o.id, o));
      } else if (o.type === 'layer') {
        const id = o.id;
        const c = o.color as Record<string, unknown> | undefined;
        let color: ColorSub | undefined;
        if (c && typeof c === 'object') {
          if (!okId(c.id)) return null;
          color = { id: c.id, visible: c.visible !== false };
        }
        let cels: Cel[];
        if (Array.isArray(o.cels)) {
          cels = [];
          let end = 0;
          for (const r of o.cels as unknown[]) {
            const k = r as Record<string, unknown>;
            if (!k || typeof k !== 'object') return null;
            const at = k.at, len = k.len;
            if (typeof at !== 'number' || !Number.isInteger(at) || at < end || typeof len !== 'number' || !Number.isInteger(len) || len < 1) return null;
            // O primeiro desenho pode usar o id da trilha e o da trilha de cor.
            const cid = k.id;
            if (!(cid === id && !cels.some((x) => x.id === id)) && !okId(cid)) return null;
            const cc = k.color;
            if (cc !== undefined && !(color && cc === color.id && !cels.some((x) => x.color === cc)) && !okId(cc)) return null;
            const tween = sanitizeNote(k.tween);
            cels.push({ at, len, id: cid as number, ...(cc !== undefined ? { color: cc as number } : {}), ...(k.gen === true ? { gen: true } : {}), ...(tween ? { tween } : {}) });
            end = at + len;
          }
        } else {
          // Projeto da 0.3: um desenho só, no quadro 1.
          cels = [{ at: 0, len: 1, id, ...(color ? { color: color.id } : {}) }];
        }
        const layer: DrawLayer = { type: 'layer', id, name: str(o.name, 'Camada'), visible, locked: o.locked === true, opacity: num(o.opacity, 1, 0, 1), clip: o.clip === true, color, cels };
        if (Array.isArray(o.looks)) {
          layer.looks = [];
          for (const l of o.looks as Record<string, unknown>[]) {
            if (!l || !isLook(l.key) || layer.looks.some((x) => x.key === l.key) || !okId(l.id)) return null;
            if (l.color !== undefined && !okId(l.color)) return null;
            layer.looks.push({ key: l.key, id: l.id, ...(l.color === undefined ? {} : { color: l.color as number }) });
          }
        }
        if (isPart(o.part)) layer.part = o.part;
        if (o.bind === 'solto' || isPart(o.bind)) layer.bind = o.bind;
        const pv = o.pivot as Record<string, unknown> | undefined;
        if (pv && typeof pv === 'object' && Number.isFinite(pv.x) && Number.isFinite(pv.y)) layer.pivot = { x: num(pv.x, 0, -1e5, 1e5), y: num(pv.y, 0, -1e5, 1e5) };
        out.push(layer);
      } else return null;
    }
    return out;
  };
  return go(raw);
}
