// O esqueleto do personagem (Fase 5): os ossos de cada tipo (bípede,
// quadrúpede, voador), a pose (quanto cada osso girou a partir do desenho),
// arrastar a mão com o cotovelo acompanhando (IK) e as poses gravadas na
// linha do tempo, com o meio gerado.
//
// "Repouso" é o lugar das juntas no desenho como ele foi feito. Uma pose só
// guarda a diferença para o repouso: o giro de cada osso (radianos, em
// relação ao osso de cima) e o quanto o corpo todo andou.
import type { PartId } from './parts';

export type RigKind = 'bipede' | 'quadrupede' | 'voador';
export type JointId = string;
export type BoneId = string;

export interface Pt {
  x: number;
  y: number;
}

/** 'raiz' não é um osso: é o corpo todo (o quadril). As pernas e o tronco saem dela. */
export const ROOT = 'raiz';

export interface Bone {
  id: BoneId;
  name: string;
  a: JointId;
  b: JointId;
  parent: BoneId;
}

export interface JointDef {
  id: JointId;
  name: string;
  /**
   * O que arrastar a junta faz ao posar:
   *  corpo: leva o personagem inteiro;
   *  gira: gira o osso `bone` em volta do começo dele;
   *  alcanca: a ponta vai até o dedo e os dois ossos (`upper`, `lower`) acompanham.
   */
  drag: { kind: 'corpo' } | { kind: 'gira'; bone: BoneId } | { kind: 'alcanca'; upper: BoneId; lower: BoneId; end?: BoneId; keep?: boolean };
  /** A mesma junta do outro lado (espelhar). */
  mirror?: JointId;
}

export interface RigDef {
  kind: RigKind;
  name: string;
  joints: JointDef[];
  bones: Bone[];
  /** Ligações só para ver (ombro com a coluna): não giram. */
  links: { a: JointId; b: JointId; bone: BoneId }[];
}

export interface Pose {
  dx: number;
  dy: number;
  rot: Record<BoneId, number>;
  /**
   * Quanto cada osso aparece do tamanho dele (1: inteiro). De frente e de
   * costas, a perna que vem para a câmera não gira no papel: ela encurta.
   */
  len?: Record<BoneId, number>;
}

/** Como o personagem foi desenhado. */
export type View = 'frente' | 'lado' | 'costas';
export const VIEWS: View[] = ['frente', 'lado', 'costas'];
/** De lado, para que lado da tela ele olha: 1 direita, −1 esquerda. */
export type Facing = 1 | -1;

export const REST_POSE: Pose = { dx: 0, dy: 0, rot: {} };

/** Uma pose gravada num quadro. */
export interface PoseKey {
  at: number;
  pose: Pose;
  /**
   * Veio de um movimento pronto (`id`): a animação passa por esta pose sem parar
   * nela. `x`: quanto o personagem já andou na folha, sem o balanço do corpo.
   */
  move?: { id: number; x: number };
}

export type Rest = Record<JointId, Pt>;

const other = (id: string) => (id.endsWith('-esq') ? id.replace(/-esq$/, '-dir') : id.endsWith('-dir') ? id.replace(/-dir$/, '-esq') : undefined);

type Side = 'esq' | 'dir';
const SIDES: Side[] = ['esq', 'dir'];

interface LimbNames {
  /** Ossos de cima para baixo: id, nome, gênero. */
  bones: [string, string, 'o' | 'a'][];
  joints: [string, string, 'o' | 'a'][];
  parent: BoneId;
  /** De onde sai a ligação (só para ver). */
  from: JointId;
  /** A ponta (pé) guarda a direção quando a perna se mexe. */
  keep: boolean;
}

function limb(n: LimbNames, s: Side): { bones: Bone[]; joints: JointDef[]; link: RigDef['links'][number] } {
  const say = (name: string, g: 'o' | 'a') => `${name} ${s === 'esq' ? (g === 'o' ? 'esquerdo' : 'esquerda') : g === 'o' ? 'direito' : 'direita'}`;
  const j = n.joints.map(([id]) => `${id}-${s}`);
  const b = n.bones.map(([id]) => `${id}-${s}`);
  const bones = n.bones.map(([, name, g], i): Bone => ({ id: b[i], name: say(name, g), a: j[i], b: j[i + 1], parent: i ? b[i - 1] : n.parent }));
  const drags: JointDef['drag'][] = [
    n.parent === ROOT ? { kind: 'corpo' } : { kind: 'gira', bone: n.parent },
    { kind: 'gira', bone: b[0] },
    { kind: 'alcanca', upper: b[0], lower: b[1], end: b[2], keep: n.keep },
    { kind: 'gira', bone: b[2] },
  ];
  const joints = n.joints.map(([, name, g], i): JointDef => ({ id: j[i], name: say(name, g), drag: drags[i], mirror: other(j[i]) }));
  return { bones, joints, link: { a: n.from, b: j[0], bone: n.parent } };
}

const ARM: LimbNames = {
  bones: [['braco', 'Braço', 'o'], ['antebraco', 'Antebraço', 'o'], ['mao', 'Mão', 'a']],
  joints: [['ombro', 'Ombro', 'o'], ['cotovelo', 'Cotovelo', 'o'], ['pulso', 'Pulso', 'o'], ['dedos', 'Ponta da mão', 'a']],
  parent: 'tronco-alto',
  from: 'pescoco',
  keep: false,
};
const LEG: LimbNames = {
  bones: [['coxa', 'Coxa', 'a'], ['canela', 'Canela', 'a'], ['pe', 'Pé', 'o']],
  joints: [['perna', 'Quadril', 'o'], ['joelho', 'Joelho', 'o'], ['tornozelo', 'Tornozelo', 'o'], ['ponta', 'Ponta do pé', 'o']],
  parent: ROOT,
  from: 'quadril',
  keep: true,
};
const FRONT: LimbNames = {
  bones: [['braco', 'Pata da frente (alto)', 'a'], ['antebraco', 'Pata da frente (baixo)', 'a'], ['mao', 'Ponta da pata da frente', 'a']],
  joints: [['ombro', 'Ombro', 'o'], ['cotovelo', 'Joelho da frente', 'o'], ['pulso', 'Tornozelo da frente', 'o'], ['dedos', 'Pata da frente', 'a']],
  parent: 'tronco-alto',
  from: 'pescoco',
  keep: true,
};
const BACK: LimbNames = {
  bones: [['coxa', 'Pata de trás (alto)', 'a'], ['canela', 'Pata de trás (baixo)', 'a'], ['pe', 'Ponta da pata de trás', 'a']],
  joints: [['perna', 'Quadril', 'o'], ['joelho', 'Joelho de trás', 'o'], ['tornozelo', 'Tornozelo de trás', 'o'], ['ponta', 'Pata de trás', 'a']],
  parent: ROOT,
  from: 'quadril',
  keep: true,
};

function limbs(list: LimbNames[]) {
  const all = list.flatMap((l) => SIDES.map((s) => limb(l, s)));
  return { bones: all.flatMap((x) => x.bones), joints: all.flatMap((x) => x.joints), links: all.map((x) => x.link) };
}

const bone = (id: BoneId, name: string, a: JointId, b: JointId, parent: BoneId): Bone => ({ id, name, a, b, parent });
const joint = (id: JointId, name: string, b: BoneId | null): JointDef => ({ id, name, drag: b ? { kind: 'gira', bone: b } : { kind: 'corpo' } });

function biped(): RigDef {
  const l = limbs([ARM, LEG]);
  return {
    kind: 'bipede',
    name: 'Bípede',
    joints: [joint('quadril', 'Meio do quadril', null), joint('peito', 'Cintura', 'tronco-baixo'), joint('pescoco', 'Pescoço', 'tronco-alto'), joint('topo', 'Alto da cabeça', 'cabeca'), ...l.joints],
    bones: [bone('tronco-baixo', 'Barriga', 'quadril', 'peito', ROOT), bone('tronco-alto', 'Peito', 'peito', 'pescoco', 'tronco-baixo'), bone('cabeca', 'Cabeça', 'pescoco', 'topo', 'tronco-alto'), ...l.bones],
    links: l.links,
  };
}

function quadruped(): RigDef {
  const l = limbs([FRONT, BACK]);
  return {
    kind: 'quadrupede',
    name: 'Quadrúpede',
    joints: [
      joint('quadril', 'Anca', null),
      joint('peito', 'Meio das costas', 'tronco-baixo'),
      joint('pescoco', 'Base do pescoço', 'tronco-alto'),
      joint('nuca', 'Nuca', 'pescoco'),
      joint('topo', 'Focinho', 'cabeca'),
      joint('rabo-1', 'Rabo, começo', 'rabo-a'),
      joint('rabo-2', 'Rabo, meio', 'rabo-b'),
      joint('rabo-3', 'Ponta do rabo', 'rabo-c'),
      ...l.joints,
    ],
    bones: [
      bone('tronco-baixo', 'Costas, atrás', 'quadril', 'peito', ROOT),
      bone('tronco-alto', 'Costas, na frente', 'peito', 'pescoco', 'tronco-baixo'),
      bone('pescoco', 'Pescoço', 'pescoco', 'nuca', 'tronco-alto'),
      bone('cabeca', 'Cabeça', 'nuca', 'topo', 'pescoco'),
      bone('rabo-a', 'Rabo, começo', 'quadril', 'rabo-1', ROOT),
      bone('rabo-b', 'Rabo, meio', 'rabo-1', 'rabo-2', 'rabo-a'),
      bone('rabo-c', 'Rabo, ponta', 'rabo-2', 'rabo-3', 'rabo-b'),
      ...l.bones,
    ],
    links: l.links,
  };
}

function flyer(): RigDef {
  const d = biped();
  const joints: JointDef[] = [];
  const bones: Bone[] = [];
  const links: RigDef['links'] = [];
  for (const s of SIDES) {
    const lado = s === 'esq' ? 'esquerda' : 'direita';
    joints.push(
      { ...joint(`asa-${s}`, `Começo da asa ${lado}`, 'tronco-alto'), mirror: other(`asa-${s}`) },
      { ...joint(`dobra-${s}`, `Dobra da asa ${lado}`, `asa-a-${s}`), mirror: other(`dobra-${s}`) },
      { ...joint(`pena-${s}`, `Ponta da asa ${lado}`, `asa-b-${s}`), mirror: other(`pena-${s}`) },
    );
    bones.push(bone(`asa-a-${s}`, `Asa ${lado}`, `asa-${s}`, `dobra-${s}`, 'tronco-alto'), bone(`asa-b-${s}`, `Ponta da asa ${lado}`, `dobra-${s}`, `pena-${s}`, `asa-a-${s}`));
    links.push({ a: 'pescoco', b: `asa-${s}`, bone: 'tronco-alto' });
  }
  return { kind: 'voador', name: 'Voador', joints: [...d.joints, ...joints], bones: [...d.bones, ...bones], links: [...d.links, ...links] };
}

export const RIGS: Record<RigKind, RigDef> = { bipede: biped(), quadrupede: quadruped(), voador: flyer() };
export const RIG_KINDS = Object.keys(RIGS) as RigKind[];

export function isRigKind(v: unknown): v is RigKind {
  return typeof v === 'string' && v in RIGS;
}

const defs = Object.fromEntries(
  RIG_KINDS.map((k) => [k, { joint: new Map(RIGS[k].joints.map((j) => [j.id, j])), bone: new Map(RIGS[k].bones.map((b) => [b.id, b])) }]),
) as Record<RigKind, { joint: Map<JointId, JointDef>; bone: Map<BoneId, Bone> }>;

export const jointDef = (kind: RigKind, id: JointId): JointDef | undefined => defs[kind].joint.get(id);
export const boneDef = (kind: RigKind, id: BoneId): Bone | undefined => defs[kind].bone.get(id);

/** O osso que termina na junta (ou, na ponta de cima de um membro, o que começa nela). */
export function boneOfJoint(kind: RigKind, id: JointId): Bone | null {
  return RIGS[kind].bones.find((b) => b.a === id) ?? RIGS[kind].bones.find((b) => b.b === id) ?? null;
}

// --- contas ------------------------------------------------------------------

/** Matriz do canvas [a, b, c, d, e, f]. */
export type Mat = [number, number, number, number, number, number];

export const apply = (m: Mat, p: Pt): Pt => ({ x: m[0] * p.x + m[2] * p.y + m[4], y: m[1] * p.x + m[3] * p.y + m[5] });
const angle = (a: Pt, b: Pt) => Math.atan2(b.y - a.y, b.x - a.x);
const dist = (a: Pt, b: Pt) => Math.hypot(b.x - a.x, b.y - a.y);

/** O ângulo equivalente a `a` mais perto de `ref` (para o meio não dar a volta inteira). */
export function near(a: number, ref: number): number {
  const t = Math.PI * 2;
  return a + Math.round((ref - a) / t) * t;
}

export interface Solved {
  /** Onde cada osso levou o desenho (matriz do repouso para a pose). Inclui 'raiz'. */
  mats: Record<BoneId, Mat>;
  /** Giro total de cada osso. */
  world: Record<BoneId, number>;
  /** Juntas na pose. */
  at: Rest;
}

/** Põe o esqueleto na pose: matriz de cada osso e lugar de cada junta. */
export function solve(kind: RigKind, rest: Rest, pose: Pose): Solved {
  const mats: Record<BoneId, Mat> = { [ROOT]: [1, 0, 0, 1, pose.dx, pose.dy] };
  const world: Record<BoneId, number> = { [ROOT]: 0 };
  const at: Rest = {};
  const place = (id: JointId, m: Mat) => {
    if (rest[id]) at[id] = apply(m, rest[id]);
  };
  place('quadril', mats[ROOT]);
  // Os ossos estão em ordem: o de cima vem antes.
  for (const b of RIGS[kind].bones) {
    const pm = mats[b.parent];
    const r = rest[b.a];
    const o = apply(pm, r);
    const t = world[b.parent] + (pose.rot[b.id] ?? 0);
    const c = Math.cos(t);
    const s = Math.sin(t);
    const k = pose.len?.[b.id] ?? 1;
    let [xx, xy, yy] = [1, 0, 1];
    if (k !== 1) {
      // Encurta só no sentido do osso: a grossura fica.
      const l = dist(r, rest[b.b]) || 1;
      const ux = (rest[b.b].x - r.x) / l;
      const uy = (rest[b.b].y - r.y) / l;
      [xx, xy, yy] = [1 + (k - 1) * ux * ux, (k - 1) * ux * uy, 1 + (k - 1) * uy * uy];
    }
    const [m0, m1, m2, m3] = [c * xx - s * xy, s * xx + c * xy, c * xy - s * yy, s * xy + c * yy];
    const m: Mat = [m0, m1, m2, m3, o.x - m0 * r.x - m2 * r.y, o.y - m1 * r.x - m3 * r.y];
    mats[b.id] = m;
    world[b.id] = t;
    at[b.a] ??= o;
    place(b.b, m);
  }
  return { mats, world, at };
}

const setRot = (p: Pose, id: BoneId, v: number): Pose => ({ ...p, rot: { ...p.rot, [id]: near(v, p.rot[id] ?? 0) } });

/** Gira o osso para ele apontar na direção `dir` (radianos, na folha). */
export function aim(kind: RigKind, rest: Rest, pose: Pose, id: BoneId, dir: number): Pose {
  const b = boneDef(kind, id);
  if (!b) return pose;
  const w = solve(kind, rest, pose).world[b.parent];
  return setRot(pose, id, dir - angle(rest[b.a], rest[b.b]) - w);
}

/** De que lado o membro dobra: +1, −1 (0: está reto). */
export function bendOf(kind: RigKind, at: Rest, upper: BoneId, lower: BoneId): number {
  const u = boneDef(kind, upper)!;
  const l = boneDef(kind, lower)!;
  const a = at[u.a], b = at[u.b], c = at[l.b];
  const cross = (b.x - a.x) * (c.y - b.y) - (b.y - a.y) * (c.x - b.x);
  const k = dist(a, b) * dist(b, c);
  return k > 0 && Math.abs(cross) / k > 0.02 ? Math.sign(cross) : 0;
}

/** O lado de dobrar quando o membro está reto: cotovelo para fora e para baixo, joelho para fora. */
function naturalBend(kind: RigKind, rest: Rest, upper: BoneId): number {
  const u = boneDef(kind, upper)!;
  if (kind === 'quadrupede') {
    // De lado: o joelho da frente e o de trás dobram para trás e para a frente do bicho.
    const face = rest.pescoco && rest.quadril && rest.pescoco.x < rest.quadril.x ? -1 : 1;
    return upper.startsWith('braco') ? face : -face;
  }
  const side = rest[u.a].x >= rest.quadril.x ? 1 : -1;
  return upper.startsWith('braco') ? -side : side;
}

/**
 * Leva a ponta de dois ossos até `target` (a mão até o dedo: o cotovelo
 * acompanha). `bend`: lado para dobrar. Longe demais: estica reto nessa direção.
 */
export function reach(kind: RigKind, rest: Rest, pose: Pose, upper: BoneId, lower: BoneId, target: Pt, bend = 0, end?: BoneId): Pose {
  const u = boneDef(kind, upper);
  const l = boneDef(kind, lower);
  if (!u || !l) return pose;
  const now = solve(kind, rest, pose);
  const o = now.at[u.a];
  const la = dist(rest[u.a], rest[u.b]) * (pose.len?.[upper] ?? 1);
  const lb = dist(rest[l.a], rest[l.b]) * (pose.len?.[lower] ?? 1);
  if (la < 1e-3 || lb < 1e-3) return pose;
  const d = Math.min(la + lb - 1e-3, Math.max(Math.abs(la - lb) + 1e-3, dist(o, target)));
  const dir = dist(o, target) < 1e-6 ? angle(o, now.at[l.b]) : angle(o, target);
  const side = bend || bendOf(kind, now.at, upper, lower) || bendOf(kind, rest, upper, lower) || naturalBend(kind, rest, upper);
  const cosA = Math.min(1, Math.max(-1, (la * la + d * d - lb * lb) / (2 * la * d)));
  const up = dir - side * Math.acos(cosA);
  const elbow = { x: o.x + la * Math.cos(up), y: o.y + la * Math.sin(up) };
  const hand = { x: o.x + d * Math.cos(dir), y: o.y + d * Math.sin(dir) };
  let p = aim(kind, rest, pose, upper, up);
  p = aim(kind, rest, p, lower, angle(elbow, hand));
  if (end) {
    // O pé continua apontado para onde estava.
    const e = boneDef(kind, end)!;
    p = aim(kind, rest, p, end, now.world[end] + angle(rest[e.a], rest[e.b]));
  }
  return p;
}

/** Dobra o membro para o outro lado, com a ponta no mesmo lugar. */
export function flip(kind: RigKind, rest: Rest, pose: Pose, upper: BoneId, lower: BoneId, end?: BoneId): Pose {
  const now = solve(kind, rest, pose);
  const side = bendOf(kind, now.at, upper, lower) || naturalBend(kind, rest, upper);
  return reach(kind, rest, pose, upper, lower, now.at[boneDef(kind, lower)!.b], -side, end);
}

/** Os membros de baixo, que ficam no chão quando o corpo mexe. */
export function legs(kind: RigKind): { upper: BoneId; lower: BoneId; end: BoneId; ankle: JointId }[] {
  const out = SIDES.map((s) => ({ upper: `coxa-${s}`, lower: `canela-${s}`, end: `pe-${s}`, ankle: `tornozelo-${s}` }));
  if (kind === 'quadrupede') out.push(...SIDES.map((s) => ({ upper: `braco-${s}`, lower: `antebraco-${s}`, end: `mao-${s}`, ankle: `pulso-${s}` })));
  return out;
}

/** Leva o corpo; com `pin`, os pés tentam ficar onde estão e os joelhos dobram. */
export function moveBody(kind: RigKind, rest: Rest, pose: Pose, dx: number, dy: number, pin: boolean): Pose {
  const before = solve(kind, rest, pose).at;
  let p: Pose = { ...pose, dx: pose.dx + dx, dy: pose.dy + dy };
  if (pin) for (const l of legs(kind)) p = reach(kind, rest, p, l.upper, l.lower, before[l.ankle], bendOf(kind, before, l.upper, l.lower), l.end);
  return p;
}

/** Começo do arraste: o que não muda enquanto o dedo está na folha. */
export interface Grab {
  joint?: JointId;
  /** Segurou o meio do osso (gira ele). */
  bone?: BoneId;
  start: Pt;
  pose: Pose;
  at: Rest;
  bend: number;
}

export function grab(kind: RigKind, rest: Rest, pose: Pose, what: { joint?: JointId; bone?: BoneId }, start: Pt): Grab {
  const at = solve(kind, rest, pose).at;
  const d = what.joint ? jointDef(kind, what.joint)?.drag : undefined;
  return { ...what, start, pose, at, bend: d?.kind === 'alcanca' ? bendOf(kind, at, d.upper, d.lower) : 0 };
}

/** A pose com o dedo em `p` (sempre a partir do começo do arraste, sem acumular erro). */
export function dragTo(kind: RigKind, rest: Rest, g: Grab, p: Pt, opts: { pin: boolean; body?: boolean }): Pose {
  const def = g.joint ? jointDef(kind, g.joint)?.drag : g.bone ? ({ kind: 'gira', bone: g.bone } as const) : undefined;
  if (opts.body || !def || def.kind === 'corpo') return moveBody(kind, rest, g.pose, p.x - g.start.x, p.y - g.start.y, opts.pin && !opts.body);
  if (def.kind === 'alcanca') {
    const w = g.at[g.joint!];
    const to = { x: w.x + p.x - g.start.x, y: w.y + p.y - g.start.y };
    return reach(kind, rest, g.pose, def.upper, def.lower, to, g.bend, def.keep ? def.end : undefined);
  }
  const b = boneDef(kind, def.bone)!;
  const o = g.at[b.a];
  if (dist(o, g.start) < 2) return g.pose;
  const turn = near(angle(o, p) - angle(o, g.start), 0);
  return setRot(g.pose, b.id, (g.pose.rot[b.id] ?? 0) + turn);
}

/** O que está debaixo do dedo: a junta mais perto (até `rj`), senão o osso (até `rb`). */
export function hit(kind: RigKind, at: Rest, p: Pt, rj: number, rb: number): { joint?: JointId; bone?: BoneId } | null {
  let best: JointId | null = null;
  let bd = rj;
  for (const j of RIGS[kind].joints) {
    const d = dist(at[j.id], p);
    if (d <= bd) {
      bd = d;
      best = j.id;
    }
  }
  if (best) return { joint: best };
  let bone: BoneId | null = null;
  bd = rb;
  for (const b of RIGS[kind].bones) {
    const d = segDist(p, at[b.a], at[b.b]);
    if (d <= bd) {
      bd = d;
      bone = b.id;
    }
  }
  return bone ? { bone } : null;
}

/** Distância de um ponto a um segmento. */
export function segDist(p: Pt, a: Pt, b: Pt): number {
  const dx = b.x - a.x;
  const dy = b.y - a.y;
  const k = dx * dx + dy * dy;
  const t = k > 0 ? Math.min(1, Math.max(0, ((p.x - a.x) * dx + (p.y - a.y) * dy) / k)) : 0;
  return Math.hypot(p.x - a.x - dx * t, p.y - a.y - dy * t);
}

/** O braço ou a perna de que a junta faz parte (para dobrar para o outro lado). */
export function limbOf(kind: RigKind, id: JointId): { upper: BoneId; lower: BoneId; end?: BoneId } | null {
  for (const j of RIGS[kind].joints) {
    const d = j.drag;
    if (d.kind !== 'alcanca') continue;
    if (j.id === id || boneDef(kind, d.upper)!.b === id) return { upper: d.upper, lower: d.lower, end: d.keep ? d.end : undefined };
  }
  return null;
}

/** "Cotovelo esq." */
export const shortJoint = (kind: RigKind, id: JointId) => (jointDef(kind, id)?.name ?? '').replace('esquerdo', 'esq.').replace('esquerda', 'esq.').replace('direito', 'dir.').replace('direita', 'dir.');

/** Quanto o osso da junta girou nesta pose, em graus (null: é uma junta que leva o corpo, não gira). */
export function turnOf(kind: RigKind, pose: Pose, id: JointId): number | null {
  if (jointDef(kind, id)?.drag.kind === 'corpo') return null;
  const b = boneOfJoint(kind, id);
  return b ? Math.round(((pose.rot[b.id] ?? 0) * 180) / Math.PI) + 0 : null;
}

/** "Pulso esquerdo" → "o pulso" */
function toJoint(name: string): string {
  const n = name.replace(/ (esquerd|direit)[oa]$/, '').toLowerCase();
  return `${/^(ponta|cintura|base|nuca|pata|dobra|anca)/.test(n) ? 'a' : 'o'} ${n}`;
}

/** A dobra no desenho (graus) e o osso que sai da junta, para o painel. */
export function jointFacts(kind: RigKind, rest: Rest, id: JointId): { bend: number | null; next: { name: string; length: number } | null } {
  const out = RIGS[kind].bones.find((b) => b.a === id);
  const inn = RIGS[kind].bones.find((b) => b.b === id);
  const deg = out && inn ? Math.round(Math.abs(near(angle(rest[out.a], rest[out.b]) - angle(rest[inn.a], rest[inn.b]), 0)) * (180 / Math.PI)) : null;
  return { bend: deg, next: out ? { name: toJoint(jointDef(kind, out.b)!.name), length: Math.round(dist(rest[out.a], rest[out.b])) } : null };
}

// --- poses na linha do tempo ---------------------------------------------------

export function isRest(p: Pose): boolean {
  return Math.abs(p.dx) < 0.01 && Math.abs(p.dy) < 0.01 && Object.values(p.rot).every((r) => Math.abs(r) < 1e-4) && Object.values(p.len ?? {}).every((k) => Math.abs(k - 1) < 1e-3);
}

/** O meio entre duas poses (0..1). */
export function mix(a: Pose, b: Pose, t: number): Pose {
  if (t <= 0) return a;
  if (t >= 1) return b;
  const rot: Pose['rot'] = {};
  for (const k of new Set([...Object.keys(a.rot), ...Object.keys(b.rot)])) rot[k] = (a.rot[k] ?? 0) * (1 - t) + (b.rot[k] ?? 0) * t;
  return { dx: a.dx * (1 - t) + b.dx * t, dy: a.dy * (1 - t) + b.dy * t, rot, ...lens([a, b], (g) => g(a) * (1 - t) + g(b) * t) };
}

/** Junta o encurtamento de várias poses (nada, se nenhuma encurta). */
function lens(ps: Pose[], f: (get: (p: Pose) => number) => number): Pick<Pose, 'len'> {
  const ids = new Set(ps.flatMap((p) => Object.keys(p.len ?? {})));
  return ids.size ? { len: Object.fromEntries([...ids].map((id) => [id, f((p) => p.len?.[id] ?? 1)])) } : {};
}

/** O meio entre `b` e `c` sem parar em nenhuma: a curva leva em conta a pose de antes e a de depois. */
function glide(a: PoseKey, b: PoseKey, c: PoseKey, d: PoseKey, f: number): Pose {
  const T = c.at - b.at;
  const t = (f - b.at) / T;
  const curve = (g: (p: Pose) => number) => {
    const [pa, pb, pc, pd] = [g(a.pose), g(b.pose), g(c.pose), g(d.pose)];
    const vb = a === b ? pc - pb : ((pc - pa) / (c.at - a.at)) * T;
    const vc = c === d ? pc - pb : ((pd - pb) / (d.at - b.at)) * T;
    const t2 = t * t;
    const t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * pb + (t3 - 2 * t2 + t) * vb + (3 * t2 - 2 * t3) * pc + (t3 - t2) * vc;
  };
  const ps = [a, b, c, d].map((k) => k.pose);
  const rot = Object.fromEntries([...new Set(ps.flatMap((p) => Object.keys(p.rot)))].map((id) => [id, curve((p) => p.rot[id] ?? 0)]));
  return { dx: curve((p) => p.dx), dy: curve((p) => p.dy), rot, ...lens(ps, curve) };
}

/** Sai devagar e chega devagar (o meio do movimento é o mais rápido). */
export const ease = (t: number) => t * t * (3 - 2 * t);

export const poseKeyAt = (keys: PoseKey[], f: number) => keys.find((k) => k.at === f) ?? null;

/** A pose do quadro `f`: a gravada, o meio entre duas, ou a mais perto nas pontas. */
export function poseAt(keys: PoseKey[], f: number): Pose {
  if (!keys.length) return REST_POSE;
  if (f <= keys[0].at) return keys[0].pose;
  for (let i = 1; i < keys.length; i++) {
    const a = keys[i - 1];
    const b = keys[i];
    if (f < b.at && a.move && f > a.at) return glide(keys[i - 2]?.move ? keys[i - 2] : a, a, b, b.move && keys[i + 1] ? keys[i + 1] : b, f);
    if (f < b.at) return mix(a.pose, b.pose, ease((f - a.at) / (b.at - a.at)));
  }
  return keys[keys.length - 1].pose;
}

/** Grava a pose no quadro (troca a que estiver lá). Os giros ficam perto dos vizinhos. */
export function setKey(keys: PoseKey[], at: number, pose: Pose): PoseKey[] {
  const prev = [...keys].reverse().find((k) => k.at < at) ?? keys.find((k) => k.at > at);
  const rot = Object.fromEntries(Object.entries(pose.rot).map(([k, v]) => [k, prev ? near(v, prev.pose.rot[k] ?? 0) : near(v, 0)]));
  // Mexer num quadro de um movimento pronto não quebra o embalo dele.
  const old = keys.find((k) => k.at === at) ?? (keys.some((k) => k.at > at) ? [...keys].reverse().find((k) => k.at < at) : undefined);
  return [...keys.filter((k) => k.at !== at), { at, pose: { ...pose, rot }, ...(old?.move ? { move: old.move } : {}) }].sort((a, b) => a.at - b.at);
}

export const removeKey = (keys: PoseKey[], at: number) => keys.filter((k) => k.at !== at);

/** Quantos quadros até a pose seguinte (null: é a última, ou não tem pose em `at`). */
export function gapAfter(keys: PoseKey[], at: number): number | null {
  const i = keys.findIndex((k) => k.at === at);
  return i < 0 || i + 1 >= keys.length ? null : keys[i + 1].at - at;
}

/** "Pose nova": grava a pose de agora e uma cópia dela `step` quadros à frente; se já tem pose ali, as seguintes esperam. */
export function addPose(keys: PoseKey[], at: number, step = 6): { keys: PoseKey[]; at: number } {
  const pose = poseAt(keys, at);
  let out = poseKeyAt(keys, at) ? keys : setKey(keys, at, pose);
  const to = at + step;
  if (out.some((k) => k.at > at && k.at <= to)) out = out.map((k) => (k.at > at ? { ...k, at: k.at + step } : k));
  return { keys: setKey(out, to, pose), at: to };
}

/** Muda o tempo até a pose seguinte; as de depois andam junto. */
export function setGap(keys: PoseKey[], at: number, gap: number): PoseKey[] {
  const now = gapAfter(keys, at);
  if (now === null) return keys;
  const by = Math.max(1, Math.min(120, Math.round(gap))) - now;
  return keys.map((k) => (k.at > at ? { ...k, at: k.at + by } : k));
}

// --- poses de teste ------------------------------------------------------------

export interface TestPose {
  id: string;
  name: string;
  /** Direção de cada osso em graus, na folha, para um lado que fica à DIREITA na tela (0 = direita, 90 = baixo). */
  aim?: Partial<Record<string, number>>;
  /** Só do lado esquerdo do personagem / só do direito. */
  esq?: Partial<Record<string, number>>;
  dir?: Partial<Record<string, number>>;
  /** Quanto o corpo desce, em tamanhos da perna (negativo: sobe). */
  down?: number;
  /** Os pés ficam no chão. */
  pin?: boolean;
}

const BIPED_TESTS: TestPose[] = [
  { id: 'em-pe', name: 'Em pé' },
  { id: 'abertos', name: 'Braços abertos', aim: { braco: 2, antebraco: 0, mao: 0 } },
  { id: 'acenar', name: 'Acenar', esq: { braco: -30, antebraco: -78, mao: -84 } },
  { id: 'agachar', name: 'Agachar', aim: { braco: 45, antebraco: 5, mao: 0 }, down: 0.32, pin: true },
  { id: 'pular', name: 'Pular', aim: { braco: -45, antebraco: -65, mao: -65, coxa: 55, canela: 118 }, down: -0.35 },
  { id: 'chutar', name: 'Chutar', aim: { braco: 35, antebraco: 10 }, esq: { coxa: 22, canela: 12 } },
];

export const TEST_POSES: Record<RigKind, TestPose[]> = {
  bipede: BIPED_TESTS,
  voador: [
    BIPED_TESTS[0],
    { id: 'asas-abertas', name: 'Asas abertas', aim: { 'asa-a': -12, 'asa-b': 4 } },
    { id: 'asas-cima', name: 'Asas para cima', aim: { 'asa-a': -62, 'asa-b': -78 } },
    { id: 'asas-baixo', name: 'Asas para baixo', aim: { 'asa-a': 32, 'asa-b': 62 }, down: -0.15 },
    BIPED_TESTS[2],
    { id: 'voar', name: 'Voar', aim: { 'asa-a': -25, 'asa-b': -5, braco: 60, antebraco: 80, coxa: 80, canela: 100 }, down: -0.3 },
  ],
  // De lado: 0 aponta para onde o bicho olha.
  quadrupede: [
    { id: 'em-pe', name: 'Em pé' },
    { id: 'andar', name: 'Andar', esq: { braco: 68, antebraco: 92, coxa: 112, canela: 98 }, dir: { braco: 112, antebraco: 122, coxa: 70, canela: 96 } },
    { id: 'correr', name: 'Correr', aim: { braco: 35, antebraco: 25, mao: 25, coxa: 145, canela: 155, pe: 150, pescoco: -20, 'rabo-a': 188, 'rabo-b': 182, 'rabo-c': 178 }, down: -0.12 },
    { id: 'sentar', name: 'Sentar', aim: { 'tronco-baixo': -38, 'tronco-alto': -32, braco: 88, antebraco: 92, mao: 60, coxa: 25, canela: 128, pe: 10 }, down: 0.42 },
    { id: 'pular', name: 'Pular', aim: { 'tronco-baixo': -20, 'tronco-alto': -16, braco: 40, antebraco: 110, mao: 110, coxa: 128, canela: 110, pe: 100 }, down: -0.3 },
    { id: 'farejar', name: 'Farejar', aim: { pescoco: 48, cabeca: 62 } },
  ],
};

const DEG = Math.PI / 180;

/** Monta uma pose de teste para este esqueleto (que lado está à direita na tela sai das juntas). */
export function testPose(kind: RigKind, rest: Rest, t: TestPose): Pose {
  if (t.id === 'sentar') return sitPose(rest, t);
  return aimed(kind, rest, t);
}

/** Bicho sentado: as costas inclinam até as patas da frente encostarem no mesmo chão das de trás. */
function sitPose(rest: Rest, t: TestPose): Pose {
  const low = (p: Pose, ids: JointId[]) => {
    const { at } = solve('quadrupede', rest, p);
    return Math.max(...ids.map((id) => at[id].y));
  };
  const sit = (back: number) => aimed('quadrupede', rest, { ...t, aim: { ...t.aim, 'tronco-baixo': back, 'tronco-alto': back + 6 } });
  const FRONT: JointId[] = ['pulso-esq', 'pulso-dir', 'dedos-esq', 'dedos-dir'];
  const BACK: JointId[] = ['tornozelo-esq', 'tornozelo-dir', 'ponta-esq', 'ponta-dir'];
  let up = -70;
  let flat = 0;
  for (let i = 0; i < 12; i++) {
    const p = sit((up + flat) / 2);
    if (low(p, FRONT) > low(p, BACK)) flat = (up + flat) / 2;
    else up = (up + flat) / 2;
  }
  const p = sit((up + flat) / 2);
  return { ...p, dy: p.dy + low(REST_POSE, [...FRONT, ...BACK]) - low(p, BACK) };
}

function aimed(kind: RigKind, rest: Rest, t: TestPose): Pose {
  let p: Pose = REST_POSE;
  const leg = dist(rest['perna-esq'], rest['joelho-esq']) + dist(rest['joelho-esq'], rest['tornozelo-esq']);
  if (t.down) p = moveBody(kind, rest, p, 0, t.down * leg, !!t.pin);
  const quad = kind === 'quadrupede';
  const face = rest.pescoco.x < rest.quadril.x ? -1 : 1;
  for (const b of RIGS[kind].bones) {
    const side = b.id.endsWith('-esq') ? 'esq' : b.id.endsWith('-dir') ? 'dir' : null;
    const base = side ? b.id.slice(0, -4) : b.id;
    const deg = (side && t[side]?.[base]) ?? t.aim?.[base];
    if (deg === undefined || deg === null) continue;
    const top = side && rest[`${limbTop(base)}-${side}`];
    const s = quad ? face : top && top.x < rest.pescoco.x ? -1 : 1;
    p = aim(kind, rest, p, b.id, (s > 0 ? deg : 180 - deg) * DEG);
  }
  return { ...p, rot: Object.fromEntries(Object.entries(p.rot).map(([k, v]) => [k, near(v, 0)])) };
}

/** A junta de cima do membro a que o osso pertence (ombro, quadril, começo da asa). */
function limbTop(base: string): string {
  return /^(braco|antebraco|mao)$/.test(base) ? 'ombro' : /^(coxa|canela|pe)$/.test(base) ? 'perna' : 'asa';
}

// --- figura de palitos dos cartões ---------------------------------------------

/** Um esqueleto de costume numa caixa de 100×100 (para o desenho dos cartões e quando não há pistas). */
export const TEMPLATE: Record<RigKind, Rest> = (() => {
  const two = (list: [string, number, number][]) => {
    const r: Rest = {};
    for (const [id, dx, y] of list) {
      r[`${id}-esq`] = { x: 50 + dx, y };
      r[`${id}-dir`] = { x: 50 - dx, y };
    }
    return r;
  };
  const bip: Rest = {
    quadril: { x: 50, y: 56 },
    peito: { x: 50, y: 42 },
    pescoco: { x: 50, y: 28 },
    topo: { x: 50, y: 3 },
    ...two([['ombro', 13, 31], ['cotovelo', 22, 43], ['pulso', 27, 54], ['dedos', 29, 60], ['perna', 7, 58], ['joelho', 9, 75], ['tornozelo', 10, 91], ['ponta', 16, 96]]),
  };
  return {
    bipede: bip,
    voador: { ...bip, ...two([['asa', 8, 34], ['dobra', 32, 22], ['pena', 48, 34]]) },
    quadrupede: {
      quadril: { x: 24, y: 42 },
      peito: { x: 42, y: 41 },
      pescoco: { x: 62, y: 38 },
      nuca: { x: 74, y: 20 },
      topo: { x: 93, y: 26 },
      'rabo-1': { x: 15, y: 38 },
      'rabo-2': { x: 8, y: 30 },
      'rabo-3': { x: 4, y: 20 },
      'ombro-esq': { x: 62, y: 48 },
      'cotovelo-esq': { x: 61, y: 67 },
      'pulso-esq': { x: 63, y: 87 },
      'dedos-esq': { x: 67, y: 95 },
      'ombro-dir': { x: 57, y: 48 },
      'cotovelo-dir': { x: 54, y: 67 },
      'pulso-dir': { x: 55, y: 87 },
      'dedos-dir': { x: 59, y: 95 },
      'perna-esq': { x: 28, y: 48 },
      'joelho-esq': { x: 32, y: 66 },
      'tornozelo-esq': { x: 27, y: 87 },
      'ponta-esq': { x: 32, y: 95 },
      'perna-dir': { x: 23, y: 48 },
      'joelho-dir': { x: 26, y: 66 },
      'tornozelo-dir': { x: 19, y: 87 },
      'ponta-dir': { x: 24, y: 95 },
    },
  };
})();

/** O esqueleto de costume em cada vista. De lado, olha para a direita. */
export const VIEW_TEMPLATE: Record<RigKind, Record<View, Rest>> = (() => {
  const pair = (r: Rest, list: [string, number, number, number, number][]) => {
    for (const [id, ax, ay, bx, by] of list) {
      r[`${id}-esq`] = { x: ax, y: ay };
      r[`${id}-dir`] = { x: bx, y: by };
    }
    return r;
  };
  const same = (id: string, x: number, y: number): [string, number, number, number, number] => [id, x, y, x, y];
  const two = (id: string, dx: number, y: number): [string, number, number, number, number] => [id, 50 + dx, y, 50 - dx, y];
  const side = pair({ quadril: { x: 49, y: 56 }, peito: { x: 49, y: 42 }, pescoco: { x: 50, y: 28 }, topo: { x: 51, y: 3 } }, [
    same('ombro', 50, 32), same('cotovelo', 48, 44), same('pulso', 51, 55), same('dedos', 53, 61),
    same('perna', 49, 57), same('joelho', 51, 74), same('tornozelo', 49, 91), same('ponta', 58, 96),
  ]);
  const wings = pair({ ...side }, [['asa', 47, 34, 47, 34], ['dobra', 27, 24, 24, 29], ['pena', 10, 33, 8, 40]]);
  const spine = (hip: number, neck: number, nape: number, nose: number): Rest => ({
    quadril: { x: 50, y: hip }, peito: { x: 50, y: (hip + neck) / 2 }, pescoco: { x: 50, y: neck }, nuca: { x: 50, y: nape }, topo: { x: 50, y: nose },
  });
  const quadFront = pair({ ...spine(38, 44, 14, 36), 'rabo-1': { x: 57, y: 33 }, 'rabo-2': { x: 65, y: 28 }, 'rabo-3': { x: 71, y: 20 } }, [
    two('ombro', 11, 48), two('cotovelo', 12, 68), two('pulso', 12, 88), two('dedos', 13, 95),
    two('perna', 6, 48), two('joelho', 6, 66), two('tornozelo', 6, 82), two('ponta', 6, 88),
  ]);
  const quadBack = pair({ ...spine(44, 36, 27, 7), 'rabo-1': { x: 53, y: 52 }, 'rabo-2': { x: 58, y: 60 }, 'rabo-3': { x: 60, y: 70 } }, [
    two('perna', 11, 48), two('joelho', 12, 68), two('tornozelo', 12, 88), two('ponta', 13, 95),
    two('ombro', 6, 48), two('cotovelo', 6, 66), two('pulso', 6, 82), two('dedos', 6, 88),
  ]);
  return {
    bipede: { frente: TEMPLATE.bipede, lado: side, costas: TEMPLATE.bipede },
    voador: { frente: TEMPLATE.voador, lado: wings, costas: TEMPLATE.voador },
    quadrupede: { frente: quadFront, lado: TEMPLATE.quadrupede, costas: quadBack },
  };
})();

/** A vista de costume de cada tipo: bicho de quatro patas quase sempre é desenhado de lado. */
export const usualView = (kind: RigKind): View => (kind === 'quadrupede' ? 'lado' : 'frente');

/** Para que lado o esqueleto olha, pelas juntas: o pescoço do bicho, os pés de quem anda em dois. */
export function facingOf(kind: RigKind, rest: Rest): Facing {
  if (kind === 'quadrupede') return rest.pescoco.x < rest.quadril.x ? -1 : 1;
  return rest['ponta-esq'].x - rest['tornozelo-esq'].x + rest['ponta-dir'].x - rest['tornozelo-dir'].x < 0 ? -1 : 1;
}

export interface Figure {
  lines: [Pt, Pt][];
  joints: Pt[];
  head: { x: number; y: number; r: number };
  /** De frente: os olhos. De lado: o nariz. De costas: nada (a cabeça vai cheia, só cabelo). */
  eyes: Pt[];
  nose: [Pt, Pt] | null;
  back: boolean;
}

/** A pose como figura de palitos numa caixa `size`×`size` (cartões "Teste o esqueleto" e tipos). */
export function figure(kind: RigKind, pose: Pose = REST_POSE, size = 80, view: View = usualView(kind)): Figure {
  const k = (size * 0.88) / 100;
  const pad = size * 0.06;
  const { at, world } = solve(kind, VIEW_TEMPLATE[kind][view], pose);
  const q = (p: Pt): Pt => ({ x: Math.round((pad + p.x * k) * 10) / 10, y: Math.round((pad + p.y * k) * 10) / 10 });
  const def = RIGS[kind];
  const lines: [Pt, Pt][] = [];
  for (const l of def.links) lines.push([q(at[l.a]), q(at[l.b])]);
  // De frente, o focinho do bicho fica por cima do pescoço.
  const under = kind === 'quadrupede' && view === 'frente' ? ['cabeca', 'pescoco'] : ['cabeca'];
  for (const b of def.bones) if (!under.includes(b.id) && !/^(mao|pe)-/.test(b.id)) lines.push([q(at[b.a]), q(at[b.b])]);
  const cab = def.bones.find((b) => b.id === 'cabeca')!;
  const a = q(at[cab.a]);
  const b = q(at[cab.b]);
  const joints = def.joints.filter((j) => /^(cotovelo|joelho|dobra)-/.test(j.id)).map((j) => q(at[j.id]));
  const head = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2, r: Math.round(dist(a, b) * 4.4) / 10 };
  const c = Math.cos(world.cabeca);
  const s = Math.sin(world.cabeca);
  const on = (x: number, y: number): Pt => ({ x: Math.round((head.x + (x * c - y * s) * head.r) * 10) / 10, y: Math.round((head.y + (x * s + y * c) * head.r) * 10) / 10 });
  return {
    lines,
    joints,
    head,
    eyes: view === 'frente' ? [on(-0.36, -0.05), on(0.36, -0.05)] : [],
    nose: view === 'lado' && kind !== 'quadrupede' ? [on(1, 0.05), on(1.35, 0.2)] : null,
    back: view === 'costas',
  };
}

// --- partes e ossos --------------------------------------------------------------

const PART_BONES: Partial<Record<PartId, BoneId[]>> = {
  tronco: [ROOT, 'tronco-baixo', 'tronco-alto'],
  cabeca: ['cabeca'],
  pescoco: ['pescoco'],
  rabo: ['rabo-a', 'rabo-b', 'rabo-c'],
  'asa-esq': ['asa-a-esq', 'asa-b-esq'],
  'asa-dir': ['asa-a-dir', 'asa-b-dir'],
};

/** Ossos que a parte cobre neste tipo de esqueleto (vazio: ele não tem essa parte). */
export function bonesOfPart(kind: RigKind, p: PartId): BoneId[] {
  const list = PART_BONES[p] ?? [p];
  return list.filter((b) => b === ROOT || defs[kind].bone.has(b));
}

/** Onde a parte se prende quando o esqueleto não tem um osso só para ela (olho → cabeça, rabo num bípede → quadril). */
const CARRIER: Partial<Record<PartId, BoneId>> = {
  'olho-esq': 'cabeca',
  'olho-dir': 'cabeca',
  sobrancelhas: 'cabeca',
  nariz: 'cabeca',
  boca: 'cabeca',
  pescoco: 'tronco-alto',
  rabo: ROOT,
  'asa-esq': 'tronco-alto',
  'asa-dir': 'tronco-alto',
};

/** De quem a parte sai: sem uma camada própria, quem está acima dela carrega os ossos. */
const ABOVE: Partial<Record<PartId, PartId>> = {
  cabeca: 'pescoco',
  pescoco: 'tronco',
  rabo: 'tronco',
  'asa-esq': 'tronco',
  'asa-dir': 'tronco',
  'braco-esq': 'tronco',
  'braco-dir': 'tronco',
  'coxa-esq': 'tronco',
  'coxa-dir': 'tronco',
  'antebraco-esq': 'braco-esq',
  'antebraco-dir': 'braco-dir',
  'mao-esq': 'antebraco-esq',
  'mao-dir': 'antebraco-dir',
  'canela-esq': 'coxa-esq',
  'canela-dir': 'coxa-dir',
  'pe-esq': 'canela-esq',
  'pe-dir': 'canela-dir',
};

/**
 * Que ossos mexem cada parte, sabendo quais têm camada própria. Uma parte sem
 * camada fica com quem está acima dela: um "Braço esquerdo" inteiro leva o
 * braço, o antebraço e a mão, e dobra no cotovelo.
 */
export function coverage(kind: RigKind, present: Set<PartId>): Map<PartId, BoneId[]> {
  const out = new Map<PartId, BoneId[]>();
  for (const p of present) {
    const own = bonesOfPart(kind, p);
    out.set(p, own.length ? [...own] : CARRIER[p] ? [CARRIER[p]] : []);
  }
  for (const p of Object.keys(ABOVE) as PartId[]) {
    if (present.has(p)) continue;
    const bones = bonesOfPart(kind, p);
    if (!bones.length) continue;
    let up: PartId | undefined = ABOVE[p];
    while (up && !present.has(up)) up = ABOVE[up];
    if (up) out.get(up)!.push(...bones);
  }
  return out;
}

/** Segmentos de um osso para pesar a malha. O tronco leva também as ligações com ombros e pernas. */
export function boneSegments(kind: RigKind, rest: Rest, id: BoneId): [Pt, Pt][] {
  const out: [Pt, Pt][] = [];
  const b = boneDef(kind, id);
  if (b) out.push([rest[b.a], rest[b.b]]);
  for (const l of RIGS[kind].links) if (l.bone === id) out.push([rest[l.a], rest[l.b]]);
  return out;
}

/** Espelha um ponto no eixo do corpo (a reta em pé que passa pelo pescoço e o quadril). */
export function mirrorPoint(rest: Rest, p: Pt): Pt {
  return { x: rest.pescoco.x + rest.quadril.x - p.x, y: p.y };
}

/** Aceita só um esqueleto completo e com números de verdade. */
export function sanitizeRest(kind: RigKind, raw: unknown): Rest | null {
  if (!raw || typeof raw !== 'object') return null;
  const out: Rest = {};
  for (const j of RIGS[kind].joints) {
    const p = (raw as Record<string, unknown>)[j.id] as Record<string, unknown> | undefined;
    if (!p || typeof p.x !== 'number' || typeof p.y !== 'number' || !Number.isFinite(p.x) || !Number.isFinite(p.y)) return null;
    out[j.id] = { x: p.x, y: p.y };
  }
  return out;
}

export function sanitizeKeys(kind: RigKind, raw: unknown): PoseKey[] {
  if (!Array.isArray(raw)) return [];
  const n = (v: unknown) => (typeof v === 'number' && Number.isFinite(v) ? v : 0);
  const seen = new Set<number>();
  const out: PoseKey[] = [];
  for (const r of raw as Record<string, unknown>[]) {
    const at = r?.at;
    if (typeof at !== 'number' || !Number.isInteger(at) || at < 0 || seen.has(at)) continue;
    seen.add(at);
    const p = (r.pose ?? {}) as Record<string, unknown>;
    const rot: Pose['rot'] = {};
    for (const [k, v] of Object.entries((p.rot ?? {}) as Record<string, unknown>)) if (defs[kind].bone.has(k)) rot[k] = n(v);
    const mv = r.move as Record<string, unknown> | undefined;
    const len: Record<BoneId, number> = {};
    for (const [k, v] of Object.entries((p.len ?? {}) as Record<string, unknown>)) if (defs[kind].bone.has(k) && typeof v === 'number' && v > 0.05 && v < 4) len[k] = v;
    out.push({ at, pose: { dx: n(p.dx), dy: n(p.dy), rot, ...(Object.keys(len).length ? { len } : {}) }, ...(mv && Number.isInteger(mv.id) ? { move: { id: mv.id as number, x: n(mv.x) } } : {}) });
  }
  return out.sort((a, b) => a.at - b.at);
}
