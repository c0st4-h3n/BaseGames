"""Simulador simples da economia da V0: em que dia cada coisa fica ao alcance do jogador?

Uso: python3 economia_v0.py
Mude os numeros abaixo e rode de novo. E uma conta de planejamento, nao o jogo: ela supoe um jogador
que colhe, abastece as maquinas, pesquisa, compra e replanta uma vez por dia.
"""
SEMENTE = dict(repolho=2, milho=4, abobora=8)
DIAS = dict(repolho=1, milho=2, abobora=3)
VENDA = dict(repolho=8, milho=16, abobora=36, fuba=30, broa=70, doce=64)
PRECO = dict(moinho=60, forno=80, esteira=30, irrigador=70, virote=60, besta=60, cerca=30, enfeite=20)
PESQUISA = dict(forno=dict(fuba=2), esteira=dict(fuba=2), irrigador=dict(doce=2), virote=dict(raspas=6, broa=1))
INICIO = 100
ATAQUES = {3: 4, 6: 10, 9: 18}                       # noite: quantos Ressecados
META = dict(moinho=2, forno=6, esteira=7, irrigador=9, virote=9)   # dia maximo para o jogador mediano
ORDEM = dict(economico=['moinho', 'forno', 'esteira', 'irrigador', 'virote'],
             equilibrado=['moinho', 'forno', 'cerca', 'esteira', 'virote', 'irrigador'],
             defensor=['cerca', 'virote', 'moinho', 'forno', 'esteira', 'irrigador'])


def jogar(perfil, ritmo, perda):
    """ritmo: quanto do ideal a pessoa consegue fazer. perda: parte da plantacao perdida em cada ataque."""
    d, plantas = INICIO, [('repolho', 2)] * 6
    est = dict.fromkeys(('milho', 'abobora', 'fuba', 'broa', 'doce', 'raspas'), 0)
    tem = dict.fromkeys(PRECO, 0); tem['besta'] = 1     # a primeira besta vem de presente
    sabe, dia_de = set(), {}
    guarda_fuba = PESQUISA['forno']['fuba'] + PESQUISA['esteira']['fuba']
    for dia in range(1, 11):
        for c, pronta in plantas:
            if pronta <= dia:
                if c == 'repolho': d += VENDA[c]
                else: est[c] += 1
        plantas = [p for p in plantas if p[1] > dia]
        k = 1 if tem['esteira'] else .45                # sem esteira, abastece a mao e perde tempo de maquina
        if tem['moinho']:
            n = min(est['milho'], int(300 / 15 * k)); est['milho'] -= n; est['fuba'] += n
        if tem['forno']:
            cap = int(300 / 25 * k)
            n = min(est['abobora'], cap); est['abobora'] -= n; est['doce'] += n; cap -= n
            n = min(est['fuba'] // 2, cap); est['fuba'] -= 2 * n; est['broa'] += n
        for nome, custo in PESQUISA.items():
            if nome not in sabe and (nome != 'esteira' or 'forno' in sabe) and all(est[i] >= q for i, q in custo.items()):
                for i, q in custo.items(): est[i] -= q
                sabe.add(nome)
        guardar = dict(milho=0 if dia > 2 and tem['moinho'] else 6, abobora=0 if dia > 6 or tem['forno'] else 3,
                       fuba=0 if 'esteira' in sabe else guarda_fuba, broa=0 if 'virote' in sabe else 1, doce=0 if 'irrigador' in sabe else 2)
        for i, q in guardar.items():
            v = max(0, est[i] - q); d += v * VENDA[i]; est[i] -= v

        def comprar(nome, maximo=1, sobra=24):
            nonlocal d
            if (nome not in PESQUISA or nome in sabe) and tem[nome] < maximo and d - PRECO[nome] >= sobra:
                d -= PRECO[nome]; tem[nome] += 1; dia_de.setdefault(nome if maximo == 1 else f'{nome} {tem[nome]}', dia)
        for nome in ORDEM[perfil]: comprar(nome)
        if dia >= 5: comprar('besta', 2, 24 if perfil == 'defensor' else 64)
        if dia >= 8: comprar('besta', 3)
        if perfil != 'economico': comprar('enfeite', 4, 70)
        vagas = int((10 if dia < 3 else 15 if dia < 5 else 30 if tem['irrigador'] else 20) * ritmo)
        mistura, i = (['repolho', 'milho'] if dia == 1 else ['milho', 'abobora', 'milho', 'repolho']), 0
        while len(plantas) < vagas and d >= SEMENTE['repolho']:
            c = mistura[i % len(mistura)]; i += 1
            if d < SEMENTE[c]: c = 'repolho'
            d -= SEMENTE[c]; plantas.append((c, dia + DIAS[c]))
        if dia in ATAQUES:
            est['raspas'] += int(ATAQUES[dia] * .7); plantas = plantas[int(len(plantas) * perda):]
    return dia_de, d


if __name__ == '__main__':
    for nome, ritmo, perda in (('experiente', 1, 0), ('mediano', .7, .3), ('com dificuldade', .5, .5)):
        for perfil in ORDEM:
            dias, sobra = jogar(perfil, ritmo, perda)
            print(f'{nome:16}{perfil:12} sobra {sobra:5}  ', '  '.join(f'{k}: dia {v}' for k, v in dias.items()))
    ruins = {k: jogar('equilibrado', .7, .3)[0].get(k, 'nunca') for k, m in META.items() if jogar('equilibrado', .7, .3)[0].get(k, 99) > m}
    print('\nMeta do jogador mediano equilibrado:', 'ok' if not ruins else f'FORA {ruins}')
