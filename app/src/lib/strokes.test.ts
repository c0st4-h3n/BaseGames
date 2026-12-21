import { describe, expect, it } from 'vitest';
import { loadStrokes, syncStrokes, type Stroke } from './strokes';
import { createProject, deleteProject } from './projects';

const s = (x: number): Stroke => ({ brush: 'lapis', color: '#1a1a1a', erase: false, params: [2, 0.5, 1, 0.4, 0.3, 4, 12, 0.12], points: new Float32Array([x, 1, 0.5, x + 1, 2, 0.7]) });

describe('traços no banco', () => {
  it('grava, desfaz, reabre e apaga com o projeto', async () => {
    const p = await createProject({ name: 'Teste', format: 'paisagem', fps: 12 });
    await syncStrokes(p.id, [s(1), s(2), s(3)], 0);
    let back = await loadStrokes(p.id);
    expect(back.map((t) => t.points[0])).toEqual([1, 2, 3]);
    expect(back[1].points).toBeInstanceOf(Float32Array);
    expect(back[1].params).toEqual(s(2).params);

    // Desfez um e fez outro: grava só do índice 2 em diante.
    await syncStrokes(p.id, [s(1), s(2), s(9)], 2);
    back = await loadStrokes(p.id);
    expect(back.map((t) => t.points[0])).toEqual([1, 2, 9]);

    // Desfez dois: o banco encolhe.
    await syncStrokes(p.id, [s(1)], 1);
    expect((await loadStrokes(p.id)).length).toBe(1);

    await deleteProject(p.id);
    expect(await loadStrokes(p.id)).toEqual([]);
  });
});
