extends "res://testes/base.gd"
## As contas da economia, com limites: margem por canteiro e por dia, por minuto de maquina, e o ano inteiro de um jogador automatico.
## Mudou um preco nas tabelas? E aqui que se ve se alguma planta ou receita passou a mandar em tudo, ou se o ano ficou vazio.

const AMIGOS := preload("res://testes/amigos.gd")
const COMECO: Array[Vector2i] = [Vector2i(17, 12), Vector2i(18, 12), Vector2i(19, 12), Vector2i(17, 13), Vector2i(18, 13), Vector2i(19, 13)]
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
		fim[r.sai] = _por_canteiro(r.sai)
	print("       por canteiro-dia: ", fim.keys().map(func(k: String) -> String: return "%s %.1f" % [k, fim[k]]))
	for c in ajustes.cultivos:                  # toda planta tem um uso que rende bem mais que vender crua
		var usos := ajustes.receitas.filter(func(r: Receita) -> bool: return r.entra.has(c.id))
		_certo(not usos.is_empty(), "%s so serve para vender" % c.id)
		var melhor := 0.0
		for r: Receita in usos:
			melhor = maxf(melhor, _por_canteiro(r.sai))
		_certo(melhor >= 1.3 * _por_canteiro(c.id), "%s: cru %.1f, feito %.1f" % [c.id, _por_canteiro(c.id), melhor])
	for r in ajustes.receitas:
		if _multi(r):                           # e o prato rende mais que a media do que entra nele
			var soma := 0.0
			var peso := 0.0
			for id in r.entra:
				soma += _por_canteiro(id) * _custo(id)[0] * r.entra[id]
				peso += _custo(id)[0] * r.entra[id]
			_certo(fim[r.sai] > 1.2 * soma / peso, "%s rende %.1f, os ingredientes soltos %.1f" % [r.sai, fim[r.sai], soma / peso])
	var v := fim.values()
	v.sort()
	_certo(v[-1] <= 1.4 * v[-4], "nenhum produto fica muito acima dos outros: %s" % [v.slice(-4)])
	_certo(v[-1] <= 5.0 * _por_canteiro("repolho"), "o melhor prato contra o repolho cru")


# ------------------------------------------------------------------ o ano
func _viver(dias: int, foco: float, semente := -1, cru := false) -> Dictionary:
	var m := mapa.mundo(ajustes)
	AMIGOS.sozinho(m)
	m.com_ataques = semente >= 0
	m.semente = maxi(0, semente)
	m.comecar(COMECO, "repolho")
	var j := Jogador.new(m, foco)
	j.cru = cru
	var r := {j = j, m = m, ganho = [], falta = [], sonho = [], novo = [], moedas = []}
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
		var quer := _desejos(m).map(func(p: float) -> float: return maxf(0.0, p - m.economia.moedas) / ritmo)
		r.falta.append(quer.min() if not quer.is_empty() else INF)
		r.sonho.append(quer.max() if not quer.is_empty() else 0.0)
		m.dormir()
	return r


## O preco de tudo que ainda da para querer: peca que nao tem, terra, lote.
func _desejos(m: Mundo) -> Array:
	var r := []
	for c in ajustes.construcoes:
		if c.tipo != "vila" and c.festa == "" and not m.tem_peca(c.id) and m.economia.falta_saber(c) == "" and (c.morador == "" or m.vila.nivel(c.morador) >= c.nivel):
			r.append(float(c.preco))
	for id in m.terras.todas():
		if m.terras.alcanca(id):
			r.append(float(m.terras.dados(id).preco))
	if m.lote() > 0:
		r.append(float(m.preco_da_terra()))
	return r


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
	# no fim do ano tem quase tudo, e ainda quer o resto
	_certo(m.terras.vivas.size() - 1 >= 6, "terras revividas: %d de 8" % (m.terras.vivas.size() - 1))
	for id: String in ["moinho", "forno", "tacho", "galinheiro", "curral", "queijeira", "ovelheiro", "tear", "irrigador"]:
		_certo(not m.obras.todas(id).is_empty(), "construiu %s" % id)
	for p in ajustes.pesquisas:
		if not p.custo.has("raspa"):
			_certo(m.economia.sabe.has(p.id), "descobriu %s" % p.id)
	var tudo := 0.0
	var tem := 0.0
	for c in ajustes.construcoes:
		if c.tipo != "vila" and c.festa == "":
			tudo += c.preco
			tem += c.preco if m.tem_peca(c.id) else 0
	for id in m.terras.todas():
		tudo += int(m.terras.dados(id).preco)
		tem += int(m.terras.dados(id).preco) if m.terras.vivas.has(id) else 0
	var renda := _soma(r.ganho.slice(-7)) / 7.0
	print("       em um ano tem %d%% do que se compra; o resto vale %.0f dias de renda" % [roundi(100.0 * tem / tudo), (tudo - tem) / renda])
	_certo(tem >= 0.6 * tudo, "quase tudo: %.0f de %.0f" % [tem, tudo])
	_certo(tudo - tem >= 3.0 * renda, "e ainda quer o resto: faltam %.0f, ganha %.0f por dia" % [tudo - tem, renda])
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


## O mesmo tempo de jogo, com e sem maquina.
func teste_processar_vale_a_pena() -> void:
	var com := _viver(35, 0.6)
	var sem := _viver(35, 0.6, -1, true)
	_mostrar("com maquinas", com)
	_mostrar("so vendendo cru", sem)
	var a := _soma(com.ganho.slice(-14))
	var b := _soma(sem.ganho.slice(-14))
	_certo(a >= 1.4 * b, "nas duas ultimas semanas: %d com maquina, %d vendendo cru" % [a, b])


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
