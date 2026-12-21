// Ajustes de entrada: o dedo desenha? mostrar o medidor de atraso?
import { useSyncExternalStore } from 'react';

export type FingerMode = 'auto' | 'sempre' | 'nunca';

export interface InputPrefs {
  /** auto: o dedo desenha até a S Pen aparecer; depois só move a folha. */
  finger: FingerMode;
  /** A S Pen já foi vista neste aparelho (para o modo auto). */
  penSeen: boolean;
  latency: boolean;
}

const KEY = 'animo.caneta';
const DEFAULTS: InputPrefs = { finger: 'auto', penSeen: false, latency: false };
let cache: InputPrefs | null = null;
const listeners = new Set<() => void>();

export function readInput(): InputPrefs {
  if (cache) return cache;
  try {
    const raw = JSON.parse(localStorage.getItem(KEY) ?? '{}');
    cache = {
      finger: ['auto', 'sempre', 'nunca'].includes(raw.finger) ? raw.finger : DEFAULTS.finger,
      penSeen: raw.penSeen === true,
      latency: raw.latency === true,
    };
  } catch {
    cache = { ...DEFAULTS };
  }
  return cache;
}

export function writeInput(patch: Partial<InputPrefs>): void {
  cache = { ...readInput(), ...patch };
  localStorage.setItem(KEY, JSON.stringify(cache));
  listeners.forEach((l) => l());
}

export function fingerDraws(p: InputPrefs): boolean {
  return p.finger === 'sempre' || (p.finger === 'auto' && !p.penSeen);
}

export function useInputPrefs(): InputPrefs {
  return useSyncExternalStore(
    (l) => {
      listeners.add(l);
      return () => listeners.delete(l);
    },
    readInput,
    readInput,
  );
}
