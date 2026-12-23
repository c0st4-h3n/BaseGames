// Movimentos prontos (Fase 7): andar, correr, acenar… para qualquer personagem.
// Cada movimento é descrito uma vez só, em três dimensões e em tamanhos de
// perna; a vista em que o personagem foi desenhado decide como isso cai no
// papel. De lado a perna gira para a frente; de frente e de costas ela vem na
// direção da câmera, e o que se vê é o osso encurtar.
import {
  REST_POSE, ROOT, TEST_POSES, boneDef, near, solve, testPose,
  type BoneId, type Facing, type JointId, type Pose, type PoseKey, type Pt, type Rest, type RigKind, type TestPose, type View,
} from './rig';

type Side = 'esq' | 'dir';
const SIDES: Side[] = ['esq', 'dir'];
const TAU = Math.PI * 2;
const DEG = Math.PI / 180;

/** Quanto o que está perto da câmera desce na folha (de frente e de costas). */
const TILT = 0.12;

/** O pé (ou a pata), em tamanhos de perna. */
interface Foot {
  /** À frente (+) ou atrás (−) do quadril. Sem ele: onde foi desenhado. */
  z?: number;
  /** Altura do chão. */
  y?: number;
  /** Para fora do corpo (de frente e de costas). */
  x?: number;
  /** Graus: calcanhar para cima (+) ou ponta para cima (−). */
  pitch?: number;
}
/** Braço em graus: 0 é caído ao lado do corpo. `up`/`low`: braço e antebraço, para a frente. `out`/`lowOut`: para fora. */
interface Arm {
  up?: number;
  low?: number;
  out?: number;
  lowOut?: number;
}
/** O corpo num instante. Distâncias em tamanhos de perna, ângulos em graus. */
interface Spec {
  /** Altura do quadril (0: como foi desenhado). */
  y?: number;
  /** Balanço para o lado (de frente e de costas). */
  x?: number;
  /** Do quadril para trás (−) ou para a frente (+) (de lado). */
  z?: number;
  /** Tronco para a frente. */
  lean?: number;
  /** Tronco para o lado (+: direita da folha). */
  roll?: number;
  /** Peito, contra o balanço da barriga. */
  chest?: number;
  /** Cabeça: para baixo (+) e para o lado. */
  nod?: number;
  tip?: number;
  /** Altura do começo do pescoço (quadrúpede de lado). */
  neck?: number;
  /** Rabo: + para cima. */
  tail?: number;
  /** Rabo para os lados. */
  wag?: number;
  feet: Record<Side, Foot>;
  /** Patas da frente (quadrúpede). */
  front?: Record<Side, Foot>;
  arms?: Record<Side, Arm>;
  /** Asas: elevação da parte de dentro e da ponta, e quanto valem (0: como foram desenhadas). */
  wings?: { a: number; b: number; k: number };
}

export interface Ctx {
  view: View;
  /** Quanto sobra acima do personagem, em pernas (para voar sem sair da folha). */
  air: number;
}

interface Part {
  secs: number;
  /** Quadros-chave por volta. */
  keys: number;
  at: (t: number, c: Ctx) => Spec;
}

export interface Motion {
  id: string;
  name: string;
  kinds: RigKind[];
  /** Repete sem emenda; senão, faz uma vez e fica na última pose. */
  loop: boolean;
  main: Part;
  intro?: Part;
  outro?: Part;
  /** Quanto avança por volta, em pernas (de lado, "Sair do lugar"). */
  travel?: number;
  /** Instante que mais parece com o movimento (figura do cartão). */
  key: number;
  /** O mesmo, de frente e de costas (quando é outro). */
  flatKey?: number;
  /** Voltas de costume. */
  times: number;
}

const sin = (t: number) => Math.sin(t * TAU);
const cos = (t: number) => Math.cos(t * TAU);
const wrap = (t: number) => t - Math.floor(t);
const smooth = (t: number) => {
  const x = Math.min(1, Math.max(0, t));
  return x * x * (3 - 2 * x);
};
const mixn = (a: number, b: number, t: number) => a + (b - a) * t;
/** Valor entre pontos [instante, valor], sem parar de repente. */
const curve = (t: number, ps: [number, number][]) => {
  if (t <= ps[0][0]) return ps[0][1];
  for (let i = 1; i < ps.length; i++) if (t <= ps[i][0]) return mixn(ps[i - 1][1], ps[i][1], smooth((t - ps[i - 1][0]) / (ps[i][0] - ps[i - 1][0])));
  return ps[ps.length - 1][1];
};
const both = <T>(f: (s: Side) => T): Record<Side, T> => ({ esq: f('esq'), dir: f('dir') });
const flat = (c: Ctx) => c.view !== 'lado';

/**
 * Passo: `duty` da volta no chão, indo para trás na mesma velocidade em que o
 * corpo avança (o pé não escorrega); no resto, volta pelo ar.
 */
function step(t: number, reach: number, duty: number, lift: number, heel = 0, toe = 0): Foot {
  const p = wrap(t);
  if (p < duty) {
    const k = p / duty;
    return { z: reach - 2 * reach * k, y: 0, pitch: toe * -(1 - smooth(k / 0.2)) + heel * smooth((k - 0.65) / 0.35) };
  }
  const k = (p - duty) / (1 - duty);
  // Sai e chega na velocidade do chão: sem tranco na hora de pisar.
  const v = (-2 * reach * (1 - duty)) / duty;
  const h = (3 - 2 * k) * k * k;
  const z = -reach * (1 - h) + reach * h + v * (k * (1 - k) * (1 - k) - k * k * (1 - k));
  return { z, y: lift * Math.sin(Math.PI * k) ** 1.5, pitch: mixn(heel, -toe, smooth(k * 1.2)) };
}
const stride = (reach: number, duty: number) => (2 * reach) / duty;

// --- bípede ---------------------------------------------------------------------

const WALK = { reach: 0.34, duty: 0.6 };
const RUN = { reach: 0.34, duty: 0.36 };

const andar: Part = {
  secs: 1,
  keys: 8,
  at: (t, c) => {
    const s = cos(t);
    return {
      y: -0.02 - 0.015 * cos(2 * t),
      x: 0.035 * sin(t + 0.05),
      lean: 3,
      roll: 2.5 * sin(t + 0.05),
      chest: -4 * sin(t + 0.05),
      nod: 1.5 * cos(2 * t),
      tip: -1.5 * sin(t),
      feet: { esq: step(t, WALK.reach, WALK.duty, flat(c) ? 0.3 : 0.13, 32, 16), dir: step(t + 0.5, WALK.reach, WALK.duty, flat(c) ? 0.3 : 0.13, 32, 16) },
      arms: { esq: { up: -26 * s - 2, low: -26 * s + 14 + 6 * -s, out: 2 }, dir: { up: 26 * s - 2, low: 26 * s + 14 + 6 * s, out: 2 } },
    };
  },
};

const correr: Part = {
  secs: 2 / 3,
  keys: 8,
  at: (t, c) => {
    const s = cos(t);
    return {
      y: -0.03 + 0.07 * Math.sin((2 * t - 0.12) * TAU - Math.PI / 2 + Math.PI),
      x: 0.02 * sin(t + 0.05),
      lean: 13,
      roll: 3 * sin(t + 0.05),
      chest: -5 * sin(t + 0.05),
      nod: -6,
      feet: { esq: step(t, RUN.reach, RUN.duty, flat(c) ? 0.42 : 0.38, 45, 6), dir: step(t + 0.5, RUN.reach, RUN.duty, flat(c) ? 0.42 : 0.38, 45, 6) },
      arms: { esq: { up: -46 * s - 8, low: -46 * s + 78, out: 6, lowOut: -4 }, dir: { up: 46 * s - 8, low: 46 * s + 78, out: 6, lowOut: -4 } },
    };
  },
};

const pular: Part = {
  secs: 4 / 3,
  keys: 12,
  at: (t, c) => {
    const crouch = curve(t, [[0, 0], [0.22, -0.26], [0.36, 0.02], [0.66, 0], [0.78, -0.2], [1, 0]]);
    const k = Math.min(1, Math.max(0, (t - 0.36) / 0.32));
    // Sem bater a cabeça na borda da folha.
    const up = Math.min(0.55, Math.max(0.28, c.air)) * 4 * k * (1 - k);
    const tuck = Math.sin(Math.PI * k) * 0.16;
    const arm = curve(t, [[0, 0], [0.22, -48], [0.4, 150], [0.6, 120], [0.78, 20], [1, 0]]);
    return {
      y: crouch + up,
      lean: curve(t, [[0, 0], [0.22, 24], [0.38, -2], [0.66, 4], [0.78, 20], [1, 0]]),
      nod: curve(t, [[0, 0], [0.22, -8], [0.4, -10], [0.7, 6], [1, 0]]),
      feet: both(() => ({ y: k > 0 && k < 1 ? up + tuck : 0, pitch: curve(t, [[0.26, 0], [0.37, 42], [0.62, 18], [0.68, 0]]) })),
      arms: both(() => ({ up: arm, low: arm + curve(t, [[0, 6], [0.22, 20], [0.4, 14], [0.78, 40], [1, 6]]), out: curve(t, [[0, 0], [0.4, 14], [0.8, 14], [1, 0]]) })),
    };
  },
};

/** De frente a mão fica ao lado da cabeça, sem tapar o rosto. O braço que acena é o "esquerdo" do esqueleto; `k`: quanto já subiu, `w`: o vai e vem da mão. */
const aceno = (k: number, w: number, c: Ctx): Spec => {
  const hi: Arm = flat(c)
    ? { up: 0, low: 0, out: 80 * k, lowOut: 130 * k + 20 * w * k }
    : { up: 108 * k, low: 165 * k + 22 * w * k + 10 * (1 - k), out: 0 };
  return {
    x: -0.02 * k,
    roll: -2 * k,
    tip: 4 * k + 1.5 * w * k,
    nod: -2 * k,
    feet: both(() => ({})),
    arms: { esq: hi, dir: { up: 0, low: 8 * k, out: 2 * k } },
  };
};

const sentar: Part = {
  secs: 1,
  keys: 6,
  at: (t) => {
    const k = smooth(t);
    const mid = Math.sin(Math.PI * Math.min(1, t));
    return {
      y: -0.46 * k,
      z: -0.4 * k,
      lean: 30 * mid + 2 * k,
      nod: -10 * mid,
      feet: both(() => ({})),
      arms: both(() => ({ up: 26 * k + 14 * mid, low: 62 * k + 10, out: 3 * k, lowOut: -6 * k })),
    };
  },
};

const dancar: Part = {
  secs: 4 / 3,
  keys: 8,
  at: (t, c) => {
    const s = sin(t);
    const beat = 0.5 - 0.5 * cos(2 * t);
    const arm = (g: number): Arm =>
      flat(c)
        ? { up: 12, low: 40, out: 58 + 34 * g * s, lowOut: 104 + 34 * g * s }
        : { up: 46 + 42 * g * s, low: 118 + 34 * g * s, out: 0 };
    return {
      y: -0.05 - 0.09 * beat,
      x: 0.11 * s,
      z: 0.05 * s,
      lean: 4 + 6 * beat,
      roll: 7 * s,
      chest: -13 * s,
      tip: 7 * s,
      nod: 7 * beat - 3,
      feet: { esq: { pitch: 30 * Math.max(0, -s), y: 0 }, dir: { pitch: 30 * Math.max(0, s), y: 0 } },
      arms: { esq: arm(1), dir: arm(-1) },
    };
  },
};

/** Respira e balança de leve: para quem só vai falar. */
const parado: Part = {
  secs: 2.5,
  keys: 8,
  at: (t, c) => ({
    y: -0.012 - 0.012 * cos(t),
    x: 0.012 * sin(t),
    roll: 0.8 * sin(t),
    chest: -1.4 * sin(t),
    tip: 2 * sin(t + 0.1),
    nod: 1.2 * cos(2 * t),
    feet: both(() => ({})),
    arms: both((s) => (flat(c) ? { up: 0, low: 6, out: 5 + 2 * sin(t + (s === 'esq' ? 0 : 0.5)), lowOut: 6 + 3 * sin(t - 0.08) } : { up: 3 * sin(t), low: 8 + 4 * sin(t - 0.08), out: 0 })),
  }),
};

const comemorar: Part = {
  secs: 5 / 6,
  keys: 8,
  at: (t, c) => {
    const s = sin(t);
    const hop = Math.max(0, -cos(2 * t));
    const w = (g: number): Arm => (flat(c) ? { up: 6, low: 12, out: 112 + 10 * g * s, lowOut: 136 - 12 * g * s } : { up: 146 + 14 * g * s, low: 168 - 10 * g * s, out: 0 });
    return {
      y: -0.05 * (1 - hop) + 0.1 * hop,
      roll: 3 * s,
      chest: -4 * s,
      tip: 5 * s,
      nod: -6,
      feet: both(() => ({ y: 0.1 * hop, pitch: 26 * hop })),
      arms: { esq: w(1), dir: w(-1) },
    };
  },
};

/** Cabeça baixa e um tchau devagar. */
const triste: Part = {
  secs: 2.5,
  keys: 10,
  at: (t, c) => {
    const w = sin(2 * t);
    return {
      y: -0.03 - 0.01 * cos(t),
      lean: 5,
      roll: -2 + sin(t),
      nod: 16,
      tip: 6,
      feet: both(() => ({})),
      arms: { esq: flat(c) ? { up: 0, low: 0, out: 62, lowOut: 128 + 15 * w } : { up: 66, low: 148 + 14 * w, out: 0 }, dir: { up: 2, low: 4, out: 2 } },
    };
  },
};

// --- voador -----------------------------------------------------------------------

const flap = (t: number, k = 1) => ({ a: 12 + 46 * cos(t), b: 4 + 58 * cos(t - 0.12), k });
const hang = (t: number, k: number): Pick<Spec, 'feet' | 'arms'> => ({
  feet: both((s) => ({ pitch: 34 * k, y: 0.07 * k, z: k > 0.02 ? (-0.1 + 0.05 * sin(t + (s === 'esq' ? 0 : 0.18))) * k : undefined })),
  arms: both(() => ({ up: -10 * k, low: 6 * k, out: 16 * k, lowOut: 20 * k })),
});
/** No ar: os pés vão com o corpo. */
const aloft = (h: number, s: Spec): Spec => ({ ...s, y: (s.y ?? 0) + h, feet: both((q) => ({ ...s.feet[q], y: (s.feet[q].y ?? 0) + h + (s.y ?? 0) })) });

const bater: Part = {
  secs: 2 / 3,
  keys: 8,
  at: (t, c) => aloft(c.air, { y: -0.07 * cos(t - 0.12), lean: 8, nod: -4, tail: 0, ...hang(t, 1), wings: flap(t) }),
};
const subir: Part = {
  secs: 1,
  keys: 10,
  at: (t, c) => {
    const k = smooth((t - 0.3) / 0.7);
    const down = -0.2 * Math.sin(Math.PI * Math.min(1, t / 0.4));
    if (t < 0.3) return { y: down, lean: -60 * down, feet: both(() => ({})), arms: both(() => ({ up: 60 * down, low: 6 })), wings: { ...flap(0), k: smooth(t / 0.28) } };
    return aloft(c.air * k, { y: down - 0.07 * cos(-0.12), lean: 8, nod: -4, ...hang(0, smooth((t - 0.3) / 0.4)), wings: flap((t - 0.3) / 0.7 * 2) });
  },
};
const planar: Part = {
  secs: 2,
  keys: 8,
  at: (t, c) =>
    aloft(c.air, { y: 0.06 * sin(t), x: 0.12 * sin(t), lean: 16, roll: 7 * cos(t), chest: 0, nod: -10, tip: -4 * cos(t), ...hang(t, 1), wings: { a: 14 + 4 * sin(t), b: 2 + 9 * sin(t - 0.1), k: 1 } }),
};
const pousar: Part = {
  secs: 5 / 3,
  keys: 16,
  at: (t, c) => {
    const fall = 1 - smooth(t / 0.68);
    const w = smooth(t / 0.68);
    const fold = 1 - smooth((t - 0.74) / 0.26);
    const wings = { ...flap(3 * Math.min(t, 0.68) / 0.68), k: fold };
    const sink = curve(t, [[0.6, 0], [0.78, -0.2], [1, 0]]);
    const arms = both(() => ({ up: -10 * fold, low: 6 * fold, out: 16 * fold, lowOut: 20 * fold }));
    const lean = curve(t, [[0, 8], [0.5, -8], [0.78, 14], [1, 0]]);
    if (t >= 0.68) return { y: sink, lean, feet: both(() => ({})), arms, wings };
    return { ...aloft(c.air * fall, { y: -0.07 * cos(-0.12) * (1 - w), lean, nod: 4 * w, ...hang(0, 1 - w), wings }), arms };
  },
};

// --- quadrúpede -------------------------------------------------------------------

const gait = (t: number, c: Ctx, off: { te: number; fe: number; td: number; fd: number }, g: { reach: number; duty: number; lift: number; heel: number }) => {
  const lift = flat(c) ? g.lift * 1.5 : g.lift;
  const f = (o: number) => step(t + o, g.reach, g.duty, lift, g.heel, 0);
  return { feet: { esq: f(off.te), dir: f(off.td) }, front: { esq: f(off.fe), dir: f(off.fd) } };
};
const QWALK = { reach: 0.27, duty: 0.66, lift: 0.13, heel: 24 };
const QTROT = { reach: 0.32, duty: 0.5, lift: 0.22, heel: 30 };
const QRUN = { reach: 0.42, duty: 0.32, lift: 0.3, heel: 34 };

const patas: Part = {
  secs: 4 / 3,
  keys: 8,
  at: (t, c) => ({
    y: -0.015 - 0.015 * cos(2 * t),
    neck: -0.015 + 0.015 * cos(2 * t),
    x: 0.03 * sin(t),
    nod: 4 * cos(2 * t + 0.1),
    tip: 2 * sin(t),
    tail: 4 * sin(2 * t),
    wag: 14 * sin(t),
    ...gait(t, c, { te: 0, fe: 0.75, td: 0.5, fd: 0.25 }, QWALK),
  }),
};
const trotar: Part = {
  secs: 0.75,
  keys: 8,
  at: (t, c) => ({
    y: 0.01 - 0.05 * cos(2 * t - 0.5),
    neck: 0.01 - 0.05 * cos(2 * t - 0.5),
    x: 0.015 * sin(t),
    nod: -4 + 3 * cos(2 * t),
    tail: 14 + 6 * sin(2 * t),
    wag: 10 * sin(t),
    ...gait(t, c, { te: 0, fe: 0.5, td: 0.5, fd: 0 }, QTROT),
  }),
};
const galope: Part = {
  secs: 2 / 3,
  keys: 8,
  at: (t, c) => ({
    y: 0.02 + 0.09 * cos(t - 0.72),
    neck: 0.02 + 0.09 * cos(t - 0.22),
    nod: 6 * cos(t - 0.3) - 6,
    tail: 24 + 12 * sin(t),
    wag: 8 * sin(t),
    ...gait(t, c, { te: 0, fe: 0.52, td: 0.9, fd: 0.42 }, QRUN),
  }),
};
const sentarBicho: Part = {
  secs: 1,
  keys: 6,
  at: (t, c) => {
    const k = smooth(t);
    return flat(c)
      ? { y: -0.16 * k, nod: -4 * k, tail: 0, wag: 10 * k, feet: both(() => ({ x: 0.2 * k, y: 0 })), front: both(() => ({})) }
      : { y: -0.5 * k, neck: 0.03 * k, nod: 0, tail: -30 * k, feet: both(() => ({ y: 0 })), front: both(() => ({})) };
  },
};

const ON_TWO: RigKind[] = ['bipede', 'voador'];

export const MOTIONS: Motion[] = [
  { id: 'bater-asas', name: 'Bater asas', kinds: ['voador'], loop: true, main: bater, intro: subir, key: 0.02, times: 4 },
  { id: 'planar', name: 'Planar', kinds: ['voador'], loop: true, main: planar, travel: 2.4, key: 0.25, times: 1 },
  { id: 'pousar', name: 'Pousar', kinds: ['voador'], loop: false, main: pousar, key: 0.5, times: 1 },
  { id: 'andar', name: 'Andar', kinds: ON_TWO, loop: true, main: andar, travel: stride(WALK.reach, WALK.duty), key: 0, flatKey: 0.8, times: 2 },
  { id: 'correr', name: 'Correr', kinds: ON_TWO, loop: true, main: correr, travel: stride(RUN.reach, RUN.duty), key: 0.87, times: 3 },
  { id: 'pular', name: 'Pular', kinds: ON_TWO, loop: true, main: pular, key: 0.52, times: 1 },
  {
    id: 'acenar', name: 'Acenar', kinds: ON_TWO, loop: true, key: 0.25, times: 3,
    intro: { secs: 0.5, keys: 3, at: (t, c) => aceno(smooth(t), 0, c) },
    main: { secs: 0.5, keys: 4, at: (t, c) => aceno(1, sin(t), c) },
    outro: { secs: 0.5, keys: 3, at: (t, c) => aceno(1 - smooth(t), 0, c) },
  },
  { id: 'sentar', name: 'Sentar', kinds: ON_TWO, loop: false, main: sentar, key: 1, times: 1 },
  { id: 'dancar', name: 'Dançar', kinds: ON_TWO, loop: true, main: dancar, key: 0.25, times: 2 },
  { id: 'parado', name: 'Parado', kinds: ON_TWO, loop: true, main: parado, key: 0.2, times: 1 },
  { id: 'comemorar', name: 'Comemorar', kinds: ON_TWO, loop: true, main: comemorar, key: 0.25, times: 3 },
  { id: 'triste', name: 'Triste', kinds: ON_TWO, loop: true, main: triste, key: 0.12, times: 1 },
  { id: 'andar-4', name: 'Andar', kinds: ['quadrupede'], loop: true, main: patas, travel: stride(QWALK.reach, QWALK.duty), key: 0.12, flatKey: 0.82, times: 2 },
  { id: 'trotar', name: 'Trotar', kinds: ['quadrupede'], loop: true, main: trotar, travel: stride(QTROT.reach, QTROT.duty), key: 0.02, times: 3 },
  { id: 'correr-4', name: 'Correr', kinds: ['quadrupede'], loop: true, main: galope, travel: stride(QRUN.reach, QRUN.duty), key: 0.98, times: 3 },
  { id: 'sentar-4', name: 'Sentar', kinds: ['quadrupede'], loop: false, main: sentarBicho, key: 1, times: 1 },
];

export const motionsOf = (kind: RigKind): Motion[] => MOTIONS.filter((m) => m.kinds.includes(kind));

/** "1 s · repete" (cartão). */
export const motionMeta = (m: Motion) => `${String(Math.round(m.main.secs * 10) / 10).replace('.', ',')} s${m.loop ? ' · repete' : ''}`;

// --- do corpo para a folha ----------------------------------------------------------

const dist = (a: Pt, b: Pt) => Math.hypot(b.x - a.x, b.y - a.y);
const ang = (a: Pt, b: Pt) => Math.atan2(b.y - a.y, b.x - a.x);
/** A mesma volta, entre −180° e 180°. */
const half = (a: number) => near(a, 0);

/** Tamanho de perna do personagem (a medida de todo movimento). */
export function legSize(rest: Rest): number {
  const l = SIDES.map((s) => dist(rest[`perna-${s}`], rest[`tornozelo-${s}`]));
  return Math.max(8, (l[0] + l[1]) / 2);
}

interface Leg {
  upper: BoneId;
  lower: BoneId;
  end: BoneId;
  hip: JointId;
  knee: JointId;
  ankle: JointId;
  tip: JointId;
}
const leg = (s: Side): Leg => ({ upper: `coxa-${s}`, lower: `canela-${s}`, end: `pe-${s}`, hip: `perna-${s}`, knee: `joelho-${s}`, ankle: `tornozelo-${s}`, tip: `ponta-${s}` });
const paw = (s: Side): Leg => ({ upper: `braco-${s}`, lower: `antebraco-${s}`, end: `mao-${s}`, hip: `ombro-${s}`, knee: `cotovelo-${s}`, ankle: `pulso-${s}`, tip: `dedos-${s}` });

interface Body {
  kind: RigKind;
  rest: Rest;
  view: View;
  face: Facing;
  L: number;
}

/** Alturas do chão das duas pernas: a que foi desenhada levantada desce. */
function ground(b: Body, l: Leg, o: Leg): number {
  const y = b.rest[l.ankle].y;
  const lo = Math.max(y, b.rest[o.ankle].y);
  return lo - y > b.L * 0.12 ? lo : y;
}

/** O tornozelo na folha e quanto ele está na direção da câmera, sem contar o avanço do corpo. */
function ankleAt(b: Body, l: Leg, o: Leg, f: Foot): { p: Pt; dz: number; turn: number } {
  const { rest, L } = b;
  const A = rest[l.ankle];
  const P = rest[l.tip];
  const pitch = (f.pitch ?? 0) * DEG;
  if (b.view === 'lado') {
    const fz = Math.max(0, (P.x - A.x) * b.face);
    const fy = Math.max(0, P.y - A.y);
    const gy = f.z === undefined && f.y === undefined ? A.y : ground(b, l, o);
    let x = f.z === undefined ? A.x : rest[l.hip].x + b.face * f.z * L;
    let y = gy - (f.y ?? 0) * L;
    if (pitch > 0) {
      // O calcanhar sobe e a ponta do pé fica: gira em volta dela.
      const c = Math.cos(pitch);
      const s = Math.sin(pitch);
      x += b.face * (fz - (fz * c - fy * s));
      y += fy - (fy * c + fz * s);
    }
    return { p: { x, y }, dz: 0, turn: b.face * pitch };
  }
  const near1 = b.view === 'frente' ? 1 : -1;
  const out = A.x >= rest[l.hip].x || rest[l.hip].x >= rest.quadril.x ? 1 : -1;
  const g = rest[l.hip].x === rest.quadril.x ? out : rest[l.hip].x > rest.quadril.x ? 1 : -1;
  const z = (f.z ?? 0) * L;
  const y = (f.z === undefined && f.y === undefined ? A.y : ground(b, l, o)) - (f.y ?? 0) * L - Math.max(0, Math.sin(pitch)) * 0.18 * L;
  return { p: { x: A.x + g * (f.x ?? 0) * L, y: y + near1 * TILT * z }, dz: z, turn: 0 };
}

/** Quanto o quadril pode subir com a perna chegando no pé (as pernas esticadas seguram o corpo). */
function room(b: Body, l: Leg, a: { p: Pt; dz: number }, hip: Pt): number {
  const { rest } = b;
  const D = dist(rest[l.hip], rest[l.ankle]);
  const R = Math.max(D, 0.995 * (dist(rest[l.hip], rest[l.knee]) + dist(rest[l.knee], rest[l.ankle])));
  const dx = a.p.x - hip.x;
  const v = Math.sqrt(Math.max((R * 0.5) ** 2, R * R - dx * dx - a.dz * a.dz));
  // Positivo: pode subir isso; negativo: precisa descer.
  return hip.y - (a.p.y - v);
}

interface Pen {
  pose: Pose;
}
const world = (b: Body, pen: Pen, id: BoneId) => (id === ROOT ? 0 : solve(b.kind, b.rest, pen.pose).world[id]);
function put(b: Body, pen: Pen, id: BoneId, w: number, k = 1) {
  const bone = boneDef(b.kind, id);
  if (!bone) return;
  const rot = half(w - world(b, pen, bone.parent));
  pen.pose = { ...pen.pose, rot: { ...pen.pose.rot, [id]: rot }, len: { ...pen.pose.len, [id]: Math.min(1.6, Math.max(0.15, k)) } };
}

/** Põe os dois ossos da perna para o pé cair exatamente no lugar. */
function setLeg(b: Body, pen: Pen, l: Leg, a: { p: Pt; dz: number; turn: number }) {
  const { rest } = b;
  const H0 = rest[l.hip];
  const K0 = rest[l.knee];
  const A0 = rest[l.ankle];
  const la = Math.max(1, dist(H0, K0));
  const lb = Math.max(1, dist(K0, A0));
  const D0 = Math.max(1, dist(H0, A0));
  // Para que lado o joelho foi desenhado, medido da reta da perna.
  const h0 = ((K0.x - H0.x) * -(A0.y - H0.y) + (K0.y - H0.y) * (A0.x - H0.x)) / D0;
  const H = solve(b.kind, rest, pen.pose).at[l.hip];
  const D = Math.max(1, dist(H, a.p));
  const d3 = Math.hypot(D, a.dz);
  const u = { x: (a.p.x - H.x) / D, y: (a.p.y - H.y) / D };
  const n = { x: -u.y, y: u.x };
  const far = d3 >= la + lb;
  const along = far ? (la / (la + lb)) * d3 : Math.max(-la, Math.min(la, (la * la - lb * lb + d3 * d3) / (2 * d3)));
  const h = far ? 0 : Math.sqrt(Math.max(0, la * la - along * along));
  let K: Pt;
  if (b.view === 'lado') {
    // `n` aponta para a esquerda da folha com a perna em pé: para a frente é −face.
    const fwd = -b.face;
    const drawn = h0 * fwd;
    // Um joelho desenhado bem dobrado para trás (jarrete) continua assim.
    const sgn = b.kind === 'quadrupede' && drawn < -0.07 * D0 ? -1 : 1;
    const s = drawn * sgn >= 0 ? h : mixn(-Math.min(h, Math.abs(h0)), h, smooth((h - Math.abs(h0)) / (0.12 * la)));
    K = { x: H.x + u.x * along + n.x * s * sgn * fwd, y: H.y + u.y * along + n.y * s * sgn * fwd };
  } else {
    const near1 = b.view === 'frente' ? 1 : -1;
    const hl = Math.sign(h0) * Math.min(Math.abs(h0), h);
    const hz = Math.sqrt(Math.max(0, h * h - hl * hl));
    const g = H0.x === rest.quadril.x ? (A0.x >= H0.x ? 1 : -1) : H0.x > rest.quadril.x ? 1 : -1;
    const t = along * (D / d3) - hz * (a.dz / d3);
    const kz = along * (a.dz / d3) + hz * (D / d3);
    const side = hl - g * hz * 0.14;
    K = { x: H.x + u.x * t + n.x * side, y: H.y + u.y * t + n.y * side + near1 * TILT * (kz - a.dz * (along / d3)) };
  }
  put(b, pen, l.upper, ang(H, K) - ang(H0, K0), dist(H, K) / la);
  put(b, pen, l.lower, ang(K, a.p) - ang(K0, A0), dist(K, a.p) / lb);
  put(b, pen, l.end, a.turn);
}

function setArm(b: Body, pen: Pen, s: Side, m: Arm) {
  const { rest } = b;
  const S = rest[`ombro-${s}`];
  const E = rest[`cotovelo-${s}`];
  const W = rest[`pulso-${s}`];
  const T = rest[`dedos-${s}`];
  const lado = b.view === 'lado';
  const g = lado ? b.face : S.x === rest.pescoco.x ? (s === 'esq' ? 1 : -1) : S.x > rest.pescoco.x ? 1 : -1;
  // De frente o braço caído fica na abertura em que foi desenhado (nem colado, nem em cruz).
  const open = (p: Pt, q: Pt) => Math.min(35, Math.max(8, Math.atan2((q.x - p.x) * g, q.y - p.y) / DEG));
  const dir = (fwd: number, out: number) => {
    const f = fwd * DEG;
    const o = out * DEG;
    const v = { x: Math.sin(o), y: Math.cos(o) * Math.cos(f), z: Math.cos(o) * Math.sin(f) };
    return lado ? { x: g * v.z, y: v.y } : { x: g * v.x, y: v.y + TILT * (b.view === 'frente' ? 1 : -1) * v.z };
  };
  const set = (id: BoneId, p: Pt, q: Pt, v: Pt) => put(b, pen, id, ang({ x: 0, y: 0 }, v) - ang(p, q), Math.min(1.1, Math.max(0.3, Math.hypot(v.x, v.y))));
  const o1 = lado ? 0 : open(S, E);
  const o2 = lado ? 0 : open(E, W);
  const v2 = dir(m.low ?? 0, o2 + (m.lowOut ?? m.out ?? 0));
  set(`braco-${s}`, S, E, dir(m.up ?? 0, o1 + (m.out ?? 0)));
  set(`antebraco-${s}`, E, W, v2);
  // A mão segue o antebraço, meio dobrada como foi desenhada.
  const bend = Math.max(-0.5, Math.min(0.5, half(ang(W, T) - ang(E, W))));
  put(b, pen, `mao-${s}`, ang({ x: 0, y: 0 }, v2) + bend - ang(W, T));
}

function setWings(b: Body, pen: Pen, w: NonNullable<Spec['wings']>) {
  if (b.kind !== 'voador') return;
  const { rest } = b;
  for (const s of SIDES) {
    const A = rest[`asa-${s}`];
    const B = rest[`dobra-${s}`];
    const C = rest[`pena-${s}`];
    // De lado as duas asas saem das costas.
    const g = b.view === 'lado' ? -b.face : A.x === rest.pescoco.x ? (s === 'esq' ? 1 : -1) : A.x > rest.pescoco.x ? 1 : -1;
    // De lado, a asa de longe bate um pouco mais fechada: dá para ver as duas.
    const lag = b.view === 'lado' && s === 'esq' ? 8 : 0;
    const aim = (id: BoneId, p: Pt, q: Pt, e: number) => {
      const drawn = ang(p, q);
      const to = Math.atan2(-Math.sin(e * DEG), g * Math.cos(e * DEG));
      const parent = world(b, pen, boneDef(b.kind, id)!.parent);
      put(b, pen, id, mixn(parent, half(to - drawn), w.k), b.view === 'lado' ? 1 - 0.22 * Math.cos(e * DEG) * w.k : 1);
    };
    aim(`asa-a-${s}`, A, B, w.a - lag);
    aim(`asa-b-${s}`, B, C, w.b - lag);
  }
}

/** O instante de um movimento como pose deste personagem. */
function toPose(b: Body, s: Spec): Pose {
  const { rest, L, kind } = b;
  const lado = b.view === 'lado';
  const quad = kind === 'quadrupede';
  const pen: Pen = { pose: { dx: lado ? b.face * (s.z ?? 0) * L : (s.x ?? 0) * L, dy: 0, rot: {} } };
  const feet = SIDES.map((q) => ({ l: leg(q), a: ankleAt(b, leg(q), leg(q === 'esq' ? 'dir' : 'esq'), s.feet[q]) }));
  const paws = quad && s.front ? SIDES.map((q) => ({ l: paw(q), a: ankleAt(b, paw(q), paw(q === 'esq' ? 'dir' : 'esq'), s.front![q]) })) : [];
  const shift = (p: Pt): Pt => ({ x: p.x + pen.pose.dx, y: p.y });
  const up = Math.min((s.y ?? 0) * L, ...feet.map(({ l, a }) => room(b, l, a, shift(rest[l.hip]))));
  pen.pose.dy = -up;

  // Tronco.
  if (quad) {
    if (lado) {
      // As costas inclinam até o começo do pescoço ficar na altura pedida.
      const v = { x: rest.pescoco.x - rest.quadril.x, y: rest.pescoco.y - rest.quadril.y };
      const len = Math.max(1, Math.hypot(v.x, v.y));
      const high = Math.min((s.neck ?? 0) * L, ...paws.map(({ l, a }) => room(b, l, a, shift(rest[l.hip]))));
      const want = v.y - high + up;
      const at = Math.asin(Math.max(-0.95, Math.min(0.95, want / len)));
      const was = Math.asin(Math.max(-1, Math.min(1, v.y / len)));
      const turn = b.face * (at - was);
      put(b, pen, 'tronco-baixo', turn);
      // Sentado, o corpo encolhe para a frente: as patas da frente ficam onde estão.
      const x = solve(kind, rest, pen.pose).at.pescoco.x - rest.pescoco.x - pen.pose.dx;
      pen.pose = { ...pen.pose, dx: pen.pose.dx - x };
    }
    const base = lado ? b.face : 1;
    const back = world(b, pen, 'tronco-alto');
    put(b, pen, 'pescoco', back * 0.4 + (lado ? base * (s.nod ?? 0) * DEG * 0.6 : (s.tip ?? 0) * DEG));
    put(b, pen, 'cabeca', back * 0.2 + (lado ? base * (s.nod ?? 0) * DEG : (s.tip ?? 0) * DEG * 1.5));
    const tail = lado ? b.face * (s.tail ?? 0) : (s.wag ?? 0);
    put(b, pen, 'rabo-a', tail * 0.5 * DEG);
    put(b, pen, 'rabo-b', tail * 0.9 * DEG);
    put(b, pen, 'rabo-c', tail * 1.3 * DEG);
  } else {
    const lean = (s.lean ?? 0) * DEG;
    if (lado) {
      put(b, pen, 'tronco-baixo', b.face * lean * 0.8);
      put(b, pen, 'tronco-alto', b.face * lean);
      put(b, pen, 'cabeca', b.face * (lean * 0.35 + (s.nod ?? 0) * DEG));
    } else {
      const k = Math.max(0.8, Math.cos(lean));
      put(b, pen, 'tronco-baixo', (s.roll ?? 0) * DEG, k);
      put(b, pen, 'tronco-alto', ((s.roll ?? 0) + (s.chest ?? 0)) * DEG, k);
      put(b, pen, 'cabeca', ((s.roll ?? 0) * 0.3 + (s.tip ?? 0)) * DEG);
    }
  }
  for (const { l, a } of [...feet, ...paws]) setLeg(b, pen, l, a);
  if (!quad && s.arms) for (const q of SIDES) setArm(b, pen, q, s.arms[q]);
  if (s.wings) setWings(b, pen, s.wings);
  const len = Object.fromEntries(Object.entries(pen.pose.len ?? {}).filter(([, k]) => Math.abs(k - 1) > 1e-3));
  return { dx: pen.pose.dx, dy: pen.pose.dy, rot: pen.pose.rot, ...(Object.keys(len).length ? { len } : {}) };
}

// --- aplicar -------------------------------------------------------------------------

export interface MotionTarget {
  kind: RigKind;
  rest: Rest;
  view: View;
  face: Facing;
}

const body = (t: MotionTarget): Body => ({ ...t, L: legSize(t.rest) });
const context = (b: Body): Ctx => ({ view: b.view, air: Math.min(0.7, Math.max(0.12, (Math.min(...Object.values(b.rest).map((p) => p.y)) * 0.75) / b.L)) });

/** Um instante solto do movimento (cartões e "Teste o esqueleto"). */
export function motionPose(target: MotionTarget, m: Motion, t = target.view === 'lado' ? m.key : (m.flatKey ?? m.key)): Pose {
  const b = body(target);
  return toPose(b, m.main.at(t, context(b)));
}

/** Só dá para sair do lugar de lado: de frente e de costas ele andaria para a câmera. */
export const canTravel = (m: Motion, view: View) => view === 'lado' && !!m.travel;

export interface ApplyOptions {
  fps: number;
  /** Voltas (movimentos que repetem). */
  times: number;
  /** Sair do lugar. */
  travel: boolean;
}

/** Quantos quadros dura (sem contar a passagem da pose de antes). */
export function motionFrames(m: Motion, o: Pick<ApplyOptions, 'fps' | 'times'>): number {
  const n = (p?: Part) => (p ? Math.max(2, Math.round(p.secs * o.fps)) : 0);
  return n(m.main) * (m.loop ? o.times : 1) + (m.id === 'acenar' ? n(m.intro) + n(m.outro) : 0);
}

/**
 * Grava o movimento a partir do quadro `at` como poses comuns, que dá para
 * mexer depois. Troca o que estava ali; se já tinha pose antes, passa por ela
 * com calma e continua do lugar aonde o personagem chegou.
 */
export function applyMotion(keys: PoseKey[], at: number, target: MotionTarget, m: Motion, o: ApplyOptions): { keys: PoseKey[]; from: number; to: number } {
  const b = body(target);
  const ctx = context(b);
  const kept = keys.filter((k) => k.at < at);
  const prev = kept[kept.length - 1];
  const x0 = prev ? (prev.move?.x ?? prev.pose.dx) : 0;
  const flying = !!prev && prev.pose.dy < -0.4 * ctx.air * b.L;
  // Uma passagem curta da pose de antes para a primeira do movimento.
  const gap = Math.max(2, Math.round(o.fps * 0.25));
  const start = prev ? Math.max(at, prev.at + gap) : at;
  const id = keys.reduce((n, k) => Math.max(n, k.move?.id ?? 0), 0) + 1;

  const parts: { p: Part; n: number; go: number }[] = [];
  const len = (p: Part) => Math.max(2, Math.round(p.secs * o.fps));
  // O voo só decola se o personagem estava no chão.
  if (m.intro && (m.id === 'acenar' || (prev && !flying))) parts.push({ p: m.intro, n: len(m.intro), go: 0 });
  const go = o.travel && canTravel(m, b.view) ? m.travel! : 0;
  for (let i = 0; i < (m.loop ? Math.max(1, o.times) : 1); i++) parts.push({ p: m.main, n: len(m.main), go });
  if (m.outro) parts.push({ p: m.outro, n: len(m.outro), go: 0 });

  const out: PoseKey[] = [];
  let f = start;
  let gone = 0;
  const add = (frame: number, t: number, q: { p: Part; go: number }) => {
    const pose = toPose(b, q.p.at(t, ctx));
    const x = x0 + b.face * (gone + q.go * t) * b.L;
    const before = out[out.length - 1]?.pose ?? prev?.pose;
    const rot = Object.fromEntries(Object.entries(pose.rot).map(([k, v]) => [k, near(v, before?.rot[k] ?? 0)]));
    out.push({ at: frame, pose: { ...pose, dx: pose.dx + x, rot }, move: { id, x } });
  };
  parts.forEach((q, i) => {
    const last = i === parts.length - 1;
    // O último quadro: uma volta que repete para um quadro antes de recomeçar; o que acaba, acaba na pose final.
    const end = last && m.loop && !m.outro ? q.n - 1 : q.n;
    const marks = new Set<number>();
    for (let k = 0; k < q.p.keys; k++) marks.add(Math.round((k * q.n) / q.p.keys));
    if (last) marks.add(end);
    for (const k of [...marks].filter((k) => k <= end).sort((p, r) => p - r)) add(f + k, k / q.n, q);
    f += q.n;
    gone += q.go;
  });
  const to = out[out.length - 1].at;
  // O que sai: as poses no caminho e o resto dos movimentos cortados no meio.
  const cut = new Set(keys.filter((k) => k.at >= at && k.at <= to && k.move).map((k) => k.move!.id));
  const after = keys.filter((k) => k.at > to && !(k.move && cut.has(k.move.id)));
  return { keys: [...kept, ...out, ...after], from: start, to };
}

/** A prévia: o movimento sozinho, desde o quadro 0. */
export function previewMotion(target: MotionTarget, m: Motion, o: ApplyOptions): { keys: PoseKey[]; frames: number } {
  const r = applyMotion([], 0, target, m, o);
  // O que acontece uma vez só espera um pouco antes de repetir.
  return { keys: r.keys, frames: r.to + 1 + (m.loop ? 0 : Math.round(o.fps * 0.7)) };
}


// --- "Teste o esqueleto" em cada vista -------------------------------------------------

export interface ViewTest {
  id: string;
  name: string;
  /** Pose de teste desenhada para esta vista… */
  test?: TestPose;
  /** …ou um instante de um movimento pronto. */
  motion?: string;
  t?: number;
}

const still: ViewTest = { id: 'em-pe', name: 'Em pé' };
const pick = (id: string, name: string, motion: string, t: number): ViewTest => ({ id, name, motion, t });
const SIDE_TESTS: ViewTest[] = [
  still,
  pick('andar', 'Andar', 'andar', 0),
  pick('correr', 'Correr', 'correr', 0.87),
  pick('acenar', 'Acenar', 'acenar', 0.25),
  pick('sentar', 'Sentar', 'sentar', 1),
  pick('pular', 'Pular', 'pular', 0.22),
];

/** As 6 poses que testam as dobras, conforme a vista em que o personagem foi desenhado. */
export function testsOf(kind: RigKind, view: View): ViewTest[] {
  if (kind === 'quadrupede' && view !== 'lado')
    return [still, pick('andar', 'Andar', 'andar-4', 0.12), pick('trotar', 'Trotar', 'trotar', 0.2), pick('correr', 'Correr', 'correr-4', 0.02), pick('no-ar', 'No ar', 'correr-4', 0.75), pick('sentar', 'Sentar', 'sentar-4', 1)];
  if (kind === 'bipede' && view === 'lado') return SIDE_TESTS;
  if (kind === 'voador' && view === 'lado')
    return [still, pick('asas-cima', 'Asas para cima', 'bater-asas', 0), pick('asas-baixo', 'Asas para baixo', 'bater-asas', 0.5), pick('planar', 'Planar', 'planar', 0.25), SIDE_TESTS[1], SIDE_TESTS[4]];
  return TEST_POSES[kind].map((test) => ({ id: test.id, name: test.name, test }));
}

export function viewTestPose(target: MotionTarget, t: ViewTest): Pose {
  if (t.test) return testPose(target.kind, target.rest, t.test);
  const m = MOTIONS.find((x) => x.id === t.motion);
  return m ? motionPose(target, m, t.t) : REST_POSE;
}
