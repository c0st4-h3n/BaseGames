// O rosto e a voz (Fase 6): que boca e que expressão aparecem em cada quadro.
// O tempo aqui é contado em 1/24 s (tique), não em quadros: trocar o projeto de
// 12 para 24 fps não desmonta a fala. Um quadro a 12 fps vale 2 tiques.
import type { Cel, DrawLayer, LayerId } from './layers';
import { MOUTH_IDS, STEP, type MouthId, type Span } from './lipsync';
import type { PartId } from './parts';
import { REST_POSE, RIGS, type Pose, type RigKind } from './rig';

export const TICKS = 24;
/** Fala mais comprida que um projeto aceita (s). */
export const VOICE_MAX = 60;

export type MoodId = 'feliz' | 'triste' | 'bravo' | 'surpreso' | 'piscar';
export const MOODS: { id: MoodId; name: string }[] = [
  { id: 'feliz', name: 'Feliz' },
  { id: 'triste', name: 'Triste' },
  { id: 'bravo', name: 'Bravo' },
  { id: 'surpreso', name: 'Surpreso' },
  { id: 'piscar', name: 'Piscar' },
];
export type Letter = Exclude<MouthId, 'X'>;
/** Um desenho a mais da camada, fora da linha do tempo: uma boca ou uma expressão. */
export type LookKey = Letter | MoodId;

export const isLetter = (k: unknown): k is Letter => typeof k === 'string' && k !== 'X' && (MOUTH_IDS as string[]).includes(k);
export const isMood = (k: unknown): k is MoodId => MOODS.some((m) => m.id === k);
export const isLook = (k: unknown): k is LookKey => isLetter(k) || isMood(k);

export interface Look {
  key: LookKey;
  /** Camadas do motor com a linha e a cor. */
  id: LayerId;
  color?: LayerId;
}

export interface Block<K extends string> {
  at: number;
  len: number;
  k: K;
}

export interface Voice {
  /** Qual gravação do projeto (os sons ficam fora da árvore). */
  key: string;
  name: string;
  /** Segundos. */
  dur: number;
  /** Volume de 0 a 9 em cada tique. */
  loud: number[];
  /** O que foi dito, se a pessoa escreveu. */
  text?: string;
}

/** O nó "Rosto" da árvore: no máximo um por projeto. */
export interface FaceLayer {
  type: 'face';
  id: LayerId;
  name: string;
  /** Desligado: sem voz, e as bocas e expressões não aparecem. */
  visible: boolean;
  opacity: number;
  voice?: Voice;
  /** Tique em que a voz começa. */
  start: number;
  /** Em ordem, sem sobrepor. Onde não tem bloco é o repouso. */
  mouths: Block<Letter>[];
  /** Onde não tem bloco é o rosto neutro. */
  moods: Block<MoodId>[];
  /** Piscar sozinho. */
  blink: boolean;
  /** A cabeça balança de leve com a voz. */
  nod: boolean;
}

export function faceLayer(id: LayerId, extra: Partial<FaceLayer> = {}): FaceLayer {
  return { type: 'face', id, name: 'Rosto', visible: true, opacity: 1, start: 0, mouths: [], moods: [], blink: true, nod: true, ...extra };
}

/** Partes que mudam com a expressão. */
export const MOOD_PARTS: PartId[] = ['olho-esq', 'olho-dir', 'sobrancelhas', 'boca'];
/** A expressão muda esta parte? (Piscar não muda a boca nem as sobrancelhas.) */
export const moodUses = (m: MoodId, p: PartId | undefined) => !!p && MOOD_PARTS.includes(p) && (m !== 'piscar' || p.startsWith('olho'));

// --- blocos -----------------------------------------------------------------------

export const ratio = (fps: number) => TICKS / fps;

const blockAt = <K extends string>(list: Block<K>[], t: number): K | null => {
  for (const b of list) if (t >= b.at && t < b.at + b.len) return b.k;
  return null;
};

/** A boca do quadro. Lábio fechado (M) e dente no lábio (F) são curtos: não podem sumir entre dois quadros. */
export function mouthAt(face: FaceLayer, f: number, fps: number): MouthId {
  const r = ratio(fps);
  for (let t = f * r; t < (f + 1) * r; t++) {
    const k = blockAt(face.mouths, t);
    if (k === 'M' || k === 'F') return k;
  }
  return blockAt(face.mouths, f * r) ?? 'X';
}

export const moodAt = (face: FaceLayer, f: number, fps: number): MoodId | null => blockAt(face.moods, f * ratio(fps));

const BLINK_EVERY = 84;
const BLINK_LEN = 3;

/** Piscada automática: a cada 3 ou 4 segundos, sem ritmo certo, sempre nos mesmos quadros. */
export function blinkAt(f: number, fps: number): boolean {
  const r = ratio(fps);
  const mid = f * r + Math.floor(r / 2);
  const k = Math.floor(mid / BLINK_EVERY);
  const at = k * BLINK_EVERY + 30 + ((k * 37 + 11) % 41);
  return mid >= at && mid < at + BLINK_LEN;
}

/** Troca o que tem de `from` até `to` (tiques) por `k` (null: esvazia). */
export function paintBlocks<K extends string>(list: Block<K>[], from: number, to: number, k: K | null): Block<K>[] {
  if (to <= from) return list;
  const out: Block<K>[] = [];
  for (const b of list) {
    const end = b.at + b.len;
    if (b.at < from) out.push({ ...b, len: Math.min(end, from) - b.at });
    if (end > to) out.push({ at: Math.max(b.at, to), len: end - Math.max(b.at, to), k: b.k });
  }
  if (k) out.push({ at: from, len: to - from, k });
  out.sort((a, b) => a.at - b.at);
  // Vizinhos iguais viram um só.
  const joined: Block<K>[] = [];
  for (const b of out) {
    const last = joined[joined.length - 1];
    if (last && last.k === b.k && last.at + last.len === b.at) last.len += b.len;
    else joined.push({ ...b });
  }
  return joined;
}

/** Leva a ponta do trecho [from, to) para `t`: o vizinho cede (ou ganha) o espaço. */
export function moveEdge<K extends string>(list: Block<K>[], from: number, to: number, side: 'start' | 'end', t: number, min: number): { list: Block<K>[]; from: number; to: number } {
  const k = blockAt(list, from);
  if (side === 'start') {
    const n = Math.max(0, Math.min(t, to - min));
    return { list: n < from ? paintBlocks(list, n, from, k) : paintBlocks(list, from, n, from > 0 ? blockAt(list, from - 1) : null), from: n, to };
  }
  const n = Math.max(t, from + min);
  return { list: n > to ? paintBlocks(list, to, n, k) : paintBlocks(list, n, to, blockAt(list, to)), from, to: n };
}

/** Um trecho de quadros com a mesma coisa, como a Timeline mostra. */
export interface Run<K extends string> {
  at: number;
  len: number;
  k: K | null;
}

export function runsOf<K extends string>(count: number, get: (f: number) => K | null): Run<K>[] {
  const out: Run<K>[] = [];
  for (let f = 0; f < count; f++) {
    const k = get(f);
    const last = out[out.length - 1];
    if (last && last.k === k) last.len++;
    else out.push({ at: f, len: 1, k });
  }
  return out;
}

/** Quantos quadros a voz e os blocos ocupam. */
export function faceFrames(face: FaceLayer | null, fps: number): number {
  if (!face) return 0;
  let end = face.voice ? face.start + face.voice.dur * TICKS : 0;
  for (const b of [...face.mouths, ...face.moods]) end = Math.max(end, b.at + b.len);
  return Math.ceil(end / ratio(fps) - 1e-6);
}

/** Tem fala ou expressão marcada? (Aí os desenhos parados ficam na tela até o fim.) */
export const faceActive = (face: FaceLayer | null): boolean => !!face && face.visible && !!(face.voice || face.mouths.length || face.moods.length);

/** Empurra a voz (e as bocas dela) para começar em outro tique. */
export function moveVoice(face: FaceLayer, start: number): FaceLayer {
  const s = Math.max(0, Math.round(start));
  const by = s - face.start;
  return { ...face, start: s, mouths: face.mouths.flatMap((b) => {
    const at = Math.max(0, b.at + by);
    const len = b.at + by + b.len - at;
    return len > 0 ? [{ ...b, at, len }] : [];
  }) };
}

// --- da fala para os blocos ---------------------------------------------------------

/** Pausa menor que isto não fecha a boca. */
const PAUSE = 3;

/** As bocas da fala (segundos) em blocos, a partir do tique `start`. */
export function blocksFrom(spans: Span[], start: number, dur: number): Block<Letter>[] {
  const n = Math.ceil(dur * TICKS);
  const list: MouthId[] = Array(n).fill('X');
  const best = new Float32Array(n);
  const over = (s: Span, i: number) => Math.min(s.end, (i + 1) / TICKS) - Math.max(s.start, i / TICKS);
  for (const s of spans) {
    for (let i = Math.max(0, Math.floor(s.start * TICKS)); i < Math.min(n, Math.ceil(s.end * TICKS)); i++) {
      const v = over(s, i);
      if (v > best[i]) {
        best[i] = v;
        list[i] = s.mouth;
      }
    }
  }
  // Cada M e F tem pelo menos um tique: é o que o olho mais nota quando falta.
  for (const s of spans) {
    if (s.mouth !== 'M' && s.mouth !== 'F') continue;
    const a = Math.min(n - 1, Math.floor(s.start * TICKS));
    const b = Math.min(n, Math.max(a + 1, Math.ceil(s.end * TICKS)));
    if (!list.slice(a, b).includes(s.mouth)) list[Math.min(n - 1, Math.floor(((s.start + s.end) / 2) * TICKS))] = s.mouth;
  }
  const runs = runsOf(n, (i) => list[i]);
  runs.forEach((r, i) => {
    const prev = runs[i - 1];
    if (!prev || i === runs.length - 1) return;
    // Som de um tique só treme na tela; pausa curtinha também: continua a boca de antes.
    if ((r.k === 'X' && r.len < PAUSE) || (r.len < 2 && r.k !== 'M' && r.k !== 'F' && r.k !== 'X')) r.k = prev.k;
  });
  let out: Block<Letter>[] = [];
  for (const r of runs) if (r.k && r.k !== 'X') out = paintBlocks(out, start + r.at, start + r.at + r.len, r.k);
  return out;
}

/** O volume (a cada STEP) em tiques, de 0 a 9. */
export function loudTicks(loud: Float32Array, dur: number): number[] {
  return Array.from({ length: Math.ceil(dur * TICKS) }, (_, i) => {
    let m = 0;
    for (let k = Math.floor(i / TICKS / STEP); k < Math.min(loud.length, Math.ceil((i + 1) / TICKS / STEP)); k++) m = Math.max(m, loud[k]);
    return Math.round(m * 9);
  });
}

/** O volume do quadro, de 0 a 1 (para a onda da Timeline). */
export function loudAt(face: FaceLayer, tick: number): number {
  return (face.voice?.loud[Math.floor(tick) - face.start] ?? 0) / 9;
}

// --- que desenho mostrar ---------------------------------------------------------------

/** Sem a boca pedida, a mais parecida que já tem desenho (sem nenhuma: o repouso). */
const NEAR: Record<Letter, Letter[]> = {
  A: ['L', 'E', 'O'],
  E: ['L', 'F', 'A'],
  O: ['U', 'A'],
  U: ['O'],
  M: [],
  F: ['E', 'M'],
  L: ['E', 'A'],
};

/** Quem decide o que aparece: o que a voz e as expressões pedem, ou o desenho escolhido na etapa Rosto. */
export interface FaceNow {
  face: FaceLayer | null;
  fps: number;
  /** undefined: o que o quadro pede; null: o desenho da camada; senão, este. */
  look?: LookKey | null;
  /** A camada que está sendo desenhada: sem o desenho pedido, ela fica vazia (não mostra o parecido). */
  track?: LayerId;
}

const lookOf = (n: DrawLayer, k: LookKey) => n.looks?.find((l) => l.key === k) ?? null;

/** O desenho a mais que a camada mostra no quadro (null: o dela mesma; 'vazio': falta desenhar). */
export function lookAt(n: DrawLayer, f: number, s: FaceNow): Look | 'vazio' | null {
  if (s.look === null) return null;
  if (s.look !== undefined) {
    const k = s.look;
    if (n.id === s.track) return lookOf(n, k) ?? 'vazio';
    if (isLetter(k) ? n.part !== 'boca' : !moodUses(k, n.part)) return null;
    return lookOf(n, k);
  }
  if (!s.face || !n.looks?.length || !n.part) return null;
  const mood = moodAt(s.face, f, s.fps);
  const feel = mood && moodUses(mood, n.part) ? lookOf(n, mood) : null;
  if (n.part === 'boca') {
    const m = mouthAt(s.face, f, s.fps);
    if (m === 'X') return feel;
    for (const k of [m, ...NEAR[m]]) {
      const l = lookOf(n, k);
      if (l) return l;
    }
    return null;
  }
  // O olho de Feliz já está fechado: não pisca por cima.
  if (s.face.blink && feel?.key !== 'feliz' && n.part.startsWith('olho') && blinkAt(f, s.fps)) return lookOf(n, 'piscar') ?? feel;
  return feel;
}

export const lookCel = (l: Look, at: number): Cel => ({ at, len: 1, id: l.id, look: l.key, ...(l.color === undefined ? {} : { color: l.color }) });

// --- cabeça que balança ------------------------------------------------------------------

/** Até uns 3 graus, só enquanto fala. */
const NOD = 0.055;

export function nodAngle(face: FaceLayer | null, f: number, fps: number): number {
  if (!face?.visible || !face.nod || !face.voice) return 0;
  const t = f * ratio(fps);
  let e = 0;
  for (let k = -8; k <= 8; k++) e += loudAt(face, t + k);
  if (!e) return 0;
  e /= 17;
  return NOD * Math.min(1, e * 1.6) * Math.sin((2 * Math.PI * t) / 40 + 1.2 * Math.sin(t / 53));
}

/** A pose com o balanço da cabeça (a mesma, se não tem o que balançar). */
export function withNod(pose: Pose | null, kind: RigKind, face: FaceLayer | null, f: number, fps: number): Pose | null {
  const a = nodAngle(face, f, fps);
  if (!a || !RIGS[kind].bones.some((b) => b.id === 'cabeca')) return pose;
  const p = pose ?? REST_POSE;
  return { ...p, rot: { ...p.rot, cabeca: (p.rot.cabeca ?? 0) + a } };
}

// --- abrir do banco ou de um arquivo -------------------------------------------------------

const int = (v: unknown): v is number => typeof v === 'number' && Number.isInteger(v);

function sanitizeBlocks<K extends string>(raw: unknown, ok: (k: unknown) => k is K): Block<K>[] {
  if (!Array.isArray(raw)) return [];
  let out: Block<K>[] = [];
  for (const b of raw as Record<string, unknown>[]) {
    if (!b || !int(b.at) || !int(b.len) || b.at < 0 || b.len < 1 || b.at + b.len > 1e6 || !ok(b.k)) continue;
    out = paintBlocks(out, b.at, b.at + b.len, b.k);
  }
  return out;
}

export function sanitizeFace(id: LayerId, o: Record<string, unknown>): FaceLayer {
  const v = o.voice as Record<string, unknown> | undefined;
  const dur = v && typeof v.dur === 'number' && v.dur > 0 && v.dur <= VOICE_MAX + 5 ? v.dur : 0;
  const voice: Voice | undefined =
    v && dur && typeof v.key === 'string' && v.key
      ? {
          key: v.key.slice(0, 60),
          name: typeof v.name === 'string' && v.name ? v.name.slice(0, 60) : 'Voz',
          dur,
          loud: (Array.isArray(v.loud) ? v.loud : []).slice(0, Math.ceil(dur * TICKS)).map((x) => (int(x) ? Math.min(9, Math.max(0, x)) : 0)),
          ...(typeof v.text === 'string' && v.text ? { text: v.text.slice(0, 2000) } : {}),
        }
      : undefined;
  return faceLayer(id, {
    visible: o.visible !== false,
    ...(voice ? { voice } : {}),
    start: int(o.start) && o.start >= 0 && o.start < 1e6 ? o.start : 0,
    mouths: sanitizeBlocks(o.mouths, isLetter),
    moods: sanitizeBlocks(o.moods, isMood),
    blink: o.blink !== false,
    nod: o.nod !== false,
  });
}
