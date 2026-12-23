// Carregamento, tela de título e criação de personagem.
import { h, hex, setText, num } from './dom.js';
import { ico, bust, FLAME } from './icons.js';
import { LOOK_SKIN, LOOK_HAIR, LOOK_DYE, HAIR_STYLES } from '../../shared/protocol.js';
import { makeRng } from '../../shared/util.js';
import { CLASSES } from '../../shared/data/classes.js';
import { createPreview } from './preview.js';

const LOGO = `<svg class="logo" viewBox="0 0 900 300" role="img" aria-label="Véu de Cinzas"><defs>
<linearGradient id="lgA" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbf8f0"/><stop offset=".45" stop-color="#cfccc4"/><stop offset=".8" stop-color="#8d8c8c"/><stop offset="1" stop-color="#6b6666"/></linearGradient>
<linearGradient id="lgM" x1="0" y1="0" x2="0" y2="1"><stop offset=".42" stop-color="#fff"/><stop offset=".86" stop-color="#000"/></linearGradient>
<mask id="lmTop" maskUnits="userSpaceOnUse" x="0" y="0" width="900" height="300"><rect y="112" width="900" height="124" fill="url(#lgM)"/></mask>
<filter id="lfBurn" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency=".035 .06" numOctaves="4" seed="11"/><feColorMatrix values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 -13 6.900" result="n"/><feComposite in="SourceGraphic" in2="n" operator="in"/></filter>
<filter id="lfEmb" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency=".035 .06" numOctaves="4" seed="11"/><feColorMatrix values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 -13 7.700" result="n"/><feComposite in="SourceGraphic" in2="n" operator="in"/></filter>
<filter id="lfBlur" x="-.2" y="-.5" width="1.400" height="2"><feGaussianBlur stdDeviation="9"/></filter></defs>
<g font-family="'VC Cinzel',Cinzel,Georgia,serif" font-weight="700" text-anchor="middle">
<text x="450" y="222" font-size="132" textLength="850" fill="#ff7a22" filter="url(#lfBlur)" opacity=".42">CINZAS</text>
<text x="450" y="222" font-size="132" textLength="850" fill="#ff8a2b" filter="url(#lfEmb)">CINZAS</text>
<text x="450" y="222" font-size="132" textLength="850" fill="url(#lgA)" filter="url(#lfBurn)">CINZAS</text>
<g mask="url(#lmTop)"><text x="450" y="222" font-size="132" textLength="850" fill="url(#lgA)">CINZAS</text></g>
<text x="450" y="92" font-size="66" textLength="330" fill="#e9e5da">VÉU DE</text></g>
<g fill="none" stroke="#b79a63" stroke-width="2"><path d="M262 70H52M638 70h210"/><path d="M262 70l-9-6-9 6 9 6zM638 70l9-6 9 6-9 6z" fill="#f0a24a" stroke="none"/><path d="M52 70l30 -5M52 70l30 5M848 70l-30-5M848 70l-30 5" stroke-width="1.200"/></g>
<path d="M260 262H640" stroke="#b79a63" stroke-width="1.500" opacity=".6"/><path d="M450 254l8 8-8 8-8-8z" fill="#f0a24a"/></svg>`;

/** Cenário pintado em SVG (aparece enquanto o mundo 3D ainda não está atrás). */
function backdrop() {
  const r = makeRng(77), W = 1600, H = 900;
  const ridge = (y, amp, step, f) => { let d = `M0 ${H}V${y}`; for (let x = 0; x <= W; x += step) d += `L${x + r() * step * .5} ${(y - r() * amp).toFixed(0)}`; return `<path d="${d}L${W} ${H}Z" fill="${f}"/>`; };
  const branch = (x, y, a, l, w, n) => { const x2 = x + Math.sin(a) * l, y2 = y - Math.cos(a) * l; let s = `<path d="M${x.toFixed(0)} ${y.toFixed(0)}Q${(x + Math.sin(a + (r() - .5)) * l * .6).toFixed(0)} ${(y - Math.cos(a) * l * .5).toFixed(0)} ${x2.toFixed(0)} ${y2.toFixed(0)}" stroke-width="${w.toFixed(1)}"/>`; if (n > 0) { const k = n > 3 ? 2 : 2 + (r() < .4 ? 1 : 0); for (let i = 0; i < k; i++) s += branch(x2, y2, a + (r() - .5) * 1.7, l * (.62 + r() * .2), w * .62, n - 1); } return s; };
  const tree = (x, y, s, a = 0) => branch(x, y, a, 150 * s, 26 * s, 5);
  const win = (x, y) => `<rect x="${x}" y="${y}" width="5" height="10" fill="#ffb457"/>`;
  const tw = (x, y, w, hh, c, cap = 1) => `<path d="M${x} ${y}h${w}v${-hh}h${-w}z${cap ? `M${x - 6} ${y - hh}h${w + 12}l${-w / 2 - 6} ${-w * 1.300}z` : ''}" fill="${c}"/>`;
  return `<svg class="bd-svg" viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><defs>
  <linearGradient id="bdS" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0c0f18"/><stop offset=".5" stop-color="#283043"/><stop offset=".72" stop-color="#5a5560"/><stop offset="1" stop-color="#1a1a20"/></linearGradient>
  <radialGradient id="bdG"><stop offset="0" stop-color="#ffb765" stop-opacity=".85"/><stop offset=".3" stop-color="#e0803a" stop-opacity=".35"/><stop offset="1" stop-color="#e0803a" stop-opacity="0"/></radialGradient>
  <linearGradient id="bdF" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8f8b93" stop-opacity="0"/><stop offset="1" stop-color="#8f8b93" stop-opacity=".5"/></linearGradient></defs>
  <rect width="${W}" height="${H}" fill="url(#bdS)"/><circle cx="800" cy="520" r="430" fill="url(#bdG)"/>
  ${ridge(590, 150, 90, '#363a4a')}<rect y="430" width="${W}" height="190" fill="url(#bdF)"/>${ridge(640, 90, 70, '#262a37')}
  <g>${tw(640, 660, 320, 60, '#191b25', 0)}${[640, 680, 720, 760, 800, 840, 880, 920].map((x) => tw(x, 604, 22, 14, '#191b25', 0)).join('')}${tw(612, 670, 46, 130, '#1d202b')}${tw(942, 670, 46, 130, '#14161f')}${tw(690, 640, 34, 120, '#171923')}${tw(872, 640, 38, 150, '#12141c')}${tw(770, 660, 60, 210, '#1b1e29')}${win(632, 575)}${win(962, 585)}${win(797, 500)}${win(797, 540)}${win(704, 560)}${win(888, 530)}${win(888, 580)}</g>
  <circle cx="800" cy="372" r="80" fill="url(#bdG)"/>
  <rect y="560" width="${W}" height="150" fill="url(#bdF)"/>${ridge(735, 60, 60, '#14161e')}
  <g fill="none" stroke="#0a0b10" stroke-linecap="round">${tree(120, 900, 1.5, .1)}${tree(1490, 900, 1.6, -.14)}${tree(330, 880, .8, -.1)}${tree(1290, 890, .85, .12)}</g>
  <rect y="690" width="${W}" height="210" fill="#0a0b10" opacity=".55"/></svg>`;
}

const LOADS = [[0, 'Acendendo a Chama Cinzenta'], [.2, 'Forjando lâminas e armaduras'], [.42, 'Acordando o que dorme no bosque'], [.62, 'Erguendo as muralhas de Cinzalva'], [.82, 'Espalhando a névoa'], [1, 'Tudo pronto']];
const NAMES = ['Kaelan', 'Ravena', 'Theron', 'Isaura', 'Dorian', 'Maelis', 'Varek', 'Elowen', 'Garrick', 'Nimue', 'Osric', 'Selene', 'Bastian', 'Iara', 'Corven', 'Lyra'];
const HAIR_NAMES = ['Careca', 'Curto', 'Longo', 'Moicano'];

export function createStart(U) {
  const { ctx, bus, layers } = U;
  let em = ''; const r = makeRng(5); for (let i = 0; i < 26; i++) em += `<i style="left:${(r() * 100).toFixed(1)}%;--s:${(1.5 + r() * 3).toFixed(1)}px;--d:${(7 + r() * 9).toFixed(1)}s;--w:${(-r() * 16).toFixed(1)}s;--x:${((r() - .5) * 180).toFixed(0)}px"></i>`;
  const fill = h('i'), lab = h('span.ld-t', { text: LOADS[0][1] }), load = h('div.ld', null, h('div.ld-bar', null, fill), lab), stage = h('div.st-stage', null, h('div.st-title', null, h('div.st-logo', { html: LOGO }), load));
  const el = h('div.start', null, h('div.bd', { html: backdrop() }), h('div.fog.a'), h('div.fog.b'), h('div.embers', { html: em }), h('div.st-vig'), stage); layers.start.append(el);
  let gone = false;
  bus.on('load:progress', ({ p }) => { fill.style.transform = `scaleX(${p})`; let t = LOADS[0][1]; for (const [k, v] of LOADS) if (p >= k) t = v; setText(lab, t); });
  const hide = () => { if (gone) return; gone = true; el.classList.add('out'); setTimeout(() => el.remove(), 900); };
  bus.on('game:start', hide); bus.on('zone:ready', hide);

  function startScreen({ save } = {}) {
    return new Promise((resolve) => {
      if (ctx.renderer?.info?.render?.frame > 2) el.classList.add('live');
      let prev = null; const finish = (v) => { U.sound('click'); prev?.play('cheer'); setTimeout(() => { prev?.dispose(); resolve(v); }, prev ? 450 : 120); el.classList.add('leaving'); };
      const title = stage.firstChild; load.classList.add('done');
      const acts = h('div.st-acts');
      if (save) acts.append(
        h('button.btn.primary.big.cont', { onclick: () => finish({ name: save.name, cls: save.cls || 'knight', look: save.look, save }) }, h('span.cont-f', { html: bust(save.look) }), h('span.cont-t', null, h('small', { text: 'Continuar como' }), h('b', { text: save.name }), h('em', { text: `Nível ${save.level} · ${num(save.gold || 0)} de ouro` }))),
        h('button.btn.big', { text: 'Novo personagem', onclick: () => { U.sound('click'); create(); } }));
      else acts.append(h('button.btn.primary.big', { text: 'Começar a jornada', onclick: () => { U.sound('click'); create(); } }));
      setTimeout(() => { load.remove(); title.append(acts); }, 260);

      function create() {
        const look = { skin: 0, hair: 1, hairStyle: 1, primary: 0, secondary: 5, gear: {} }; let name = '';
        const cv = h('canvas.cg-cv'), pic = h('div.cg-pic'), err = h('p.cg-err', { role: 'alert' });
        const input = h('input.cg-name', { type: 'text', maxlength: 16, placeholder: 'Como vão lembrar de você?', autocomplete: 'off', spellcheck: false, 'aria-label': 'Nome do personagem', oninput: () => { name = input.value; if (err.textContent) check(); }, onkeydown: (e) => { e.stopPropagation(); if (e.key === 'Enter') input.blur(); } });
        const check = () => { const n = name.trim().replace(/\s+/g, ' ').replace(/[’‘`´]/g, "'"); let m = ''; if (n.length < 3) m = 'Use pelo menos 3 letras.'; else if (!/^[\p{L}][\p{L} '’-]*$/u.test(n)) m = 'Use só letras, espaço, hífen ou apóstrofo.'; setText(err, m); input.classList.toggle('bad', !!m); return m ? null : n; };
        const paint = () => { if (prev) prev.set({ ...look, gear: { weapon: 'sword_rusty', chest: 'chest_cloth', helm: null } }); else pic.innerHTML = bust(look); sw.forEach((f) => f()); };
        const sw = [];
        const swatches = (key, pal, label) => { const b = pal.map((c, i) => h('button.swt', { 'aria-label': `${label} ${i + 1}`, style: { '--c': hex(c) }, onclick: () => { look[key] = i; U.sound('click'); paint(); } })); sw.push(() => b.forEach((x, i) => { x.classList.toggle('on', look[key] === i); x.setAttribute('aria-pressed', String(look[key] === i)); })); return h('div.cg-row', null, h('label', { text: label }), h('div.swts', null, b)); };
        const styles = Array.from({ length: HAIR_STYLES }, (_, i) => h('button', { text: HAIR_NAMES[i], onclick: () => { look.hairStyle = i; U.sound('click'); paint(); } })); sw.push(() => styles.forEach((x, i) => { x.classList.toggle('on', look.hairStyle === i); x.setAttribute('aria-pressed', String(look.hairStyle === i)); }));
        const rnd = (n) => Math.floor(Math.random() * n);
        const dice = h('button.btn.sq', { 'aria-label': 'Sortear nome e aparência', title: 'Sortear nome e aparência', html: ico('dice'), onclick: () => { name = input.value = NAMES[rnd(NAMES.length)]; look.skin = rnd(LOOK_SKIN.length); look.hair = rnd(LOOK_HAIR.length); look.hairStyle = rnd(HAIR_STYLES); look.primary = rnd(LOOK_DYE.length); look.secondary = rnd(LOOK_DYE.length); setText(err, ''); input.classList.remove('bad'); U.sound('click'); paint(); } });
        const c = CLASSES.knight;
        const page = h('div.cg', null,
          h('div.cg-view', null, h('i.cg-glow'), cv, pic, h('div.cg-cls', null, h('b', { text: c.name }), h('span', { text: c.desc }))),
          h('div.cg-panel.frame', null, h('div.cg-scroll', null, h('h2', { text: 'Novo personagem' }),
            h('div.cg-row', null, h('label', { text: 'Nome' }), h('div.cg-nm', null, input, dice), err),
            swatches('skin', LOOK_SKIN, 'Tom de pele'), h('div.cg-row', null, h('label', { text: 'Cabelo' }), h('div.seg', null, styles), swatches('hair', LOOK_HAIR, 'Cor do cabelo').lastChild), swatches('primary', LOOK_DYE, 'Cor principal'), swatches('secondary', LOOK_DYE, 'Cor secundária')),
            save ? h('p.cg-warn', { text: `Ao entrar, este personagem substitui ${save.name}, nível ${save.level}.` }) : null,
            h('div.cg-foot', null, h('button.btn', { text: 'Voltar', onclick: () => { U.sound('click'); prev?.dispose(); prev = null; page.remove(); title.hidden = false; el.classList.remove('creating'); } }),
              h('button.btn.primary', { text: 'Entrar no mundo', onclick: () => { const n = check(); if (!n) { U.sound('error'); input.focus(); return; } finish({ name: n, cls: 'knight', look: { ...look, gear: {} }, save: null }); } }))));
        title.hidden = true; el.classList.add('creating'); stage.append(page);
        prev = createPreview(ctx, cv); cv.hidden = !prev; pic.hidden = !!prev; paint();
      }
    });
  }
  return { startScreen, visible: () => !gone };
}
