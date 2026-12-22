// Põe os desenhos na pose do esqueleto. Uma parte que se mexe inteira (a mão)
// só ganha a matriz do osso dela; uma parte com mais de um osso (o braço
// inteiro) dobra pela malha, no motor. As malhas ficam guardadas até o desenho
// ou as juntas mudarem; as partes dobradas ficam guardadas enquanto a animação
// toca, para o segundo giro do loop sair de graça.
import { layerPixels, pixelsAt, type Engine, type Scene } from '../lib/engine';
import { celShown, engineIds, walk, type Cel, type DrawLayer, type LayerId, type RigLayer, type Stage, type Tree } from '../lib/layers';
import { ROOT, solve, type BoneId, type Pose, type Solved } from '../lib/rig';
import { addMask, addPixels, emptyMask, fillInside, type Mask } from '../lib/rigfit';
import { bindings } from '../lib/rigtree';
import { bend, buildSkin, sameMats, type Skin } from '../lib/skin';
import type { Posed } from './compose';

/** Blocos de 4 px: bastam para achar juntas e montar a malha. */
export const MASK_STEP = 4;
/** Enquanto se mexe, a dobra sai na metade do tamanho (4× menos pixels); parou, sai nítida. */
const DRAFT = 2;
/** Quanto guardar de partes já dobradas (pixels; × 4 bytes). */
const KEEP_PX = 16_000_000;

/** A mancha do que foi desenhado numa camada do motor. */
export function layerMask(engine: Engine, scene: Scene, id: LayerId): Mask | null {
  const W = scene.width();
  const H = scene.height();
  const px = scene.has_layer(id) ? layerPixels(engine, scene, id) : null;
  if (!px) return null;
  const m = emptyMask(W, H, MASK_STEP);
  addPixels(m, px, W, H);
  return m.on.includes(1) ? m : null;
}

/** A mancha de um desenho inteiro (linha e cor). */
export function celMask(engine: Engine, scene: Scene, c: Cel): Mask | null {
  const a = layerMask(engine, scene, c.id);
  const b = c.color === undefined ? null : layerMask(engine, scene, c.color);
  if (a && b) addMask(a, b);
  return a ?? b;
}

interface Bent {
  key: string;
  cv: HTMLCanvasElement | null;
  x: number;
  y: number;
  /** 1, ou DRAFT enquanto se mexe. */
  k: number;
  px: number;
}

export type Posing = (n: DrawLayer, id: LayerId) => Posed | null;

export class Poser {
  private masks = new Map<LayerId, Mask | null>();
  private skins = new Map<LayerId, { key: string; rest: RigLayer['rest']; skin: Skin | null }>();
  private bent = new Map<string, Bent>();
  private bentPx = 0;
  /** Enquanto arrasta: um canvas por camada, reaproveitado. */
  private live = new Map<LayerId, Bent>();
  private bound: { tree: Tree; map: Map<LayerId, BoneId[]> } | null = null;
  private solved: { rig: RigLayer; pose: Pose; s: Solved } | null = null;

  constructor(
    private engine: Engine,
    private scene: Scene,
  ) {}

  /** O desenho destas camadas mudou: esquece o que saiu dele. */
  forget(ids: Iterable<LayerId>): void {
    for (const id of ids) {
      this.masks.delete(id);
      this.bound = null;
      this.drop(id);
      for (const [cel, k] of this.skins) if (cel === id || k.key.startsWith(`${id}|`)) this.skins.delete(cel);
    }
  }

  /** Joga fora as partes dobradas desta camada. */
  private drop(id: LayerId): void {
    this.live.delete(id);
    for (const [k, b] of this.bent) {
      if (!k.startsWith(`${id}|`)) continue;
      this.bent.delete(k);
      this.bentPx -= b.px;
    }
  }

  private mask(id: LayerId): Mask | null {
    let m = this.masks.get(id);
    if (m === undefined) this.masks.set(id, (m = layerMask(this.engine, this.scene, id)));
    return m;
  }

  /** Camadas presas no esqueleto e os ossos delas. */
  bones(tree: Tree, rig: RigLayer): Map<LayerId, BoneId[]> {
    if (this.bound?.tree !== tree) {
      const drawn = (n: DrawLayer) => engineIds(n).some((id) => this.mask(id));
      this.bound = { tree, map: bindings(tree, rig, drawn) };
    }
    return this.bound.map;
  }

  private skin(rig: RigLayer, c: Cel, bones: BoneId[]): Skin | null {
    const key = `${c.color ?? ''}|${bones.join()}`;
    const old = this.skins.get(c.id);
    if (old && old.key === key && old.rest === rig.rest) return old.skin;
    this.drop(c.id);
    if (c.color !== undefined) this.drop(c.color);
    const a = this.mask(c.id);
    const b = c.color === undefined ? null : this.mask(c.color);
    let m = a ?? b;
    if (a && b) {
      m = { ...a, on: a.on.slice() };
      addMask(m, b);
    }
    const skin = m && buildSkin(fillInside(m), rig.kind, rig.rest, bones);
    this.skins.set(c.id, { key, rest: rig.rest, skin });
    return skin;
  }

  private solve(rig: RigLayer, pose: Pose): Solved {
    if (this.solved?.rig !== rig || this.solved.pose !== pose) this.solved = { rig, pose, s: solve(rig.kind, rig.rest, pose) };
    return this.solved.s;
  }

  /** Como a pose mexe cada camada no quadro `f`. `keep`: guarda as partes dobradas (tocando, exportando). `draft`: rascunho rápido. */
  posing(tree: Tree, rig: RigLayer, stage: Stage, f: number, pose: Pose, keep: boolean, draft = false): Posing {
    const map = this.bones(tree, rig);
    const { mats } = this.solve(rig, pose);
    return (n, id) => {
      const bones = map.get(n.id);
      if (!bones?.length) return null;
      const ms = bones.map((b) => mats[b] ?? mats[ROOT]);
      if (sameMats(ms)) return sameMats([ms[0], [1, 0, 0, 1, 0, 0]]) ? null : { m: ms[0] };
      const cel = celShown(n, f, stage);
      const skin = cel && this.skin(rig, cel, bones);
      if (!skin) return null;
      return this.bendLayer(id, skin, mats, ms.map((m) => m.map((v, i) => (i < 4 ? v.toFixed(3) : v.toFixed(1))).join()).join('/'), keep, draft && !keep ? DRAFT : 1);
    };
  }

  private bendLayer(id: LayerId, skin: Skin, mats: Solved['mats'], mkey: string, keep: boolean, k: number): Posed {
    const key = `${id}|${k}|${mkey}`;
    const seen = keep ? this.bent.get(key) : this.live.get(id);
    if (seen?.key === key) {
      if (keep) {
        this.bent.delete(key);
        this.bent.set(key, seen);
      }
      return seen;
    }
    const to = bend(skin, mats);
    if (k > 1) for (let i = 0; i < to.length; i++) to[i] /= k;
    const r = this.scene.warp_layer(id, skin.xy, to, skin.tris);
    const [x = 0, y = 0, w = 0, h = 0] = r;
    const out: Bent = { key, cv: null, x, y, k, px: w * h };
    if (w && h) {
      const cv = (!keep && seen?.cv) || document.createElement('canvas');
      if (cv.width < w || cv.height < h || keep) {
        cv.width = keep ? w : Math.max(cv.width, w);
        cv.height = keep ? h : Math.max(cv.height, h);
      }
      const ctx = cv.getContext('2d')!;
      ctx.clearRect(0, 0, cv.width, cv.height);
      ctx.putImageData(new ImageData(pixelsAt(this.engine, this.scene, this.scene.warp_ptr(), w * h * 4), w, h), 0, 0);
      out.cv = cv;
    }
    if (!keep) {
      this.live.set(id, out);
      return out;
    }
    this.bent.set(key, out);
    this.bentPx += out.px;
    for (const [old, b] of this.bent) {
      if (this.bentPx <= KEEP_PX || old === key) break;
      this.bent.delete(old);
      this.bentPx -= b.px;
    }
    return out;
  }

  /** As malhas das partes que dobram, já na pose (para "Mostrar malha"). */
  meshes(tree: Tree, rig: RigLayer, stage: Stage, f: number, pose: Pose): { xy: Float32Array; tris: Uint32Array }[] {
    const map = this.bones(tree, rig);
    const { mats } = this.solve(rig, pose);
    const out: { xy: Float32Array; tris: Uint32Array }[] = [];
    walk(tree, (n) => {
      if (n.type !== 'layer' || !n.visible) return;
      const bones = map.get(n.id);
      const cel = bones && bones.length > 1 ? celShown(n, f, stage) : null;
      const skin = cel && bones && this.skin(rig, cel, bones);
      if (skin) out.push({ xy: bend(skin, mats), tris: skin.tris });
    });
    return out;
  }
}
