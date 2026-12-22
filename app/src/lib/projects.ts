// Projetos ficam no próprio tablet (IndexedDB do app). Nada vai para a internet.
import { deleteByProject, withStores } from './db';
import type { Tree } from './layers';

export type FormatId = 'paisagem' | 'quadrado' | 'vertical';
export type Fps = 12 | 24;

export const FORMATS: Record<FormatId, { label: string; width: number; height: number }> = {
  paisagem: { label: 'Paisagem', width: 1920, height: 1080 },
  quadrado: { label: 'Quadrado', width: 1080, height: 1080 },
  vertical: { label: 'Vertical', width: 1080, height: 1920 },
};

export interface Project {
  id: string;
  name: string;
  format: FormatId;
  width: number;
  height: number;
  fps: Fps;
  createdAt: number;
  updatedAt: number;
  /** Miniatura da folha para a tela Projetos. */
  thumb?: Blob;
  /** Quantos traços e baldes o projeto tem. */
  strokes?: number;
  /** Camadas e pastas (sem pixels). Projetos da 0.1/0.2 não têm: usam uma camada "Desenho". */
  layers?: Tree;
  /** Imagem do personagem original (camada de referência). */
  refImage?: Blob;
  /** Gravações de voz (WAV), pela chave que o nó Rosto guarda. Sobra mais de uma só para o desfazer; ao abrir, fica a usada. */
  voices?: Record<string, Blob>;
}

export interface NewProject {
  name: string;
  format: FormatId;
  fps: Fps;
}

export const NAME_MAX = 60;

/** Limpa o nome digitado. Devolve null se não sobrar nada utilizável. */
export function cleanName(raw: string): string | null {
  const name = raw.replace(/\s+/g, ' ').trim().slice(0, NAME_MAX);
  return /[\p{L}\p{N}]/u.test(name) ? name : null;
}

/** Sugestão de nome para o próximo projeto: "Projeto 1", "Projeto 2"… sem repetir. */
export function suggestName(existing: Pick<Project, 'name'>[]): string {
  const taken = new Set(existing.map((p) => p.name.toLocaleLowerCase('pt-BR')));
  let n = existing.length + 1;
  while (taken.has(`projeto ${n}`)) n++;
  return `Projeto ${n}`;
}

async function tx<T>(mode: IDBTransactionMode, run: (store: IDBObjectStore) => IDBRequest<T>): Promise<T> {
  return withStores<T>(['projects'], mode, (t) => run(t.objectStore('projects')));
}

function newId(): string {
  return globalThis.crypto?.randomUUID?.() ?? `p-${Date.now().toString(36)}-${Math.random().toString(36).slice(2)}`;
}

export async function listProjects(): Promise<Project[]> {
  const all = await tx<Project[]>('readonly', (s) => s.getAll());
  return all.sort((a, b) => b.updatedAt - a.updatedAt);
}

export function getProject(id: string): Promise<Project | undefined> {
  return tx<Project | undefined>('readonly', (s) => s.get(id));
}

export async function createProject(input: NewProject, now = Date.now(), extra: Partial<Pick<Project, 'layers' | 'refImage' | 'voices' | 'thumb' | 'strokes'>> = {}): Promise<Project> {
  const name = cleanName(input.name);
  if (!name) throw new Error('Nome inválido');
  const { width, height } = FORMATS[input.format];
  const project: Project = { id: newId(), name, format: input.format, width, height, fps: input.fps, createdAt: now, updatedAt: now, ...extra };
  await tx('readwrite', (s) => s.add(project));
  return project;
}

export async function renameProject(id: string, rawName: string, now = Date.now()): Promise<Project> {
  const name = cleanName(rawName);
  if (!name) throw new Error('Nome inválido');
  const current = await getProject(id);
  if (!current) throw new Error('Projeto não encontrado');
  const next = { ...current, name, updatedAt: now };
  await tx('readwrite', (s) => s.put(next));
  return next;
}

export async function deleteProject(id: string): Promise<void> {
  await withStores(['projects', 'ops'], 'readwrite', (t) => {
    t.objectStore('projects').delete(id);
    deleteByProject(t.objectStore('ops'), id);
  });
}

/** Atualiza miniatura e contagem depois de desenhar. */
export type ProjectPatch = { [K in 'thumb' | 'strokes' | 'layers' | 'refImage' | 'voices' | 'fps']?: Project[K] | null };

/** Atualiza miniatura, contagem, camadas ou referência. `undefined` mantém; `null` tira. */
export async function touchProject(id: string, patch: ProjectPatch, now = Date.now()): Promise<void> {
  const current = await getProject(id);
  if (!current) return;
  const next: Record<string, unknown> = { ...current, updatedAt: now };
  for (const [k, v] of Object.entries(patch)) {
    if (v === null) delete next[k];
    else if (v !== undefined) next[k] = v;
  }
  await tx('readwrite', (s) => s.put(next as unknown as Project));
}

/** Pede ao Android para não apagar os dados do app quando faltar espaço. */
export async function askPersistentStorage(): Promise<boolean> {
  try {
    return (await navigator.storage?.persist?.()) ?? false;
  } catch {
    return false;
  }
}

/** "hoje", "ontem", "há 3 dias", "12 de mar." */
export function editedLabel(ts: number, now = Date.now()): string {
  const day = (t: number) => {
    const d = new Date(t);
    return new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime();
  };
  const days = Math.round((day(now) - day(ts)) / 86_400_000);
  if (days <= 0) return 'hoje';
  if (days === 1) return 'ontem';
  if (days < 7) return `há ${days} dias`;
  return new Date(ts).toLocaleDateString('pt-BR', { day: 'numeric', month: 'short' });
}
