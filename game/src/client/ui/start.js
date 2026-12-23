// Carregamento, tela de título, escolha de classe e criação de personagem.
import { h, hex, setText, num, esc } from './dom.js';
import { ico, art, bust, sigil } from './icons.js';
import { LOOK_SKIN, LOOK_HAIR, LOOK_DYE, HAIR_STYLES } from '../../shared/protocol.js';
import { CLASSES, SKILLS } from '../../shared/data/classes.js';
import { createStage, portrait, updatePortraits } from './preview.js';
import { createScene } from './title.js';

const LOGO = `<svg class="logo" viewBox="0 0 900 292" role="img" aria-label="Véu de Cinzas"><defs>
<linearGradient id="lgA" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffaf0"/><stop offset=".38" stop-color="#ffe3a0"/><stop offset=".56" stop-color="#c98f35"/><stop offset=".72" stop-color="#f6cf7c"/><stop offset="1" stop-color="#8a5a1d"/></linearGradient>
<linearGradient id="lgS" gradientUnits="userSpaceOnUse" x1="-300" y1="0" x2="0" y2="80"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".95"/><stop offset="1" stop-color="#fff" stop-opacity="0"/><animateTransform attributeName="gradientTransform" type="translate" values="0 0;1300 0;1300 0" keyTimes="0;.32;1" dur="9s" repeatCount="indefinite"/></linearGradient></defs>
<g font-family="'VC Cinzel',Cinzel,Georgia,serif" text-anchor="middle">
<text x="450" y="208" font-size="150" font-weight="500" textLength="860" fill="#000" opacity=".55" transform="translate(0 5)">CINZAS</text>
<text x="450" y="208" font-size="150" font-weight="500" textLength="860" fill="url(#lgA)">CINZAS</text><text x="450" y="208" font-size="150" font-weight="500" textLength="860" fill="url(#lgS)">CINZAS</text>
<text x="450" y="72" font-size="54" font-weight="500" textLength="290" fill="#f0dcae">VÉU DE</text></g>
<g fill="none" stroke="#d8b062" stroke-width="1.600"><path d="M276 54H46M624 54h230"/><path d="M46 54l34-6M46 54l34 6M854 54l-34-6M854 54l-34 6" stroke-width="1.100"/><path d="M50 252H404M850 252H496" opacity=".75"/><path d="M414 252q36-26 72 0-36 26-72 0z" stroke-width="1.800"/></g>
<circle cx="450" cy="252" r="7.500" fill="#e8c577"/><circle cx="450" cy="252" r="3.400" fill="#0a0606"/><path d="M286 47l7 7-7 7-7-7zM614 47l7 7-7 7-7-7z" fill="#c0182a"/></svg>`;

const LOADS = [[0, 'O sol negro se ergue'], [.2, 'Forjando lâminas, cajados e adagas'], [.42, 'Acordando o que dorme no bosque'], [.62, 'Erguendo a catedral de Cinzalva'], [.82, 'Acendendo as velas'], [1, 'O Olho vai se abrir']];
const NAMES = ['Kaelan', 'Ravena', 'Theron', 'Isaura', 'Dorian', 'Maelis', 'Varek', 'Elowen', 'Garrick', 'Nimue', 'Osric', 'Selene', 'Bastian', 'Iara', 'Corven', 'Lyra'];
const HAIR_NAMES = ['Sem cabelo', 'Curto', 'Longo', 'Solto'];
const ORDER = ['mage', 'knight', 'assassin'];
/** Papel de cada classe na criação (0..5). */
const ROLES = {
  knight: { tag: 'Linha de frente', bars: [5, 3, 1, 3], tip: 'O mais fácil para começar' },
  mage: { tag: 'Dano à distância', bars: [2, 5, 5, 2], tip: 'Lute de longe e não seja tocado' },
  assassin: { tag: 'Dano explosivo', bars: [3, 4, 2, 5], tip: 'Ataque pelas costas e suma' },
};
const BARS = ['Resistência', 'Dano', 'Alcance', 'Velocidade'];
// ordem das amostras: do sangue ao osso, do osso ao carvão (sem os tons quase repetidos)
const SKINS = [0, 1, 2, 3, 4, 5], HAIRS = [0, 1, 2, 3, 4, 6, 5, 7], DYES = [2, 0, 4, 6, 7, 9, 5, 8];
const has = (pal, list) => list.filter((i) => pal[i] != null);

export function createStart(U) {
  const { ctx, bus, layers } = U;
  const scene = createScene();
  const fill = h('i'), lab = h('span.ld-t', { text: LOADS[0][1] }), load = h('div.ld', null, h('div.ld-bar', null, fill), lab);
  const title = h('div.st-title', null, h('div.st-logo', { html: LOGO }), load), stage = h('div.st-stage', null, title);
  const el = h('div.start', null, scene.el, stage); layers.start.append(el);
  let gone = false;
  bus.on('load:progress', ({ p }) => { fill.style.transform = `scaleX(${p})`; scene.progress(p); let t = LOADS[0][1]; for (const [k, v] of LOADS) if (p >= k) t = v; setText(lab, t); });
  const hide = () => { if (gone) return; gone = true; el.classList.add('out'); setTimeout(() => { el.remove(); scene.dispose(); }, 1300); };
  bus.on('game:start', hide); bus.on('zone:ready', hide);

  function startScreen({ save } = {}) {
    return new Promise((resolve) => {
      let st = null, alive = true; const click = () => U.sound('click');
      (function faces(t0) { if (!alive) return; const t = performance.now(); updatePortraits((t - t0) / 1000); setTimeout(faces, 80, t); })(performance.now());
      const finish = (v) => { click(); scene.shut(); alive = false; const s = st; st = null; setTimeout(() => { s?.dispose(); resolve(v); }, s ? 700 : 450); el.classList.add('leaving'); };
      load.classList.add('done'); scene.awake();
      const acts = h('div.st-acts');
      if (save) {
        const face = h('span.cont-f'), c = CLASSES[save.cls] || CLASSES.knight; portrait(face, { look: save.look }, bust(save.look));
        acts.append(h('button.btn.primary.big.cont', { onclick: () => finish({ name: save.name, cls: c.id, look: save.look, save }) }, face, h('span.cont-t', null, h('small', { text: 'Continuar como' }), h('b', { text: save.name }), h('em', { text: `${c.name}, nível ${save.level}` }), h('em.cont-g', { html: art('coin') + num(save.gold || 0) }))),
          h('button.btn.big.alt', { text: 'Novo personagem', onclick: () => { click(); create(); } }));
      } else acts.append(h('button.btn.primary.big', { text: 'Atravessar o véu', onclick: () => { click(); create(); } }));
      setTimeout(() => { load.remove(); title.append(acts); }, 500);

      function create() {
        const look = { skin: 0, hair: 0, hairStyle: 2, primary: 0, secondary: 5, gear: {} }; let name = '', cls = 'knight', step = 1;
        const full = (c) => ({ ...look, gear: { ...CLASSES[c].startGear } });
        title.hidden = true; el.classList.add('creating');
        const cv = h('canvas.cg-cv'), pic = h('div.cg-pic'), page = h('div.cg', { 'data-step': '1' });
        const view = h('div.cg-view', null, cv, pic);
        const cards = ORDER.map((id) => { const c = CLASSES[id]; return h('button.cc', { 'aria-label': `${c.name}. ${ROLES[id].tag}`, 'data-cls': id, onclick: () => pick(id) }, h('span.cc-s', { html: sigil(id) }), h('b', { text: c.name }), h('small', { text: ROLES[id].tag })); });
        const info = h('div.cg-info'), foot = h('div.cg-foot');
        const skTip = h('p.cs-tip');
        function detail() {
          const c = CLASSES[cls], R = ROLES[cls]; let cur = 1;
          const sk = c.skills.slice(1).map((id, i) => { const s = SKILLS[id]; return h('button.cs', { 'aria-label': s.name, html: art(s.icon), onclick: () => { cur = i + 1; click(); paintSk(); }, onpointerenter: (e) => { if (e.pointerType === 'mouse') { cur = i + 1; paintSk(); } } }); });
          const paintSk = () => { sk.forEach((b, i) => b.classList.toggle('on', i + 1 === cur)); const s = SKILLS[c.skills[cur]]; skTip.innerHTML = `<b>${esc(s.name)}</b>${c.unlock[cur] > 1 ? `<small>Nível ${c.unlock[cur]}</small>` : ''}<span>${esc(s.desc)}</span>`; };
          info.textContent = ''; info.append(h('div.ci-top', null, h('span.ci-s', { html: sigil(cls) }), h('div', null, h('h2', { text: c.name }), h('em', { text: R.tip }))), h('p.ci-d', { text: c.desc }),
            h('dl.ci-b', null, BARS.map((t, i) => h('div', null, h('dt', { text: t }), h('dd', { 'aria-label': `${R.bars[i]} de 5`, html: Array.from({ length: 5 }, (_, k) => `<i class="${k < R.bars[i] ? 'on' : ''}" style="--i:${k}"></i>`).join('') })))),
            h('div.ci-sk', null, sk), skTip); paintSk();
        }
        function pick(id, silent) {
          cls = id; if (!silent) U.sound('click'); cards.forEach((b) => { const on = b.dataset.cls === id; b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on)); });
          st?.select(ORDER.indexOf(id), silent); detail(); paint(); info.classList.remove('in'); void info.offsetWidth; info.classList.add('in');
        }

        // --------------------------------------------------- passo 2: nome e aparência
        const err = h('p.cg-err', { role: 'alert' });
        const input = h('input.cg-name', { type: 'text', maxlength: 16, placeholder: 'Seu nome', autocomplete: 'off', spellcheck: false, 'aria-label': 'Nome do personagem', oninput: () => { name = input.value; if (err.textContent) check(); }, onkeydown: (e) => { e.stopPropagation(); if (e.key === 'Enter') input.blur(); } });
        const check = () => { const n = name.trim().replace(/\s+/g, ' ').replace(/[’‘`´]/g, "'"); let m = ''; if (n.length < 3) m = 'Use pelo menos 3 letras.'; else if (!/^[\p{L}][\p{L} '-]*$/u.test(n)) m = 'Use só letras, espaço, hífen ou apóstrofo.'; setText(err, m); input.classList.toggle('bad', !!m); return m ? null : n; };
        const sw = [];
        const paint = () => { if (st) ORDER.forEach((id, i) => st.setLook(i, full(id))); else pic.innerHTML = bust(full(cls)); sw.forEach((f) => f()); };
        const swatches = (key, pal, list, label) => { const b = list.map((i) => h('button.swt', { 'aria-label': `${label} ${i + 1}`, style: { '--c': hex(pal[i]) }, onclick: () => { look[key] = i; click(); paint(); } })); sw.push(() => b.forEach((x, k) => { x.classList.toggle('on', look[key] === list[k]); x.setAttribute('aria-pressed', String(look[key] === list[k])); })); return h('div.cg-row', null, h('label', { text: label }), h('div.swts', null, b)); };
        const styles = Array.from({ length: HAIR_STYLES }, (_, i) => h('button', { text: HAIR_NAMES[i], onclick: () => { look.hairStyle = i; click(); paint(); } })); sw.push(() => styles.forEach((x, i) => { x.classList.toggle('on', look.hairStyle === i); x.setAttribute('aria-pressed', String(look.hairStyle === i)); }));
        const any = (l) => l[Math.floor(Math.random() * l.length)], S = has(LOOK_SKIN, SKINS), H = has(LOOK_HAIR, HAIRS), D = has(LOOK_DYE, DYES);
        const dice = h('button.btn.sq', { 'aria-label': 'Sortear nome e aparência', title: 'Sortear nome e aparência', html: ico('dice'), onclick: () => { name = input.value = any(NAMES); look.skin = any(S); look.hair = any(H); look.hairStyle = 1 + Math.floor(Math.random() * (HAIR_STYLES - 1)); look.primary = any(D); look.secondary = any(D); setText(err, ''); input.classList.remove('bad'); click(); paint(); } });
        const form = h('div.cg-form', null, h('div.cg-row', null, h('label', { text: 'Nome' }), h('div.cg-nm', null, input, dice), err), swatches('skin', LOOK_SKIN, S, 'Pele'),
          h('div.cg-row', null, h('label', { text: 'Cabelo' }), h('div.seg', null, styles), swatches('hair', LOOK_HAIR, H, 'Cor do cabelo').lastChild), swatches('primary', LOOK_DYE, D, 'Traje'), swatches('secondary', LOOK_DYE, D, 'Detalhes'));
        const warn = save ? h('p.cg-warn', { text: `${save.name}, nível ${save.level}, será substituído ao entrar.` }) : null;

        const back = h('button.btn', { text: 'Voltar', onclick: () => { click(); if (step === 2) return go(1); st?.dispose(); st = null; page.remove(); title.hidden = false; el.classList.remove('creating'); scene.setMode('title'); } });
        const next = h('button.btn.primary', { onclick: () => {
          if (step === 1) { click(); st?.flourish(ORDER.indexOf(cls)); return go(2); }
          const n = check(); if (!n) { U.sound('error'); input.focus(); return; } st?.flourish(ORDER.indexOf(cls)); finish({ name: n, cls, look: { ...look, gear: {} }, save: null });
        } });
        function go(n) { step = n; page.dataset.step = String(n); st?.close(n === 2); scene.setMode(n === 2 ? 'near' : 'class', view); head.textContent = n === 1 ? 'Escolha sua classe' : CLASSES[cls].name; next.textContent = n === 1 ? 'Escolher aparência' : 'Entrar no mundo'; scroll.scrollTop = 0; }
        foot.append(back, next);
        const head = h('h1.cg-h'), scroll = h('div.cg-scroll', null, info, form, warn);
        page.append(head, view, h('div.cc-row', null, cards), h('div.cg-panel.frame', null, scroll, foot));
        stage.append(page); st = createStage(cv, ORDER); cv.hidden = !st; pic.hidden = !!st; if (st) st.onPick = (i) => { if (ORDER[i] !== cls) pick(ORDER[i]); };
        paint(); pick(cls, true); go(1);
      }
    });
  }
  return { startScreen, visible: () => !gone };
}
