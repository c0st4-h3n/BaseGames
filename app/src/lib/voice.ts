// A voz do personagem, tudo no tablet: gravar pelo microfone ou abrir um áudio
// pronto, tirar o silêncio das pontas, ajustar as bocas (Rhubarb num worker) e
// tocar junto com a animação.
import { TICKS, VOICE_MAX, blocksFrom, loudTicks, type Block, type Letter, type Voice } from './face';
import { loudness, mouthSpans, speechRange, type Cue } from './lipsync';

/** Taxa em que a voz fica guardada (mono, 16 bits). */
export const RATE = 48000;
const LIPS_RATE = 16000;

// --- WAV ------------------------------------------------------------------------

export function wavBytes(pcm: Int16Array, rate = RATE): Uint8Array<ArrayBuffer> {
  const out = new Uint8Array(44 + pcm.length * 2);
  const v = new DataView(out.buffer);
  const tag = (at: number, s: string) => [...s].forEach((c, i) => (out[at + i] = c.charCodeAt(0)));
  tag(0, 'RIFF');
  v.setUint32(4, 36 + pcm.length * 2, true);
  tag(8, 'WAVEfmt ');
  v.setUint32(16, 16, true);
  v.setUint16(20, 1, true);
  v.setUint16(22, 1, true);
  v.setUint32(24, rate, true);
  v.setUint32(28, rate * 2, true);
  v.setUint16(32, 2, true);
  v.setUint16(34, 16, true);
  tag(36, 'data');
  v.setUint32(40, pcm.length * 2, true);
  for (let i = 0; i < pcm.length; i++) v.setInt16(44 + i * 2, pcm[i], true);
  return out;
}

/** Lê um WAV guardado pelo app (mono, 16 bits, RATE). Null se não for um. */
export function wavSamples(bytes: Uint8Array): Int16Array | null {
  const v = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  if (bytes.length < 44 || v.getUint32(0) !== 0x52494646 || v.getUint32(8) !== 0x57415645) return null;
  if (v.getUint16(22, true) !== 1 || v.getUint32(24, true) !== RATE || v.getUint16(34, true) !== 16) return null;
  const n = Math.min(v.getUint32(40, true), bytes.length - 44) >> 1;
  const pcm = new Int16Array(n);
  for (let i = 0; i < n; i++) pcm[i] = v.getInt16(44 + i * 2, true);
  return pcm;
}

// --- abrir e preparar ---------------------------------------------------------------

export interface Take {
  pcm: Int16Array;
  dur: number;
  loud: Float32Array;
}

export class VoiceError extends Error {}

/** Corta o silêncio das pontas e deixa o volume bom. */
export function trimTake(x: Float32Array): Take {
  const to16 = (a: Float32Array, k: number) => Int16Array.from(a, (v) => Math.max(-32767, Math.min(32767, v * k * 32767)));
  const range = speechRange(loudness(to16(x, 1), RATE));
  if (!range) throw new VoiceError('Não deu para ouvir nenhuma voz. Fale mais perto do tablet e tente de novo.');
  const cut = x.subarray(Math.floor(range.start * RATE), Math.min(Math.ceil(range.end * RATE), Math.floor(range.start * RATE) + VOICE_MAX * RATE));
  let peak = 0;
  for (const v of cut) peak = Math.max(peak, Math.abs(v));
  // Gravação baixinha sobe até 8×; alta demais desce um pouco.
  const pcm = to16(cut, Math.min(8, 0.9 / Math.max(peak, 1e-4)));
  return { pcm, dur: pcm.length / RATE, loud: loudness(pcm, RATE) };
}

/** Abre qualquer áudio que o aparelho saiba ler (gravação, WhatsApp, MP3…). */
export async function openTake(file: Blob): Promise<Take> {
  let buf: AudioBuffer;
  try {
    buf = await new OfflineAudioContext(1, 1, RATE).decodeAudioData(await file.arrayBuffer());
  } catch {
    throw new VoiceError('Não deu para abrir esse áudio. Tente um arquivo MP3, M4A, OGG ou WAV.');
  }
  const mono = new Float32Array(buf.length);
  for (let c = 0; c < buf.numberOfChannels; c++) {
    const d = buf.getChannelData(c);
    for (let i = 0; i < d.length; i++) mono[i] += d[i] / buf.numberOfChannels;
  }
  return trimTake(mono);
}

async function forLips(pcm: Int16Array): Promise<Int16Array> {
  const ctx = new OfflineAudioContext(1, Math.max(1, Math.ceil((pcm.length * LIPS_RATE) / RATE)), LIPS_RATE);
  const src = ctx.createBufferSource();
  const b = ctx.createBuffer(1, pcm.length, RATE);
  b.getChannelData(0).set(Float32Array.from(pcm, (v) => v / 32768));
  src.buffer = b;
  src.connect(ctx.destination);
  src.start();
  return Int16Array.from((await ctx.startRendering()).getChannelData(0), (v) => Math.max(-32767, Math.min(32767, v * 32767)));
}

// --- ajustar as bocas -----------------------------------------------------------------

type FromWorker = { type: 'ready' } | { type: 'error'; error?: string } | { type: 'result'; result: { mouthCues: Cue[] } };

/** Os formatos de boca do Rhubarb. O worker nasce e morre aqui: não segura memória. */
async function cuesOf(pcm16: Int16Array): Promise<Cue[]> {
  const url = (f: string) => new URL(`fala/${f}`, document.baseURI).href;
  const w = new Worker(url('worker.js'));
  try {
    return await new Promise<Cue[]>((done, fail) => {
      w.onerror = (e) => fail(new Error(e.message || 'worker'));
      w.onmessage = (e: MessageEvent<FromWorker>) => {
        const m = e.data;
        if (m.type === 'ready') w.postMessage({ type: 'analyze', id: 1, pcm16, options: { sampleRate: LIPS_RATE, extendedShapes: 'GHX' } });
        else if (m.type === 'result') done(m.result.mouthCues);
        else if (m.type === 'error') fail(new Error(m.error ?? 'worker'));
      };
      w.postMessage({ type: 'init', wasmPath: url('rhubarb.wasm'), dataPath: url('rhubarb.data'), jsPath: url('rhubarb.js'), recognizer: 'phonetic' });
    });
  } finally {
    w.terminate();
  }
}

export interface Synced {
  mouths: Block<Letter>[];
  /** Usou o texto que a pessoa escreveu (false: não combinou com o som, ou não tem texto). */
  byText: boolean;
}

export async function syncTake(t: Take, text: string, start: number): Promise<Synced> {
  let cues: Cue[];
  try {
    cues = await cuesOf(await forLips(t.pcm));
  } catch {
    throw new VoiceError('Não deu para ajustar as bocas. Tente de novo.');
  }
  const { spans, byText } = mouthSpans(cues, t.loud, text);
  return { mouths: blocksFrom(spans, start, t.dur), byText };
}

export const voiceOf = (t: Take, key: string, name: string): Voice => ({ key, name, dur: t.dur, loud: loudTicks(t.loud, t.dur) });

/** Refaz a gravação a partir do WAV guardado. */
export async function loadTake(wav: Blob): Promise<Take | null> {
  const pcm = wavSamples(new Uint8Array(await wav.arrayBuffer()));
  return pcm && { pcm, dur: pcm.length / RATE, loud: loudness(pcm, RATE) };
}

// --- gravar -----------------------------------------------------------------------------

export interface Recording {
  /** Volume agora, de 0 a 1. */
  level(): number;
  /** Segundos gravados. */
  time(): number;
  stop(): Promise<Blob>;
  cancel(): void;
}

export async function startRecording(): Promise<Recording> {
  if (!navigator.mediaDevices?.getUserMedia || typeof MediaRecorder === 'undefined') throw new VoiceError('Este aparelho não deixa o app gravar. Use Importar.');
  let stream: MediaStream;
  try {
    stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: true, autoGainControl: true } });
  } catch (e) {
    const name = e instanceof DOMException ? e.name : '';
    if (name === 'NotAllowedError' || name === 'SecurityError') throw new VoiceError('O microfone está bloqueado. Libere em Ajustes do Android › Apps › Animô › Permissões.');
    if (name === 'NotFoundError') throw new VoiceError('Não achei um microfone. Use Importar.');
    throw new VoiceError('O microfone está ocupado por outro app. Feche o outro app e tente de novo.');
  }
  const ctx = new AudioContext();
  const an = ctx.createAnalyser();
  an.fftSize = 1024;
  ctx.createMediaStreamSource(stream).connect(an);
  const buf = new Float32Array(an.fftSize);
  const rec = new MediaRecorder(stream);
  const parts: Blob[] = [];
  rec.ondataavailable = (e) => e.data.size && parts.push(e.data);
  rec.start(500);
  const began = performance.now();
  const close = () => {
    stream.getTracks().forEach((t) => t.stop());
    void ctx.close();
  };
  return {
    level: () => {
      an.getFloatTimeDomainData(buf);
      let s = 0;
      for (const v of buf) s += v * v;
      return Math.min(1, Math.max(0, (20 * Math.log10(Math.sqrt(s / buf.length) + 1e-6) + 50) / 42));
    },
    time: () => (performance.now() - began) / 1000,
    stop: () =>
      new Promise((done) => {
        const end = () => {
          close();
          done(new Blob(parts, { type: rec.mimeType }));
        };
        if (rec.state === 'inactive') return end();
        rec.onstop = end;
        rec.stop();
      }),
    cancel: () => {
      if (rec.state !== 'inactive') rec.stop();
      close();
    },
  };
}

// --- tocar com a animação --------------------------------------------------------------

/** Toca a voz em loop com a animação; o relógio é o do som, para a boca não atrasar. */
export class VoicePlayer {
  private ctx: AudioContext | null = null;
  private buf: AudioBuffer;
  private src: AudioBufferSourceNode[] = [];
  private run: { t0: number; cycle: number; at: number; next: number; fps: number; total: number } | null = null;

  /** Monta o som já na criação, para o Tocar começar na hora. */
  constructor(pcm: Int16Array) {
    this.buf = new AudioBuffer({ length: Math.max(1, pcm.length), sampleRate: RATE });
    const out = this.buf.getChannelData(0);
    for (let i = 0; i < pcm.length; i++) out[i] = pcm[i] / 32768;
  }

  start(o: { frame: number; total: number; fps: number; start: number }): void {
    this.stop();
    const ctx = (this.ctx ??= new AudioContext());
    void ctx.resume();
    this.run = { t0: ctx.currentTime + 0.06 - o.frame / o.fps, cycle: o.total / o.fps, at: o.start / TICKS, next: 0, fps: o.fps, total: o.total };
    this.ahead();
  }

  /** Marca no relógio do som as voltas do loop que estão para começar. */
  private ahead(): void {
    const { ctx, run, buf } = this;
    if (!ctx || !run) return;
    while (run.t0 + run.next * run.cycle < ctx.currentTime + 0.4) {
      const t = run.t0 + run.next * run.cycle + run.at;
      const end = run.t0 + (run.next + 1) * run.cycle;
      const skip = Math.max(0, ctx.currentTime - t);
      if (skip < buf.duration && Math.max(t, ctx.currentTime) < end) {
        const s = ctx.createBufferSource();
        s.buffer = buf;
        s.connect(ctx.destination);
        s.start(Math.max(t, ctx.currentTime), skip);
        s.stop(end);
        s.onended = () => (this.src = this.src.filter((x) => x !== s));
        this.src.push(s);
      }
      run.next++;
    }
  }

  /** O quadro que combina com o que está saindo do alto-falante. */
  frame(): number {
    const { ctx, run } = this;
    if (!ctx || !run) return 0;
    this.ahead();
    const lag = Math.min(0.3, ctx.outputLatency || ctx.baseLatency || 0);
    const f = Math.floor((ctx.currentTime - lag - run.t0) * run.fps + 1e-3);
    return ((Math.max(0, f) % run.total) + run.total) % run.total;
  }

  stop(): void {
    for (const s of this.src) {
      s.onended = null;
      s.stop();
    }
    this.src = [];
    this.run = null;
  }

  close(): void {
    this.stop();
    void this.ctx?.close();
    this.ctx = null;
  }
}
