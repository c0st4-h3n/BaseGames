// Modo guiado: um passo por tela. Personagem, esqueleto, mexer, falar, vídeo.
// Usa a mesma folha, o mesmo projeto e o mesmo motor do modo avançado; aqui só
// muda o que aparece. O que o app decide sozinho (juntas, boca, voltas do
// movimento) fica em editor/autopilot.ts.
import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { GUIDE_STEPS, deleteProject, listProjects, renameProject, touchProject, uniqueName, type Guide } from '../lib/projects';
import { go } from '../lib/router';
import { useBackHandler } from '../lib/back';
import { BRUSHES, PALETTE, type BrushId } from '../lib/brushes';
import { CHARACTERS, characterOf } from '../lib/characters';
import { TICKS, faceLayer, withNod, type FaceLayer } from '../lib/face';
import { find, findFace, findRig, insert, stageOf, targetOf, update, type LayerId, type RigLayer, type Tree } from '../lib/layers';
import { motionPose, motionsOf, type Motion } from '../lib/motion';
import { VIEW_TEMPLATE, poseAt, type JointId, type Rest, type View } from '../lib/rig';
import { colorHere, frameCount } from '../lib/timeline';
import { toScreen, toSheet, type Pt, type View as Camera } from '../lib/view';
import { RATE, loadTake } from '../lib/voice';
import { Cancelled, exportGif, exportMp4, fileName, hasSound, mp4Problem, saveToGallery } from '../lib/exporter';
import { shareFile } from '../lib/share';
import { fingerDraws, useInputPrefs, writeInput } from '../lib/input';
import { buildCast, buildFace, drawingLayers, findJoints, framing, guessMouth, inkBox, keyOf, moldPainter, setMotion, withoutMouth, type Bench } from '../editor/autopilot';
import { Surface, type FaceNowProps, type FillDone, type RigView, type StrokeDone, type SurfaceHandle, type ToolNow } from '../editor/Surface';
import { useDoc } from '../editor/useDoc';
import { useVoice } from '../editor/useVoice';
import { Button, ProgressBar, Segmented, Toggle } from '../ui/controls';
import { ColorSwatches } from '../ui/drawing';
import { MotionCard } from '../ui/animation';
import { RigFigure } from '../ui/rig';
import { Ask, BigRecorder, CharacterCards, GuidedScreen, Menu, NamedTool, StepBar } from '../ui/guided';

type Pen = 'lapis' | 'borracha' | 'balde';

/** Doze cores que resolvem um personagem: pele, cabelo e roupa. */
const COLORS = [
  PALETTE[0],
  PALETTE[2],
  { hex: '#6b4630', name: 'Marrom-escuro' },
  { hex: '#c98a62', name: 'Pele morena' },
  { hex: '#f0c3a0', name: 'Pele clara' },
  ...PALETTE.filter((c) => ['Vermelho', 'Amarelo', 'Verde', 'Azul-claro', 'Azul', 'Roxo', 'Rosa'].includes(c.name)),
];
const ORDER = ['acenar', 'parado', 'andar', 'pular', 'dancar', 'comemorar', 'triste', 'correr', 'sentar'];
const MOVES = ORDER.map((id) => motionsOf('bipede').find((m) => m.id === id)).filter((m): m is Motion => !!m);
const PEN_SIZE = { lapis: 9, borracha: 46 };
/** Pouco, e sem afinar as pontas: um olho pequeno ou um pingo não podem sumir. */
const SMOOTH = 12;
const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

type Film = { kind: 'idle' } | { kind: 'running'; done: number; total: number } | { kind: 'done'; name: string; bytes: Uint8Array; mime: string };

export function Guided({ id, toast }: { id: string; toast: (msg: string) => void }) {
  const surface = useRef<SurfaceHandle>(null);
  const [guide, setGuide] = useState<Guide>({ step: 0, reach: 0, mode: 'desenho' });
  const guideRef = useRef(guide);
  const [, setRev] = useState(0);
  const bump = () => setRev((n) => n + 1);
  const { doc, saving, save, scheduleSave } = useDoc(id, toast, surface, {
    onLoad: (project, tree) => {
      let g = project.guide ?? { step: 0, reach: 0, mode: 'desenho' };
      // No avançado a pessoa pode ter apagado o esqueleto.
      if (g.step > 0 && !findRig(tree)) g = { ...g, step: 0, reach: 0, drawn: undefined, face: undefined };
      guideRef.current = g;
      setGuide(g);
    },
  });
  const hist = doc?.history;
  const step = guide.step;
  const set = useCallback(
    (patch: Partial<Guide>) => {
      const g = { ...guideRef.current, ...patch };
      guideRef.current = g;
      setGuide(g);
      saving.current = saving.current.then(() => touchProject(id, { guide: g })).catch(() => toast('Não deu para guardar. Veja se o tablet tem espaço.'));
    },
    [id, saving, toast],
  );
  const quiet = useCallback(
    (t: Tree) => {
      if (!hist || t === hist.tree) return;
      hist.setTreeQuiet(t);
      bump();
      scheduleSave();
    },
    [hist, scheduleSave],
  );

  const fps = doc?.project.fps ?? 12;
  const W = doc?.project.width ?? 1920;
  const H = doc?.project.height ?? 1080;
  const tree = hist?.tree;
  const rig = tree ? findRig(tree) : null;
  const face = tree ? findFace(tree) : null;
  const bench: Bench | null = doc ? { engine: doc.engine, scene: doc.scene, hist: doc.history } : null;

  // --- desenhar -----------------------------------------------------------------
  const [pen, setPen] = useState<Pen>('lapis');
  const [color, setColor] = useState<string>(PALETTE[0].hex);
  const [palette, setPalette] = useState(false);
  const [mold, setMold] = useState(true);
  const [menu, setMenu] = useState(false);
  const selected = useMemo(() => (tree ? (drawingLayers(tree)[0]?.id ?? null) : null), [tree]);
  const penRef = useRef({ pen, color, step });
  penRef.current = { pen, color, step };
  const getTool = useCallback((eraser: boolean): ToolNow => {
    const t = penRef.current;
    if (t.step === 1) return { kind: 'rig', mode: 'juntas', pin: false, mirror: false };
    if (t.step !== 0) return { kind: 'view', say: '' };
    if (t.pen === 'balde' && !eraser) return { kind: 'bucket', color: t.color, settings: { tolerance: 20, gap: 10, expand: 3, sample: 'todas' } };
    const erase = eraser || t.pen === 'borracha';
    const bid: BrushId = erase ? 'borracha' : 'caneta';
    return { kind: 'brush', brush: { id: bid, color: t.color, erase, settings: { ...BRUSHES[bid].defaults, size: erase ? PEN_SIZE.borracha : PEN_SIZE.lapis, smoothing: SMOOTH, taper: false } } };
  }, []);
  // O balde pinta por baixo da linha; numa foto, pinta nela mesma.
  const prepare = useCallback(
    (kind: 'stroke' | 'fill'): Tree | void => {
      if (!hist || kind !== 'fill' || guideRef.current.mode === 'imagem') return;
      const t = targetOf(hist.tree, selected, true, 0, stageOf(hist.tree, fps, { look: null }));
      const n = t && find(hist.tree, t.track)?.node;
      if (!t?.cel || n?.type !== 'layer' || t.cel.color !== undefined) return;
      const cid = hist.newId();
      const next = n.color ? hist.tree : update(hist.tree, n.id, { color: { id: cid, visible: true } });
      hist.prepare(colorHere(next, n.id, t.cel.at, cid) ?? next);
      return withoutMouth(hist.tree);
    },
    [hist, selected, fps],
  );
  const onStroke = useCallback(
    (layer: LayerId, s: StrokeDone, record: number) => {
      hist?.commit(layer, { kind: 'stroke', seq: hist.nextSeq(), ...s }, record);
      setPalette(false);
      bump();
      scheduleSave();
    },
    [hist, scheduleSave],
  );
  const onFill = useCallback(
    (layer: LayerId, f: FillDone, record: number) => {
      if (!hist) return;
      hist.commit(layer, { kind: 'fill', seq: hist.nextSeq(), color: f.color, runs: f.runs }, record);
      if (f.border) {
        // Pintou o fundo: atrapalharia o esqueleto.
        hist.undo();
        toast('A cor escapou para o fundo. Feche a linha e toque dentro do desenho.');
      }
      setPalette(false);
      bump();
      scheduleSave();
    },
    [hist, scheduleSave, toast],
  );
  const undo = useCallback(() => {
    if (!hist || penRef.current.step !== 0 || !hist.undo()) return;
    bump();
    scheduleSave();
    surface.current?.invalidate();
  }, [hist, scheduleSave]);
  const redo = useCallback(() => {
    if (!hist || penRef.current.step !== 0 || !hist.redo()) return;
    bump();
    scheduleSave();
    surface.current?.invalidate();
  }, [hist, scheduleSave]);
  const input = useInputPrefs();
  const onPen = useCallback(() => !input.penSeen && writeInput({ penSeen: true }), [input.penSeen]);

  // --- o que o app faz sozinho ---------------------------------------------------
  const speech = (f: FaceLayer | null) => (f?.voice ? f.start / TICKS + f.voice.dur : 0);
  /** Acha as juntas (e a boca) no desenho de agora. */
  const findAll = (view?: View): boolean => {
    if (!bench) return false;
    const next = findJoints(bench, view);
    if (!next) return false;
    quiet(next);
    set({ drawn: keyOf(bench.hist), mouth: guessMouth(bench, findRig(next)!), face: undefined });
    return true;
  };
  /** Do esqueleto para o movimento: bocas no lugar e poses do tamanho dele. */
  const settle = () => {
    if (!bench) return;
    const g = guideRef.current;
    if (g.mode !== 'pronto') {
      const r = findRig(bench.hist.tree);
      const m = g.mouth ?? null;
      const key = `${g.drawn}|${m ? `${Math.round(m.x)},${Math.round(m.y)}` : ''}|${r?.view}`;
      if (r && key !== g.face) {
        buildFace(bench, r, m);
        set({ face: key });
      }
    }
    move(g.motion ?? MOVES[0].id);
  };
  const move = (mid: string, f = bench ? findFace(bench.hist.tree) : null) => {
    if (!bench) return;
    const m = MOVES.find((x) => x.id === mid) ?? MOVES[0];
    quiet(setMotion(bench.hist.tree, m, fps, speech(f)));
    if (guideRef.current.motion !== m.id) set({ motion: m.id });
  };
  /** Monta o personagem pronto escolhido, se ainda não é ele. */
  const cast = () => {
    const g = guideRef.current;
    const who = characterOf(g.who) ?? CHARACTERS[0];
    if (!bench || g.drawn === who.id) return;
    quiet(buildCast(bench, who, W, H));
    set({ who: who.id, drawn: who.id });
    saving.current = saving.current
      .then(async () => {
        const all = await listProjects();
        const me = all.find((p) => p.id === id);
        // Só troca o nome que o app deu.
        if (me && new RegExp(`^(Personagem|${CHARACTERS.map((c) => c.name).join('|')})( \\d+)?$`).test(me.name)) await renameProject(id, uniqueName(who.name, all.filter((p) => p !== me)));
      })
      .catch(() => undefined);
  };

  // --- andar pelos passos -----------------------------------------------------------
  const [busy, setBusy] = useState(false);
  const [frame, setFrame] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [joint, setJoint] = useState<JointId | null>(null);
  const [film, setFilm] = useState<Film>({ kind: 'idle' });
  const abort = useRef<AbortController | null>(null);

  const enter = (to: number) => {
    const g = guideRef.current;
    if (to >= 2 && g.step < 2) settle();
    // Voltando a desenhar, o desfazer vale para o desenho, sem as bocas.
    if (to === 0 && bench && g.mode !== 'pronto') bench.hist.focus(drawingLayers(bench.hist.tree).flatMap((n) => n.cels.flatMap((c) => (c.color === undefined ? [c.id] : [c.id, c.color]))));
    toast('');
    setPalette(false);
    setJoint(null);
    setFilm({ kind: 'idle' });
    setFrame(0);
    setPlaying(to >= 2 && !calm());
    set({ step: to, reach: Math.max(guideRef.current.reach, to) });
  };
  /** Sai do primeiro passo. false: ainda falta alguma coisa. */
  const passFirst = (to: number): boolean => {
    if (!bench) return false;
    const g = guideRef.current;
    if (g.mode === 'pronto') {
      const fresh = g.drawn !== (g.who ?? CHARACTERS[0].id);
      cast();
      if (fresh) set({ motion: guideRef.current.motion });
      enter(Math.max(2, to));
      return true;
    }
    const ink = inkBox(bench);
    if (!ink || ink.h < H * 0.12) return toast('Desenhe o personagem primeiro.'), false;
    if (findRig(bench.hist.tree) && g.drawn === keyOf(bench.hist)) return enter(to), true;
    if (!findAll()) return toast('Não achei o corpo. Desenhe de corpo inteiro e tente de novo.'), false;
    // Desenho novo: as bolinhas têm que ser conferidas de novo.
    set({ reach: 1 });
    enter(1);
    return true;
  };
  /** Passos com conta pesada: o botão responde antes de começar. */
  const later = (fn: () => void) => {
    if (busy) return;
    setBusy(true);
    setTimeout(() => {
      try {
        fn();
      } catch (e) {
        console.error(e);
        toast('Algo deu errado neste passo. Tente de novo.');
      } finally {
        setBusy(false);
      }
    }, 30);
  };
  const goStep = (to: number) => {
    const g = guideRef.current;
    if (to === g.step || film.kind === 'running') return;
    voice.cancel();
    if (to === 1 && g.mode === 'pronto') return toast('Este personagem já vem com esqueleto.');
    if (to > g.reach) return toast('Termine este passo para liberar o próximo.');
    later(() => (g.step === 0 ? void passFirst(to) : enter(to)));
  };
  const next = () => later(() => (guideRef.current.step === 0 ? void passFirst(1) : enter(Math.min(4, guideRef.current.step + 1))));

  // Uma imagem chega pronta: vai direto conferir as bolinhas.
  const started = useRef(false);
  useEffect(() => {
    if (!doc || started.current) return;
    started.current = true;
    const g = guideRef.current;
    if (g.mode === 'imagem' && !g.drawn) {
      setMold(false);
      later(() => void passFirst(1));
    } else {
      if (g.mode === 'imagem') setMold(false);
      if (g.step === 0) enter(0);
      else setPlaying(g.step >= 2 && !calm());
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [doc]);

  const home = async () => {
    abort.current?.abort();
    voice.cancel();
    setPlaying(false);
    await save();
    await saving.current;
    const g = guideRef.current;
    // Abriu e não fez nada: não deixa um projeto vazio na lista.
    if (bench && g.reach === 0 && (g.mode === 'pronto' ? !g.drawn : !inkBox(bench))) await deleteProject(id).catch(() => undefined);
    go({ name: 'projetos' }, true);
  };
  const back = () => {
    if (film.kind === 'running') return abort.current?.abort();
    if (palette) return setPalette(false);
    if (step === 0) return void home();
    goStep(guide.mode === 'pronto' && step === 2 ? 0 : step - 1);
  };
  useBackHandler(!menu, back);
  const advanced = () =>
    later(() => {
      if (guideRef.current.mode === 'pronto' && step === 0) cast();
      voice.cancel();
      setPlaying(false);
      void save().then(async () => {
        await saving.current;
        go({ name: 'editor', id }, true);
      });
    });

  // --- voz ------------------------------------------------------------------------
  const voice = useVoice({
    project: doc?.project ?? null,
    face,
    playing,
    persist: (patch) => {
      saving.current = saving.current.then(() => touchProject(id, patch)).catch(() => toast('Não deu para guardar a voz. Veja se o tablet tem espaço.'));
    },
    onVoice: (v, mouths) => {
      if (!hist) return;
      const old = findFace(hist.tree);
      const f: FaceLayer = { ...(old ?? faceLayer(hist.newId())), visible: true, voice: v, mouths };
      quiet(old ? update<FaceLayer>(hist.tree, old.id, f) : insert(hist.tree, f, null, hist.tree[0]?.type === 'ref' ? 1 : 0));
      move(guideRef.current.motion ?? MOVES[0].id, f);
      setFrame(0);
      setPlaying(true);
    },
    onMouths: () => undefined,
    onNote: toast,
  });
  const recording = voice.state.kind === 'recording';

  // --- tocar ------------------------------------------------------------------------
  const total = tree ? frameCount(tree, fps) : 1;
  const totalRef = useRef(total);
  totalRef.current = total;
  const frameRef = useRef(frame);
  frameRef.current = frame;
  const live = playing && step >= 2 && film.kind !== 'running';
  const player = face?.visible && !recording ? voice.player : null;
  const voiceStart = face?.start ?? 0;
  useEffect(() => {
    if (!live) return;
    const at = frameRef.current < total ? frameRef.current : 0;
    let raf = 0;
    if (player) {
      player.start({ frame: at, total, fps, start: voiceStart });
      const loop = () => {
        setFrame(player.frame());
        raf = requestAnimationFrame(loop);
      };
      raf = requestAnimationFrame(loop);
    } else {
      const t0 = performance.now() - (at * 1000) / fps;
      const loop = (now: number) => {
        setFrame(Math.max(0, Math.floor(((now - t0) * fps) / 1000)) % Math.max(1, total));
        raf = requestAnimationFrame(loop);
      };
      raf = requestAnimationFrame(loop);
    }
    return () => {
      cancelAnimationFrame(raf);
      player?.stop();
    };
  }, [live, player, total, fps, voiceStart, guide.motion]);
  // Saiu do app: para de tocar.
  useEffect(() => {
    const hide = () => document.visibilityState === 'hidden' && setPlaying(false);
    document.addEventListener('visibilitychange', hide);
    return () => document.removeEventListener('visibilitychange', hide);
  }, []);

  const acting = step >= 2;
  const poses = rig?.poses;
  const pose = useMemo(() => (acting && poses?.length ? withNod(poseAt(poses, frame), 'bipede', face, frame, fps) : null), [acting, poses, frame, face, fps]);
  const rigView = useMemo<RigView | null>(() => rig && { rig, pose, show: step === 1, keep: acting, moving: false, joint, doubts: false, turn: false, mesh: false }, [rig, pose, step, acting, joint]);
  const faceNow = useMemo<FaceNowProps>(() => (acting ? { fps } : { fps, look: null }), [acting, fps]);
  // Desenhando e conferindo as bolinhas, a boca que o app fez não aparece.
  const shownTree = useMemo(() => (tree && !acting && guide.mode !== 'pronto' ? withoutMouth(tree) : tree), [tree, acting, guide.mode]);

  // --- a folha ------------------------------------------------------------------------
  const camera = useRef<Camera | null>(null);
  const [zoomed, setZoomed] = useState(false);
  const [dot, setDot] = useState<Pt | null>(null);
  const stepRef = useRef(step);
  stepRef.current = step;
  const mouth = guide.mouth ?? null;
  const mouthRef = useRef(mouth);
  mouthRef.current = mouth;
  const placeDot = useCallback(() => setDot(stepRef.current === 1 && camera.current && mouthRef.current ? toScreen(camera.current, mouthRef.current) : null), []);
  useEffect(placeDot, [placeDot, step, mouth]);
  const onView = useCallback(
    (v: Camera, moved: boolean) => {
      camera.current = v;
      setZoomed(moved);
      placeDot();
    },
    [placeDot],
  );
  const tall = !!guide.tall;
  const upright = step === 4 && tall;
  const area = useMemo(() => (doc && rig && acting ? framing({ engine: doc.engine, scene: doc.scene, hist: doc.history }, rig, W, H, upright) : null), [doc, rig, acting, upright, W, H]);
  // A folha enche o palco na altura; num celular em pé aparece o miolo dela.
  const wide = useMemo(() => {
    const b = doc && step > 0 ? inkBox({ engine: doc.engine, scene: doc.scene, hist: doc.history }) : null;
    return b ? Math.min(W, 2 * Math.max(W / 2 - b.x, b.x + b.w - W / 2) + 80) : 2;
  }, [doc, step, W]);
  const view = useMemo(() => (step === 4 ? (area ?? { x: 0, y: 0, w: W, h: H }) : { x: (W - wide) / 2, y: area?.y ?? 0, w: wide, h: area?.h ?? H }), [step, area, wide, W, H]);
  const backdrop = useMemo(() => (step === 0 && mold && guide.mode === 'desenho' ? moldPainter(W, H) : null), [step, mold, guide.mode, W, H]);

  // --- vídeo --------------------------------------------------------------------------
  const make = async () => {
    if (!doc || film.kind === 'running') return;
    const ac = new AbortController();
    abort.current = ac;
    setPlaying(false);
    setFilm({ kind: 'running', done: 0, total });
    await save(false);
    try {
      const size = tall ? { width: 1080, height: 1920 } : { width: W, height: H };
      const blob = face?.voice ? doc.project.voices?.[face.voice.key] : undefined;
      const take = face?.visible && face.voice ? (voice.sound ?? (blob && (await loadTake(blob)))) : null;
      const gif = await mp4Problem(size.width, size.height, fps);
      const job = {
        ...size,
        ...(take && face ? { sound: { pcm: take.pcm, rate: RATE, at: face.start / TICKS } } : {}),
        frames: total,
        fps,
        scale: 1,
        signal: ac.signal,
        render: (f: number, ctx: CanvasRenderingContext2D, k: number) => surface.current?.renderFrame(f, ctx, area ? (k * size.width) / area.w : k, area ?? undefined),
        onProgress: (done: number) => setFilm((x) => (x.kind === 'running' ? { ...x, done } : x)),
      };
      const mute = !gif && !!take && !(await hasSound(RATE));
      const bytes = gif ? await exportGif(job) : await exportMp4(job);
      const mime = gif ? 'image/gif' : 'video/mp4';
      const name = fileName(doc.project.name, gif ? 'gif' : 'mp4');
      const saved = await saveToGallery(name, bytes, mime).catch(() => false);
      if (gif) toast('Este aparelho não faz MP4. Saiu um GIF, sem som.');
      else if (mute) toast('O vídeo saiu sem som: este aparelho não grava áudio em vídeo.');
      if (!saved) {
        toast('Não deu para salvar na galeria. Escolha onde guardar.');
        await shareFile(name, bytes, mime, 'Animação do Animô').catch(() => undefined);
      }
      setFilm({ kind: 'done', name, bytes, mime });
      setPlaying(!calm());
    } catch (e) {
      setFilm({ kind: 'idle' });
      setPlaying(!calm());
      if (!(e instanceof Cancelled)) toast('Não deu para fazer o vídeo. Tente de novo.');
    } finally {
      abort.current = null;
    }
  };
  useEffect(() => () => abort.current?.abort(), []);

  if (doc === null)
    return (
      <main className="app-main app-safe">
        <div className="app-empty">
          <h1 className="t-headline">Projeto não encontrado</h1>
          <p className="t-body-lg">Ele pode ter sido apagado.</p>
          <Button variant="primary" icon="back" onClick={() => go({ name: 'projetos' }, true)}>Ir para o início</Button>
        </div>
      </main>
    );
  if (!doc || !hist || !shownTree) return <GuidedScreen>{null}</GuidedScreen>;

  const ready = guide.mode === 'pronto';
  const cards = step === 0 && ready;
  const says = ((): [string, string?] => {
    if (cards) return ['Escolha um personagem', 'Ele já vem com esqueleto e bocas.'];
    if (step === 0) return guide.mode === 'imagem' ? ['Ajuste seu personagem', 'Apague o que sobrou do fundo. Se já está bom, continue.'] : ['Desenhe seu personagem', 'De corpo inteiro e de frente. Braços longe do corpo ajudam.'];
    if (step === 1) return ['As bolinhas estão no lugar certo?', mouth ? 'Se alguma caiu fora, arraste. A azul é a boca.' : 'Se alguma caiu fora, arraste.'];
    if (step === 2) return ['Como ele se mexe?', 'Toque em um movimento para ver.'];
    if (step === 3) return recording ? ['Fale agora', 'Toque no quadrado quando terminar.'] : face?.voice ? ['Ele já está falando', 'A boca acompanha a voz sozinha.'] : ['O que ele fala?', 'Toque no microfone e fale. A boca acompanha sozinha.'];
    if (film.kind === 'running') return ['Fazendo o vídeo…', 'Não feche o app. Leva poucos segundos.'];
    return film.kind === 'done' ? ['Vídeo salvo', 'Ele está na galeria, na pasta Animô.'] : ['Ficou bom?', 'Se quiser mudar algo, toque no passo lá em cima ou volte.'];
  })();
  const onward = (label = 'Continuar') => (
    <Button variant="primary" large disabled={busy || recording || voice.state.kind === 'syncing'} onClick={next}>
      {label}
    </Button>
  );

  return (
    <GuidedScreen>
      <header className="am-bar">
        <Button variant="plain" icon="back" iconOnly label="Voltar" onClick={back} />
        <StepBar steps={GUIDE_STEPS} now={step} reach={guide.reach} onGo={goStep} />
        <Button variant="plain" icon="more" iconOnly label="Mais opções" aria-haspopup="menu" onClick={() => setMenu(true)} />
      </header>
      <Ask title={says[0]} text={says[1]} />
      <div className={`app-board${cards ? ' is-cast' : ''}${step === 4 ? (tall ? ' is-tall' : ' is-fit') : ''}${acting ? ' is-still' : ''}`}>
        <div className="am-board">
          {cards ? (
            <CharacterCards list={CHARACTERS} value={guide.who ?? CHARACTERS[0].id} onPick={(who) => set({ who })} />
          ) : (
            <Surface
              ref={surface}
              engine={doc.engine}
              scene={doc.scene}
              tree={shownTree}
              frame={acting ? frame : 0}
              onion={null}
              selected={selected}
              refImage={null}
              getTool={getTool}
              prepare={prepare}
              fingerDraws={fingerDraws(input)}
              onPen={onPen}
              onStroke={onStroke}
              onFill={onFill}
              onBlocked={(m) => m && toast(m)}
              onUndo={undo}
              onRedo={redo}
              onView={onView}
              latency={false}
              rigView={rigView}
              faceNow={faceNow}
              home={view}
              backdrop={backdrop}
              onJoint={setJoint}
              onRest={(rest: Rest) => rig && quiet(update<RigLayer>(hist.tree, rig.id, { rest, doubts: [] }))}
            />
          )}
          {step === 0 && guide.mode === 'desenho' && <Toggle floating checked={mold} onChange={setMold}>Molde</Toggle>}
          {step === 1 && dot && mouth && <MouthDot at={dot} onMove={(d) => camera.current && set({ mouth: toSheet(camera.current, d) })} />}
          {zoomed && !acting && !cards && (
            <span className="app-fit"><Button icon="fullscreen" onClick={() => surface.current?.fit()}>Ver tudo</Button></span>
          )}
          {acting && film.kind !== 'running' && !recording && (
            <span className="app-play"><Button icon={playing ? 'pause' : 'play'} iconOnly label={playing ? 'Pausar' : 'Tocar'} onClick={() => setPlaying((p) => !p)} /></span>
          )}
          {palette && (
            <div className="am-popover app-colors" role="dialog" aria-label="Cor">
              <ColorSwatches
                colors={COLORS}
                color={color}
                onColor={(c) => {
                  setColor(c);
                  if (pen === 'borracha') setPen('lapis');
                }}
              />
            </div>
          )}
        </div>
      </div>

      <footer className="am-foot">
        {cards && <><div className="left" />{onward()}</>}
        {step === 0 && !cards && (
          <>
            <div className="left am-tools" role="toolbar" aria-label="Ferramentas">
              <NamedTool icon="pencil" name="Lápis" active={pen === 'lapis'} onClick={() => setPen('lapis')} />
              <NamedTool icon="eraser" name="Apagar" active={pen === 'borracha'} onClick={() => setPen('borracha')} />
              <NamedTool icon="bucket" name="Pintar" active={pen === 'balde'} onClick={() => setPen('balde')} />
              <NamedTool color={color} name="Cor" onClick={() => setPalette((p) => !p)} />
              <NamedTool icon="undo" name="Desfazer" disabled={!hist.canUndo} onClick={undo} />
            </div>
            {onward()}
          </>
        )}
        {step === 1 && (
          <>
            <div className="left app-joints">
              <Button disabled={busy} onClick={() => later(() => findAll(rig?.view) && toast('Bolinhas recolocadas.'))}>Achar de novo</Button>
              <Segmented
                label="Como ele foi desenhado"
                value={rig?.view ?? 'frente'}
                onChange={(v) => later(() => void findAll(v))}
                options={[
                  { value: 'frente', label: 'De frente' },
                  { value: 'lado', label: 'De lado' },
                  { value: 'costas', label: 'De costas' },
                ]}
              />
            </div>
            {onward('Está certo')}
          </>
        )}
        {step === 2 && <><MotionStrip rig={rig} value={guide.motion ?? MOVES[0].id} onPick={(m) => (move(m), setFrame(0), setPlaying(true))} />{onward()}</>}
        {step === 3 && (
          <>
            <BigRecorder
              state={voice.state}
              problem={voice.problem}
              onRecord={() => (setPlaying(false), void voice.record())}
              onStop={() => void voice.stop()}
              onImport={() => (setPlaying(false), void voice.importFile())}
            />
            {voice.state.kind === 'ready' ? onward() : voice.state.kind === 'empty' && <Button variant="ghost" large disabled={busy} onClick={next}>Seguir sem voz</Button>}
          </>
        )}
        {step === 4 && film.kind === 'running' && (
          <>
            <div className="left"><ProgressBar label={`Fazendo o vídeo… ${Math.round((100 * film.done) / film.total)}%`} done={film.done} total={film.total} /></div>
            <Button large onClick={() => abort.current?.abort()}>Cancelar</Button>
          </>
        )}
        {step === 4 && film.kind === 'idle' && (
          <>
            <div className="left">
              <Segmented
                label="Formato do vídeo"
                value={tall ? 'pe' : 'deitado'}
                onChange={(v) => set({ tall: v === 'pe' })}
                options={[
                  { value: 'deitado', label: 'Deitado' },
                  { value: 'pe', label: 'Em pé' },
                ]}
              />
            </div>
            <Button variant="primary" icon="save" large onClick={() => void make()}>Salvar na galeria</Button>
          </>
        )}
        {step === 4 && film.kind === 'done' && (
          <>
            <div className="left"><Button variant="ghost" icon="share" onClick={() => void shareFile(film.name, film.bytes, film.mime, 'Animação do Animô').catch(() => undefined)}>Compartilhar</Button></div>
            <Button large onClick={() => void home()}>Fazer outro</Button>
          </>
        )}
      </footer>
      {menu && (
        <Menu
          label="Mais opções"
          onClose={() => setMenu(false)}
          items={[
            { icon: 'sliders', label: 'Modo avançado', hint: 'Camadas, quadro a quadro e linha do tempo', disabled: busy || film.kind === 'running', onPick: advanced },
            { icon: 'home', label: 'Ir para o início', onPick: () => void home() },
          ]}
        />
      )}
    </GuidedScreen>
  );
}

/** A bolinha azul da boca, por cima da folha. `at` em px do palco. */
function MouthDot({ at, onMove }: { at: Pt; onMove: (p: Pt) => void }) {
  const [drag, setDrag] = useState<{ id: number; dx: number; dy: number; p: Pt } | null>(null);
  const p = drag?.p ?? at;
  return (
    <button
      type="button"
      className="app-mouth-dot"
      aria-label="Boca: arraste para o lugar certo"
      style={{ transform: `translate(${p.x}px, ${p.y}px)` }}
      onPointerDown={(e) => {
        e.currentTarget.setPointerCapture(e.pointerId);
        setDrag({ id: e.pointerId, dx: at.x - e.clientX, dy: at.y - e.clientY, p: at });
      }}
      onPointerMove={(e) => drag?.id === e.pointerId && setDrag({ ...drag, p: { x: e.clientX + drag.dx, y: e.clientY + drag.dy } })}
      onPointerUp={() => {
        if (drag) onMove(drag.p);
        setDrag(null);
      }}
      onPointerCancel={() => setDrag(null)}
      onKeyDown={(e) => {
        const d = { ArrowLeft: [-3, 0], ArrowRight: [3, 0], ArrowUp: [0, -3], ArrowDown: [0, 3] }[e.key];
        if (!d) return;
        e.preventDefault();
        onMove({ x: at.x + d[0], y: at.y + d[1] });
      }}
    >
      <i />
      {drag && <span className="t-label-sm">Boca</span>}
    </button>
  );
}

function MotionStrip({ rig, value, onPick }: { rig: RigLayer | null; value: string; onPick: (id: string) => void }) {
  const view = rig?.view ?? 'frente';
  const box = useRef<HTMLDivElement>(null);
  const cards = useMemo(() => {
    const t = { kind: 'bipede' as const, view, face: 1 as const, rest: VIEW_TEMPLATE.bipede[view] };
    return MOVES.map((m) => ({ m, figure: <RigFigure kind="bipede" view={view} pose={motionPose(t, m)} /> }));
  }, [view]);
  useEffect(() => {
    const el = box.current?.querySelector<HTMLElement>('.is-selected');
    if (el && box.current) box.current.scrollLeft = el.offsetLeft - box.current.offsetLeft - box.current.clientWidth / 2 + el.clientWidth / 2;
  }, []);
  return (
    <div className="am-motions is-strip" role="group" aria-label="Movimentos" ref={box}>
      {cards.map(({ m, figure }) => (
        <MotionCard key={m.id} name={m.name} figure={figure} selected={m.id === value} onSelect={() => onPick(m.id)} />
      ))}
    </div>
  );
}
