// Carrega o motor em Rust (WebAssembly) uma vez e guarda.
import init, { engine_version, polyline_length } from '../engine/pkg/animo_engine';

export interface Engine {
  version: string;
  polylineLength(points: Float32Array): number;
}

let ready: Promise<Engine> | null = null;

export function loadEngine(): Promise<Engine> {
  ready ??= init().then(() => ({
    version: engine_version(),
    polylineLength: (points: Float32Array) => polyline_length(points),
  }));
  return ready;
}
