// Arquivo .animo: o projeto inteiro num zip, para guardar fora do tablet ou
// levar para outro aparelho.
//   animo.json         nome, formato, fps, camadas
//   camadas/<id>.bin   traços, baldes e recortes de cada camada (binário, ver encodeOps)
//   voz.wav            a voz do personagem (se tiver)
//   referencia         imagem do personagem original (se tiver)
//   capa.png           miniatura
import { strFromU8, strToU8, unzipSync, zipSync, type Zippable } from 'fflate';
import { BRUSHES, type BrushId } from './brushes';
import { allIds, findFace, findRig, sanitizeTree, walk, type Tree } from './layers';
import { loadOps, saveOps, type LayerOps, type Op } from './ops';
import { FORMATS, cleanName, createProject, getProject, sanitizeGuide, type FormatId, type Guide, type Project } from './projects';
import { APP_VERSION } from './version';

const MAGIC = 0x31504f41; // "AOP1"
const BRUSH_IDS = Object.keys(BRUSHES) as BrushId[];

const KIND = { stroke: 0, fill: 1, xform: 2, cut: 3, put: 4 } as const;

/** Operações de uma camada em binário (little-endian). */
export function encodeOps(ops: Op[]): Uint8Array {
  let size = 8;
  for (const o of ops) {
    size += 5;
    if (o.kind === 'stroke') size += 4 + 3 + o.params.length * 4 + 4 + o.points.length * 4;
    else if (o.kind === 'fill') size += 4 + 4 + o.runs.length * 4;
    else if (o.kind === 'xform') size += 6 * 4;
    else if (o.kind === 'cut') size += 4 + o.runs.length * 4;
    else size += 16 + 4 + o.px.length;
  }
  const buf = new ArrayBuffer(size);
  const v = new DataView(buf);
  const bytes = new Uint8Array(buf);
  let p = 0;
  const u8 = (x: number) => v.setUint8(p++, x);
  const u32 = (x: number) => ((v.setUint32(p, x >>> 0, true), (p += 4)));
  const i32 = (x: number) => ((v.setInt32(p, x | 0, true), (p += 4)));
  const f32 = (x: number) => ((v.setFloat32(p, x, true), (p += 4)));
  const color = (c: string) => u32(parseInt(c.slice(1), 16));
  u32(MAGIC);
  u32(ops.length);
  for (const o of ops) {
    u8(KIND[o.kind]);
    u32(o.seq);
    if (o.kind === 'stroke') {
      color(o.color);
      u8(Math.max(0, BRUSH_IDS.indexOf(o.brush)));
      u8(o.erase ? 1 : 0);
      u8(o.params.length);
      o.params.forEach(f32);
      u32(o.points.length);
      o.points.forEach(f32);
    } else if (o.kind === 'fill') {
      color(o.color);
      u32(o.runs.length);
      o.runs.forEach(u32);
    } else if (o.kind === 'xform') {
      for (let k = 0; k < 6; k++) f32(o.m[k] ?? 0);
    } else if (o.kind === 'cut') {
      u32(o.runs.length);
      o.runs.forEach(u32);
    } else {
      i32(o.x);
      i32(o.y);
      u32(o.w);
      u32(o.h);
      u32(o.px.length);
      bytes.set(o.px, p);
      p += o.px.length;
    }
  }
  return bytes;
}

export function decodeOps(bytes: Uint8Array): Op[] {
  const v = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  let p = 0;
  const need = (n: number) => {
    if (p + n > bytes.byteLength) throw new Error('Arquivo cortado');
  };
  const u8 = () => (need(1), v.getUint8(p++));
  const u32 = () => (need(4), (p += 4), v.getUint32(p - 4, true));
  const i32 = () => (need(4), (p += 4), v.getInt32(p - 4, true));
  const f32 = () => (need(4), (p += 4), v.getFloat32(p - 4, true));
  const color = () => `#${u32().toString(16).padStart(6, '0').slice(-6)}`;
  const u32s = () => {
    const len = u32();
    need(len * 4);
    const a = new Uint32Array(len);
    for (let k = 0; k < len; k++) a[k] = u32();
    return a;
  };
  if (u32() !== MAGIC) throw new Error('Não é uma camada do Animô');
  const n = u32();
  const out: Op[] = [];
  for (let i = 0; i < n; i++) {
    const kind = u8();
    const seq = u32();
    if (kind === KIND.stroke) {
      const c = color();
      const brush = BRUSH_IDS[u8()] ?? 'caneta';
      const erase = u8() === 1;
      const np = u8();
      const params = Array.from({ length: np }, f32);
      const len = u32();
      need(len * 4);
      const points = new Float32Array(len);
      for (let k = 0; k < len; k++) points[k] = f32();
      out.push({ kind: 'stroke', seq, brush, color: c, erase, params, points });
    } else if (kind === KIND.fill) {
      const c = color();
      out.push({ kind: 'fill', seq, color: c, runs: u32s() });
    } else if (kind === KIND.xform) {
      out.push({ kind: 'xform', seq, m: Array.from({ length: 6 }, f32) });
    } else if (kind === KIND.cut) {
      out.push({ kind: 'cut', seq, runs: u32s() });
    } else if (kind === KIND.put) {
      const x = i32();
      const y = i32();
      const w = u32();
      const h = u32();
      const len = u32();
      need(len);
      out.push({ kind: 'put', seq, x, y, w, h, px: bytes.slice(p, p + len) });
      p += len;
    } else throw new Error('Operação desconhecida');
  }
  return out;
}

interface Manifest {
  formato: 'animo';
  /** 2: tem esqueleto; 3: tem voz, bocas ou expressões (um app antigo perderia isso sem avisar). */
  versao: 1 | 2 | 3;
  app: string;
  nome: string;
  format: FormatId;
  largura: number;
  altura: number;
  fps: number;
  camadas: Tree;
  /** Onde a pessoa está no modo guiado. */
  guia?: Guide;
  referencia?: string;
}

function hasFace(tree: Tree): boolean {
  let yes = !!findFace(tree);
  walk(tree, (n) => {
    if (n.type === 'layer' && n.looks?.length) yes = true;
  });
  return yes;
}

export async function buildAnimo(project: Project, ops: LayerOps): Promise<Uint8Array> {
  const tree = project.layers ?? [];
  const files: Zippable = {};
  const manifest: Manifest = {
    formato: 'animo',
    versao: hasFace(tree) ? 3 : findRig(tree) ? 2 : 1,
    app: APP_VERSION,
    nome: project.name,
    format: project.format,
    largura: project.width,
    altura: project.height,
    fps: project.fps,
    camadas: tree,
    guia: project.guide,
    referencia: project.refImage?.type,
  };
  files['animo.json'] = strToU8(JSON.stringify(manifest, null, 1));
  const keep = new Set(allIds(tree));
  for (const [layer, list] of ops) if (keep.has(layer) && list.length) files[`camadas/${layer}.bin`] = encodeOps(list);
  const key = findFace(tree)?.voice?.key;
  const voice = key === undefined ? undefined : project.voices?.[key];
  if (voice) files['voz.wav'] = new Uint8Array(await voice.arrayBuffer());
  if (project.refImage) files.referencia = [new Uint8Array(await project.refImage.arrayBuffer()), { level: 0 }];
  if (project.thumb) files['capa.png'] = [new Uint8Array(await project.thumb.arrayBuffer()), { level: 0 }];
  return zipSync(files, { level: 6 });
}

/** Lê um .animo e cria um projeto novo com ele. */
export async function importAnimo(bytes: Uint8Array): Promise<Project> {
  let files: Record<string, Uint8Array>;
  try {
    files = unzipSync(bytes);
  } catch {
    throw new Error('Esse arquivo não é um projeto do Animô.');
  }
  const raw = files['animo.json'];
  if (!raw) throw new Error('Esse arquivo não é um projeto do Animô.');
  const m = JSON.parse(strFromU8(raw)) as Partial<Manifest>;
  if (m.formato !== 'animo') throw new Error('Esse arquivo não é um projeto do Animô.');
  if (typeof m.versao !== 'number' || m.versao > 3) throw new Error('Esse projeto é de uma versão mais nova do Animô. Atualize o app.');
  const format: FormatId = m.format && m.format in FORMATS ? m.format : 'paisagem';
  const tree = sanitizeTree(m.camadas) ?? [];
  const ops: LayerOps = new Map();
  for (const id of allIds(tree)) {
    const f = files[`camadas/${id}.bin`];
    if (f) ops.set(id, decodeOps(f));
  }
  const refImage = files.referencia ? new Blob([files.referencia.slice()], { type: m.referencia || 'image/png' }) : undefined;
  const thumb = files['capa.png'] ? new Blob([files['capa.png'].slice()], { type: 'image/png' }) : undefined;
  const key = findFace(tree)?.voice?.key;
  const voices = key !== undefined && files['voz.wav'] ? { [key]: new Blob([files['voz.wav'].slice()], { type: 'audio/wav' }) } : undefined;
  let count = 0;
  ops.forEach((l) => (count += l.length));
  const project = await createProject(
    { name: cleanName(m.nome ?? '') ?? 'Projeto importado', format, fps: m.fps === 24 ? 24 : 12 },
    Date.now(),
    { layers: tree.length ? tree : undefined, refImage, thumb, voices, strokes: count, guide: tree.length ? sanitizeGuide(m.guia) : undefined },
  );
  await saveOps(project.id, [...ops].map(([layer, list]) => ({ layer, ops: list, from: 0 })));
  return project;
}

export function fileName(project: Pick<Project, 'name'>): string {
  const base = project.name.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^\w\- ]+/g, '').trim().replace(/\s+/g, '-') || 'projeto';
  return `${base}.animo`;
}

/** Monta o arquivo do projeto salvo no banco. */
export async function exportProject(id: string): Promise<{ name: string; bytes: Uint8Array }> {
  const project = await getProject(id);
  if (!project) throw new Error('Projeto não encontrado');
  const bytes = await buildAnimo(project, await loadOps(id));
  return { name: fileName(project), bytes };
}
