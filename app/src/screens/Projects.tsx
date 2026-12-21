import { useCallback, useEffect, useState } from 'react';
import {
  FORMATS,
  NAME_MAX,
  cleanName,
  createProject,
  deleteProject,
  editedLabel,
  listProjects,
  renameProject,
  suggestName,
  type FormatId,
  type Fps,
  type Project,
} from '../lib/projects';
import { go } from '../lib/router';
import { exportProject, importAnimo } from '../lib/animo-file';
import { pickFile, shareFile } from '../lib/share';
import { useBackHandler } from '../lib/back';
import { Button, Segmented, TextField } from '../ui/controls';
import { Dialog, NewProjectCard, ProjectCard } from '../ui/navigation';

type Modal =
  | { kind: 'new' }
  | { kind: 'options'; project: Project }
  | { kind: 'rename'; project: Project }
  | { kind: 'delete'; project: Project }
  | null;

export function Projects({ toast }: { toast: (msg: string) => void }) {
  const [projects, setProjects] = useState<Project[] | null>(null);
  const [failed, setFailed] = useState(false);
  const [modal, setModal] = useState<Modal>(null);
  const close = useCallback(() => setModal(null), []);
  useBackHandler(modal !== null, close);

  const reload = useCallback(() => {
    listProjects().then(setProjects, () => setFailed(true));
  }, []);
  useEffect(reload, [reload]);

  const [busy, setBusy] = useState(false);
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
      if (!(e instanceof Error && /cancel/i.test(e.message))) toast('Não deu para exportar o projeto. Tente de novo.');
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
      <div className="app-empty">
        <h1 className="t-headline">Não deu para abrir seus projetos</h1>
        <p className="t-body-lg">O armazenamento do app não respondeu. Feche o Animô e abra de novo. Se continuar, me mande um print desta tela.</p>
      </div>
    );
  }
  if (!projects) return null;

  return (
    <>
      {projects.length === 0 ? (
        <div className="app-empty">
          <h1 className="t-display">Bora animar</h1>
          <p className="t-body-lg">Crie um projeto para começar. Ele fica salvo aqui no tablet, sem precisar de internet.</p>
          <Button variant="primary" icon="plus" large onClick={() => setModal({ kind: 'new' })}>
            Criar meu primeiro projeto
          </Button>
          <Button variant="ghost" icon="folder" disabled={busy} onClick={() => void openFile()}>
            Abrir arquivo .animo
          </Button>
        </div>
      ) : (
        <>
          <div className="app-head">
            <h1 className="t-headline">Projetos</h1>
            <div className="am-row">
              <Button variant="secondary" icon="folder" disabled={busy} onClick={() => void openFile()}>
                Abrir arquivo
              </Button>
              <Button variant="primary" icon="plus" onClick={() => setModal({ kind: 'new' })}>
                Novo projeto
              </Button>
            </div>
          </div>
          <div className="am-projects">
            {projects.map((p) => (
              <ProjectCard
                key={p.id}
                name={p.name}
                meta={`${p.width}×${p.height} · ${p.fps} fps · ${editedLabel(p.updatedAt)}`}
                aspect={p.width / p.height}
                onOpen={() => go({ name: 'editor', id: p.id })}
                onMore={() => setModal({ kind: 'options', project: p })}
                image={thumbs.get(p.id)}
              />
            ))}
            <NewProjectCard onClick={() => setModal({ kind: 'new' })} />
          </div>
        </>
      )}

      {modal?.kind === 'new' && (
        <NewProjectDialog
          suggested={suggestName(projects)}
          onClose={close}
          onCreate={async (name, format, fps) => {
            const p = await createProject({ name, format, fps });
            close();
            go({ name: 'editor', id: p.id });
          }}
        />
      )}
      {modal?.kind === 'options' && (
        <Dialog
          title={modal.project.name}
          onClose={close}
          actions={
            <>
              <Button onClick={() => setModal({ kind: 'rename', project: modal.project })}>Renomear</Button>
              <Button
                disabled={busy}
                onClick={() => {
                  const p = modal.project;
                  close();
                  void exportFile(p);
                }}
              >
                Exportar .animo
              </Button>
              <Button variant="danger" icon="trash" onClick={() => setModal({ kind: 'delete', project: modal.project })}>
                Apagar
              </Button>
            </>
          }
        >
          <p>
            {modal.project.width}×{modal.project.height} · {modal.project.fps} fps · criado {editedLabel(modal.project.createdAt)}
          </p>
          <p className="app-muted">Exportar gera um arquivo .animo com tudo (camadas, traços e o personagem original), para guardar uma cópia ou abrir em outro aparelho.</p>
        </Dialog>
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
          <p>O projeto e todos os quadros somem deste tablet. Não dá para desfazer.</p>
        </Dialog>
      )}
    </>
  );
}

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
