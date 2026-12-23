// Utilidades de DOM da interface (sem framework).

/** h('div.classe.outra', {onclick, text, html, title, style:{}, ...attrs}, ...filhos) */
export function h(sel, props, ...kids) {
  const parts = sel.split('.');
  const el = document.createElement(parts[0] || 'div');
  if (parts.length > 1) el.className = parts.slice(1).join(' ');
  if (props) for (const k in props) {
    const v = props[k];
    if (v == null || v === false) continue;
    if (k === 'text') el.textContent = v;
    else if (k === 'html') el.innerHTML = v;
    else if (k === 'style') { for (const s in v) s.startsWith('--') ? el.style.setProperty(s, v[s]) : (el.style[s] = v[s]); }
    else if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else el.setAttribute(k, v === true ? '' : v);
  }
  add(el, kids);
  return el;
}
function add(el, kids) {
  for (const k of kids) {
    if (k == null || k === false) continue;
    if (Array.isArray(k)) add(el, k);
    else el.append(k.nodeType ? k : document.createTextNode(k));
  }
}

const ESC = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
export const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ESC[c]);
export const num = (n) => Math.round(n || 0).toLocaleString('pt-BR');
export const hex = (n) => '#' + (n >>> 0).toString(16).padStart(6, '0');

/** Só escreve no DOM quando o valor muda. */
export function setText(el, v) { if (el._t !== v) { el._t = v; el.textContent = v; } }
export function setClass(el, c, on) { on = !!on; const k = '_c_' + c; if (el[k] !== on) { el[k] = on; el.classList.toggle(c, on); } }
export function setVar(el, name, v) { const k = '_v_' + name; if (el[k] !== v) { el[k] = v; el.style.setProperty(name, v); } }

/** Reinicia uma animação CSS ligada a uma classe. */
export function pulse(el, cls) {
  el.classList.remove(cls); void el.offsetWidth; el.classList.add(cls);
}

/** Barra com preenchimento por scaleX e "fantasma" atrasado na perda. */
export class Bar {
  constructor(cls, { text = true } = {}) {
    this.fill = h('i.bar-fill'); this.ghost = h('i.bar-ghost'); this.txt = text ? h('b.bar-txt') : null;
    this.el = h('div.bar.' + cls, null, h('span.bar-clip', null, this.ghost, this.fill), this.txt);
    this.f = -1;
  }
  set(v, max, label) {
    const f = max > 0 ? Math.max(0, Math.min(1, v / max)) : 0;
    if (f !== this.f) {
      const s = `scaleX(${f.toFixed(4)})`;
      this.ghost.classList.toggle('up', f > this.f);
      this.fill.style.transform = s; this.ghost.style.transform = s; this.f = f;
    }
    if (this.txt && label !== undefined) setText(this.txt, label);
  }
}
