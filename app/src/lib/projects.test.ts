import { beforeEach, describe, expect, it } from 'vitest';
import { IDBFactory } from 'fake-indexeddb';
import { cleanName, createProject, deleteProject, editedLabel, getProject, listProjects, renameProject, sanitizeGuide, suggestName, uniqueName } from './projects';

beforeEach(() => {
  globalThis.indexedDB = new IDBFactory();
});

describe('nome do projeto', () => {
  it('limpa espaços e recusa nomes sem letra ou número', () => {
    expect(cleanName('  Meu   boneco  ')).toBe('Meu boneco');
    expect(cleanName('   ')).toBeNull();
    expect(cleanName('---')).toBeNull();
    expect(cleanName('Açaí 2')).toBe('Açaí 2');
    expect(cleanName('x'.repeat(80))).toHaveLength(60);
  });

  it('sugere um nome que ainda não existe', () => {
    expect(suggestName([])).toBe('Projeto 1');
    expect(suggestName([{ name: 'Projeto 2' }])).toBe('Projeto 3');
    expect(suggestName([{ name: 'projeto 2' }, { name: 'Outro' }])).toBe('Projeto 3');
  });
});

describe('modo guiado', () => {
  it('o nome do personagem não repete', () => {
    expect(uniqueName('Nina', [])).toBe('Nina');
    expect(uniqueName('Nina', [{ name: 'nina' }, { name: 'Nina 2' }])).toBe('Nina 3');
  });
  it('só aceita um guia bem formado', () => {
    expect(sanitizeGuide(null)).toBeUndefined();
    expect(sanitizeGuide({ mode: 'outro', step: 1 })).toBeUndefined();
    expect(sanitizeGuide({ mode: 'desenho', step: 9, reach: 2, mouth: { x: 1, y: 'a' } })).toMatchObject({ step: 2, reach: 2, mouth: undefined });
    expect(sanitizeGuide({ mode: 'imagem', step: 1, reach: 3, mouth: null, tall: true })).toMatchObject({ step: 1, mouth: null, tall: true });
  });
});

describe('armazenamento', () => {
  it('cria, lista do mais recente, renomeia e apaga', async () => {
    const a = await createProject({ name: 'Primeiro', format: 'paisagem', fps: 12 }, 1000);
    const b = await createProject({ name: 'Segundo', format: 'vertical', fps: 24 }, 2000);
    expect(b).toMatchObject({ width: 1080, height: 1920, fps: 24 });
    expect((await listProjects()).map((p) => p.name)).toEqual(['Segundo', 'Primeiro']);

    await renameProject(a.id, '  Renomeado ', 3000);
    expect((await listProjects()).map((p) => p.name)).toEqual(['Renomeado', 'Segundo']);

    await deleteProject(b.id);
    expect(await getProject(b.id)).toBeUndefined();
    expect(await listProjects()).toHaveLength(1);
  });

  it('não cria nem renomeia com nome inválido', async () => {
    await expect(createProject({ name: ' ', format: 'quadrado', fps: 12 })).rejects.toThrow();
    const p = await createProject({ name: 'Ok', format: 'quadrado', fps: 12 });
    await expect(renameProject(p.id, '')).rejects.toThrow();
    expect((await getProject(p.id))?.name).toBe('Ok');
  });
});

describe('quando foi editado', () => {
  const now = new Date(2026, 11, 21, 15, 0).getTime();
  it('fala em português simples', () => {
    expect(editedLabel(new Date(2026, 11, 21, 9, 0).getTime(), now)).toBe('hoje');
    expect(editedLabel(new Date(2026, 11, 20, 23, 0).getTime(), now)).toBe('ontem');
    expect(editedLabel(new Date(2026, 11, 18).getTime(), now)).toBe('há 3 dias');
    expect(editedLabel(new Date(2026, 2, 12).getTime(), now)).toMatch(/12/);
  });
});
