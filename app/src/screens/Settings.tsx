import { useEffect, useState } from 'react';
import { Capacitor } from '@capacitor/core';
import type { ThemeChoice } from '../lib/theme';
import { href } from '../lib/router';
import { loadEngine } from '../lib/engine';
import { APP_BUILD, APP_COMMIT, APP_VERSION } from '../lib/version';
import { Segmented, Toggle } from '../ui/controls';
import { useInputPrefs, writeInput } from '../lib/input';
import { Icon } from '../ui/icons';

function webviewVersion(): string {
  const m = /Chrome\/([\d.]+)/.exec(navigator.userAgent);
  return m ? `Chrome ${m[1]}` : navigator.userAgent.slice(0, 60);
}

export function Settings({ theme, setTheme }: { theme: ThemeChoice; setTheme: (t: ThemeChoice) => void }) {
  const [engine, setEngine] = useState('carregando…');
  const [persisted, setPersisted] = useState<boolean | null>(null);
  const input = useInputPrefs();
  const [screen, setScreen] = useState(() => `${screen_()}`);

  useEffect(() => {
    loadEngine().then((e) => setEngine(`${e.version} (WebAssembly)`), (err) => setEngine(`não carregou: ${String(err).slice(0, 80)}`));
    navigator.storage?.persisted?.().then(setPersisted, () => setPersisted(null));
    const on = () => setScreen(screen_());
    addEventListener('resize', on);
    return () => removeEventListener('resize', on);
  }, []);

  return (
    <>
      <section className="app-card" aria-labelledby="s-tema">
        <h2 className="t-title" id="s-tema">Aparência</h2>
        <div className="row">
          <span className="t-body">Tema</span>
          <Segmented
            label="Tema"
            value={theme}
            onChange={setTheme}
            options={[
              { value: 'sistema', label: 'Sistema' },
              { value: 'claro', label: 'Claro' },
              { value: 'escuro', label: 'Escuro' },
            ]}
          />
        </div>
        <p className="t-body-sm app-muted">A folha de desenho é sempre branca, em qualquer tema: a cor que você vê é a cor final.</p>
      </section>

      <section className="app-card" aria-labelledby="s-caneta">
        <h2 className="t-title" id="s-caneta">Caneta e dedo</h2>
        <div className="row">
          <span className="t-body">O dedo desenha</span>
          <Segmented
            label="O dedo desenha"
            value={input.finger}
            onChange={(finger) => writeInput({ finger })}
            options={[
              { value: 'auto', label: 'Até achar a caneta' },
              { value: 'sempre', label: 'Sempre' },
              { value: 'nunca', label: 'Nunca' },
            ]}
          />
        </div>
        <p className="t-body-sm app-muted">
          {input.finger === 'auto'
            ? input.penSeen
              ? 'A S Pen já foi encontrada neste tablet, então o dedo só move a folha.'
              : 'Ainda sem S Pen: o dedo desenha. Quando a caneta tocar a tela, o dedo passa a só mover a folha.'
            : input.finger === 'sempre'
              ? 'O dedo desenha mesmo com a S Pen. Dois dedos continuam movendo a folha.'
              : 'O dedo só move a folha. Só a caneta desenha.'}
        </p>
        <Toggle checked={input.latency} onChange={(latency) => writeInput({ latency })}>
          Medidor de atraso no editor
        </Toggle>
        <p className="t-body-sm app-muted">Mostra, num canto da folha, quanto tempo o traço leva da caneta até a tela. Serve para os testes.</p>
      </section>

      <section className="app-card" aria-labelledby="s-gestos">
        <h2 className="t-title" id="s-gestos">Gestos na folha</h2>
        <dl className="app-dl t-body">
          <dt>Dois dedos</dt>
          <dd>movem, giram e dão zoom</dd>
          <dt>Toque com dois dedos</dt>
          <dd>desfaz</dd>
          <dt>Toque com três dedos</dt>
          <dd>refaz</dd>
          <dt>Botão da S Pen</dt>
          <dd>apaga enquanto aperta</dd>
          <dt>Balde</dt>
          <dd>segure para ver a área, solte para pintar</dd>
        </dl>
      </section>

      <section className="app-card" aria-labelledby="s-teste">
        <h2 className="t-title" id="s-teste">Para testar</h2>
        <a className="app-link-row" href={href({ name: 'caneta' })}>
          <span>
            <span className="t-label">Testar a S Pen</span>
            <br />
            <span className="t-body-sm app-muted">Mostra pressão, inclinação e quantos pontos por segundo chegam no app.</span>
          </span>
          <Icon.pen />
        </a>
        <a className="app-link-row" href={href({ name: 'catalogo' })}>
          <span>
            <span className="t-label">Catálogo do design system</span>
            <br />
            <span className="t-body-sm app-muted">Todos os componentes, no tema claro e no escuro, lado a lado.</span>
          </span>
          <Icon.folder />
        </a>
      </section>

      <section className="app-card" aria-labelledby="s-sobre">
        <h2 className="t-title" id="s-sobre">Sobre este aparelho</h2>
        <dl className="app-dl t-body">
          <dt>Versão do app</dt>
          <dd>{APP_VERSION} · build {APP_BUILD} · {APP_COMMIT}</dd>
          <dt>Motor</dt>
          <dd>{engine}</dd>
          <dt>Rodando como</dt>
          <dd>{Capacitor.isNativePlatform() ? 'APK Android' : 'navegador'}</dd>
          <dt>Navegador interno</dt>
          <dd>{webviewVersion()}</dd>
          <dt>Tela</dt>
          <dd>{screen}</dd>
          <dt>Projetos protegidos</dt>
          <dd>{persisted === null ? 'não informado' : persisted ? 'sim, o Android não apaga sozinho' : 'ainda não'}</dd>
        </dl>
        <p className="t-body-sm app-muted">Se algo der errado, mande um print desta parte junto com o comentário.</p>
      </section>
    </>
  );
}

function screen_(): string {
  const dpr = devicePixelRatio || 1;
  return `${Math.round(innerWidth * dpr)}×${Math.round(innerHeight * dpr)} px (${innerWidth}×${innerHeight} × ${dpr.toFixed(2)})`;
}
