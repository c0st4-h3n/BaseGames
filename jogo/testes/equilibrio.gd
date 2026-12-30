extends "res://testes/base.gd"
## As contas da economia, com limites: margem por canteiro e por dia, por minuto de maquina, e o ano inteiro de um jogador automatico.
## Mudou um preco nas tabelas? E aqui que se ve se alguma planta ou receita passou a mandar em tudo, ou se o ano ficou vazio.

const COMECO: Array[Vector2i] = [Vector2i(17, 12), Vector2i(18, 12), Vector2i(19, 12), Vector2i(17, 13), Vector2i(18, 13), Vector2i(19, 13)]
const MATERIAL: Array[String] = ["madeira", "pedra", "tijolo"]
var ajustes: Ajustes = load("res://dados/ajustes.tres")
var mapa := Mapa.new()


func _venda(id: String) -> float:
	return ajustes.itens()[id].venda


func _entra(r: Receita) -> float:
	var v := 0.0
	for id in r.entra:
		v += _venda(id) * r.entra[id]
	return v


## O caminho de menos canteiro ate um item: [canteiros vezes dias, moedas de semente].
func _custo(id: String, fundo := 0) -> Array:
	var c := ajustes.cultivo(id)
	if c != null:
		return [float(c.dias), float(c.semente)]
	if _das_familias(id):                       # nao toma canteiro: entra pelo que renderia vendido
		return [0.0, _venda(id)]
	var melhor := [INF, INF]
	if fundo < 6:
		for r in ajustes.receitas:
			if r.sai == id:
				var soma := [0.0, 0.0]
				for x in r.entra:
					var u := _custo(x, fundo + 1)
					soma[0] += u[0] * r.entra[x] / r.quantos_sai
					soma[1] += u[1] * r.entra[x] / r.quantos_sai
				if soma[0] < melhor[0]:
					melhor = soma
	return melhor


## Quanto um item rende por canteiro e por dia, ja descontada a semente.
func _por_canteiro(id: String) -> float:
	var c := _custo(id)
	return (_venda(id) - c[1]) / c[0]


## Ovo, leite e la: quem faz sao as vizinhas.
func _das_familias(id: String) -> bool:
	return ajustes.itens()[id].grupo == "criacao"


func _multi(r: Receita) -> bool:
	return r.entra.size() > 1


# ------------------------------------------------------------------ as tabelas
## Dentro da estacao nenhuma planta ganha em tudo: a barata rende mais por moeda, a demorada mais por canteiro.
func teste_plantas() -> void:
	for e in 4:
		var lista := ajustes.cultivos.filter(func(c: Cultivo) -> bool: return c.estacao == e)
		var cru := {}
		var moeda := {}
		for c: Cultivo in lista:
			cru[c.id] = _por_canteiro(c.id)
			moeda[c.id] = float(c.venda - c.semente) / c.semente / c.dias
			_certo(cru[c.id] >= 5.0 and cru[c.id] <= 13.0, "%s rende %.1f por canteiro-dia" % [c.id, cru[c.id]])
			_certo(c.venda >= 3 * c.semente and c.venda <= 6 * c.semente, "%s: semente %d, venda %d" % [c.id, c.semente, c.venda])
		var rico: String = cru.find_key(cru.values().max())
		var pobre: String = moeda.find_key(moeda.values().max())
		print("       estacao %d  por canteiro-dia %s  por moeda-dia %s" % [e, cru.keys().map(func(k: String) -> String: return "%s %.1f" % [k, cru[k]]), moeda.keys().map(func(k: String) -> String: return "%s %.2f" % [k, moeda[k]])])
		_certo(rico != pobre, "estacao %d: %s ganha em tudo" % [e, rico])
		_certo(cru.values().max() <= 2.0 * cru.values().min(), "estacao %d: uma planta vale o dobro da outra" % e)
	# e as estacoes valem parecido
	var por_estacao := range(4).map(func(e: int) -> float: return ajustes.cultivos.filter(func(c: Cultivo) -> bool: return c.estacao == e).map(func(c: Cultivo) -> float: return _por_canteiro(c.id)).max())
	_certo(por_estacao.max() <= 1.4 * por_estacao.min(), "a melhor planta de cada estacao: %s" % [por_estacao])


## Processar sempre vale mais que vender cru; juntar ingredientes vale mais que vender cada um.
func teste_receitas() -> void:
	var minuto := {}
	for r in ajustes.receitas:
		var ganho := _venda(r.sai) * r.quantos_sai - _entra(r)
		var vezes := _venda(r.sai) * r.quantos_sai / _entra(r)
		_certo(vezes >= (1.45 if _multi(r) else 1.15), "%s de %s so multiplica por %.2f" % [r.sai, Producao.chave(r), vezes])
		_certo(vezes <= 3.0, "%s de %s multiplica por %.2f" % [r.sai, Producao.chave(r), vezes])
		minuto.get_or_add(r.maquina, {})[r.sai + "<" + Producao.chave(r)] = ganho / r.segundos * 60.0
	for maquina: String in minuto:
		var v: Array = minuto[maquina].values()
		print("       %-10s moedas por minuto: %s" % [maquina, minuto[maquina].keys().map(func(k: String) -> String: return "%s %.0f" % [k, minuto[maquina][k]])])
		_certo(v.max() <= 5.0 * v.min(), "%s: a melhor receita rende %.1f vezes a pior" % [maquina, v.max() / v.min()])


## Cada passo a mais na cadeia rende mais por canteiro, e nenhuma cadeia deixa as outras para tras.
func teste_cadeias() -> void:
	var fim := {}
	for r in ajustes.receitas:
		if _custo(r.sai)[0] > 0.0:              # queijo, tecido e pao de queijo nao pedem canteiro
			fim[r.sai] = _por_canteiro(r.sai)
	print("       por canteiro-dia: ", fim.keys().map(func(k: String) -> String: return "%s %.1f" % [k, fim[k]]))
	for c in ajustes.cultivos:                  # toda planta tem um uso que rende bem mais que vender crua
		var usos := ajustes.receitas.filter(func(r: Receita) -> bool: return r.entra.has(c.id))
		if c.id == "repolho":                   # a comida mais barata da mesa: um pe da um jantar, e quem janta faz bem mais
			for x in ajustes.cultivos:
				_certo(c.semente <= x.semente and ajustes.itens()[c.id].porcoes >= ajustes.itens()[x.id].porcoes, "%s alimenta mais barato que o repolho" % x.id)
			for especie: String in Ajustes.familias():
				var f: Dictionary = Ajustes.familias()[especie]
				_certo((int(f.cada[1]) - int(f.cada[0])) * _venda(f.faz) > _venda(c.id), "o jantar da %s paga o repolho" % especie)
			continue
		_certo(not usos.is_empty(), "%s so serve para vender" % c.id)
		var melhor := 0.0
		for r: Receita in usos:
			melhor = maxf(melhor, fim[r.sai])
		_certo(melhor >= 1.3 * _por_canteiro(c.id), "%s: cru %.1f, feito %.1f" % [c.id, _por_canteiro(c.id), melhor])
	for r in ajustes.receitas:
		if _multi(r) and fim.has(r.sai):        # e o prato rende mais que a media do que entra nele
			var soma := 0.0
			var peso := 0.0
			for id in r.entra:
				soma += (_venda(id) - _custo(id)[1]) * r.entra[id]
				peso += _custo(id)[0] * r.entra[id]
			_certo(fim[r.sai] > 1.2 * soma / peso, "%s rende %.1f, os ingredientes soltos %.1f" % [r.sai, fim[r.sai], soma / peso])
	var v := fim.values()
	v.sort()
	_certo(v[-1] <= 1.4 * v[-4], "nenhum produto fica muito acima dos outros: %s" % [v.slice(-4)])
	_certo(v[-1] <= 5.0 * _por_canteiro("repolho"), "o melhor prato contra o repolho cru")


# ------------------------------------------------------------------ o ano
func _viver(dias: int, foco: float, semente := -1, cru := false, sorte := 0) -> Dictionary:
	var m := mapa.mundo(ajustes)
	m.com_ataques = semente >= 0
	m.semente = maxi(sorte, semente)
	m.comecar(COMECO, "repolho")
	var j := Jogador.new(m, foco)
	j.cru = cru
	j.viz = Vizinhanca.new(m)
	j.viz.atencao = 0.3                         # fala com quatro ou cinco vizinhos por dia, em rodizio
	var r := {j = j, m = m, ganho = [], falta = [], sonho = [], novo = [], moedas = [], preso = [], pilha = {}}
	var antes := 0
	var tinha := 0
	for d in dias:
		j.viver_o_dia()
		r.ganho.append(m.contas.ganhou - antes)
		antes = m.contas.ganhou
		r.moedas.append(m.economia.moedas)
		r.novo.append(j.dias.size() - tinha)
		tinha = j.dias.size()
		var ritmo: float = maxf(1.0, r.ganho.slice(-4).reduce(func(a: float, b: float) -> float: return a + b, 0.0) / mini(4, d + 1))
		var quer := _desejos(m, ritmo)
		r.falta.append(quer.min() if not quer.is_empty() else INF)
		r.sonho.append(quer.max() if not quer.is_empty() else 0.0)
		r.preso.append(_preso(m))
		var pede := _ainda_pede(m)
		for id: String in MATERIAL:
			r.pilha[id] = maxi(r.pilha.get(id, 0), m.economia.total(id) - pede.get(id, 0))
		m.dormir()
	return r


## O que falta de material para a proxima terra ou casa que o dinheiro ja paga.
func _preso(m: Mundo) -> Array:
	var r := []
	var obras: Array[Dictionary] = []
	for id in m.vila.presentes():
		var o := m.vila.proxima_obra(id)
		if not o.is_empty() and m.vila.nivel(id) >= int(o.nivel) and m.economia.moedas >= int(o.moedas):
			obras.append(o.custa)
	if m.lote() == 0 and m.vila.chegou(Empreitada.QUEM):
		for id in m.terras.todas():
			if not m.terras.vivas.has(id) and not m.terras.em_obra.has(id) and m.terras.alcanca(id) and m.economia.moedas >= int(m.terras.dados(id).preco):
				obras.append(m.terras.dados(id).get("custa", {}))
				break
	for custa in obras:
		for item: String in custa:
			if item in MATERIAL and m.economia.total(item) < int(custa[item]) and not item in r:
				r.append(item)
	return r


## Tudo que as terras e as casas que faltam ainda vao pedir.
func _ainda_pede(m: Mundo) -> Dictionary:
	var r := {}
	var obras: Array[Dictionary] = []
	for especie: String in Ajustes.familias():
		var casa: Array = Ajustes.familias()[especie].casa
		for x: Dictionary in casa.slice(maxi(0, m.vila.familia(especie) - 1)):
			obras.append(x.custa)
	for id in m.terras.todas():
		if not m.terras.vivas.has(id) and not m.terras.em_obra.has(id):
			obras.append(m.terras.dados(id).get("custa", {}))
	for custa in obras:
		for item: String in custa:
			r[item] = r.get(item, 0) + int(custa[item])
	return r


## Em quantos dias da para ter cada coisa que falta: peca, roupa, terra e lote, juntando o dinheiro e o material. Nada de vizinho que nem chegou.
func _desejos(m: Mundo, ritmo: float) -> Array:
	var r := []
	for c in ajustes.construcoes:
		if c.tipo in ["enfeite", "movel", "chao", "producao"] and c.festa == "" and m.da_epoca(c) and not m.tem_peca(c.id) and m.economia.falta_saber(c) == "" and (c.morador == "" or m.vila.nivel(c.morador) >= c.nivel):
			r.append(_espera(m, c.preco, c.custa, ritmo))
	for x in ajustes.roupas:
		if not m.aparencia.armario.has(x.id) and (x.morador == "" or m.vila.nivel(x.morador) >= x.nivel):
			r.append(_espera(m, x.preco, x.custa, ritmo))
	for id in m.terras.todas():
		if m.terras.alcanca(id):
			r.append(_espera(m, m.terras.dados(id).preco, m.terras.dados(id).get("custa", {}), ritmo))
	if m.lote() > 0:
		r.append(_espera(m, m.preco_da_terra(), {}, ritmo))
	return r.filter(func(d: float) -> bool: return d < INF)


func _espera(m: Mundo, preco: float, custa: Dictionary, ritmo: float) -> float:
	var d := maxf(0.0, preco - m.economia.moedas) / ritmo
	for id: String in custa:
		var falta: int = int(custa[id]) - m.economia.total(id)
		if falta > 0:
			var i: Item = ajustes.itens()[id]
			var por_dia := Vila.rende(m.vila.nivel(i.de), false) if i.grupo == "vila" else 2
			d = maxf(d, float(falta) / por_dia if por_dia > 0 else INF)
	return d


static func _soma(lista: Array) -> float:
	return lista.reduce(func(a: float, b: float) -> float: return a + b, 0.0)


## A maior sequencia de dias em que isto acontece.
static func _seguidos(lista: Array, ruim: Callable) -> int:
	var pior := 0
	var n := 0
	for x: Variant in lista:
		n = n + 1 if ruim.call(x) else 0
		pior = maxi(pior, n)
	return pior


func _mostrar(nome: String, r: Dictionary) -> void:
	var semanas := []
	for s in ceili(r.ganho.size() / 7.0):
		semanas.append(int(_soma(r.ganho.slice(s * 7, s * 7 + 7))))
	print("       %-14s ganho por semana %s  canteiros %d  terras %d  coisas %d" % [nome, semanas, r.m.economia.terra, r.m.terras.vivas.size() - 1, r.j.dias.size()])


func teste_o_ano() -> void:
	var hora := Time.get_ticks_msec()
	var r := _viver(Calendario.ANO, 0.6)
	var durou := Time.get_ticks_msec() - hora
	var j: Jogador = r.j
	var m: Mundo = r.m
	_mostrar("foco 0.60", r)
	print("       um ano em %d ms" % durou)
	_certo(durou < 20000, "um ano em %d ms" % durou) # a meta e 10 s; a folga e para quando rodam varios testes juntos
	# nunca trava
	_certo(_seguidos(r.ganho, func(x: int) -> bool: return x == 0) <= 3, "dias seguidos sem vender: %s" % [r.ganho])
	# sempre ha um proximo desejo perto, e um grande longe
	var perto: int = r.falta.filter(func(x: float) -> bool: return x <= 3.0).size()
	_certo(perto >= Calendario.ANO * 0.95, "o proximo desejo a ate 3 dias: %d de %d dias" % [perto, Calendario.ANO])
	_certo(_seguidos(r.novo, func(x: int) -> bool: return x == 0) <= 4, "dias seguidos sem nada novo: %s" % [r.novo])
	var sonha: int = r.sonho.slice(0, 50).filter(func(x: float) -> bool: return x >= 1.0).size()
	_certo(sonha >= 45, "dias com um sonho a mais de um dia: %d de 50. %s" % [sonha, r.sonho.map(func(x: float) -> float: return snappedf(x, 0.1))])
	# a renda cresce, sem disparar
	var s := range(8).map(func(i: int) -> float: return _soma(r.ganho.slice(i * 7, i * 7 + 7)))
	_certo(s[1] > s[0] and s[3] > s[1], "o primeiro mes cresce")
	_certo(s.max() <= 3.0 * s[3], "do segundo mes em diante nao dispara: %s" % [s])
	# no fim do ano tem a maior parte das coisas, e o que falta e o mais caro: sonho para os outros anos
	_certo(m.terras.vivas.size() - 1 >= 4, "terras revividas: %d de 8" % (m.terras.vivas.size() - 1))
	for id: String in ["moinho", "forno", "tacho", "granja", "leiteria", "queijeira", "fiacao", "tear", "irrigador"]:
		_certo(not m.obras.todas(id).is_empty(), "construiu %s" % id)
	for p in ajustes.pesquisas:
		if not p.custo.has("raspa"):
			_certo(m.economia.sabe.has(p.id), "descobriu %s" % p.id)
	var t := _tem(m)
	var renda := _soma(r.ganho.slice(-7)) / 7.0
	print("       em um ano tem %d de %d coisas; as que faltam valem %.0f dias de renda. Amizade %d de 60" % [t.tem, t.todas, t.falta / renda, m.vila.total()])
	# a roupa do nivel 5 e premio de amizade para a vida toda: no primeiro ano ninguem chega la, e ela nao entra nesta conta
	var do_ano: int = t.todas - ajustes.roupas.filter(func(x: Roupa) -> bool: return x.nivel >= 5).size()
	_certo(m.vila.niveis.values().max() < 5, "nivel 5 ja no primeiro ano: %s" % m.vila.niveis)
	# a sorte da banca e das visitas muda o ano: em dezesseis sementes ele acaba com 67 a 77 coisas, 72 na media. Uma so diria pouco
	var media: float = (t.tem + _soma([1, 2, 3].map(func(x: int) -> float: return _tem(_viver(Calendario.ANO, 0.6, -1, false, x).m).tem))) / 4.0
	_certo(media >= 0.55 * do_ano, "a maior parte: %.1f de %d" % [media, do_ano])
	_certo(t.falta >= 14.0 * renda, "e ainda quer o resto: faltam %.0f, ganha %.0f por dia" % [t.falta, renda])
	# nada manda em tudo
	var total := _soma(j.vendas.values())
	var partes := {}
	for id in j.vendas:
		partes[id] = j.vendas[id] / total
	var ordem := partes.keys()
	ordem.sort_custom(func(a: String, b: String) -> bool: return partes[a] > partes[b])
	print("       de onde veio o dinheiro: ", ordem.slice(0, 10).map(func(id: String) -> String: return "%s %.0f%%" % [id, partes[id] * 100.0]))
	_certo(partes[ordem[0]] <= 0.35, "%s deu %.0f%% do dinheiro" % [ordem[0], partes[ordem[0]] * 100.0])
	_certo(ordem.filter(func(id: String) -> bool: return partes[id] >= 0.03).size() >= 7, "pelo menos sete coisas valem a pena")


## Quantas das coisas que se compram ja tem, e quanto custam as outras.
func _tem(m: Mundo) -> Dictionary:
	var r := {tem = 0, todas = 0, falta = 0.0}
	var conta := func(ja: bool, preco: float) -> void:
		r.todas += 1
		r.tem += int(ja)
		r.falta += 0.0 if ja else preco
	for c in ajustes.construcoes:
		if c.tipo not in ["vila", "defesa"] and c.festa == "": # aqui nao tem ataque: ninguem compra defesa
			conta.call(m.tem_peca(c.id), c.preco)
	for x in ajustes.roupas:
		conta.call(m.aparencia.armario.has(x.id), x.preco)
	for id in m.terras.todas():
		conta.call(m.terras.vivas.has(id), m.terras.dados(id).preco)
	return r


## Tres anos: o dinheiro nunca vira um numero que nao serve para nada, e o que os vizinhos fazem tem uso.
func teste_tres_anos() -> void:
	var r := _viver(3 * Calendario.ANO, 0.7)
	var m: Mundo = r.m
	_mostrar("tres anos", r)
	var de_epoca := ajustes.construcoes.filter(func(c: Construcao) -> bool: return c.estacao >= 0 and not m.tem_peca(c.id)).map(func(c: Construcao) -> String: return c.id)
	_igual(de_epoca, [], "enfeite de estacao que ele nao conseguiu em tres anos")
	var premios := ajustes.roupas.filter(func(x: Roupa) -> bool: return x.nivel >= 5)
	var ganhou := premios.filter(func(x: Roupa) -> bool: return m.aparencia.armario.has(x.id)).size()
	print("       roupas do nivel 5: %d de %d" % [ganhou, premios.size()])
	_certo(ganhou >= 3, "em tres anos da para vestir o que os amigos do peito ensinam: %d" % ganhou)
	for i in 6:
		var d: int = (i + 1) * Calendario.ANO / 2 - 1
		print("       dia %3d: ganha %4d por dia, %5d moedas, proximo desejo a %.1f dias, o maior a %.1f" % [d + 1, _soma(r.ganho.slice(d - 13, d + 1)) / 14.0, r.moedas[d], r.falta[d], r.sonho[d]])
	_certo(_seguidos(r.ganho, func(x: int) -> bool: return x == 0) <= 4, "nunca trava")
	var perto: int = r.falta.filter(func(x: float) -> bool: return x <= 3.0).size()
	_certo(perto >= 0.85 * r.falta.size(), "o proximo desejo a ate 3 dias: %d de %d dias" % [perto, r.falta.size()])
	_certo(r.falta.slice(0, -7).max() < INF, "sempre ha um proximo desejo, ate a ultima semana: %d" % r.falta.find(INF))
	var renda := _soma(r.ganho.slice(-28)) / 28.0
	_certo(r.moedas.max() <= 12.0 * renda, "o maior monte de moedas, %d, vale mais de doze dias de %.0f" % [r.moedas.max(), renda])
	_certo(renda <= 3.0 * _soma(r.ganho.slice(28, 56)) / 28.0, "a renda nao dispara: %.0f" % renda)
	var sobra := {}
	for id: String in ["ferragem", "muda", "palha", "linha", "tinta"] + MATERIAL:
		sobra[id] = m.economia.total(id)
		_certo(sobra[id] <= 120, "%s sobrando: %d" % [id, sobra[id]])
	print("       sobrou: ", sobra)
	_igual(m.vila.estado.size(), 16, "os dezesseis moram aqui")
	for especie: String in Ajustes.familias():
		_igual(m.vila.familia(especie), 4, "a familia da %s esta completa" % especie)
	_igual(m.terras.vivas.size() - 1, 8, "e todas as terras abriram")
	# depois da ultima terra ainda ha o que juntar, e o dinheiro nao fica parado
	var caras := m.terras.todas().map(func(id: String) -> int: return m.terras.dados(id).preco)
	_certo(ajustes.construcoes.any(func(c: Construcao) -> bool: return c.tipo == "enfeite" and c.preco > caras.max()), "um enfeite mais caro que a ultima terra")
	print("       no fim: %d moedas paradas, %.1f dias de renda" % [r.moedas[-1], r.moedas[-1] / renda])
	_certo(r.moedas[-1] <= 6.0 * renda, "no fim sobram %d moedas, mais de seis dias de %.0f" % [r.moedas[-1], renda])


## Madeira, pedra e tijolo: quem ja tem o dinheiro nao fica parado por causa deles, e o que sobra sempre tem onde usar.
func teste_material() -> void:
	for foco: float in [0.3, 0.6]:
		var r := _viver(Calendario.ANO, foco)
		for item in MATERIAL:
			var parado := _seguidos(r.preso, func(x: Array) -> bool: return item in x)
			_certo(parado <= 6, "foco %.1f: %d dias seguidos com dinheiro e sem %s" % [foco, parado, item])
		print("       foco %.1f: o maior monte alem do que as obras pedem %s, dias com dinheiro e sem material %d" % [foco, r.pilha, r.preso.filter(func(x: Array) -> bool: return not x.is_empty()).size()])
		_certo(r.pilha.values().max() <= 60, "um monte sem uso: %s" % r.pilha)
	for item in MATERIAL:                       # e depois da ultima terra e da ultima casa?
		var usos := ajustes.construcoes.filter(func(c: Construcao) -> bool: return c.custa.has(item) and not c.unica and c.tipo in ["enfeite", "movel", "chao"])
		_certo(usos.size() >= 3 and usos.any(func(c: Construcao) -> bool: return c.lote > 1), "%s serve para %d enfeites" % [item, usos.size()])


## O mesmo tempo de jogo, com e sem maquina.
func teste_processar_vale_a_pena() -> void:
	var com := _viver(35, 0.6)
	var sem := _viver(35, 0.6, -1, true)
	_mostrar("com maquinas", com)
	_mostrar("so vendendo cru", sem)
	var a := _soma(com.ganho.slice(-14))
	var b := _soma(sem.ganho.slice(-14))
	_certo(a >= 1.4 * b, "nas duas ultimas semanas: %d com maquina, %d vendendo cru" % [a, b])


## A primeira terra: perto do dia 13 para quem joga pouco, e nunca antes do 9 para quem joga sempre.
func teste_a_primeira_terra() -> void:
	var viva := {}
	for foco: float in [0.3, 0.6]:
		viva[foco] = range(4).map(func(sorte: int) -> int: return _viver(20, foco, -1, false, sorte).j.dias.get("viva_sul", 99))
	print("       a primeira terra viva no dia: joga pouco %s, normal %s" % [viva[0.3], viva[0.6]])
	_certo(_soma(viva[0.3]) / 4.0 <= 14.0, "quem joga pouco: %s" % [viva[0.3]])
	_certo(viva[0.6].min() >= 9 and _soma(viva[0.6]) <= _soma(viva[0.3]), "quem joga sempre: %s" % [viva[0.6]])


## Quem joga pouco tambem chega longe, e quem apanha dos Ressecados nao trava.
func teste_ninguem_fica_para_tras() -> void:
	var calmo := _viver(28, 0.3)
	_mostrar("foco 0.30", calmo)
	_certo(_seguidos(calmo.ganho, func(x: int) -> bool: return x == 0) <= 4, "calmo: %s" % [calmo.ganho])
	_certo(calmo.m.terras.vivas.size() >= 2 and calmo.m.producao.e_maquina(calmo.m.obras.todas("forno")[0]), "em um mes, forno e uma terra viva")
	for semente in 2:
		var r := _viver(21, 0.6, semente)
		_mostrar("com ataques %d" % semente, r)
		_certo(_seguidos(r.ganho, func(x: int) -> bool: return x == 0) <= 4, "atacado: %s" % [r.ganho])
		_certo(_soma(r.ganho.slice(-7)) > 2.0 * _soma(r.ganho.slice(0, 7)), "e continua crescendo: %s" % [r.ganho])
