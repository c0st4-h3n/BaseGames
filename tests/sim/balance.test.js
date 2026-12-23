// Roteiro de balanceamento: joga a cadeia inteira de missões. Relatório: node tests/sim/autoplayer.js [seed] [bots] [skill]
import test from 'node:test';
import assert from 'node:assert/strict';
import { autoplay, summary } from './autoplayer.js';

test('cadeia de missões inteira, com bots, até o Colosso', (t) => {
  const r = autoplay({ seed: 1, maxMin: 60 }), s = summary(r); t.diagnostic(JSON.stringify(s));
  assert.ok(r.done, 'não terminou: ' + JSON.stringify(s)); assert.ok(r.level >= 7 && r.level <= 9);
  assert.ok(r.quests.q_ent.done >= 9 && r.quests.q_ent.done <= 25, `até o ent: ${r.quests.q_ent.done} min`); // jogador eficiente; pessoa real leva ~2x
  assert.equal(r.corrections, 0, 'POS legítimo nunca é corrigido'); assert.ok(r.msPerTick < 2);
});
test('sozinho (sem bots) as missões até o ent são possíveis', () => { const r = autoplay({ seed: 4, bots: 0, stopAt: 'q_ent', maxMin: 60 }); assert.ok(r.done); assert.ok(r.deaths <= 8, `mortes ${r.deaths}`); });
