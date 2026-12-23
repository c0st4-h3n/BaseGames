// Ponto de entrada. Monta o contexto compartilhado (ctx) e liga os módulos. Ver docs/CONTRACTS.md.
import { createBus } from './client/bus.js';
import { createState } from './client/state.js';
import { assets, MODEL_LIST } from './client/assets.js';
import { loadSave, storeSave } from './client/save.js';
import { createNet } from './net/net.js';
import { C, S } from './shared/protocol.js';
import * as core from './client/core/index.js';
import * as world from './client/world/index.js';
import * as vfx from './client/vfx/index.js';
import * as audio from './client/audio/index.js';
import * as ui from './client/ui/index.js';

const params = new URLSearchParams(location.search);
const bus = createBus();
const state = createState();
state.isTouch = matchMedia('(pointer: coarse)').matches || 'ontouchstart' in window || params.has('touch');

/** Contexto compartilhado. Cada módulo preenche a sua parte em init(). */
const ctx = {
  bus, state, assets, params,
  canvas: document.getElementById('game'),
  uiRoot: document.getElementById('ui-root'),
  net: null,        // {send(msg)}
  // preenchidos por core.init: renderer, scene, camera, entities, input, actions
  // preenchidos por world.init: world ; vfx.init: vfx ; audio.init: audio ; ui.init: ui
};
window.__game = ctx; // depuração e testes automatizados

async function boot() {
  await ui.init(ctx);                       // tela de carregamento visível o quanto antes
  bus.emit('load:progress', { p: 0.02, label: 'Acendendo a chama…' });
  await core.init(ctx);
  await world.init(ctx);
  await vfx.init(ctx);
  await audio.init(ctx);
  await assets.preload(MODEL_LIST, (p, name) => bus.emit('load:progress', { p: 0.05 + p * 0.8, label: name }));

  ctx.net = await createNet({
    simOpts: { seed: (Date.now() & 0xffff) || 1, bots: Number(params.get('bots') ?? 14) },
    onMessage(m) {
      state.apply(m);
      if (m.t === S.SAVE) storeSave(m.data);
      if (m.t === S.ZONE) return void enterZone(m);
      bus.emit('s:' + m.t, m);
    },
  });
  bus.emit('load:progress', { p: 1, label: 'Pronto' });

  // Tela inicial / criação de personagem. Resolve com {name, look, cls, save}.
  const save = params.has('fresh') ? null : loadSave();
  const start = params.has('autostart')
    ? { name: save?.name || 'Testador', cls: 'knight', look: save?.look || { skin: 0, hair: 1, hairStyle: 1, primary: 0, secondary: 5, gear: {} }, save }
    : await ctx.ui.startScreen({ save });
  bus.emit('game:start', start);            // áudio destrava aqui (veio de um clique)
  ctx.net.send({ t: C.JOIN, name: start.name, cls: start.cls || 'knight', look: start.look, save: start.save || null });

  let last = performance.now();
  function frame(now) {
    requestAnimationFrame(frame);
    const dt = Math.min(0.1, (now - last) / 1000); last = now;
    core.update(dt); world.update(dt); vfx.update(dt); audio.update(dt); ui.update(dt);
    core.render(dt);
  }
  requestAnimationFrame(frame);
}

let zoneToken = 0;
async function enterZone(m) {
  const token = ++zoneToken;
  bus.emit('zone:loading', { zone: m.zone });
  await world.loadZone(m.zone);
  if (token !== zoneToken) return;
  bus.emit('s:zone', m);                    // core recria as entidades; ui/áudio reagem
  bus.emit('zone:ready', { zone: m.zone });
}

boot().catch((e) => { console.error(e); const el = document.getElementById('boot-error'); if (el) { el.hidden = false; el.textContent = 'Erro ao iniciar: ' + (e.message || e); } });
