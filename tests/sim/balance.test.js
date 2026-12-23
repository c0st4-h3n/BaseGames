// Roteiro de balanceamento: joga a cadeia inteira de missões. Relatório: node tests/sim/autoplayer.js [seed] [bots] [skill] [classe]
import test from 'node:test';
import assert from 'node:assert/strict';
import { autoplay, summary } from './autoplayer.js';

const CLS = ['knight', 'mage', 'assassin'];
test('as três classes completam a cadeia com bots, em tempo parecido, e o Morvak dura 2,5–4 min', (t) => {
  const total = [];
  for (const cls of CLS) {
    const r = autoplay({ cls, seed: 12, maxMin: 60 }), s = summary(r); t.diagnostic(cls + ' ' + JSON.stringify(s));
    assert.ok(r.done, cls + ' não terminou'); assert.ok(r.level >= 7 && r.level <= 9);
    assert.ok(r.quests.q_ent.done >= 9 && r.quests.q_ent.done <= 25, `${cls} até o Suplicante: ${r.quests.q_ent.done} min`); // jogador eficiente; pessoa real leva ~2x
    assert.equal(r.corrections, 0, 'POS legítimo nunca é corrigido'); assert.ok(r.msPerTick < 2);
    const f = r.fights.find((x) => x.def === 'morvak'); if (f) assert.ok(f.ms > 135000 && f.ms < 250000, `${cls} Morvak ${f.ms}`);
    total.push(r.quests.q_ent.done);
  }
  assert.ok(Math.max(...total) / Math.min(...total) < 1.6, 'tempos até o Suplicante: ' + total);
});
test('sozinho (sem bots) as missões até o Suplicante são possíveis nas três classes', () => {
  for (const cls of CLS) for (const seed of [4, 11]) { const r = autoplay({ cls, seed, bots: 0, stopAt: 'q_ent', maxMin: 40 }); assert.ok(r.done, `${cls}/${seed} não terminou`); assert.ok(r.deaths <= 8, `${cls}/${seed} mortes ${r.deaths}`); }
});
