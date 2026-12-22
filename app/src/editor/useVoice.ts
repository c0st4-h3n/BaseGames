// A voz do personagem dentro do editor: gravar, importar, guardar no projeto e
// ajustar as bocas. O nó Rosto da árvore só guarda a chave da gravação; o som
// fica no registro do projeto (e entra no .animo).
import { useCallback, useEffect, useRef, useState } from 'react';
import type { Block, FaceLayer, Letter, Voice } from '../lib/face';
import type { Project, ProjectPatch } from '../lib/projects';
import { pickFile } from '../lib/share';
import { VoiceError, VoicePlayer, loadTake, openTake, startRecording, syncTake, voiceOf, wavBytes, type Recording, type Take } from '../lib/voice';
import type { RecorderState } from '../ui/face';

const say = (e: unknown) => (e instanceof VoiceError ? e.message : 'Não deu certo. Tente de novo.');

export function useVoice({
  project,
  face,
  playing,
  persist,
  onVoice,
  onMouths,
  onNote,
}: {
  project: Project | null;
  face: FaceLayer | null;
  playing: boolean;
  /** Grava no registro do projeto. */
  persist: (patch: ProjectPatch) => void;
  /** Voz nova, com as bocas já ajustadas. */
  onVoice: (v: Voice, mouths: Block<Letter>[]) => void;
  /** Só as bocas (o texto mudou). */
  onMouths: (text: string, mouths: Block<Letter>[]) => void;
  onNote: (msg: string) => void;
}) {
  const [recording, setRecording] = useState<Recording | null>(null);
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);
  const [take, setTake] = useState<{ key: string; take: Take } | null>(null);
  const [player, setPlayer] = useState<VoicePlayer | null>(null);
  const blobs = useRef<Record<string, Blob>>({});
  const alive = useRef(true);
  const now = useRef({ face, persist, onVoice, onMouths, onNote });
  now.current = { face, persist, onVoice, onMouths, onNote };
  const rec = useRef<Recording | null>(null);
  rec.current = recording;
  useEffect(() => {
    alive.current = true;
    return () => {
      alive.current = false;
      rec.current?.cancel();
    };
  }, []);

  useEffect(() => {
    blobs.current = { ...project?.voices };
  }, [project]);

  // A gravação do nó Rosto (também depois de desfazer): o som pronto para tocar.
  const key = face?.voice?.key;
  useEffect(() => {
    if (!project || key === undefined) return setTake(null);
    let on = true;
    const b = blobs.current[key] ?? project.voices?.[key];
    void (b ? loadTake(b) : Promise.resolve(null)).then((t) => {
      if (!on) return;
      setTake(t && { key, take: t });
      if (!t) setProblem('O som desta gravação não está no aparelho. Grave ou importe de novo.');
    });
    return () => {
      on = false;
    };
  }, [project, key]);
  const sound = take?.key === key ? take?.take : undefined;
  const pcm = sound?.pcm;
  useEffect(() => {
    if (!pcm) return setPlayer(null);
    const p = new VoicePlayer(pcm);
    setPlayer(p);
    return () => p.close();
  }, [pcm]);

  const use = useCallback(async (file: Blob, name: string) => {
    setBusy(true);
    setProblem(null);
    try {
      const t = await openTake(file);
      const start = now.current.face?.start ?? 0;
      const { mouths } = await syncTake(t, '', start);
      if (!alive.current) return;
      const k = `voz-${Date.now().toString(36)}`;
      blobs.current[k] = new Blob([wavBytes(t.pcm)], { type: 'audio/wav' });
      now.current.persist({ voices: { ...blobs.current } });
      now.current.onVoice(voiceOf(t, k, name), mouths);
    } catch (e) {
      if (alive.current) setProblem(say(e));
    } finally {
      if (alive.current) setBusy(false);
    }
  }, []);

  const record = useCallback(async () => {
    setProblem(null);
    try {
      const r = await startRecording();
      if (alive.current) setRecording(r);
      else r.cancel();
    } catch (e) {
      setProblem(say(e));
    }
  }, []);
  const stop = useCallback(async () => {
    const r = rec.current;
    if (!r) return;
    rec.current = null;
    setRecording(null);
    setBusy(true);
    await use(await r.stop(), 'Gravação');
  }, [use]);
  const cancel = useCallback(() => {
    rec.current?.cancel();
    setRecording(null);
  }, []);
  const importFile = useCallback(async () => {
    const f = await pickFile('audio/*,.ogg,.opus,.m4a');
    if (f) await use(f, f.name.replace(/\.[^.]+$/, '').slice(0, 40) || 'Áudio');
  }, [use]);

  /** Ajusta as bocas de novo, agora com o texto do que foi dito. */
  const resync = useCallback(
    async (text: string) => {
      const f = now.current.face;
      if (!sound || !f) return;
      setBusy(true);
      setProblem(null);
      try {
        const r = await syncTake(sound, text, f.start);
        if (!alive.current) return;
        now.current.onMouths(text.trim(), r.mouths);
        if (text.trim()) now.current.onNote(r.byText ? 'Bocas ajustadas pelo texto.' : 'O texto não combinou com o tamanho da fala. As bocas foram ajustadas só pelo som.');
      } catch (e) {
        if (alive.current) setProblem(say(e));
      } finally {
        if (alive.current) setBusy(false);
      }
    },
    [sound],
  );

  const v = face?.voice;
  const state: RecorderState = recording
    ? { kind: 'recording', level: recording.level, time: recording.time }
    : busy
      ? { kind: 'syncing' }
      : v
        ? { kind: 'ready', name: v.name, dur: v.dur, loud: v.loud, playing }
        : { kind: 'empty' };
  return { state, problem, sound, player, record, stop, cancel, importFile, resync, busy: busy || !!recording };
}
