// Barramento de eventos do cliente. Eventos de rede chegam como 's:<tipo>' (ex.: 's:hit'), DEPOIS de aplicados em state.
export function createBus() {
  const map = new Map();
  return {
    on(type, fn) { let a = map.get(type); if (!a) map.set(type, (a = [])); a.push(fn); return () => this.off(type, fn); },
    off(type, fn) { const a = map.get(type); if (a) { const i = a.indexOf(fn); if (i > -1) a.splice(i, 1); } },
    emit(type, data) {
      const a = map.get(type); if (!a) return;
      for (const fn of a.slice()) { try { fn(data); } catch (e) { console.error(`[bus] erro em '${type}':`, e); } }
    },
  };
}
