// Entrada crua: teclado, ponteiros (mouse/toque) e joystick da UI. Não conhece regras do jogo.
import { clamp } from '../../shared/util.js';

const MOVE_KEYS = { KeyW: 'f', ArrowUp: 'f', KeyS: 'b', ArrowDown: 'b', KeyA: 'l', ArrowLeft: 'l', KeyD: 'r', ArrowRight: 'r' };

export function createInput(ctx, cam, hooks) {
  const { canvas, state } = ctx;
  const held = { f: 0, b: 0, l: 0, r: 0 };
  const joy = { x: 0, y: 0 };
  const ptrs = new Map(); // pointerId -> {x,y,sx,sy,t,drag,btn,touch}
  let pinch = 0, bothButtons = false;
  const mouse = { x: 0, y: 0, inside: false, moved: false };
  const typing = () => { const e = document.activeElement; return !!e && (e.tagName === 'INPUT' || e.tagName === 'TEXTAREA' || e.isContentEditable); };
  const clear = () => { held.f = held.b = held.l = held.r = 0; joy.x = joy.y = 0; ptrs.clear(); pinch = 0; bothButtons = false; canvas.style.cursor = ''; };

  addEventListener('keydown', (e) => {
    if (typing() || e.ctrlKey || e.metaKey || e.altKey) return;
    const k = MOVE_KEYS[e.code];
    if (k) { held[k] = 1; e.preventDefault(); return; }
    if (e.code === 'Tab') { e.preventDefault(); if (!e.repeat && !ctx.ui?.isOpen?.()) hooks.tab(); }
  });
  addEventListener('keyup', (e) => { const k = MOVE_KEYS[e.code]; if (k) held[k] = 0; });
  addEventListener('focusin', () => { if (typing()) held.f = held.b = held.l = held.r = 0; });
  addEventListener('blur', clear);
  document.addEventListener('visibilitychange', () => { if (document.hidden) clear(); });
  canvas.addEventListener('contextmenu', (e) => e.preventDefault());

  const pinchDist = () => { const it = ptrs.values(); const a = it.next().value, b = it.next().value; return Math.hypot(a.x - b.x, a.y - b.y); };

  canvas.addEventListener('pointerdown', (e) => {
    if (typing()) document.activeElement.blur();
    if (e.pointerType === 'touch') e.preventDefault();
    try { canvas.setPointerCapture(e.pointerId); } catch { /* ponteiro sintético */ }
    ptrs.set(e.pointerId, { x: e.clientX, y: e.clientY, sx: e.clientX, sy: e.clientY, t: performance.now(), drag: ptrs.size > 0, btn: e.button, touch: e.pointerType !== 'mouse' });
    if (ptrs.size === 2) { for (const p of ptrs.values()) p.drag = true; pinch = pinchDist(); }
  });
  canvas.addEventListener('pointermove', (e) => {
    if (e.pointerType === 'mouse') { mouse.x = e.clientX; mouse.y = e.clientY; mouse.inside = true; mouse.moved = true; }
    const p = ptrs.get(e.pointerId); if (!p) return;
    const dx = e.clientX - p.x, dy = e.clientY - p.y; p.x = e.clientX; p.y = e.clientY;
    if (!p.touch) bothButtons = (e.buttons & 3) === 3;
    if (ptrs.size >= 2) { const d = pinchDist(); if (pinch > 0 && d > 0) cam.zoomBy(clamp((pinch - d) * 0.0055, -0.3, 0.3)); pinch = d; return; }
    if (!p.drag) {
      if (Math.hypot(p.x - p.sx, p.y - p.sy) < (p.touch ? 11 : 5)) return;
      p.drag = true; if (!p.touch) canvas.style.cursor = 'grabbing';
      return; // o primeiro trecho só define o arrasto: evita um salto da câmera
    }
    cam.lookBy(dx, dy);
  });
  const end = (e, cancel) => {
    const p = ptrs.get(e.pointerId); if (!p) return; ptrs.delete(e.pointerId);
    pinch = 0; bothButtons = false; if (!ptrs.size) canvas.style.cursor = '';
    if (!cancel && !p.drag && performance.now() - p.t < 600 && !ctx.ui?.isOpen?.()) hooks.click(p.x, p.y, p.touch, p.btn);
  };
  canvas.addEventListener('pointerup', (e) => end(e, false));
  canvas.addEventListener('pointercancel', (e) => end(e, true));
  canvas.addEventListener('pointerleave', () => { mouse.inside = false; });
  canvas.addEventListener('wheel', (e) => { e.preventDefault(); const u = e.deltaMode === 1 ? 16 : 1; cam.zoomBy(clamp(e.deltaY * u * 0.0011, -0.35, 0.35)); }, { passive: false });

  return {
    mouse, get dragging() { for (const p of ptrs.values()) if (p.drag) return true; return false; },
    /** Escreve em out {x: direita, y: frente, m: intensidade 0..1}. */
    read(out) {
      let x = held.r - held.l, y = held.f - held.b;
      if (bothButtons) y = 1;
      if (!x && !y) { x = joy.x; y = joy.y; }
      const l = Math.hypot(x, y);
      if (l < 0.12) { out.x = out.y = out.m = 0; } else { out.x = x / l; out.y = y / l; out.m = Math.min(1, l); }
      return out;
    },
    setJoystick(x, y) { joy.x = clamp(+x || 0, -1, 1); joy.y = clamp(+y || 0, -1, 1); },
    lookBy: (dx, dy) => cam.lookBy(dx, dy),
    zoomBy: (d) => cam.zoomBy(d),
    clear,
  };
}
