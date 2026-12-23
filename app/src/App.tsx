import { useCallback, useEffect, useRef, useState, type ReactNode } from 'react';
import { Capacitor } from '@capacitor/core';
import { App as CapApp } from '@capacitor/app';
import { go, isHome, useRoute } from './lib/router';
import { handleBack } from './lib/back';
import { useTheme } from './lib/theme';
import { askPersistentStorage } from './lib/projects';
import { TitleBar } from './ui/navigation';
import { Home } from './screens/Home';
import { Guided } from './screens/Guided';
import { Editor } from './screens/Editor';
import { Settings } from './screens/Settings';
import { PenTest } from './screens/PenTest';
import { Catalog } from './screens/Catalog';

export function App() {
  const route = useRoute();
  const [theme, setTheme] = useTheme();
  const [toastMsg, setToastMsg] = useState<string | null>(null);
  const toastTimer = useRef<number>(0);
  const toast = useCallback((msg: string) => {
    setToastMsg(msg);
    clearTimeout(toastTimer.current);
    toastTimer.current = window.setTimeout(() => setToastMsg(null), 2600);
  }, []);

  useEffect(() => {
    void askPersistentStorage();
  }, []);

  // Voltar do Android: diálogo/tela cheia → tela anterior → sair do app.
  const routeRef = useRef(route);
  routeRef.current = route;
  useEffect(() => {
    if (!Capacitor.isNativePlatform()) return;
    const sub = CapApp.addListener('backButton', () => {
      if (handleBack()) return;
      if (isHome(routeRef.current)) void CapApp.exitApp();
      else if (history.length > 1) history.back();
      else go({ name: 'projetos' }, true);
    });
    return () => void sub.then((s) => s.remove());
  }, []);

  // Esc no navegador funciona como o voltar para diálogos.
  useEffect(() => {
    document.title = route.name === 'editor' ? 'Animô · editor' : 'Animô';
  }, [route]);

  let screen: ReactNode;
  switch (route.name) {
    case 'projetos':
      screen = <Home toast={toast} />;
      break;
    case 'guiado':
      screen = <Guided key={route.id} id={route.id} toast={toast} />;
      break;
    case 'editor':
      screen = <Editor id={route.id} toast={toast} />;
      break;
    case 'ajustes':
      screen = <Page title="Ajustes" up="projetos"><Settings theme={theme} setTheme={setTheme} /></Page>;
      break;
    case 'caneta':
      screen = <Page title="Testar a S Pen" up="ajustes"><PenTest /></Page>;
      break;
    case 'catalogo':
      screen = <Page title="Catálogo" up="ajustes"><Catalog /></Page>;
      break;
  }
  return (
    <>
      {screen}
      {toastMsg && <div className="app-toast t-label" role="status">{toastMsg}</div>}
    </>
  );
}

/** Uma tela simples: barra com voltar e o conteúdo rolando. */
function Page({ title, up, children }: { title: string; up: 'projetos' | 'ajustes'; children: ReactNode }) {
  return (
    <div className="am-guided app-safe">
      <TitleBar title={title} onBack={() => go({ name: up }, true)} />
      <main className="app-main">
        <div className="app-main-inner">{children}</div>
      </main>
    </div>
  );
}
