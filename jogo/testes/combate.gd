extends "res://testes/base.gd"
## Muitas noites de ataque com defesas diferentes: limites do estrago e quanto cada defesa ajuda.

var ajustes: Ajustes = load("res://dados/ajustes.tres")
var mapa := Mapa.new()


## Uma fazenda de meio de partida: 24 plantas, moinho, forno e, se pedir, defesa.
func _fazenda(bestas: Array = [], cercas: Array = [], semente := 7) -> Mundo:
	var m := mapa.mundo(ajustes)
	m.semente = semente
	m.economia.terra = 36
	for y in 4:
		for x in 6:
			var q := Vector2i(16 + x, 12 + y)
			m.abrir(q)
			m.cultivos.plantar(q, "milho")
	for p in m.economia.pecas:
		m.economia.pecas[p] = 200
	_certo(m.construir("moinho", Vector2i(16, 9)) and m.construir("forno", Vector2i(20, 9)), "maquinas no lugar")
	for b: Vector2i in bestas:
		_certo(m.construir("besta", b), "besta em %s: %s" % [b, m.impede("besta", b)])
	for c: Vector2i in cercas:
		_certo(m.construir("cerca", c), "cerca em %s: %s" % [c, m.impede("cerca", c)])
	return m


## Leva ate o anoitecer do dia pedido e roda o ataque inteiro. Devolve o estrago.
func _noite(m: Mundo, dia: int, cada := Callable()) -> Dictionary:
	m.relogio.dia = dia
	m.relogio.passos = m.relogio.duracao_dia - 1
	m.passo()
	_certo(m.ataque != null, "era para ter ataque no dia %d" % dia)
	while m.em_ataque():
		m.passo()
		if cada.is_valid():
			cada.call(m)
	return m.estrago


func teste_limites() -> void:
	var pior := 0
	var piores_maquinas := 0
	var longo := 0
	for s in 40:
		for qual: int in [1, 2, 3]:
			var m := _fazenda([], [], s)
			var moedas := m.economia.moedas
			var e := _noite(m, Ataque.dia_do(s, qual))
			pior = maxi(pior, e.plantas)
			piores_maquinas = maxi(piores_maquinas, e.maquinas)
			longo = maxi(longo, m.ataque.passos)
			if m.economia.moedas != moedas or m.obras.todas("moinho").size() != 1:
				_certo(false, "mexeu no que nao podia")
			for i in m.ataque.pos.size():
				if m.ataque.estado[i] != Ataque.Estado.FORA:
					_certo(false, "semente %d: %d ainda na fazenda" % [s, i])
	_certo(pior <= 12, "no maximo metade das 24 plantas, foram %d" % pior)
	_certo(pior >= 8, "sem defesa, o ataque doi: %d" % pior)
	_igual(piores_maquinas, 2, "as duas maquinas racham sem defesa")
	_certo(longo <= 600, "cabe na noite: %d" % longo)
	print("       sem defesa: ate %d plantas e %d maquinas, ate %d passos" % [pior, piores_maquinas, longo])


## O ano inteiro sem defesa, com todos os tipos: doi, mas nunca passa dos limites.
func teste_limites_do_ano() -> void:
	var pior := {plantas = 0, maquinas = 0, itens = 0, passos = 0}
	for s in 10:
		for qual in range(4, 13):
			var m := _fazenda([], [], s)
			for id: String in ["milho", "broa", "doce"]:
				m.economia.caixote[id] = 4
			var e := _noite(m, Ataque.dia_do(s, qual))
			for k: String in ["plantas", "maquinas", "itens"]:
				pior[k] = maxi(pior[k], e[k])
			pior.passos = maxi(pior.passos, m.ataque.passos)
			_certo(e.plantas <= 12 and e.itens <= 5 and e.maquinas <= 2, "semente %d ataque %d: %s" % [s, qual, e])
			_certo(12 - e.itens == Economia.soma(m.economia.caixote) and m.ataque.vivos() == 0, "o que falta no caixote e o que contou")
	_certo(pior.plantas == 12 and pior.itens >= 2 and pior.passos <= 600, "e doi: %s" % pior)
	print("       no ano, sem defesa: %s" % pior)


func teste_ninguem_atravessa() -> void:
	var ruim := []
	for s in 25:
		var cercas := []
		for x in range(14, 25):
			for y: int in [11, 17]:
				if s % 2 == 0:
					cercas.append(Vector2i(x, y))
		var m := _fazenda([], cercas, s)
		_certo(m.construir("casa_tatu", Vector2i(26, 13)) and m.construir("mesa", Vector2i(8, 13)) and m.construir("fonte", Vector2i(18, 18)), "casa, mesa e fonte no lugar")
		for x in range(11, 14):
			_certo(m.construir("caminho_terra", Vector2i(x, 15)), "caminho no lugar")
		_noite(m, Ataque.dia_do(s, [3, 7][s / 2 % 2]), func(w: Mundo) -> void:
			for i in w.ataque.pos.size():
				if not w.ataque.na_fazenda(i) and w.ataque.estado[i] != Ataque.Estado.CAINDO:
					continue
				var q := Grade.quadrado(w.ataque.pos[i])
				if not w.terras.viva(q):         # ainda vindo de fora
					continue
				var o := w.obras.em(q)
				var barra: bool = not o.is_empty() and not o.id in ["esteira", "caminho_terra"] and not o.get("caida", false)
				if w.ataque.tipo[i] == Ataque.Tipo.POEIRA and not o.is_empty() and o.id in ["cerca", "fonte"]:
					barra = false                # essa voa por cima
				if not w.chao.livre(q) or barra:
					ruim.append([s, i, q, o.get("id", "")]))
	_igual(ruim.slice(0, 5), [], "%d passos dentro de alguma coisa" % ruim.size())


func teste_defesa_ajuda() -> void:
	var soma := {}
	var bestas := {nenhuma = [], uma = [Vector2i(22, 11)], duas = [Vector2i(22, 11), Vector2i(15, 11)], quatro = [Vector2i(22, 11), Vector2i(15, 11), Vector2i(23, 16), Vector2i(14, 16)]}
	for nome: String in bestas:
		for virote: int in [0, 1]:
			var linha := []
			for qual: int in [1, 2, 3]:
				var t := [0.0, 0.0, 0.0]
				for s in 12:
					var m := _fazenda(bestas[nome], [], s)
					m.economia.pecas.virote = virote
					var e := _noite(m, Ataque.dia_do(s, qual))
					t = [t[0] + e.cairam / 12.0, t[1] + e.plantas / 12.0, t[2] + e.maquinas / 12.0]
				linha.append("%.1f cairam, %.1f plantas, %.1f maq" % t)
				soma["%s%d%d" % [nome, virote, qual]] = t
			print("       %-8s virote %d | %s" % [nome, virote, " | ".join(linha)])
	for qual: int in [1, 2, 3]:
		_certo(soma["nenhuma0%d" % qual][1] > soma["duas0%d" % qual][1], "duas bestas salvam plantas no ataque %d" % qual)
	_certo(soma.quatro13[0] >= 11.0 * 12.0 / 18.0, "defesa boa segura o terceiro ataque")


# ------------------------------------------------------------------ cada tipo e cada defesa, com a onda escolhida
func _vem(m: Mundo, quem: Dictionary, cada := Callable()) -> Dictionary:
	var onda := {dia = m.relogio.dia, semente = 11, qual = 1, lados = [1], farelos = 0, torroes = 0, cascas = 0, poeiras = 0, grandao = "", vida_grandao = 0}
	onda.merge(quem, true)
	m.relogio.passos = m.relogio.duracao_dia
	m._vir(onda)
	while m.em_ataque():
		m.passo()
		if cada.is_valid():
			cada.call(m)
	return m.estrago


## Junta os fatos com estes nomes: [passo, fato].
func _ouvir(nomes: Array, onde: Array) -> Callable:
	return func(w: Mundo) -> void:
		for f in w.ataque.fatos:
			if f.nome in nomes:
				onde.append([w.ataque.passos, f.duplicate()])


func teste_casca() -> void:
	for virote: int in [0, 1]:
		var m := _fazenda([Vector2i(22, 13)])
		m.economia.pecas.virote = virote
		var ouviu := []
		var e := _vem(m, {cascas = 1}, _ouvir([&"descascou", &"acertou", &"caiu"], ouviu))
		var nomes := ouviu.map(func(x: Array) -> StringName: return x[1].nome)
		_igual(nomes, [&"descascou", &"acertou", &"caiu"] if virote else [&"descascou", &"acertou", &"acertou", &"caiu"], "virote %d: a primeira so quebra a casca" % virote)
		_igual([e.cairam, m.ataque.casca[0]], [1, 0], "e depois cai como os outros")
	var sozinha := _vem(_fazenda(), {cascas = 3})
	_igual(sozinha.plantas, 3, "sem defesa, come como um Farelo")


## A Vila de agora ainda pode ser so o gancho, sem mesa nem banca: para o teste, empresta as duas.
func _com_mesa(m: Mundo) -> void:
	if not m.vila.get("mesa") is Dictionary:
		var g := GDScript.new()
		g.source_code = "extends Vila\nvar mesa: Dictionary[String, int] = {}\nvar banca: Dictionary[String, int] = {}\n"
		g.reload()
		m.vila = g.new(m.ajustes, m.economia, m.relogio, m.obras, m.terras)


func teste_poeira_leva_e_solta() -> void:
	var cercado := []
	for x in range(13, 24):
		cercado.append_array([Vector2i(x, 11), Vector2i(x, 17)])
	for y in range(12, 17):
		cercado.append_array([Vector2i(13, y), Vector2i(23, y)])
	# cada lugar de onde ela leva
	for de: String in ["caixote", "mesa", "banca"]:
		var m := _fazenda([], cercado)
		_com_mesa(m)
		if de != "caixote":
			_certo(m.construir(de, Vector2i(20, 18)), "%s no lugar" % de)
		m.estoque(de)["milho"] = 2
		m.estoque(de)["broa"] = 3
		var ouviu := []
		var e := _vem(m, {poeiras = 1}, _ouvir([&"pegou", &"levou", &"quebrou"], ouviu))
		_igual(ouviu.map(func(x: Array) -> StringName: return x[1].nome), [&"pegou", &"levou"], "%s: passou por cima das cercas" % de)
		_igual([ouviu[0][1].de, ouviu[0][1].item, ouviu[1][1].item, ouviu[1][1].de], [de, "broa", "broa", de], "%s: leva do que mais tem" % de)
		_igual([e.itens, m.estoque(de)["broa"], m.estoque(de)["milho"]], [1, 2, 2], "%s: um so" % de)
	# acertada, larga; e de manha o item esta de volta
	var m := _fazenda([Vector2i(17, 7), Vector2i(14, 10)])
	m.economia.caixote.broa = 3
	var ouviu := []
	var viu := []
	var e := _vem(m, {poeiras = 1}, func(w: Mundo) -> void:
		_ouvir([&"pegou", &"soltou", &"levou"], ouviu).call(w)
		if w.ataque.carga[0]:
			viu.append(w.carga_de(0)))
	if ouviu.size() == 2:
		_igual([ouviu[1][1].nome, e.itens, e.devolveu, m.economia.caixote.broa, viu[0]], [&"soltou", 0, 1, 2, "broa"], "largou no chao")
	else:
		_igual([ouviu.size(), e.itens], [0, 0], "caiu antes de pegar")
	m.dormir()
	_igual(m.economia.caixote.broa, 3, "de manha volta para o caixote")
	_igual(_vem(_fazenda(), {poeiras = 3}).itens, 0, "sem nada para levar, vai embora")
	# muitas: o limite da noite continua cinco
	m = _fazenda()
	m.economia.caixote.milho = 40
	_igual([_vem(m, {poeiras = 9}).itens, m.economia.caixote.milho], [5, 35], "no maximo cinco itens por noite")


## A Poeira que pega o ultimo item, e o caixote que esvazia pela esteira antes dela chegar.
func teste_poeira_sem_item() -> void:
	var m := _fazenda()
	m.economia.caixote.milho = 1
	var e := _vem(m, {poeiras = 3}, func(w: Mundo) -> void:
		if w.ataque.passos == 5:
			w.economia.caixote.milho = 0)
	_igual([e.itens, m.economia.caixote.milho], [0, 0], "nunca fica devendo")


func teste_grandao_primavera() -> void:
	var bestas := [Vector2i(22, 11), Vector2i(23, 13), Vector2i(22, 15), Vector2i(24, 11), Vector2i(24, 15)]
	var m := _fazenda(bestas)
	var ouviu := []
	var e := _vem(m, {grandao = "primavera", vida_grandao = 14}, _ouvir([&"filhote", &"caiu", &"entrou"], ouviu))
	_igual(ouviu.filter(func(x: Array) -> bool: return x[1].nome == &"filhote").size(), 3, "solta tres Farelos ao cair")
	_igual([e.vieram, e.venceu, m.ataque.pos.size(), m.ataque.antes.size(), m.ataque.sustos.size()], [4, true, 4, 4, 4], "e eles contam")
	var tinha: int = m.economia.pecas.trofeu_grandao
	m.dormir()
	_igual([m.economia.mochila.raspa, m.economia.pecas.trofeu_grandao], [e.cairam + Ataque.RASPAS_GRANDAO, tinha + 1], "raspas a mais e o trofeu")
	for outra: String in ["verao", "outono", "inverno"]:
		m = _fazenda(bestas)
		m.economia.pecas.virote = 1
		_igual([_vem(m, {grandao = outra, vida_grandao = 14}).vieram, m.estrago.venceu], [1, true], "o do %s cai sozinho" % outra)


func teste_grandao_verao_corre() -> void:
	var chegou := {}
	for qual: String in ["primavera", "verao"]:
		var ouviu := []
		_vem(_fazenda(), {grandao = qual, vida_grandao = 20}, _ouvir([&"rachou"], ouviu))
		_igual(ouviu.size(), 1, "racha uma maquina e vai embora")
		chegou[qual] = ouviu[0][0] - 60
	_certo(chegou.verao < chegou.primavera * 0.7, "o do verao chega bem antes: %s" % chegou)


## O do outono e os Torroes largam as maquinas e vao atras dos enfeites, que de manha voltam.
func teste_grandao_outono_gosta_de_enfeite() -> void:
	var m := _fazenda()
	for x in 10:
		_certo(m.construir("vaso", Vector2i(23 + x % 5, 13 + x / 5 * 3)), "vaso %d no lugar" % x)
	_certo(m.construir("fonte", Vector2i(21, 18)), "fonte, de dois quadrados")
	var e := _vem(m, {grandao = "outono", vida_grandao = 30, torroes = 2})
	_igual(e.maquinas, 0, "nenhuma maquina")
	_certo(e.enfeites >= 6 and e.enfeites <= 9, "derruba ate tres cada: %d" % e.enfeites)
	m.dormir()
	_certo(m.obras.feitas.values().all(func(o: Dictionary) -> bool: return not o.get("caida", false)), "de manha esta tudo de pe")


func teste_grandao_inverno_congela() -> void:
	var m := _fazenda([Vector2i(23, 13), Vector2i(20, 16)])
	var ouviu := []
	_vem(m, {grandao = "inverno", vida_grandao = 60, farelos = 6}, _ouvir([&"congelou", &"atirou"], ouviu))
	var gelos := ouviu.filter(func(x: Array) -> bool: return x[1].nome == &"congelou")
	_certo(gelos.size() >= 2, "congelou %d vezes" % gelos.size())
	for g: Array in gelos:
		_igual(ouviu.filter(func(x: Array) -> bool: return x[1].nome == &"atirou" and x[1].q == g[1].q and x[0] > g[0] and x[0] < g[0] + Ataque.GELO).size(), 0, "por cinco segundos ela nao atira")


## Nunca fica sem o que fazer nem trava: sem maquina vai na cerca, sem cerca no vaso, sem nada faz cara feia para o caixote.
func teste_grandao_sem_alvo() -> void:
	for caso: Array in [[["cerca", 5], "cercas"], [["vaso", 5], "enfeites"], [["cerca", 0], ""]]:
		var m := mapa.mundo(ajustes)
		m.economia.pecas[caso[0][0]] = 9
		for x: int in caso[0][1]:
			m.construir(caso[0][0], Vector2i(18 + x, 14))
		var e := _vem(m, {grandao = "verao", vida_grandao = 30})
		_igual(m.ataque.vivos(), 0, "foi embora")
		if caso[1] != "":
			_igual(e[caso[1]], 3, "derrubou tres: %s" % caso[1])
		else:
			_igual([e.plantas, e.maquinas, e.itens, e.cercas, e.enfeites], [0, 0, 0, 0, 0], "e nao estragou nada")


func teste_isca() -> void:
	var perdeu := [0, 0]
	for com in 2:
		for s in 8:
			var m := _fazenda([Vector2i(23, 12)])
			if com:
				_certo(m.construir("isca", Vector2i(25, 13)), "isca no lugar")
			perdeu[com] += _vem(m, {farelos = 9, semente = s}).plantas
	_certo(perdeu[1] * 2 < perdeu[0], "com a isca perde menos da metade: %s" % [perdeu])
	var m := _fazenda()
	m.construir("isca", Vector2i(24, 13))
	var ouviu := []
	var e := _vem(m, {farelos = 1}, _ouvir([&"quebrou", &"mordeu", &"comeu"], ouviu))
	var caiu: Array = ouviu.filter(func(x: Array) -> bool: return x[1].nome == &"quebrou")
	_certo(caiu.size() == 1 and absi(caiu[0][0] - ouviu[0][0] - 245) < 12, "aguenta 25 segundos de um Farelo: %s" % [caiu])
	_igual([e.iscas, e.enfeites, e.cercas, e.plantas, m.obras.em(Vector2i(24, 13)).get("caida")], [1, 0, 0, 1, true], "conta separado, e so depois ele vai para a planta")
	m.dormir()
	_certo(not m.obras.em(Vector2i(24, 13)).has("caida"), "de manha a isca volta")


func teste_esguicho() -> void:
	var tempo := []
	for com in 2:
		var m := _fazenda()
		if com:
			_certo(m.construir("esguicho", Vector2i(25, 8)), "esguicho no lugar")
		var ouviu := []
		var fora := [0]
		_vem(m, {torroes = 1}, func(w: Mundo) -> void:
			_ouvir([&"rachou"], ouviu).call(w)
			var a := w.ataque
			if a.estado[0] == Ataque.Estado.ANDANDO and a.tempo[0] > 0.15:
				var anda := a.pos[0].distance_to(a.antes[0]) / Ataque.PASSO
				var perto: bool = com == 1 and a.antes[0].distance_to(Grade.centro(Vector2i(25, 8))) <= Ataque.RAIO_ESGUICHO
				fora[0] += int(absf(anda - ajustes.passo_torrao * (Ataque.AGUA if perto else 1.0)) > 0.02 or a.molhado[0] != int(perto)))
		_igual(fora[0], 0, "a velocidade certa em cada passo")
		tempo.append(ouviu[0][0])
	_certo(tempo[1] > tempo[0] + 40, "a agua atrasa: %s" % [tempo])


## O que e da vila nao estraga: casa, mesa, banca e caminho. Casa tambem barra, e disso cuida `ninguem_atravessa`.
func teste_vila_nao_estraga() -> void:
	for s in 6:
		var m := mapa.mundo(ajustes)
		m.semente = s
		for x: Array in [["casa_capivara", 14, 12], ["casa_tatu", 20, 12], ["mesa", 18, 16], ["banca", 21, 16], ["caminho_pedra", 18, 13]]:
			m.economia.pecas[x[0]] = 1
			_certo(m.construir(x[0], Vector2i(x[1], x[2])), "%s no lugar" % x[0])
		var antes := JSON.stringify(m.para_dados(false).obras)
		var e := _noite(m, Ataque.dia_do(s, 8))
		_igual([e.maquinas, e.cercas, e.enfeites, e.plantas], [0, 0, 0, 0], "nada para estragar")
		_igual(JSON.stringify(m.para_dados(false).obras), antes, "tudo como estava")


## O Torrao racha o cercado, mas o bicho nunca se machuca: nada do que e dele muda, e consertando volta tudo.
func teste_criacao() -> void:
	for id: String in ["galinheiro", "curral", "ovelheiro"]:
		var m := mapa.mundo(ajustes)
		m.economia.pecas[id] = 1
		_certo(m.construir(id, Vector2i(18, 13)), "%s no lugar" % id)
		var o := m.obras.em(Vector2i(18, 13))
		o["bicho"] = "Mimosa"
		o.saida["ovo"] = 2
		var antes := o.duplicate(true)
		var e := _vem(m, {torroes = 2})
		_igual([e.maquinas, o.rachada], [1, true], "%s rachou" % id)
		o.rachada = false
		_igual(o, antes, "%s: so a madeira" % id)


## Com as oito terras vivas, eles vem de mais longe, e a noite cabe do mesmo jeito.
func teste_fazenda_inteira() -> void:
	var soma := [0.0, 0.0, 0.0]
	var longo := 0
	var us: Array[int] = []
	for s in 8:
		var m := _fazenda([Vector2i(22, 11), Vector2i(15, 11), Vector2i(23, 16), Vector2i(14, 16)] if s % 2 else [], [], s)
		for t in m.terras.todas():
			m.terras.vivas[t] = true
		m.economia.caixote.broa = 9
		var hora := [Time.get_ticks_usec()]
		var e := _noite(m, Ataque.dia_do(s, 9), func(_w: Mundo) -> void:
			var agora := Time.get_ticks_usec()
			us.append(agora - hora[0])
			hora[0] = agora)
		longo = maxi(longo, m.ataque.passos)
		_igual(m.ataque.vivos(), 0, "todos foram embora")
		if s % 2 == 0:
			soma = [soma[0] + e.plantas / 4.0, soma[1] + e.maquinas / 4.0, soma[2] + e.itens / 4.0]
	_certo(soma[0] >= 8.0 and soma[0] <= 12.0 and soma[1] >= 1.0, "chegam a tempo de estragar: %s" % [soma])
	_certo(longo <= 600, "cabe na noite: %d" % longo)
	us.sort()
	print("       mapa inteiro: %s de estrago, ate %d passos; por passo, o do meio leva %d us, 1 em 100 leva %d, o pior %d" % [soma, longo, us[us.size() / 2], us[us.size() * 99 / 100], us[-1]])
	# roca numa terra nova, longe do meio: eles vao la
	var m := mapa.mundo(ajustes)
	m.terras.vivas["leste"] = true
	m.economia.terra = 36
	var plantou := 0
	for y in range(6, 18):
		for x in range(34, 44):
			if plantou < 12 and m.abrir(Vector2i(x, y)):
				m.cultivos.plantar(Vector2i(x, y), "milho")
				plantou += 1
	_igual([plantou, _vem(m, {farelos = 8, lados = [3]}).plantas], [12, 6], "a roca longe tambem e deles, ate a metade")


## O mapa de distancias refeito so onde mudou da a mesma conta que refazer inteiro.
func teste_campo_em_pedacos() -> void:
	var s := RandomNumberGenerator.new()
	var iguais := 0
	for rodada in 6:
		s.seed = rodada
		var peso := Campo.vazio()
		var livres := PackedInt32Array()
		for y in range(-12, 36):
			for x in range(-16, 48):
				if s.randf() > 0.15:
					peso[Campo.lugar(Vector2i(x, y))] = [1, 1, 1, 1, 1, 9, 4][s.randi_range(0, 6)]
					livres.append(Campo.lugar(Vector2i(x, y)))
		var alvos: Dictionary[int, int] = {}
		for k in 20:
			alvos[livres[s.randi_range(0, livres.size() - 1)]] = 80 if k % 3 == 0 else 0
		var campo := Campo.new(peso, alvos)
		for vez in 40:
			var i := livres[s.randi_range(0, livres.size() - 1)]
			if vez % 2:
				peso[i] = [1, 9, 4, 2][s.randi_range(0, 3)]
				campo.pesar(i, peso[i])
			else:
				if s.randf() < 0.6 and alvos.size() > 1:
					alvos.erase(alvos.keys()[s.randi_range(0, alvos.size() - 1)])
				else:
					alvos[i] = 0
				campo.mirar(alvos)
			iguais += int(campo.dist == Campo.new(peso, alvos).dist)
	_igual(iguais, 240, "campos iguais aos refeitos do zero")
	var fechado := Campo.vazio()
	fechado[Campo.lugar(Vector2i(3, 3))] = 1
	var preso := Campo.new(fechado, {Campo.lugar(Vector2i(9, 9)): 0} as Dictionary[int, int])
	_igual([preso.em(Vector2i(3, 3)), preso.proximo(Vector2i(3, 3)), preso.em(Vector2i(-99, 0))], [Campo.LONGE, Vector2i(3, 3), Campo.LONGE], "sem caminho, fica onde esta")
