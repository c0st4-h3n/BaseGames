// Progresso salvo no navegador (por aparelho). Pode falhar/sumir: sempre com try/catch.
const KEY = 'vdc.save.v1';
export function loadSave() { try { const s = JSON.parse(localStorage.getItem(KEY) || 'null'); return s && s.v === 1 ? s : null; } catch { return null; } }
export function storeSave(data) { try { localStorage.setItem(KEY, JSON.stringify(data)); } catch { /* ok */ } }
export function clearSave() { try { localStorage.removeItem(KEY); } catch { /* ok */ } }
