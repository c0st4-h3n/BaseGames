// Exportar a animação, tudo no tablet: MP4 (H.264 pelo codificador do próprio
// aparelho, WebCodecs, e o mp4-muxer, MIT) ou GIF (gifenc, MIT).
// Cada quadro é desenhado pela folha (sem personagem original e sem onion
// skin) num canvas do tamanho escolhido.
import { Capacitor, registerPlugin } from '@capacitor/core';

export type RenderFrame = (frame: number, ctx: CanvasRenderingContext2D, k: number) => void;

export interface ExportJob {
  frames: number;
  fps: number;
  /** Tamanho da folha. */
  width: number;
  height: number;
  /** Escala do arquivo (1 = tamanho do projeto). */
  scale: number;
  render: RenderFrame;
  /** A voz (mono, 16 bits) e o segundo em que ela começa. */
  sound?: { pcm: Int16Array; rate: number; at: number };
  onProgress: (done: number, total: number) => void;
  signal: AbortSignal;
}

export class Cancelled extends Error {
  constructor() {
    super('Exportação cancelada.');
  }
}

/** Tamanho do arquivo: inteiro, par (o H.264 pede) e no máximo `maxW` de largura. */
export function outSize(w: number, h: number, scale: number, maxW = Infinity): { w: number; h: number; k: number } {
  const k = Math.min(scale, maxW / w);
  const even = (v: number) => Math.max(2, Math.round(v / 2) * 2);
  return { w: even(w * k), h: even(h * k), k };
}

export const GIF_MAX_W = 960;

/** O GIF parte de no máximo 960 px de largura; `scale` 0,5 é a metade disso. */
export function gifSize(w: number, h: number, scale: number) {
  return outSize(w, h, Math.min(1, GIF_MAX_W / w) * scale);
}

const AVC = ['avc1.640028', 'avc1.4d0028', 'avc1.42e028', 'avc1.42e01f'];

async function avcConfig(w: number, h: number, fps: number): Promise<VideoEncoderConfig | null> {
  if (typeof VideoEncoder === 'undefined') return null;
  for (const codec of AVC) {
    const cfg: VideoEncoderConfig = { codec, width: w, height: h, framerate: fps, bitrate: Math.round(w * h * fps * 0.25), avc: { format: 'avc' } };
    try {
      const r = await VideoEncoder.isConfigSupported(cfg);
      if (r.supported) return cfg;
    } catch {
      // tenta o próximo perfil
    }
  }
  return null;
}

/** Por que o MP4 não dá neste aparelho (undefined: dá). */
export async function mp4Problem(w: number, h: number, fps: number): Promise<string | undefined> {
  if (typeof VideoEncoder === 'undefined') return 'este aparelho não tem codificador de vídeo';
  return (await avcConfig(w, h, fps)) ? undefined : 'o codificador não aceita esse tamanho';
}

type SoundCodec = 'aac' | 'opus';
const SOUND: [SoundCodec, string][] = [
  ['aac', 'mp4a.40.2'],
  ['opus', 'opus'],
];

/** AAC, que toca em qualquer lugar; se o aparelho não tem, Opus. */
async function soundConfig(rate: number): Promise<{ codec: SoundCodec; cfg: AudioEncoderConfig } | null> {
  if (typeof AudioEncoder === 'undefined') return null;
  for (const [codec, id] of SOUND) {
    const cfg: AudioEncoderConfig = { codec: id, sampleRate: rate, numberOfChannels: 1, bitrate: 128_000 };
    try {
      if ((await AudioEncoder.isConfigSupported(cfg)).supported) return { codec, cfg };
    } catch {
      // tenta o próximo
    }
  }
  return null;
}

/** O MP4 deste aparelho sai com som? */
export async function hasSound(rate: number): Promise<boolean> {
  return (await soundConfig(rate)) !== null;
}

/** A trilha do vídeo inteiro: silêncio, a voz no lugar dela, silêncio. */
export function soundTrack(s: NonNullable<ExportJob['sound']>, seconds: number): Float32Array<ArrayBuffer> {
  const out = new Float32Array(Math.round(seconds * s.rate));
  const at = Math.round(s.at * s.rate);
  for (let i = 0; i < s.pcm.length && at + i < out.length; i++) out[at + i] = s.pcm[i] / 32768;
  return out;
}

async function encodeSound(track: Float32Array<ArrayBuffer>, cfg: AudioEncoderConfig, signal: AbortSignal, add: (chunk: EncodedAudioChunk, meta?: EncodedAudioChunkMetadata) => void): Promise<void> {
  let failed: Error | null = null;
  const enc = new AudioEncoder({ output: add, error: (e) => (failed = e) });
  enc.configure(cfg);
  const size = cfg.sampleRate / 10;
  try {
    for (let i = 0; i < track.length; i += size) {
      if (signal.aborted) throw new Cancelled();
      if (failed) throw failed;
      const data = track.slice(i, i + size);
      const d = new AudioData({ format: 'f32', sampleRate: cfg.sampleRate, numberOfFrames: data.length, numberOfChannels: 1, timestamp: Math.round((i / cfg.sampleRate) * 1e6), data });
      enc.encode(d);
      d.close();
      while (enc.encodeQueueSize > 20) await new Promise((r) => setTimeout(r, 4));
    }
    await enc.flush();
    if (failed) throw failed;
  } finally {
    if (enc.state !== 'closed') enc.close();
  }
}

const tick = () => new Promise((r) => setTimeout(r, 0));

function canvasFor(w: number, h: number) {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  return { c, ctx: c.getContext('2d', { willReadFrequently: true })! };
}

export async function exportMp4(job: ExportJob): Promise<Uint8Array> {
  const { Muxer, ArrayBufferTarget } = await import('mp4-muxer');
  const { w, h, k } = outSize(job.width, job.height, job.scale);
  const cfg = await avcConfig(w, h, job.fps);
  if (!cfg) throw new Error('Este aparelho não tem codificador de vídeo para esse tamanho. Tente o GIF ou a metade do tamanho.');
  const target = new ArrayBufferTarget();
  const sound = job.sound && (await soundConfig(job.sound.rate));
  const muxer = new Muxer({
    target,
    video: { codec: 'avc', width: w, height: h, frameRate: job.fps },
    ...(sound ? { audio: { codec: sound.codec, numberOfChannels: 1, sampleRate: sound.cfg.sampleRate } } : {}),
    fastStart: 'in-memory',
  });
  let failed: Error | null = null;
  const enc = new VideoEncoder({
    output: (chunk, meta) => muxer.addVideoChunk(chunk, meta),
    error: (e) => (failed = e instanceof Error ? e : new Error(String(e))),
  });
  enc.configure(cfg);
  const { c, ctx } = canvasFor(w, h);
  const us = 1e6 / job.fps;
  try {
    for (let f = 0; f < job.frames; f++) {
      if (job.signal.aborted) throw new Cancelled();
      if (failed) throw failed;
      job.render(f, ctx, k);
      const vf = new VideoFrame(c, { timestamp: Math.round(f * us), duration: Math.round(us) });
      enc.encode(vf, { keyFrame: f % (job.fps * 2) === 0 });
      vf.close();
      while (enc.encodeQueueSize > 2) await new Promise((r) => setTimeout(r, 4));
      job.onProgress(f + 1, job.frames);
      await tick();
    }
    await enc.flush();
    if (failed) throw failed;
    if (sound && job.sound) await encodeSound(soundTrack(job.sound, job.frames / job.fps), sound.cfg, job.signal, (c, m) => muxer.addAudioChunk(c, m));
  } finally {
    if (enc.state !== 'closed') enc.close();
  }
  muxer.finalize();
  return new Uint8Array(target.buffer);
}

export async function exportGif(job: ExportJob): Promise<Uint8Array> {
  const { GIFEncoder, quantize, applyPalette } = await import('gifenc');
  const { w, h, k } = gifSize(job.width, job.height, job.scale);
  const gif = GIFEncoder();
  const { ctx } = canvasFor(w, h);
  const delay = Math.round(1000 / job.fps);
  for (let f = 0; f < job.frames; f++) {
    if (job.signal.aborted) throw new Cancelled();
    job.render(f, ctx, k);
    const { data } = ctx.getImageData(0, 0, w, h);
    const palette = quantize(data, 256);
    gif.writeFrame(applyPalette(data, palette), w, h, { palette, delay, repeat: 0 });
    job.onProgress(f + 1, job.frames);
    await tick();
  }
  gif.finish();
  return gif.bytes();
}

/** "Bolinha-que-cai.mp4" */
export function fileName(project: string, ext: string): string {
  const base = project.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^\w-]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 40) || 'animacao';
  return `${base}.${ext}`;
}

interface GalleryPlugin {
  save(o: { path: string; name: string; mime: string }): Promise<{ uri: string }>;
}
const Gallery = registerPlugin<GalleryPlugin>('Gallery');

/**
 * Salva na galeria (Android 10+). Fora do app, baixa o arquivo. Devolve
 * false se não deu (aí o Compartilhar é o caminho).
 */
export async function saveToGallery(name: string, bytes: Uint8Array, mime: string): Promise<boolean> {
  if (!Capacitor.isNativePlatform() || !Capacitor.isPluginAvailable('Gallery')) {
    const { shareFile } = await import('./share');
    await shareFile(name, bytes, mime, name);
    return true;
  }
  const { Filesystem, Directory } = await import('@capacitor/filesystem');
  const { base64 } = await import('./share');
  const { uri } = await Filesystem.writeFile({ path: name, data: base64(bytes), directory: Directory.Cache });
  try {
    await Gallery.save({ path: uri, name, mime });
    return true;
  } catch {
    return false;
  }
}
