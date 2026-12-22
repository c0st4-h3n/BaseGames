// Carrega o motor em Rust (WebAssembly) uma vez e guarda.
import init, { Scene, engine_version, polyline_length } from '../engine/pkg/animo_engine';

export { Scene };

export interface Engine {
  version: string;
  polylineLength(points: Float32Array): number;
  /** Memória do WebAssembly: os pixels das camadas moram aqui (ver Scene.layer_ptr). */
  memory: WebAssembly.Memory;
  Scene: typeof Scene;
}

let ready: Promise<Engine> | null = null;

export function loadEngine(): Promise<Engine> {
  ready ??= init().then((out) => ({
    version: engine_version(),
    polylineLength: (points: Float32Array) => polyline_length(points),
    memory: out.memory,
    Scene,
  }));
  return ready;
}

/** Pixels RGBA de uma camada, lidos direto da memória do motor (sem cópia). Vazio se a camada não existe. */
export function layerPixels(engine: Engine, s: Scene, layer: number): Uint8ClampedArray<ArrayBuffer> | null {
  const ptr = s.layer_ptr(layer);
  if (!ptr) return null;
  return new Uint8ClampedArray(engine.memory.buffer, ptr, s.width() * s.height() * 4);
}

/** Pixels RGBA num endereço qualquer do motor (a prévia do balde, a parte dobrada). */
export function pixelsAt(engine: Engine, s: Scene, ptr: number, len = s.width() * s.height() * 4): Uint8ClampedArray<ArrayBuffer> {
  return new Uint8ClampedArray(engine.memory.buffer, ptr, len);
}
