import { describe, expect, it } from 'vitest';
import { allIds, drawLayer, sanitizeTree, walk, type DrawLayer } from './layers';
import { GROUPS, GUIDE_ORDER, PARTS, PART_IDS, applyMatrix, autoPivot, guidedTree, partLayers, rotation, translation, withArticle } from './parts';

describe('partes do personagem', () => {
  it('19 partes no guiado (mais 4 de bichos e asas), cada uma num grupo só, começando pelo tronco', () => {
    expect(PART_IDS.length).toBe(23);
    expect(GROUPS.flatMap((g) => g.parts).sort()).toEqual([...PART_IDS].sort());
    expect(GUIDE_ORDER[0]).toBe('tronco');
    expect(new Set(GUIDE_ORDER).size).toBe(19);
    expect(withArticle('braco-esq')).toBe('o braço esquerdo');
    expect(withArticle('sobrancelhas')).toBe('as sobrancelhas');
  });

  it('a pasta do guiado tem uma camada por parte, com ids novos', () => {
    let n = 10;
    const g = guidedTree(() => n++, 3);
    const layers: DrawLayer[] = [];
    walk([g.node], (x) => x.type === 'layer' && layers.push(x));
    expect(layers.length).toBe(19);
    expect(layers.every((l) => l.cels[0].at === 3 && l.cels[0].id === l.id)).toBe(true);
    expect(new Set(allIds([g.node])).size).toBe(allIds([g.node]).length);
    expect(g.first).toBe(g.ids.get('tronco'));
    expect(partLayers([g.node]).get('mao-esq')?.name).toBe('Mão esquerda');
  });

  it('ponto de giro: centro no rosto, ponta perto da parte de cima no resto', () => {
    const torso = { x: 100, y: 100, w: 100, h: 200 };
    // Braço pendurado à direita do tronco: gira em cima (ombro).
    const arm = { x: 210, y: 110, w: 30, h: 150 };
    const s = autoPivot('braco-esq', arm, torso);
    expect(s.x).toBe(225);
    expect(s.y).toBeLessThan(150);
    // Braço esticado na horizontal: gira na ponta perto do tronco.
    const flat = autoPivot('braco-esq', { x: 210, y: 120, w: 150, h: 30 }, torso);
    expect(flat.x).toBeLessThan(250);
    expect(flat.y).toBe(135);
    // Antebraço embaixo do braço: gira na ponta de cima (cotovelo).
    const fore = autoPivot('antebraco-esq', { x: 212, y: 250, w: 26, h: 120 }, arm);
    expect(fore.y).toBeLessThan(300);
    // Coxa embaixo do tronco: gira em cima (quadril).
    expect(autoPivot('coxa-dir', { x: 110, y: 290, w: 40, h: 160 }, torso).y).toBeLessThan(340);
    expect(autoPivot('olho-dir', { x: 0, y: 0, w: 20, h: 10 }, null)).toEqual({ x: 10, y: 5 });
    // Cabeça sem tronco desenhado: gira embaixo (pescoço).
    const head = autoPivot('cabeca', { x: 0, y: 0, w: 100, h: 120 }, null);
    expect(head.y).toBeGreaterThan(60);
    expect(PARTS['canela-dir'].joint).toBe('Joelho');
  });

  it('girar em volta do ponto deixa o ponto parado; arrastar move inteiro', () => {
    const m = rotation(Math.PI / 2, 50, 60);
    const p = applyMatrix(m, { x: 50, y: 60 });
    expect(p.x).toBeCloseTo(50);
    expect(p.y).toBeCloseTo(60);
    const q = applyMatrix(m, { x: 60, y: 60 });
    expect(q.x).toBeCloseTo(50);
    expect(q.y).toBeCloseTo(70);
    expect(translation(3.4, -2.6)).toEqual([1, 0, 0, 1, 3, -3]);
  });

  it('a parte e o ponto de giro passam pelo sanitize; lixo não', () => {
    const t = sanitizeTree([
      { ...drawLayer(1, 'Braço'), part: 'braco-dir', pivot: { x: 10.5, y: 20 } },
      { ...drawLayer(2, 'X'), part: 'asa', pivot: { x: 'a', y: 1 } },
    ])!;
    expect((t[0] as DrawLayer).part).toBe('braco-dir');
    expect((t[0] as DrawLayer).pivot).toEqual({ x: 10.5, y: 20 });
    expect((t[1] as DrawLayer).part).toBeUndefined();
    expect((t[1] as DrawLayer).pivot).toBeUndefined();
  });
});
