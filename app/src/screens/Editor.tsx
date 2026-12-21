// Editor, versão 0.1: o esqueleto da tela (topo, trilho, palco, painel) e a
// tela cheia. As ferramentas chegam desligadas e acendem a partir da 0.2.
import { useCallback, useEffect, useState } from 'react';
import { getProject, type Project } from '../lib/projects';
import { go } from '../lib/router';
import { useBackHandler } from '../lib/back';
import { useFullscreen } from '../lib/fullscreen';
import { Button, ModeTabs, ToolRail, type Step, type Tool } from '../ui/controls';
import { GuideCard, LayerList, LayerRow } from '../ui/animation';

const SOON = 'chega na versão 0.2';
const TOOLS: Tool[] = [
  { id: 'lapis', icon: 'pencil', label: `Lápis (${SOON})`, disabled: true },
  { id: 'pincel', icon: 'brush', label: `Pincel (${SOON})`, disabled: true },
  { id: 'borracha', icon: 'eraser', label: `Borracha (${SOON})`, disabled: true },
  { id: 'balde', icon: 'bucket', label: 'Balde (chega na versão 0.3)', disabled: true },
  { id: 'laco', icon: 'lasso', label: 'Laço (chega na versão 0.5)', disabled: true },
  { id: 'mover', icon: 'move', label: 'Mover (chega na versão 0.3)', disabled: true },
  { id: 'esqueleto', icon: 'bone', label: 'Esqueleto (chega na versão 0.6)', disabled: true },
  { id: 'rosto', icon: 'face', label: 'Rosto (chega na versão 0.7)', disabled: true },
];

export function Editor({ id }: { id: string }) {
  const [project, setProject] = useState<Project | null | undefined>(undefined);
  const [step, setStep] = useState<Step>('Desenhar');
  const [full, setFull] = useFullscreen();
  const [triedFull, setTriedFull] = useState(() => localStorage.getItem('animo.guia.telaCheia') === '1');
  const enterFull = useCallback(() => {
    void setFull(true);
    localStorage.setItem('animo.guia.telaCheia', '1');
    setTriedFull(true);
  }, [setFull]);

  useEffect(() => {
    getProject(id).then((p) => setProject(p ?? null), () => setProject(null));
  }, [id]);

  // Sair do editor sempre devolve as barras do Android.
  useEffect(() => () => void setFull(false), [setFull]);
  const exitFull = useCallback(() => void setFull(false), [setFull]);
  useBackHandler(full, exitFull);

  if (project === undefined) return null;
  if (project === null) {
    return (
      <div className="app-main app-safe">
        <div className="app-empty">
          <h1 className="t-headline">Projeto não encontrado</h1>
          <p className="t-body-lg">Ele pode ter sido apagado.</p>
          <Button variant="primary" icon="back" onClick={() => go({ name: 'projetos' }, true)}>Voltar para Projetos</Button>
        </div>
      </div>
    );
  }

  const sheet = (
    <svg
      className="am-sheet"
      viewBox={`0 0 ${project.width} ${project.height}`}
      style={{ width: project.width >= project.height ? '100%' : 'auto', height: project.width >= project.height ? 'auto' : '100%' }}
      role="img"
      aria-label={`Folha em branco, ${project.width} por ${project.height}`}
    />
  );

  return (
    <div className={`app-editor ${full ? 'is-full' : 'app-safe'}`}>
      <header className="app-topbar">
        <div className="left">
          <Button variant="plain" icon="back" iconOnly label="Voltar para Projetos" onClick={() => history.back()} />
          <span className="t-title-sm title">{project.name}</span>
        </div>
        <ModeTabs value={step} onChange={setStep} available={['Desenhar']} />
        <div className="right">
          <Button variant="secondary" icon="fullscreen" iconOnly label="Tela cheia" onClick={enterFull} />
        </div>
      </header>
      <div className="app-body">
        <ToolRail tools={TOOLS} divideAfter={5} />
        <main className="app-stage" aria-label="Palco">
          {sheet}
          {full && (
            <Button className="app-exit-full" variant="plain" icon="fullscreenExit" iconOnly label="Sair da tela cheia" onClick={() => setFull(false)} />
          )}
        </main>
        <aside className="app-panel" aria-label="Painel">
          {!triedFull ? (
            <GuideCard
              step={1}
              of={2}
              title="Seu projeto está pronto"
              text={
                <>
                  Esta é a versão 0.1: a folha de {project.width}×{project.height} já está aqui, e o desenho com a S Pen chega na 0.2. Primeiro, teste a tela
                  cheia: as barras do Android somem e fica só a folha.
                </>
              }
              action={
                <Button variant="primary" icon="fullscreen" onClick={enterFull} style={{ width: '100%' }}>
                  Entrar em tela cheia
                </Button>
              }
            />
          ) : (
            <GuideCard
              step={2}
              of={2}
              title="Agora, a S Pen"
              text="Risque por 30 segundos no teste da caneta. Os números de lá mostram se a pressão e a velocidade chegam certinho no app, e calibram o traço da versão 0.2."
              action={
                <Button variant="primary" icon="pen" onClick={() => go({ name: 'caneta' })} style={{ width: '100%' }}>
                  Testar a S Pen
                </Button>
              }
            />
          )}
          <section className="am-stack">
            <h2 className="t-title-sm">Camadas</h2>
            <LayerList>
              <LayerRow name="Desenho" sub="Vazia · o traço cai aqui" selected />
            </LayerList>
            <p className="t-body-sm app-muted">Pastas, camada de cor e o personagem original a 40% chegam na versão 0.3.</p>
          </section>
        </aside>
      </div>
    </div>
  );
}
