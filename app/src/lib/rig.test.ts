import { describe, expect, it } from 'vitest';
import {
  RIGS, RIG_KINDS, addPose, hit, jointFacts, limbOf, turnOf, TEMPLATE, TEST_POSES, REST_POSE, ROOT, bendOf, coverage, dragTo, figure, flip, gapAfter, grab, isRest, moveBody, poseAt, reach, sanitizeKeys, sanitizeRest, setGap, setKey, solve, testPose, type Pose,
} from './rig';

const bip = TEMPLATE.bipede;
const pose = (r: number): Pose => ({ dx: 0, dy: 0, rot: { cabeca: r } });
const d = (a: { x: number; y: number }, b: { x: number; y: number }) => Math.hypot(a.x - b.x, a.y - b.y);

describe('esqueletos prontos', () => {
  it('bípede com 15 ossos, quadrúpede e voador com 19, todos ligados', () => {
    expect(RIG_KINDS.map((k) => RIGS[k].bones.length)).toEqual([15, 19, 19]);
    for (const k of RIG_KINDS) {
      const joints = new Set(RIGS[k].joints.map((j) => j.id));
      const seen = new Set<string>([ROOT]);
      for (const b of RIGS[k].bones) {
        expect(joints.has(b.a) && joints.has(b.b)).toBe(true);
        expect(seen.has(b.parent), `${b.id} vem depois do osso de cima`).toBe(true);
        seen.add(b.id);
      }
      for (const j of RIGS[k].joints) expect(TEMPLATE[k][j.id], `${k} ${j.id}`).toBeTruthy();
      for (const j of RIGS[k].joints) if (j.mirror) expect(joints.has(j.mirror)).toBe(true);
    }
  });
});

describe('pose', () => {
  it('em repouso nada sai do lugar', () => {
    const s = solve('bipede', bip, REST_POSE);
    for (const j of RIGS.bipede.joints) expect(d(s.at[j.id], bip[j.id])).toBeLessThan(1e-9);
  });

  it('levar a mão: o cotovelo acompanha e os ossos não esticam', () => {
    const g = grab('bipede', bip, REST_POSE, { joint: 'pulso-esq' }, bip['pulso-esq']);
    const target = { x: 80, y: 20 };
    const p = dragTo('bipede', bip, g, target, { pin: false });
    const at = solve('bipede', bip, p).at;
    expect(d(at['pulso-esq'], target)).toBeLessThan(0.01);
    expect(d(at['ombro-esq'], at['cotovelo-esq'])).toBeCloseTo(d(bip['ombro-esq'], bip['cotovelo-esq']), 5);
    expect(d(at['cotovelo-esq'], at['pulso-esq'])).toBeCloseTo(d(bip['cotovelo-esq'], bip['pulso-esq']), 5);
    expect(d(at['ombro-esq'], bip['ombro-esq'])).toBeLessThan(1e-9);
    // Longe demais: estica reto na direção do dedo.
    const far = solve('bipede', bip, dragTo('bipede', bip, g, { x: 500, y: 31 }, { pin: false })).at;
    expect(far['pulso-esq'].y).toBeCloseTo(31, 0);
  });

  it('dobrar para o outro lado deixa a mão no lugar', () => {
    const p = reach('bipede', bip, REST_POSE, 'braco-esq', 'antebraco-esq', { x: 75, y: 45 });
    const a = solve('bipede', bip, p).at;
    const b = solve('bipede', bip, flip('bipede', bip, p, 'braco-esq', 'antebraco-esq')).at;
    expect(d(a['pulso-esq'], b['pulso-esq'])).toBeLessThan(0.01);
    expect(bendOf('bipede', a, 'braco-esq', 'antebraco-esq')).toBe(-bendOf('bipede', b, 'braco-esq', 'antebraco-esq'));
  });

  it('abaixar o corpo com os pés no chão dobra os joelhos e o pé fica apontado igual', () => {
    const p = moveBody('bipede', bip, REST_POSE, 0, 12, true);
    const s = solve('bipede', bip, p);
    for (const side of ['esq', 'dir']) {
      expect(d(s.at[`tornozelo-${side}`], bip[`tornozelo-${side}`])).toBeLessThan(0.01);
      expect(s.world[`pe-${side}`]).toBeCloseTo(0, 5);
    }
    expect(s.at.quadril.y).toBeCloseTo(bip.quadril.y + 12, 5);
    expect(isRest(moveBody('bipede', bip, REST_POSE, 0, 0, false))).toBe(true);
  });

  it('segurar a cintura ou o osso gira em volta do começo dele', () => {
    const g = grab('bipede', bip, REST_POSE, { bone: 'braco-esq' }, bip['cotovelo-esq']);
    const o = bip['ombro-esq'];
    const p = dragTo('bipede', bip, g, { x: o.x + 30, y: o.y }, { pin: false });
    const at = solve('bipede', bip, p).at;
    expect(at['cotovelo-esq'].y).toBeCloseTo(o.y, 4);
    // Voltar o dedo ao começo volta a pose (não acumula erro).
    expect(isRest(dragTo('bipede', bip, g, bip['cotovelo-esq'], { pin: false }))).toBe(true);
  });
});

describe('poses na linha do tempo', () => {
  it('gera o meio e segura nas pontas', () => {
    let k = setKey([], 4, pose(0));
    k = setKey(k, 8, pose(1));
    expect(poseAt(k, 0).rot.cabeca).toBe(0);
    expect(poseAt(k, 6).rot.cabeca).toBeCloseTo(0.5);
    expect(poseAt(k, 5).rot.cabeca).toBeLessThan(0.25);
    expect(poseAt(k, 20).rot.cabeca).toBe(1);
    expect(poseAt([], 3)).toBe(REST_POSE);
  });
  it('o meio vai pelo caminho curto', () => {
    const k = setKey(setKey([], 0, pose(3)), 4, pose(-3));
    expect(k[1].pose.rot.cabeca).toBeCloseTo(-3 + Math.PI * 2);
  });
  it('mudar o tempo empurra as poses seguintes', () => {
    const k = [0, 6, 12].map((at) => ({ at, pose: REST_POSE }));
    expect(gapAfter(k, 6)).toBe(6);
    expect(gapAfter(k, 12)).toBeNull();
    expect(setGap(k, 0, 10).map((x) => x.at)).toEqual([0, 10, 16]);
    expect(setGap(k, 0, 0).map((x) => x.at)).toEqual([0, 1, 7]);
  });
});

describe('na folha', () => {
  it('pega a junta antes do osso, e nada longe dos dois', () => {
    const at = solve('bipede', bip, REST_POSE).at;
    expect(hit('bipede', at, { x: 77, y: 54 }, 3, 3)).toEqual({ joint: 'pulso-esq' });
    expect(hit('bipede', at, { x: 58, y: 66 }, 3, 3)).toEqual({ bone: 'coxa-esq' });
    expect(hit('bipede', at, { x: 58, y: 66 }, 3, 0)).toBeNull();
    expect(hit('bipede', at, { x: 5, y: 5 }, 3, 3)).toBeNull();
  });
  it('sabe de que membro é a junta e quanto ela girou', () => {
    expect(limbOf('bipede', 'cotovelo-dir')).toEqual({ upper: 'braco-dir', lower: 'antebraco-dir', end: undefined });
    expect(limbOf('bipede', 'tornozelo-esq')?.end).toBe('pe-esq');
    expect(limbOf('bipede', 'topo')).toBeNull();
    expect(turnOf('bipede', { dx: 0, dy: 0, rot: { 'antebraco-esq': Math.PI / 2 } }, 'cotovelo-esq')).toBe(90);
    expect(turnOf('bipede', REST_POSE, 'quadril')).toBeNull();
    expect(jointFacts('bipede', bip, 'cotovelo-esq').next?.name).toBe('o pulso');
  });
  it('pose nova copia a pose 6 quadros à frente e empurra as seguintes', () => {
    const p = pose(1);
    const a = addPose([], 0);
    expect(a.keys.map((k) => k.at)).toEqual([0, 6]);
    const b = addPose([{ at: 0, pose: p }, { at: 6, pose: pose(0) }, { at: 20, pose: p }], 0);
    expect(b.at).toBe(6);
    expect(b.keys.map((k) => k.at)).toEqual([0, 6, 12, 26]);
    expect(b.keys[1].pose.rot.cabeca).toBe(1);
  });
});

describe('poses de teste', () => {
  it('sentado, o bicho põe as patas da frente e de trás no mesmo chão', () => {
    const r = TEMPLATE.quadrupede;
    const { at } = solve('quadrupede', r, testPose('quadrupede', r, TEST_POSES.quadrupede.find((t) => t.id === 'sentar')!));
    const low = (ids: string[], q = at) => Math.max(...ids.map((i) => q[i].y));
    const F = ['pulso-esq', 'dedos-esq', 'pulso-dir', 'dedos-dir'];
    const B = ['tornozelo-esq', 'ponta-esq', 'tornozelo-dir', 'ponta-dir'];
    expect(low(F)).toBeCloseTo(low(B), 0);
    expect(low(B)).toBeCloseTo(low([...F, ...B], r), 0);
    expect(at.pescoco.y).toBeLessThan(at.quadril.y);
  });
  it('6 por tipo, com números de verdade e ossos do mesmo tamanho', () => {
    for (const k of RIG_KINDS) {
      expect(TEST_POSES[k].length).toBe(6);
      expect(isRest(testPose(k, TEMPLATE[k], TEST_POSES[k][0]))).toBe(true);
      for (const t of TEST_POSES[k]) {
        const s = solve(k, TEMPLATE[k], testPose(k, TEMPLATE[k], t)).at;
        for (const b of RIGS[k].bones) expect(d(s[b.a], s[b.b]), `${t.id} ${b.id}`).toBeCloseTo(d(TEMPLATE[k][b.a], TEMPLATE[k][b.b]), 4);
        const f = figure(k, testPose(k, TEMPLATE[k], t));
        expect(f.lines.flat().every((p) => Number.isFinite(p.x) && Number.isFinite(p.y))).toBe(true);
      }
    }
  });
  it('acenar levanta a mão esquerda, também quando ela está à esquerda na tela', () => {
    const t = TEST_POSES.bipede.find((x) => x.id === 'acenar')!;
    const swapped = Object.fromEntries(Object.entries(bip).map(([k, p]) => [k, { x: 100 - p.x, y: p.y }]));
    for (const rest of [bip, swapped]) {
      const at = solve('bipede', rest, testPose('bipede', rest, t)).at;
      expect(at['pulso-esq'].y).toBeLessThan(at['ombro-esq'].y - 10);
      expect(Math.sign(at['cotovelo-esq'].x - 50)).toBe(Math.sign(rest['ombro-esq'].x - 50));
    }
  });
});

describe('partes e ossos', () => {
  it('um braço inteiro leva os três ossos; com antebraço à parte, só o dele', () => {
    const c = coverage('bipede', new Set(['tronco', 'braco-esq', 'braco-dir', 'antebraco-dir', 'cabeca', 'boca'] as const));
    expect(c.get('braco-esq')).toEqual(['braco-esq', 'antebraco-esq', 'mao-esq']);
    expect(c.get('braco-dir')).toEqual(['braco-dir']);
    expect(c.get('antebraco-dir')).toEqual(['antebraco-dir', 'mao-dir']);
    expect(c.get('boca')).toEqual(['cabeca']);
    expect(c.get('tronco')).toEqual(expect.arrayContaining([ROOT, 'coxa-esq', 'pe-dir']));
    expect(c.get('tronco')).not.toContain('cabeca');
    // Cada osso é de uma camada só (fora o rosto, que vai junto com a cabeça).
    const all = [...c].filter(([p]) => p !== 'boca').flatMap(([, b]) => b);
    expect(new Set(all).size).toBe(all.length);
    expect(all.length).toBe(16);
  });
});

describe('abrir do arquivo', () => {
  it('recusa esqueleto incompleto e limpa poses estranhas', () => {
    expect(sanitizeRest('bipede', bip)).toEqual(bip);
    expect(sanitizeRest('bipede', { ...bip, topo: { x: NaN, y: 0 } })).toBeNull();
    expect(sanitizeRest('quadrupede', bip)).toBeNull();
    const k = sanitizeKeys('bipede', [{ at: 4, pose: { dx: 1, rot: { cabeca: 0.5, nada: 1 } } }, { at: 4 }, { at: -1 }, { at: 0 }, null]);
    expect(k).toEqual([{ at: 0, pose: { dx: 0, dy: 0, rot: {} } }, { at: 4, pose: { dx: 1, dy: 0, rot: { cabeca: 0.5 } } }]);
  });
});
