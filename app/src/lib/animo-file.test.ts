import { describe, expect, it } from 'vitest';
import { buildAnimo, decodeOps, encodeOps, fileName, importAnimo } from './animo-file';
import { drawLayer, group } from './layers';
import { loadOps, type LayerOps, type Op } from './ops';
import { createProject, getProject } from './projects';

const ops: Op[] = [
  { kind: 'stroke', seq: 3, brush: 'pincel', color: '#d62d12', erase: false, params: [2, 0.7, 0.9, 0.3, 0.85, 4, 12, 0.12], points: new Float32Array([1.5, 2.25, 0.5, 9, 9, 1]) },
  { kind: 'fill', seq: 4, color: '#0000ff', runs: new Uint32Array([10, 2, 30, 11, 2, 31]) },
  { kind: 'stroke', seq: 7, brush: 'borracha', color: '#1a1a1a', erase: true, params: [15, 0.9], points: new Float32Array([5, 5, 1]) },
];

describe('arquivo .animo', () => {
  it('operações em binário vão e voltam iguais', () => {
    const back = decodeOps(encodeOps(ops));
    expect(back.length).toBe(3);
    expect(back[0]).toMatchObject({ kind: 'stroke', seq: 3, brush: 'pincel', color: '#d62d12', erase: false });
    expect(Array.from((back[0] as Extract<Op, { kind: 'stroke' }>).points)).toEqual([1.5, 2.25, 0.5, 9, 9, 1]);
    expect((back[0] as Extract<Op, { kind: 'stroke' }>).params[1]).toBeCloseTo(0.7);
    expect(Array.from((back[1] as Extract<Op, { kind: 'fill' }>).runs)).toEqual([10, 2, 30, 11, 2, 31]);
    expect(back[2]).toMatchObject({ brush: 'borracha', erase: true });
  });

  it('girar, recortar e colar (0.5) também vão e voltam', () => {
    const more: Op[] = [
      { kind: 'xform', seq: 8, m: [0, 1, -1, 0, 120.5, -3] },
      { kind: 'cut', seq: 9, runs: new Uint32Array([4, 1, 9]) },
      { kind: 'put', seq: 9, x: -2, y: 5, w: 2, h: 1, px: new Uint8Array([1, 2, 3, 255, 9, 8, 7, 128]) },
    ];
    const back = decodeOps(encodeOps([...ops, ...more]));
    expect(back.length).toBe(6);
    expect(back[3]).toEqual(more[0]);
    expect(Array.from((back[4] as Extract<Op, { kind: 'cut' }>).runs)).toEqual([4, 1, 9]);
    expect(back[5]).toMatchObject({ kind: 'put', seq: 9, x: -2, y: 5, w: 2, h: 1 });
    expect(Array.from((back[5] as Extract<Op, { kind: 'put' }>).px)).toEqual([1, 2, 3, 255, 9, 8, 7, 128]);
  });

  it('arquivo cortado ou de outro app não entra', () => {
    const b = encodeOps(ops);
    expect(() => decodeOps(b.slice(0, b.length - 3))).toThrow();
    expect(() => decodeOps(new Uint8Array(12))).toThrow();
  });

  it('exportar e importar cria um projeto igual', async () => {
    const tree = [group(2, 'Personagem', [drawLayer(3, 'Cabeça', { color: { id: 4, visible: true } })]), drawLayer(1, 'Fundo')];
    const p = await createProject({ name: 'Meu boneco', format: 'quadrado', fps: 24 }, Date.now(), { layers: tree, refImage: new Blob([new Uint8Array([1, 2, 3])], { type: 'image/png' }) });
    const layerOps: LayerOps = new Map([
      [3, ops.slice(0, 1)],
      [4, ops.slice(1, 2)],
      [99, ops.slice(2)],
    ]);
    const zip = await buildAnimo(p, layerOps);
    const q = await importAnimo(zip);
    expect(q.id).not.toBe(p.id);
    expect(q).toMatchObject({ name: 'Meu boneco', format: 'quadrado', width: 1080, fps: 24, strokes: 2 });
    expect(q.layers).toEqual(tree);
    // (no jsdom o Blob guardado volta como objeto comum; confere o que foi lido do zip)
    expect(q.refImage?.size).toBe(3);
    expect((await getProject(q.id))?.layers).toEqual(tree);
    const back = await loadOps(q.id);
    expect([...back.keys()].sort()).toEqual([3, 4]);
    expect(back.get(4)![0].kind).toBe('fill');
  });

  it('recusa o que não é do Animô', async () => {
    await expect(importAnimo(new Uint8Array([1, 2, 3]))).rejects.toThrow('não é um projeto');
  });

  it('nome de arquivo sem acento nem símbolo', () => {
    expect(fileName({ name: 'Ação: o gato/2' })).toBe('Acao-o-gato2.animo');
  });
});
