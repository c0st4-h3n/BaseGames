// Tela inicial: três jeitos de começar e os projetos de antes.
import { useCallback, useEffect, useState, type ReactNode } from 'react';
import {
  FORMATS,
  GUIDE_STEPS,
  NAME_MAX,
  cleanName,
  createProject,
  deleteProject,
  editedLabel,
  listProjects,
  renameProject,
  suggestName,
  uniqueName,
  type FormatId,
  type Fps,
  type Project,
} from '../lib/projects';
import { go } from '../lib/router';
import { exportProject, importAnimo } from '../lib/animo-file';
import { pickFile, shareFile } from '../lib/share';
import { useBackHandler } from '../lib/back';
import { CHARACTERS, characterOf } from '../lib/characters';
import { defaultTree } from '../lib/layers';
import { saveOps } from '../lib/ops';
import { placePhoto } from '../editor/photo';
import { Button, Segmented, TextField } from '../ui/controls';
import { CastFigure, GuidedScreen, Menu, StartCard } from '../ui/guided';
import { Dialog, ProjectCard } from '../ui/navigation';

type Modal =
  | { kind: 'new' }
  | { kind: 'menu' }
  | { kind: 'options'; project: Project }
  | { kind: 'rename'; project: Project }
  | { kind: 'delete'; project: Project }
  | null;

const where = (p: Project) => (p.guide ? `Passo ${p.guide.step + 1} de ${GUIDE_STEPS.length}` : 'Modo avançado');

export function Home({ toast }: { toast: (msg: string) => void }) {
  const [projects, setProjects] = useState<Project[] | null>(null);
  const [failed, setFailed] = useState(false);
  const [modal, setModal] = useState<Modal>(null);
  const [busy, setBusy] = useState(false);
  const close = useCallback(() => setModal(null), []);
  useBackHandler(modal !== null && modal.kind !== 'menu' && modal.kind !== 'options', close);

  const reload = useCallback(() => {
    listProjects().then(setProjects, () => setFailed(true));
  }, []);
  useEffect(reload, [reload]);

  const begin = async (mode: 'desenho' | 'pronto') => {
    if (busy || !projects) return;
    setBusy(true);
    try {
      const p = await createProject({ name: uniqueName('Personagem', projects), format: 'paisagem', fps: 12 }, Date.now(), { guide: { step: 0, reach: 0, mode } });
      go({ name: 'guiado', id: p.id });
    } catch {
      setBusy(false);
      toast('Não deu para começar. Veja se o tablet tem espaço livre.');
    }
  };
  const bring = async () => {
    if (busy || !projects) return;
    const file = await pickFile('image/*');
    if (!file) return;
    setBusy(true);
    try {
      const { width, height } = FORMATS.paisagem;
      const got = await placePhoto(file, width, height);
      if (typeof got === 'string') return toast(got);
      const layers = defaultTree();
      const p = await createProject({ name: uniqueName('Personagem', projects), format: 'paisagem', fps: 12 }, Date.now(), { layers, strokes: 1, guide: { step: 0, reach: 0, mode: 'imagem' } });
      await saveOps(p.id, [{ layer: layers[0].id, from: 0, ops: [{ kind: 'put', seq: 0, ...got }] }]);
      go({ name: 'guiado', id: p.id });
    } catch {
      toast('Não deu para abrir essa imagem. Tente outra.');
    } finally {
      setBusy(false);
    }
  };

  const openFile = async () => {
    const file = await pickFile('.animo,application/zip,application/octet-stream');
    if (!file) return;
    setBusy(true);
    try {
      const p = await importAnimo(new Uint8Array(await file.arrayBuffer()));
      toast(`“${p.name}” entrou nos seus projetos.`);
      reload();
    } catch (e) {
      toast(e instanceof Error ? e.message : 'Não deu para abrir esse arquivo.');
    } finally {
      setBusy(false);
    }
  };
  const exportFile = async (p: Project) => {
    setBusy(true);
    try {
      const f = await exportProject(p.id);
      await shareFile(f.name, f.bytes, 'application/zip', `Projeto ${p.name}`);
    } catch (e) {
      // Fechar o "Compartilhar" sem escolher nada não é erro.
      if (!(e instanceof Error && /cancel/i.test(e.message))) toast('Não deu para guardar o arquivo. Tente de novo.');
    } finally {
      setBusy(false);
    }
  };

  // Miniaturas: uma URL por Blob, liberada quando a lista muda.
  const [thumbs, setThumbs] = useState<Map<string, string>>(new Map());
  useEffect(() => {
    const m = new Map<string, string>();
    for (const p of projects ?? []) if (p.thumb instanceof Blob) m.set(p.id, URL.createObjectURL(p.thumb));
    setThumbs(m);
    return () => m.forEach((u) => URL.revokeObjectURL(u));
  }, [projects]);

  if (failed) {
    return (
      <main className="app-main app-safe">
        <div className="app-empty">
          <h1 className="t-headline">Não deu para abrir seus projetos</h1>
          <p className="t-body-lg">O armazenamento do app não respondeu. Feche o Animô e abra de novo. Se continuar, me mande um print desta tela.</p>
        </div>
      </main>
    );
  }

  return (
    <GuidedScreen>
      <header className="am-bar">
        <div className="brand">Animô</div>
        <Button variant="plain" icon="more" iconOnly label="Mais opções" aria-haspopup="menu" onClick={() => setModal({ kind: 'menu' })} />
      </header>
      <main className="app-start">
        <div>
          <h1>Quem vai ser animado?</h1>
          <p>Em cinco passos, ele se mexe, fala e vira vídeo.</p>
          <div className="am-starts">
            <StartCard picture={<DrawPicture />} title="Desenhar agora" text="Com um molde clarinho para ajudar" disabled={busy} onClick={() => void begin('desenho')} />
            <StartCard picture={<PhotoPicture />} title="Trazer uma imagem" text="Foto do papel ou figura da galeria" disabled={busy} onClick={() => void bring()} />
            <StartCard picture={<CastPicture />} title="Usar um pronto" text="Não precisa saber desenhar" disabled={busy} onClick={() => void begin('pronto')} />
          </div>
          {!!projects?.length && (
            <>
              <h2>Continuar de onde parou</h2>
              <div className="am-recents">
                {projects.map((p) => (
                  <ProjectCard
                    key={p.id}
                    name={p.name}
                    meta={`${where(p)} · ${editedLabel(p.updatedAt)}`}
                    image={thumbs.get(p.id)}
                    onOpen={() => go({ name: p.guide ? 'guiado' : 'editor', id: p.id })}
                    onMore={() => setModal({ kind: 'options', project: p })}
                  />
                ))}
              </div>
            </>
          )}
        </div>
      </main>

      {modal?.kind === 'menu' && (
        <Menu
          label="Mais opções"
          onClose={close}
          items={[
            { icon: 'folder', label: 'Abrir arquivo .animo', disabled: busy, onPick: () => void openFile() },
            { icon: 'plus', label: 'Projeto em branco', hint: 'Abre direto no modo avançado', onPick: () => setModal({ kind: 'new' }) },
            null,
            { icon: 'settings', label: 'Ajustes', hint: 'Tema, caneta e versão do app', onPick: () => go({ name: 'ajustes' }) },
          ]}
        />
      )}
      {modal?.kind === 'options' && (
        <Menu
          label={modal.project.name}
          onClose={close}
          items={[
            { icon: 'pencil', label: 'Renomear', onPick: () => setModal({ kind: 'rename', project: modal.project }) },
            { icon: 'save', label: 'Guardar arquivo', hint: 'Uma cópia .animo, para abrir em outro aparelho', disabled: busy, onPick: () => void exportFile(modal.project) },
            null,
            { icon: 'trash', label: 'Apagar', danger: true, onPick: () => setModal({ kind: 'delete', project: modal.project }) },
          ]}
        />
      )}
      {modal?.kind === 'new' && (
        <NewProjectDialog
          suggested={suggestName(projects ?? [])}
          onClose={close}
          onCreate={async (name, format, fps) => {
            const p = await createProject({ name, format, fps });
            close();
            go({ name: 'editor', id: p.id });
          }}
        />
      )}
      {modal?.kind === 'rename' && (
        <RenameDialog
          project={modal.project}
          onClose={close}
          onSave={async (name) => {
            await renameProject(modal.project.id, name);
            close();
            reload();
          }}
        />
      )}
      {modal?.kind === 'delete' && (
        <Dialog
          title={`Apagar “${modal.project.name}”?`}
          onClose={close}
          dismissable={false}
          actions={
            <>
              <Button onClick={close}>Cancelar</Button>
              <Button
                variant="danger"
                icon="trash"
                onClick={async () => {
                  await deleteProject(modal.project.id);
                  close();
                  reload();
                  toast('Projeto apagado');
                }}
              >
                Apagar projeto
              </Button>
            </>
          }
        >
          <p>O projeto some deste aparelho. Não dá para desfazer.</p>
        </Dialog>
      )}
    </GuidedScreen>
  );
}

// --- figuras dos três começos (desenho, não interface: cores próprias) -------------------

const picture = (viewBox: string, children: ReactNode) => (
  <svg viewBox={viewBox} aria-hidden="true">
    {children}
  </svg>
);
const DrawPicture = () =>
  picture(
    '-150 -205 300 330',
    <>
      <g fill="none" stroke="currentColor" strokeLinecap="round" strokeLinejoin="round">
        <path opacity="0.16" strokeWidth="6" d="M0 -98V-4M-63 -40L-32 -76H32L63 -40L78 -2M-23 106L-20 54L0 -4L20 54L23 106" />
        <circle cx="0" cy="-134" r="36" strokeWidth="7" />
        <path strokeWidth="7" d="M0 -92V-4M0 -80L-40 -44L-66 -20M-14 -136h.1M14 -136h.1M-12 -120Q0 -110 12 -120" />
      </g>
      <g transform="translate(-62 -18) rotate(8)" fill={CHARACTERS[2].hair} stroke="currentColor" strokeWidth="3" strokeLinejoin="round">
        <path d="M0 0L-26 10L-82 66L-66 82L-10 26Z" />
        <path d="M0 0L-26 10L-10 26Z" fill={CHARACTERS[1].skin} />
      </g>
    </>,
  );
const PhotoPicture = () =>
  picture(
    '-190 -205 380 330',
    <>
      <g transform="rotate(-5 0 -40)">
        <rect className="app-photo" x="-112" y="-190" width="224" height="300" rx="8" />
        <g transform="translate(0 -14) scale(.82)">
          <CastFigure who={characterOf('teo')!} pose={{ E: [40, 30], D: [40, 30] }} />
        </g>
      </g>
      <path className="app-corners" d="M-140 -160v-34h34M140 -160v-34h-34M-140 80v34h34M140 80v34h-34" />
    </>,
  );
const CastPicture = () =>
  picture(
    '-270 -205 540 330',
    <>
      <g transform="translate(-155 14) scale(.86)"><CastFigure who={characterOf('bip')!} pose={{ D: [128, 175] }} /></g>
      <g transform="translate(155 14) scale(.86)"><CastFigure who={characterOf('gomo')!} pose={{ E: [140, 165], D: [140, 165] }} /></g>
      <CastFigure who={characterOf('nina')!} pose={{ E: [128, 175] }} talking="A" />
    </>,
  );

function nameError(raw: string): string | null {
  return cleanName(raw) ? null : 'Escreva um nome com pelo menos 1 letra ou número.';
}

function NewProjectDialog({ suggested, onClose, onCreate }: { suggested: string; onClose: () => void; onCreate: (name: string, f: FormatId, fps: Fps) => Promise<void> }) {
  const [name, setName] = useState(suggested);
  const [format, setFormat] = useState<FormatId>('paisagem');
  const [fps, setFps] = useState<Fps>(12);
  const [touched, setTouched] = useState(false);
  const [busy, setBusy] = useState(false);
  const error = touched ? nameError(name) : null;
  const submit = async () => {
    setTouched(true);
    if (nameError(name) || busy) return;
    setBusy(true);
    try {
      await onCreate(name, format, fps);
    } finally {
      setBusy(false);
    }
  };
  return (
    <Dialog
      title="Novo projeto"
      onClose={onClose}
      actions={
        <>
          <Button onClick={onClose}>Cancelar</Button>
          <Button variant="primary" onClick={submit} disabled={busy}>Criar projeto</Button>
        </>
      }
    >
      <form className="am-stack" style={{ gap: 'var(--space-4)' }} onSubmit={(e) => { e.preventDefault(); submit(); }}>
        <TextField
          label="Nome do projeto"
          value={name}
          maxLength={NAME_MAX}
          onChange={(e) => setName(e.target.value)}
          onBlur={() => setTouched(true)}
          error={error}
          hint="Dá para trocar depois."
          enterKeyHint="done"
          autoComplete="off"
        />
        <div className="am-field">
          <span className="label" id="fmt">Formato da folha</span>
          <Segmented
            label="Formato da folha"
            tall
            value={format}
            onChange={setFormat}
            options={(Object.keys(FORMATS) as FormatId[]).map((id) => ({ value: id, label: FORMATS[id].label, detail: `${FORMATS[id].width}×${FORMATS[id].height}` }))}
          />
        </div>
        <div className="am-field">
          <span className="label">Quadros por segundo</span>
          <Segmented
            label="Quadros por segundo"
            value={fps}
            onChange={setFps}
            options={[
              { value: 12, label: '12 fps' },
              { value: 24, label: '24 fps' },
            ]}
          />
          <span className="hint">12 é o jeito clássico de desenho animado: metade dos desenhos, movimento ainda suave.</span>
        </div>
      </form>
    </Dialog>
  );
}

function RenameDialog({ project, onClose, onSave }: { project: Project; onClose: () => void; onSave: (name: string) => Promise<void> }) {
  const [name, setName] = useState(project.name);
  const [touched, setTouched] = useState(false);
  const error = touched ? nameError(name) : null;
  const submit = () => {
    setTouched(true);
    if (!nameError(name)) onSave(name);
  };
  return (
    <Dialog
      title="Renomear projeto"
      onClose={onClose}
      actions={
        <>
          <Button onClick={onClose}>Cancelar</Button>
          <Button variant="primary" onClick={submit}>Salvar nome</Button>
        </>
      }
    >
      <form onSubmit={(e) => { e.preventDefault(); submit(); }}>
        <TextField label="Nome do projeto" value={name} maxLength={NAME_MAX} onChange={(e) => setName(e.target.value)} onBlur={() => setTouched(true)} error={error} autoComplete="off" enterKeyHint="done" />
      </form>
    </Dialog>
  );
}
