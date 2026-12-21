// Camadas e pastas de um projeto. A árvore é só a organização (nome, ordem,
// visibilidade…); os pixels de cada camada ficam no motor, com o mesmo id.
// A lista vai de cima para baixo, como o painel mostra: a primeira cobre as outras.

export type LayerId = number;

/** Camada de cor embaixo de uma camada de linha. O balde pinta aqui. */
export interface ColorSub {
  id: LayerId;
  visible: boolean;
}

export interface DrawLayer {
  type: 'layer';
  id: LayerId;
  name: string;
  visible: boolean;
  locked: boolean;
  /** 0..1 */
  opacity: number;
  /** Recortada na camada de baixo (só aparece onde a de baixo tem desenho). */
  clip: boolean;
  color?: ColorSub;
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

export type Node = DrawLayer | RefLayer | Group;
export type Tree = Node[];

export const REF_MIN = 0.2;
export const REF_MAX = 0.6;

export function drawLayer(id: LayerId, name: string, extra: Partial<DrawLayer> = {}): DrawLayer {
  return { type: 'layer', id, name, visible: true, locked: false, opacity: 1, clip: false, ...extra };
}

export function group(id: LayerId, name: string, children: Node[] = []): Group {
  return { type: 'group', id, name, visible: true, opacity: 1, open: true, children };
}

export function refLayer(id: LayerId): RefLayer {
  return { type: 'ref', id, name: 'Personagem original', visible: true, opacity: 0.4 };
}

export function defaultTree(): Tree {
  return [drawLayer(1, 'Desenho')];
}

/** Todos os ids usados (camadas, pastas e camadas de cor). */
export function allIds(tree: Tree): LayerId[] {
  const out: LayerId[] = [];
  walk(tree, (n) => {
    out.push(n.id);
    if (n.type === 'layer' && n.color) out.push(n.color.id);
  });
  return out;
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

/** Ids do motor (camadas e camadas de cor) dentro de um nó. */
export function engineIds(n: Node): LayerId[] {
  if (n.type === 'ref') return [];
  if (n.type === 'layer') return n.color ? [n.id, n.color.id] : [n.id];
  return n.children.flatMap(engineIds);
}

/**
 * Duplica um nó. Devolve a árvore nova, o id do nó novo e os pares
 * [origem, destino] de camadas do motor para copiar os pixels.
 */
export function duplicate(tree: Tree, id: LayerId, firstId = nextId(tree)): { tree: Tree; id: LayerId; copies: [LayerId, LayerId][]; next: LayerId } | null {
  const f = find(tree, id);
  if (!f || f.node.type === 'ref') return null;
  let next = firstId;
  const copies: [LayerId, LayerId][] = [];
  const copy = (n: Node): Node => {
    const nid = next++;
    if (n.type === 'group') return { ...n, id: nid, children: n.children.map(copy) };
    if (n.type === 'ref') return { ...n, id: nid };
    copies.push([n.id, nid]);
    let color: ColorSub | undefined;
    if (n.color) {
      const cid = next++;
      copies.push([n.color.id, cid]);
      color = { ...n.color, id: cid };
    }
    return { ...n, id: nid, color };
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

/** Camadas do motor visíveis, de baixo para cima (para o balde "enxergar todas"). */
export function visibleBottomUp(tree: Tree): LayerId[] {
  const out: LayerId[] = [];
  const go = (list: Node[]) => {
    for (let i = list.length - 1; i >= 0; i--) {
      const n = list[i];
      if (!n.visible) continue;
      if (n.type === 'group') go(n.children);
      else if (n.type === 'layer') {
        if (n.color?.visible) out.push(n.color.id);
        out.push(n.id);
      }
    }
  };
  go(tree);
  return out;
}

/** Onde o traço e o balde caem quando `selected` está selecionado. */
export interface Target {
  /** Camada do motor que recebe a tinta. */
  layer: LayerId;
  /** Camada de linha da unidade (o balde "esta camada" olha só para ela). */
  line: LayerId;
  locked: boolean;
  visible: boolean;
  name: string;
  isColor: boolean;
}

export function targetOf(tree: Tree, selected: LayerId | null, forBucket: boolean): Target | null {
  if (selected === null) return null;
  const owner = ownerOfColor(tree, selected);
  if (owner) {
    return { layer: selected, line: owner.id, locked: owner.locked, visible: shown(tree, owner.id) && !!owner.color?.visible, name: `Cor de ${owner.name}`, isColor: true };
  }
  const f = find(tree, selected);
  if (!f || f.node.type !== 'layer') return null;
  const n = f.node;
  // O balde numa camada com cor pinta a cor, sem sujar a linha.
  if (forBucket && n.color) return { layer: n.color.id, line: n.id, locked: n.locked, visible: shown(tree, n.id) && n.color.visible, name: `Cor de ${n.name}`, isColor: true };
  return { layer: n.id, line: n.id, locked: n.locked, visible: shown(tree, n.id), name: n.name, isColor: false };
}

export function countLayers(n: Node): number {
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
      } else if (o.type === 'layer') {
        const c = o.color as Record<string, unknown> | undefined;
        let color: ColorSub | undefined;
        if (c && typeof c === 'object') {
          if (!okId(c.id)) return null;
          color = { id: c.id, visible: c.visible !== false };
        }
        out.push({ type: 'layer', id: o.id, name: str(o.name, 'Camada'), visible, locked: o.locked === true, opacity: num(o.opacity, 1, 0, 1), clip: o.clip === true, color });
      } else return null;
    }
    return out;
  };
  return go(raw);
}
