// Módulo core: renderer, câmera, entrada, entidades e jogador local. Contrato em docs/CONTRACTS.md.
import { createPipeline } from './renderer.js';
import { createCamera } from './camera.js';
import { createInput } from './input.js';
import { createEntities } from './entities.js';
import { createPlayer } from './player.js';
import { installDevWorld } from './devworld.js';

let ctx, pipe, cam, input, entities, player, hoverT = 0, devDone = false;

export async function init(c) {
  ctx = c; ctx.core = {};
  pipe = createPipeline(ctx);
  ctx.renderer = pipe.renderer; ctx.scene = pipe.scene; ctx.camera = pipe.camera;
  cam = createCamera(ctx, pipe);
  entities = createEntities(ctx, pipe, cam);
  player = createPlayer(ctx, cam, entities);
  input = createInput(ctx, cam, { click: (x, y, touch) => player.click(x, y, touch), tab: () => player.actions.targetNearest() });
  ctx.entities = entities; ctx.actions = player.actions; ctx.cam = cam;
  ctx.input = { setJoystick: input.setJoystick, lookBy: input.lookBy, zoomBy: input.zoomBy };
  Object.assign(ctx.core, {
    player, overlay: pipe.overlay, setQuality: pipe.setQuality,
    stats: () => ({ ...pipe.stats(), ...entities.stats() }),
  });
  pipe.start();
}

export function update(dt) {
  if (!devDone) { devDone = true; installDevWorld(ctx); }
  const { state } = ctx;
  player.update(dt, input);
  const me = state.me();
  if (me && !entities.loading) {
    const f = me.flags & 2 || state.self?.auto;
    cam.update(dt, me.x, entities.heightAt(me.x, me.z), me.z, player.moving, player.heading, !!f, !!me.dead);
  }
  if ((hoverT -= dt) <= 0) { // entidade sob o cursor: 12 vezes por segundo basta
    hoverT = 0.08; const m = input.mouse;
    const v = !state.isTouch && m.inside && !input.dragging && !ctx.ui?.isOpen?.() ? entities.pick(m.x, m.y, false) : null, id = v ? v.id : 0;
    if (id !== entities.hover) { entities.setHover(id); if (!input.dragging) ctx.canvas.style.cursor = id ? 'pointer' : ''; }
  }
  entities.update(dt);
}

export function render(dt) { pipe.render(dt); }
