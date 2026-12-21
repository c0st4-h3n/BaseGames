// Carrega o motor em Rust (WebAssembly) uma vez e guarda.
import init, { Drawing, engine_version, polyline_length } from '../engine/pkg/animo_engine';

export { Drawing };

export interface Engine {
  version: string;
  polylineLength(points: Float32Array): number;
  /** Memória do WebAssembly: a imagem da folha mora aqui (ver Drawing.preview_ptr). */
  memory: WebAssembly.Memory;
  Drawing: typeof Drawing;
}

let ready: Promise<Engine> | null = null;

export function loadEngine(): Promise<Engine> {
  ready ??= init().then((out) => ({
    version: engine_version(),
    polylineLength: (points: Float32Array) => polyline_length(points),
    memory: out.memory,
    Drawing,
  }));
  return ready;
}

/** Imagem RGBA da folha, lida direto da memória do motor (sem cópia). */
export function previewPixels(engine: Engine, d: Drawing): Uint8ClampedArray<ArrayBuffer> {
  return new Uint8ClampedArray(engine.memory.buffer, d.preview_ptr(), d.width() * d.height() * 4);
}
