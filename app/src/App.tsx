import { useCallback, useEffect, useRef, useState, type ReactNode } from 'react';
import { Capacitor } from '@capacitor/core';
import { App as CapApp } from '@capacitor/app';
import { go, isHome, useRoute, type Route } from './lib/router';
import { handleBack } from './lib/back';
import { useTheme } from './lib/theme';
import { askPersistentStorage } from './lib/projects';
import { versionLabel } from './lib/version';
import { SideNav, TabBar, type Destination } from './ui/navigation';
import { Projects } from './screens/Projects';
import { Editor } from './screens/Editor';
import { Settings } from './screens/Settings';
import { PenTest } from './screens/PenTest';
import { Catalog } from './screens/Catalog';

const DESTINATIONS: Destination[] = [
  { id: 'projetos', label: 'Projetos', icon: 'folder', href: '#/projetos' },
  { id: 'personagens', label: 'Personagens', icon: 'user', href: '#/personagens' },
  { id: 'movimentos', label: 'Movimentos', icon: 'motion', href: '#/movimentos' },
  { id: 'ajustes', label: 'Ajustes', icon: 'settings', href: '#/ajustes' },
];

function section(route: Route): string {
  return route.name === 'catalogo' || route.name === 'caneta' ? 'ajustes' : route.name;
}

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
  if (route.name === 'editor') {
    return (
      <>
        <Editor id={route.id} toast={toast} />
        {toastMsg && <div className="app-toast t-label" role="status">{toastMsg}</div>}
      </>
    );
  }
  switch (route.name) {
    case 'projetos':
      screen = <Projects toast={toast} />;
      break;
    case 'personagens':
      screen = <Soon title="Personagens" text="Aqui vão ficar os personagens que você separou em partes e rigou, prontos para usar em qualquer projeto. Chega na versão 0.5." />;
      break;
    case 'movimentos':
      screen = <Soon title="Movimentos" text="Andar, correr, pular, acenar, sentar e dançar, prontos para aplicar no esqueleto. Chega na versão 0.8." />;
      break;
    case 'ajustes':
      screen = <Settings theme={theme} setTheme={setTheme} />;
      break;
    case 'caneta':
      screen = <PenTest />;
      break;
    case 'catalogo':
      screen = <Catalog />;
      break;
  }

  return (
    <div className="app-home app-safe">
      <SideNav items={DESTINATIONS} current={section(route)} footer={<><div className="grow" /><div className="version t-caption">Versão {versionLabel}</div></>} />
      <main className="app-main">
        <div className="app-main-inner">{screen}</div>
      </main>
      <TabBar items={DESTINATIONS} current={section(route)} onGo={(d) => (location.hash = d.href)} />
      {toastMsg && <div className="app-toast t-label" role="status">{toastMsg}</div>}
    </div>
  );
}

function Soon({ title, text }: { title: string; text: string }) {
  return (
    <>
      <div className="app-head">
        <h1 className="t-headline">{title}</h1>
      </div>
      <div className="app-empty" style={{ paddingTop: 0 }}>
        <p className="t-body-lg">{text}</p>
      </div>
    </>
  );
}
