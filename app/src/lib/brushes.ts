// Pincéis do Animô: lápis, caneta, pincel e borracha.
// Cada um guarda os próprios ajustes (tamanho, opacidade, suavização…).

export type BrushId = 'lapis' | 'caneta' | 'pincel' | 'borracha';

export interface BrushSettings {
  /** Diâmetro em px da folha. */
  size: number;
  /** 0.05..1 */
  opacity: number;
  /** 0..100: quanto o estabilizador segura o traço. */
  smoothing: number;
  /** A pressão muda a espessura. */
  pressureSize: boolean;
  /** Afinar as pontas do traço. */
  taper: boolean;
}

interface BrushKind {
  label: string;
  hardness: number;
  /** Espessura com pressão zero, como fração do tamanho. */
  minSize: number;
  /** Opacidade com pressão zero, como fração da opacidade (lápis clareia quando aperta pouco). */
  minOpacity: number;
  erase: boolean;
  defaults: BrushSettings;
  sizeRange: [number, number];
}

export const BRUSHES: Record<BrushId, BrushKind> = {
  lapis: {
    label: 'Lápis',
    hardness: 0.55,
    minSize: 0.45,
    minOpacity: 0.3,
    erase: false,
    defaults: { size: 4, opacity: 0.9, smoothing: 20, pressureSize: true, taper: true },
    sizeRange: [1, 30],
  },
  caneta: {
    label: 'Caneta',
    hardness: 0.95,
    minSize: 0.12,
    minOpacity: 1,
    erase: false,
    defaults: { size: 6, opacity: 1, smoothing: 35, pressureSize: true, taper: true },
    sizeRange: [1, 60],
  },
  pincel: {
    label: 'Pincel',
    hardness: 0.7,
    minSize: 0.3,
    minOpacity: 0.85,
    erase: false,
    defaults: { size: 24, opacity: 0.9, smoothing: 25, pressureSize: true, taper: true },
    sizeRange: [2, 120],
  },
  borracha: {
    label: 'Borracha',
    hardness: 0.9,
    minSize: 0.6,
    minOpacity: 1,
    erase: true,
    defaults: { size: 30, opacity: 1, smoothing: 10, pressureSize: true, taper: false },
    sizeRange: [2, 200],
  },
};

/** Cores do desenho (conteúdo do usuário, não cores da interface). */
export const PALETTE = [
  { hex: '#1a1a1a', name: 'Preto' },
  { hex: '#6b675f', name: 'Cinza' },
  { hex: '#ffffff', name: 'Branco' },
  { hex: '#8a5a3b', name: 'Marrom' },
  { hex: '#d62d12', name: 'Vermelho' },
  { hex: '#e8590c', name: 'Laranja' },
  { hex: '#f2c14e', name: 'Amarelo' },
  { hex: '#2f9e44', name: 'Verde' },
  { hex: '#4dabf7', name: 'Azul-claro' },
  { hex: '#2d4bf0', name: 'Azul' },
  { hex: '#7048e8', name: 'Roxo' },
  { hex: '#e64980', name: 'Rosa' },
] as const;

export interface BucketSettings {
  /** 0..100 % */
  tolerance: number;
  /** 0..12 px */
  gap: number;
  /** 0..4 px */
  expand: number;
  /** O que o balde enxerga. */
  sample: 'esta' | 'todas';
}

export const BUCKET_DEFAULTS: BucketSettings = { tolerance: 20, gap: 4, expand: 2, sample: 'todas' };

export function sanitizeBucket(b: Partial<BucketSettings> | undefined): BucketSettings {
  const num = (v: unknown, d: number, lo: number, hi: number) => (typeof v === 'number' && Number.isFinite(v) ? Math.min(hi, Math.max(lo, Math.round(v))) : d);
  const d = BUCKET_DEFAULTS;
  return {
    tolerance: num(b?.tolerance, d.tolerance, 0, 100),
    gap: num(b?.gap, d.gap, 0, 12),
    expand: num(b?.expand, d.expand, 0, 4),
    sample: b?.sample === 'esta' ? 'esta' : 'todas',
  };
}

export interface ToolState {
  /** Ferramenta do trilho. "pincel" no trilho escolhe entre caneta e pincel. */
  tool: 'lapis' | 'pincel' | 'borracha' | 'balde';
  bucket: BucketSettings;
  /** Qual pincel o botão Pincel usa. */
  paintBrush: 'caneta' | 'pincel';
  color: string;
  settings: Record<BrushId, BrushSettings>;
  recentColors: string[];
}

const KEY = 'animo.pinceis';

export function defaultToolState(): ToolState {
  return {
    tool: 'lapis',
    bucket: { ...BUCKET_DEFAULTS },
    paintBrush: 'caneta',
    color: PALETTE[0].hex,
    settings: Object.fromEntries((Object.keys(BRUSHES) as BrushId[]).map((id) => [id, { ...BRUSHES[id].defaults }])) as Record<BrushId, BrushSettings>,
    recentColors: [],
  };
}

export function loadToolState(): ToolState {
  const base = defaultToolState();
  try {
    const raw = JSON.parse(localStorage.getItem(KEY) ?? 'null');
    if (!raw || typeof raw !== 'object') return base;
    for (const id of Object.keys(BRUSHES) as BrushId[]) {
      base.settings[id] = sanitize(id, { ...base.settings[id], ...(raw.settings?.[id] ?? {}) });
    }
    if (['lapis', 'pincel', 'borracha', 'balde'].includes(raw.tool)) base.tool = raw.tool;
    base.bucket = sanitizeBucket(raw.bucket);
    if (['caneta', 'pincel'].includes(raw.paintBrush)) base.paintBrush = raw.paintBrush;
    if (isHex(raw.color)) base.color = raw.color;
    if (Array.isArray(raw.recentColors)) base.recentColors = raw.recentColors.filter(isHex).slice(0, 6);
  } catch {
    // Ajuste corrompido: volta ao padrão.
  }
  return base;
}

export function saveToolState(s: ToolState): void {
  localStorage.setItem(KEY, JSON.stringify(s));
}

export function sanitize(id: BrushId, s: BrushSettings): BrushSettings {
  const [lo, hi] = BRUSHES[id].sizeRange;
  const num = (v: unknown, d: number) => (typeof v === 'number' && Number.isFinite(v) ? v : d);
  const d = BRUSHES[id].defaults;
  return {
    size: Math.min(hi, Math.max(lo, num(s.size, d.size))),
    opacity: Math.min(1, Math.max(0.05, num(s.opacity, d.opacity))),
    smoothing: Math.min(100, Math.max(0, Math.round(num(s.smoothing, d.smoothing)))),
    pressureSize: typeof s.pressureSize === 'boolean' ? s.pressureSize : d.pressureSize,
    taper: typeof s.taper === 'boolean' ? s.taper : d.taper,
  };
}

export function isHex(v: unknown): v is string {
  return typeof v === 'string' && /^#[0-9a-f]{6}$/i.test(v);
}

/** Pincel que o traço usa agora (com o balde ativo, a caneta da S Pen desenha com o lápis). */
export function activeBrush(s: ToolState): BrushId {
  if (s.tool === 'pincel') return s.paintBrush;
  if (s.tool === 'balde') return 'lapis';
  return s.tool;
}

/** Corda do estabilizador em px de TELA, para a mesma suavização ter a mesma sensação em qualquer zoom. */
export function ropeScreenPx(smoothing: number): number {
  return Math.pow(Math.min(100, Math.max(0, smoothing)) / 100, 1.5) * 40;
}

/**
 * Parâmetros do motor (ordem de PARAMS_LEN em engine/src/lib.rs):
 * [raio, dureza, opacidade, espessura mínima, opacidade mínima, corda, afinamento, espaçamento]
 * `scale` = px de tela por px da folha (zoom atual).
 */
export function engineParams(id: BrushId, s: BrushSettings, scale: number): number[] {
  const k = BRUSHES[id];
  const radius = s.size / 2;
  return [
    radius,
    k.hardness,
    s.opacity,
    s.pressureSize ? k.minSize : 1,
    k.minOpacity,
    ropeScreenPx(s.smoothing) / Math.max(scale, 0.01),
    s.taper ? Math.max(6, radius * 6) : 0,
    0.12,
  ];
}

export function hexToRgb(hex: string): [number, number, number] {
  const n = parseInt(hex.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}
