import { describe, expect, it } from 'vitest';
import type { PartId } from './parts';
import { autoPivot } from './parts';
import { RIGS, solve, testPose, TEST_POSES, type Pt } from './rig';
import { emptyMask, fillInside, fitRig, guessView, maskBox, type Mask } from './rigfit';
import { bend, buildSkin, sameMats } from './skin';

const W = 800;
const H = 800;
/** Pinta riscos grossos (cápsulas) numa mancha. */
function draw(...caps: [number, number, number, number, number][]): Mask {
  const m = emptyMask(W, H, 4);
  for (let y = 0; y < m.h; y++) {
    for (let x = 0; x < m.w; x++) {
      const px = x * 4 + 2;
      const py = y * 4 + 2;
      for (const [ax, ay, bx, by, r] of caps) {
        const dx = bx - ax, dy = by - ay;
        const t = Math.min(1, Math.max(0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy || 1)));
        if (Math.hypot(px - ax - dx * t, py - ay - dy * t) <= r) m.on[y * m.w + x] = 1;
      }
    }
  }
  return m;
}
const HEAD: [number, number, number, number, number] = [400, 140, 400, 141, 80];
const NECK: [number, number, number, number, number] = [400, 200, 400, 260, 18];
const TRUNK: [number, number, number, number, number] = [400, 300, 400, 420, 55];
const ARM_R: [number, number, number, number, number][] = [[440, 280, 540, 340, 18], [540, 340, 600, 440, 16]];
const ARM_L: [number, number, number, number, number][] = [[360, 280, 260, 340, 18], [260, 340, 200, 440, 16]];
const LEGS: [number, number, number, number, number][] = [[430, 450, 440, 720, 22], [370, 450, 360, 720, 22]];
const near = (p: Pt, x: number, y: number, tol: number) => expect(Math.hypot(p.x - x, p.y - y), `(${p.x}, ${p.y}) perto de (${x}, ${y})`).toBeLessThan(tol);

describe('achar as juntas', () => {
  it('desenho inteiro numa camada só: acha pescoço, mãos, quadril e pés', () => {
    const { rest, doubts } = fitRig({ kind: 'bipede', parts: new Map([['tronco', draw(HEAD, NECK, TRUNK, ...ARM_R, ...ARM_L, ...LEGS)]]), pivots: new Map(), W, H });
    near(rest.pescoco, 400, 235, 40);
    near(rest.quadril, 400, 460, 45);
    near(rest['dedos-esq'], 600, 440, 40);
    near(rest['dedos-dir'], 200, 440, 40);
    near(rest['cotovelo-esq'], 540, 340, 45);
    near(rest['tornozelo-esq'], 438, 690, 40);
    near(rest['tornozelo-dir'], 362, 690, 40);
    near(rest.topo, 400, 60, 40);
    expect(doubts).toContain('cotovelo-esq');
    expect(doubts).not.toContain('dedos-esq');
  });

  it('com braço, cabeça e pernas separados usa os pontos de giro, com poucas dúvidas', () => {
    const parts = new Map<PartId, Mask>([
      ['tronco', draw(TRUNK)],
      ['cabeca', draw(HEAD, NECK)],
      ['braco-esq', draw(...ARM_R)],
      ['braco-dir', draw(...ARM_L)],
      ['coxa-esq', draw(LEGS[0])],
      ['coxa-dir', draw(LEGS[1])],
    ]);
    const T = maskBox(parts.get('tronco')!);
    const pivots = new Map([...parts].filter(([p]) => p !== 'tronco').map(([p, m]) => [p, { ...autoPivot(p, maskBox(m)!, T), sure: false }]));
    const { rest, doubts } = fitRig({ kind: 'bipede', parts, pivots, W, H });
    near(rest['ombro-esq'], 440, 285, 60);
    near(rest['dedos-esq'], 605, 448, 30);
    near(rest['cotovelo-esq'], 540, 340, 50);
    near(rest['joelho-esq'], 435, 580, 40);
    // As dobras dos quatro membros inteiros: é o que dá para errar.
    expect(doubts.sort()).toEqual(['cotovelo-dir', 'cotovelo-esq', 'joelho-dir', 'joelho-esq']);
  });

  it('quadrúpede olhando para a esquerda, e folha vazia não quebra', () => {
    const body = draw([250, 400, 550, 400, 60], [230, 380, 160, 280, 30], [160, 270, 110, 290, 35], [600, 380, 680, 300, 10], ...[240, 290, 500, 560].map((x): [number, number, number, number, number] => [x, 430, x, 660, 14]));
    const { rest, doubts } = fitRig({ kind: 'quadrupede', parts: new Map([['tronco', body]]), pivots: new Map(), W, H });
    expect(rest.topo.x).toBeLessThan(rest.quadril.x);
    near(rest['pulso-esq'], 240, 620, 60);
    // `x` das patas de trás: 500 e 560; as juntas ficam dentro do desenho.
    near(rest['tornozelo-dir'], 560, 620, 60);
    near(rest['joelho-dir'], 560, 540, 45);
    near(rest.topo, 115, 290, 45);
    near(rest['rabo-3'], 675, 305, 25);
    const inside = (p: Pt) => body.on[Math.floor(p.y / 4) * body.w + Math.floor(p.x / 4)] === 1;
    for (const id of ['quadril', 'peito', 'pescoco', 'nuca', 'perna-esq', 'ombro-dir', 'cotovelo-esq', 'joelho-dir', 'rabo-1']) expect(inside(rest[id]), `${id} dentro do desenho`).toBe(true);
    expect(doubts).not.toContain('topo');
    for (const kind of ['bipede', 'quadrupede', 'voador'] as const) {
      const r = fitRig({ kind, parts: new Map(), pivots: new Map(), W, H }).rest;
      for (const b of RIGS[kind].bones) expect(Math.hypot(r[b.a].x - r[b.b].x, r[b.a].y - r[b.b].y), `${kind} ${b.id}`).toBeGreaterThan(5);
    }
  });

  it('preenche o miolo de um contorno', () => {
    const m = emptyMask(40, 40, 4);
    for (let i = 2; i < 8; i++) for (const [x, y] of [[i, 2], [i, 7], [2, i], [7, i]]) m.on[y * 10 + x] = 1;
    const f = fillInside(m);
    expect(f.on[5 * 10 + 5]).toBe(1);
    expect(f.on[0]).toBe(0);
  });
});

describe('malha', () => {
  const whole = draw(HEAD, NECK, TRUNK, ...ARM_R, ...ARM_L, ...LEGS);
  const { rest } = fitRig({ kind: 'bipede', parts: new Map([['tronco', whole]]), pivots: new Map(), W, H });
  const bones = ['raiz', ...RIGS.bipede.bones.map((b) => b.id)];
  const skin = buildSkin(whole, 'bipede', rest, bones)!;

  it('cada canto soma 1 e a mão obedece ao braço dela', () => {
    const B = bones.length;
    let hand = -1;
    let best = Infinity;
    for (let i = 0; i < skin.xy.length / 2; i++) {
      let s = 0;
      for (let b = 0; b < B; b++) s += skin.w[i * B + b];
      expect(s).toBeCloseTo(1, 4);
      const k = Math.hypot(skin.xy[i * 2] - 600, skin.xy[i * 2 + 1] - 440);
      if (k < best) {
        best = k;
        hand = i;
      }
    }
    const arm = ['braco-esq', 'antebraco-esq', 'mao-esq'].reduce((s, b) => s + skin.w[hand * B + bones.indexOf(b)], 0);
    expect(arm).toBeGreaterThan(0.95);
  });

  it('em repouso não mexe; acenando a mão sobe e as pernas ficam', () => {
    const still = bend(skin, solve('bipede', rest, { dx: 0, dy: 0, rot: {} }).mats);
    for (let i = 0; i < still.length; i++) expect(still[i]).toBeCloseTo(skin.xy[i], 1);
    const s = solve('bipede', rest, testPose('bipede', rest, TEST_POSES.bipede[2]));
    const to = bend(skin, s.mats);
    let up = Infinity;
    let legs = 0;
    for (let i = 0; i < to.length; i += 2) {
      if (skin.xy[i] > 560) up = Math.min(up, to[i + 1]);
      if (skin.xy[i + 1] > 600) legs = Math.max(legs, Math.hypot(to[i] - skin.xy[i], to[i + 1] - skin.xy[i + 1]));
    }
    expect(up).toBeLessThan(230);
    expect(legs).toBeLessThan(0.5);
    expect(sameMats([s.mats['coxa-esq'], s.mats['canela-esq']])).toBe(true);
    expect(sameMats([s.mats['braco-esq'], s.mats['antebraco-esq']])).toBe(false);
  });
});

describe('a vista do personagem', () => {
  // De perfil, olhando para a direita: um braço na frente do corpo, pés para o mesmo lado.
  const side = (f: 1 | -1) => {
    const x = (v: number) => 400 + (v - 400) * f;
    return draw([400, 140, 400, 141, 70], [400, 200, 400, 260, 18], [400, 290, 400, 420, 45], [x(396), 440, x(400), 720, 24], [x(400), 730, x(460), 732, 12]);
  };
  const front = draw(HEAD, NECK, TRUNK, ...ARM_R, ...ARM_L, ...LEGS, [440, 730, 480, 732, 11], [360, 730, 320, 732, 11]);
  const one = (m: Mask) => ({ kind: 'bipede' as const, parts: new Map<PartId, Mask>([['tronco', m]]), pivots: new Map(), W, H });

  it('descobre de lado e para onde olha; na dúvida, de frente', () => {
    expect(guessView(one(side(1)))).toEqual({ view: 'lado', face: 1 });
    expect(guessView(one(side(-1)))).toEqual({ view: 'lado', face: -1 });
    expect(guessView(one(front)).view).toBe('frente');
  });

  it('um olho só não engana: com os ombros separados, é de frente', () => {
    const parts = new Map<PartId, Mask>([['tronco', draw(TRUNK)], ['cabeca', draw(HEAD)], ['braco-esq', draw(...ARM_R)], ['braco-dir', draw(...ARM_L)]]);
    const pivots = new Map([['braco-esq', { x: 440, y: 280, sure: false }], ['braco-dir', { x: 360, y: 280, sure: false }]] as [PartId, { x: number; y: number; sure: boolean }][]);
    const eyes = [{ x: 430, y: 120, w: 20, h: 20 }];
    expect(guessView({ kind: 'bipede', parts, pivots, W, H, marks: { eyes, other: [] } }).view).toBe('frente');
    // Os dois braços saindo do mesmo lugar, e o rosto virado: de lado.
    const same = new Map([['braco-esq', { x: 402, y: 280, sure: false }], ['braco-dir', { x: 398, y: 280, sure: false }]] as [PartId, { x: number; y: number; sure: boolean }][]);
    expect(guessView({ kind: 'bipede', parts, pivots: same, W, H, marks: { eyes, other: [] } })).toEqual({ view: 'lado', face: 1 });
  });

  it('de lado, ombros e quadris ficam no meio do corpo e os pés apontam para onde ele olha', () => {
    for (const f of [1, -1] as const) {
      const { rest, view, face } = fitRig(one(side(f)));
      expect([view, face]).toEqual(['lado', f]);
      for (const s of ['esq', 'dir']) {
        near(rest[`ombro-${s}`], 400, 290, 40);
        near(rest[`perna-${s}`], 400, 460, 45);
        near(rest[`joelho-${s}`], 400, 580, 40);
        near(rest[`tornozelo-${s}`], 400, 700, 45);
        expect((rest[`ponta-${s}`].x - rest[`tornozelo-${s}`].x) * f).toBeGreaterThan(35);
      }
    }
  });

  it('o que a pessoa disse vale mais que o palpite', () => {
    const r = fitRig({ ...one(front), view: 'costas' });
    expect(r.view).toBe('costas');
    expect(r.rest['dedos-esq'].x).toBeGreaterThan(r.rest['dedos-dir'].x);
  });

  it('bicho de frente: quatro patas, focinho embaixo do alto da cabeça', () => {
    const cat = draw([400, 200, 400, 260, 70], [400, 380, 400, 460, 80], ...[330, 375, 425, 470].map((x): [number, number, number, number, number] => [x, 460, x, x === 330 || x === 470 ? 700 : 690, 13]));
    const input = { kind: 'quadrupede' as const, parts: new Map<PartId, Mask>([['tronco', cat]]), pivots: new Map(), W, H };
    const { rest, view } = fitRig(input);
    expect(view).toBe('frente');
    near(rest['pulso-esq'], 470, 640, 60);
    near(rest['pulso-dir'], 330, 640, 60);
    near(rest['tornozelo-esq'], 425, 620, 70);
    expect(rest.topo.y).toBeGreaterThan(rest.nuca.y);
    expect(Math.abs(rest.topo.x - 400)).toBeLessThan(15);
    expect(fitRig({ ...input, view: 'costas' }).rest['tornozelo-esq'].x).toBeGreaterThan(450);
  });
});
