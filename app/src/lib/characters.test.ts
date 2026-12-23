import { describe, expect, it } from 'vitest';
import { CHARACTERS, castLayers, castOps, castRest } from './characters';
import { RIGS } from './rig';

describe('personagens prontos', () => {
  const W = 1920;
  const H = 1080;
  it('têm todas as juntas do bípede, dentro da folha', () => {
    const rest = castRest(W, H);
    for (const j of RIGS.bipede.joints) {
      expect(rest[j.id], j.id).toBeDefined();
      expect(rest[j.id].x > 0 && rest[j.id].x < W && rest[j.id].y > 0 && rest[j.id].y < H).toBe(true);
    }
    // O esquerdo do personagem fica à direita na tela.
    expect(rest['pulso-esq'].x).toBeGreaterThan(rest['pulso-dir'].x);
  });
  it('cada um tem as mesmas partes, as bocas da fala e o olho que pisca, e cabe na folha', () => {
    for (const c of CHARACTERS) {
      const layers = castLayers(c);
      expect(layers.map((l) => l.part)).toEqual(['braco-esq', 'boca', 'olho-esq', 'cabeca', 'tronco', 'braco-dir', 'coxa-esq', 'coxa-dir']);
      expect(layers[1].looks!.map((l) => l.key).sort()).toEqual(['A', 'E', 'F', 'L', 'M', 'O', 'U']);
      expect(layers[2].looks!.map((l) => l.key)).toEqual(['piscar']);
      for (const l of [...layers, ...layers.flatMap((x) => x.looks ?? [])]) {
        const ops = castOps(l.shapes, 1, W, H);
        expect(ops.length).toBeGreaterThan(0);
        for (const o of ops) if (o.kind === 'stroke') for (let i = 0; i < o.points.length; i += 3) expect(o.points[i + 1] > 40 && o.points[i + 1] < H - 40).toBe(true);
      }
    }
  });
});
