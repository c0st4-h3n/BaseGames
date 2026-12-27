"""Conta inicial do combate da V0: quantos Ressecados cada defesa segura?

Uso: python3 combate_v0.py
Modelo simples, em linha reta: o inimigo entra na borda, anda ate o alvo, estraga e vai embora de barriga cheia.
Nao considera desvio nem erro de tiro, entao so serve de ponto de partida. A calibragem de verdade e no Marco 4.
"""
FARELO = dict(vida=2, vel=1.1, morde=4.0, leva=1)        # morde: segundos ate acabar com uma planta. leva: quantas estraga
TORRAO = dict(vida=9, vel=.55, morde=8.0, leva=1)        # racha uma maquina e vai embora
BESTA = dict(dano=1, recarga=2.2, alcance=5.0)
CERCA = dict(vida=40, farelo=1, torrao=3)                # dano por segundo que cada um causa nela
DT, CAMINHO, ALVO_BESTA = .1, 14.0, 10.0                 # metros da borda ao alvo; onde fica a besta
RITMO = 0.8                                              # segundos entre um inimigo e outro


def ataque(farelos, torroes, bestas, virote=False, cerca=False):
    fila = [dict(FARELO, tipo='farelo') for _ in range(farelos)]
    passo = max(1, len(fila) // (torroes + 1)) if torroes else 0
    for i in range(torroes): fila.insert((i + 1) * passo + i, dict(TORRAO, tipo='torrao'))
    for i, e in enumerate(fila): e.update(x=-i * RITMO * e['vel'], come=0, fora=False)
    recarga, muro, t = [0.0] * bestas, CERCA['vida'] if cerca else 0, 0.0
    derrotados = plantas = maquinas = 0
    while t < 90 and any(e['vida'] > 0 and not e['fora'] for e in fila):
        t += DT; vivos = [e for e in fila if e['vida'] > 0 and not e['fora']]
        for e in vivos:
            if muro > 0 and 6 <= e['x'] < 6.2: muro -= CERCA[e['tipo']] * DT; continue
            if e['x'] < CAMINHO: e['x'] += e['vel'] * DT; continue
            e['come'] += DT
            if e['come'] >= e['morde']:
                e['fora'] = True
                if e['tipo'] == 'farelo': plantas += e['leva']
                else: maquinas += 1
        for i in range(bestas):
            recarga[i] -= DT
            alvos = [e for e in vivos if e['vida'] > 0 and not e['fora'] and abs(e['x'] - ALVO_BESTA) <= BESTA['alcance']]
            if recarga[i] <= 0 and alvos:
                a = max(alvos, key=lambda e: e['x']); a['vida'] -= BESTA['dano'] * (2 if virote else 1); recarga[i] = BESTA['recarga']
                derrotados += a['vida'] <= 0
    return derrotados, len(fila), plantas, maquinas, t


if __name__ == '__main__':
    casos = [('1o ataque', 4, 0, [(1, 0, 0), (1, 0, 1)]), ('2o ataque', 8, 2, [(1, 0, 0), (1, 0, 1), (2, 0, 0), (2, 0, 1)]),
             ('3o, por lado', 7, 2, [(1, 0, 1), (1, 1, 1), (2, 0, 1), (2, 1, 1)])]
    for nome, f, t, defesas in casos:
        for b, v, c in defesas:
            d, n, p, m, s = ataque(f, t, b, bool(v), bool(c))
            print(f"{nome:13} {b} besta{'s' if b > 1 else ' '}{' + virote' if v else '         '}{' + cerca' if c else '        '}  derruba {d:2} de {n:2}   perde {p} plantas, {m} maquinas   dura {s:4.0f} s")
