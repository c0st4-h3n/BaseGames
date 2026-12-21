// Tema: segue o Android ("Sistema") ou fica fixo em Claro/Escuro.
import { useEffect, useState } from 'react';
import { Capacitor, SystemBars, SystemBarsStyle } from '@capacitor/core';

export type ThemeChoice = 'sistema' | 'claro' | 'escuro';
const KEY = 'animo.tema';

export function readTheme(): ThemeChoice {
  const v = localStorage.getItem(KEY);
  return v === 'claro' || v === 'escuro' ? v : 'sistema';
}

export function applyTheme(choice: ThemeChoice): void {
  const root = document.documentElement;
  if (choice === 'sistema') delete root.dataset.theme;
  else root.dataset.theme = choice === 'escuro' ? 'dark' : 'light';
  // A barra do Android e a cor do topo acompanham o fundo do app (token paper).
  const paper = getComputedStyle(root).getPropertyValue('--paper').trim();
  document.querySelector('meta[name="theme-color"]')?.setAttribute('content', paper);
  if (Capacitor.isNativePlatform()) {
    const dark = choice === 'escuro' || (choice === 'sistema' && matchMedia('(prefers-color-scheme: dark)').matches);
    // Style.Dark = ícones claros, para fundo escuro.
    void SystemBars.setStyle({ style: dark ? SystemBarsStyle.Dark : SystemBarsStyle.Light }).catch(() => {});
  }
}

export function useTheme(): [ThemeChoice, (c: ThemeChoice) => void] {
  const [choice, setChoice] = useState<ThemeChoice>(readTheme);
  useEffect(() => {
    applyTheme(choice);
    if (choice !== 'sistema') return;
    const mq = matchMedia('(prefers-color-scheme: dark)');
    const onChange = () => applyTheme('sistema');
    mq.addEventListener('change', onChange);
    return () => mq.removeEventListener('change', onChange);
  }, [choice]);
  return [
    choice,
    (c) => {
      localStorage.setItem(KEY, c);
      setChoice(c);
    },
  ];
}
