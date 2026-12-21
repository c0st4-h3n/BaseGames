// Tela cheia. No APK, esconde as barras do Android (modo imersivo, plugin
// nativo "Immersive" em android/app/src/main/java/app/animo/studio).
// No navegador, usa a Fullscreen API.
import { Capacitor, registerPlugin } from '@capacitor/core';
import { useEffect, useState } from 'react';

interface ImmersivePlugin {
  set(options: { on: boolean }): Promise<{ on: boolean }>;
}

const Immersive = registerPlugin<ImmersivePlugin>('Immersive');
const native = () => Capacitor.isNativePlatform() && Capacitor.isPluginAvailable('Immersive');

let nativeOn = false;
const listeners = new Set<(on: boolean) => void>();
const emit = (on: boolean) => listeners.forEach((l) => l(on));

export function isFullscreen(): boolean {
  return native() ? nativeOn : document.fullscreenElement != null;
}

export async function setFullscreen(on: boolean): Promise<void> {
  if (native()) {
    nativeOn = (await Immersive.set({ on })).on;
    emit(nativeOn);
    return;
  }
  try {
    if (on && !document.fullscreenElement) await document.documentElement.requestFullscreen({ navigationUI: 'hide' });
    if (!on && document.fullscreenElement) await document.exitFullscreen();
  } catch {
    // O navegador pode recusar (por exemplo, fora de um toque). Sem tela cheia, o app segue normal.
  }
  emit(isFullscreen());
}

export function useFullscreen(): [boolean, (on: boolean) => Promise<void>] {
  const [on, setOn] = useState(isFullscreen);
  useEffect(() => {
    listeners.add(setOn);
    const onDoc = () => setOn(isFullscreen());
    document.addEventListener('fullscreenchange', onDoc);
    return () => {
      listeners.delete(setOn);
      document.removeEventListener('fullscreenchange', onDoc);
    };
  }, []);
  return [on, setFullscreen];
}
