extends "res://testes/base.gd"
## O mapa de 64 x 48: a fazenda do comeco igual a de sempre, vaos livres, caminho ate a roca e lugar para construir.

const ROCA := Vector2i(18, 13)                  ## no meio da roca do comeco
## Os quadrados fechados da fazenda antes do mapa grande, mais o vao embaixo do arco do portao: 0 livre, 1 fechado, 2 so para passar; primeiro obra, depois chao.
const FAZENDA := "0e2f2175fb8095cb67aa4898f3a6395e"
const PE: Array[Vector2i] = [Vector2i(5, 13), Vector2i(6, 13), Vector2i(5, 14), Vector2i(6, 14)] ## o cata-vento
const PERTO: Array[String] = ["sul", "leste", "oeste", "norte"]
const DO_ANO: Array[String] = ["Arvore", "Mangueira", "Ipe", "Arbusto", "Tufo"]

var _mapa := Mapa.new()


static func digital(m: Mapa) -> String:
	var t := ""
	for g: Grade in [m.grade, m.chao]:
		for y in Grade.FAZENDA.y:
			for x in Grade.FAZENDA.x:
				var q := Vector2i(x, y)
				t += "2" if g.reservado(q) else ("0" if g.livre(q) or (g == m.chao and q in [PE[1], PE[2]]) else "1") # estes dois eram chao quando ali ficava a vaca
	return t.md5_text()


func _mundo(vivas: Array[String]) -> Mundo:
	var m := Mapa.new().mundo(Ajustes.new())
	for id in vivas:
		m.terras.vivas[id] = true
	return m


func teste_fazenda_igual() -> void:
	_igual(digital(_mapa), FAZENDA, "os quadrados da fazenda do comeco nao mudaram")
	var m := _mundo([])
	for q in PE:
		_certo(not _mapa.grade.livre(q) and not _mapa.grade.reservado(q) and not _mapa.chao.livre(q), "o pe do cata-vento ocupa %s, para obra e para passo" % q)
		for id: String in ["caminho_pedra", "caminho_terra", "esteira", "vaso", "cerca"]:
			_certo(m.impede(id, q) != "", "nem %s em %s" % [id, q])
		var sai := m.saida(q)                   # quem estava num deles na versao antiga acorda do lado, com caminho para casa
		_certo(m.pisa(sai) and (sai - q).length_squared() <= 2, "de %s se sai para %s" % [q, sai])
	for y in range(11, 17):                     # e em volta ninguem ficou ilhado
		for x in range(3, 9):
			var q := Vector2i(x, y)
			_certo(not m.pisa(q) or m.saida(q) == q, "ilhado em %s" % q)


## Embaixo do arco passa a vila inteira: nada em cima, so caminho e esteira. Quem ja plantava ali recebe a planta de volta.
func teste_portao_livre() -> void:
	var m := _mundo([])
	var q := Grade.quadrado(Vector2(_mapa.dados.lugares.portao[0], _mapa.dados.lugares.portao[1]))
	_certo("Precisa ficar livre" in m.impede("casa_capivara", q - Vector2i(1, 1)) and "Precisa ficar livre" in m.impede("besta", q), "casa e besta nao: %s" % m.impede("besta", q))
	_igual([m.impede("caminho_terra", q), m.impede("esteira", q), m.pode_abrir(q)], ["", "", false], "caminho e esteira, sim")
	var velho := m.para_dados()
	velho.canteiros = [[q.x, q.y, "repolho", 9, false], [18, 13, "repolho", 1, false]]
	var semente: int = m.economia.mochila.repolho
	_certo(m.de_dados(JSON.parse_string(JSON.stringify(velho))), "a partida velha abre")
	_igual([m.cultivos.canteiros.size(), m.economia.mochila.repolho - semente], [1, 1], "o canteiro do arco volta para a mao, colhido")


func teste_instancias() -> void:
	var pecas := Acervo.malhas()
	var t := Terras.new()
	var fora := 0
	for i: Dictionary in _mapa.dados.instancias:
		_certo(pecas.has(i.peca) or pecas.has(i.peca + "_primavera"), "peca que nao existe: " + str(i.peca))
		if i.has("terra"):
			_certo(i.quando in ["viva", "seca"] and i.terra in t.todas(), "terra ou estado errado: %s" % i)
			_certo(t.de(Grade.quadrado(Vector2(i.x, i.z))) == i.terra, "fora da terra dela: %s" % i)
			_certo(Mapa.conta(i) == (i.quando == "viva"), "so a viva conta: %s" % i)
		elif not Grade.dentro(Grade.quadrado(Vector2(i.x, i.z))):
			fora += 1
			_certo(not Mapa.conta(i), "moldura barrando: %s" % i)
	_certo(fora > 200, "tem mata em volta do mapa: %d" % fora)
	for e: String in Cenario.ESTACOES:
		for p in DO_ANO:
			_certo(pecas.has("%s_%s" % [p, e]), "falta %s_%s" % [p, e])


func teste_vaos_livres() -> void:
	for lista: Array[Rect2i] in [Mapa.VAOS, Mapa.VAOS_LONGE]:
		for lado in 4:
			for q in _quadros(lista[lado]):
				_certo(_mapa.chao.livre(q), "vao %s fechado em %s" % [Mapa.NOMES[lado], q])
	# e o corredor inteiro de um vao ao outro
	for lado in 4:
		for q in _quadros(Mapa.VAOS[lado].merge(Mapa.VAOS_LONGE[lado])):
			if not Rect2i(Vector2i.ZERO, Grade.FAZENDA).has_point(q):
				_certo(_mapa.chao.livre(q) and _mapa.grade.livre(q), "corredor %s fechado em %s" % [Mapa.NOMES[lado], q])


func teste_caminho_ate_a_roca() -> void:
	var todas: Array[String] = Terras.new().todas()
	for vivas: Array[String] in [[] as Array[String], PERTO, todas]:
		var m := _mundo(vivas)
		var chega := _alcance(m, ROCA)
		for lado in 4:
			for q in _quadros(Mapa.vao(lado, m.terras)):
				_certo(chega.has(q), "com %d terras, o vao %s nao chega na roca de %s" % [vivas.size(), Mapa.NOMES[lado], q])
		for id in PERTO + (["sudeste", "sudoeste", "nordeste", "noroeste"] as Array[String]):
			var r := m.terras.area(id)
			var pisa := 0
			var solto := 0
			for q in _quadros(r):
				if m.pisa(q):
					pisa += 1
					solto += 0 if chega.has(q) else 1
			if m.terras.vivas.has(id):
				_certo(solto <= 4, "%s: %d quadrados sem caminho" % [id, solto])
			else:
				_igual(pisa, 0, "terra seca nao se pisa: " + id)


func teste_lugar_para_construir() -> void:
	var todas: Array[String] = Terras.new().todas()
	var m := _mundo(todas)
	for id in todas:
		var r := m.terras.area(id)
		var livres := 0
		for q in _quadros(r):
			livres += 1 if m.grade.livre(q) else 0
		var parte := float(livres) / r.get_area()
		_certo(parte >= 0.6, "%s: so %d%% livre" % [id, roundi(parte * 100.0)])
		var cabem := 0
		var usado := {}
		for y in range(r.position.y, r.end.y - 2):
			for x in range(r.position.x, r.end.x - 2):
				var bloco := _quadros(Rect2i(x, y, 3, 3))
				if bloco.all(func(q: Vector2i) -> bool: return m.cabe(q) and not usado.has(q)):
					cabem += 1
					for q in bloco:
						usado[q] = true
		_certo(cabem >= (4 if r.get_area() < 200 else 6), "%s: cabem so %d casas" % [id, cabem])


## A parte que se ve: seca vira viva, barra so o que esta vivo, e a estacao troca a malha.
func teste_cenario_por_terra() -> void:
	var c := Cenario.new()
	add_child(c)
	c.montar("fazenda", ["cenario", "fazenda", "maquinas"])
	_igual(c.cercado().size(), 1, "comeca so com a fazenda")
	var no_lago := Grade.centro(Vector2i(40, 5))
	_certo(not c.livre(no_lago).is_equal_approx(no_lago), "nao se anda na terra seca")
	_certo(c.passeio.end.x < 16.0, "o passeio para antes da terra seca")
	_igual(c.barreiras.filter(func(b: Dictionary) -> bool: return absf(b.centro.x) > 17.5 or absf(b.centro.y) > 13.5).size(), 0, "nada seco barra")
	var antes := c.barreiras.size()
	c.reviver("leste")
	c.reviver("leste")                          # de novo nao faz nada
	c.reviver("lugar_nenhum")
	_certo(c.barreiras.size() > antes, "a terra viva trouxe o que barra")
	var uma_vez := c.barreiras.size()
	c.viver(["fazenda", "leste"])
	_igual(c.barreiras.size(), uma_vez, "reviver de novo nao repete barreira")
	_certo(c.livre(no_lago).is_equal_approx(no_lago), "agora se anda na beira do lago")
	_certo(c.dentro(Vector2(20.5, 7.0)), "nao se anda na agua")
	_certo(not c.dentro(Vector2(24.5, 7.0)), "se passa pela ponte")
	# a pe da fazenda ate o fim da terra nova, sem travar na divisa
	var p := Vector2(12.0, -0.5)
	for k in 400:
		p = c.andar(p, p + Vector2(0.06, 0.0))
	_certo(p.x > 30.0 and p.x < 32.0, "andou da fazenda ate a beira do mapa e parou nela: %.2f" % p.x)
	# canto de fora: leste viva e norte seca, nao se corta pela terra seca
	_certo(not c.livre(Vector2(14.0, -14.0)).is_equal_approx(Vector2(14.0, -14.0)), "o canto seco continua fechado")
	for e in 4:
		c.estacao(e)
		var certas := 0
		for x in c._troca:
			if x[1] in DO_ANO and x[0].mesh != Acervo.malha("%s_%s" % [x[1], Cenario.ESTACOES[e]]):
				certas -= 1
		_igual(certas, 0, "todo o mato mudou para " + Cenario.ESTACOES[e])
	c.estacao(9)                                # fora da conta: fica na ultima
	c.viver(Terras.new().todas())
	_igual(c.vivas.size(), 9, "as oito terras e a fazenda")
	await get_tree().process_frame
	_igual(c.get_children().filter(func(n: Node) -> bool: return String(n.name).ends_with("seca")).size(), 0, "nao sobrou nada seco em cena")
	c.queue_free()


## Reviver uma por vez, durante o jogo, da o mesmo chao que abrir a partida com todas vivas.
func teste_ordem_de_reviver() -> void:
	var uma := Cenario.new()
	var todas := Cenario.new()
	for c: Cenario in [uma, todas]:
		add_child(c)
		c.montar("fazenda", ["cenario", "fazenda", "maquinas"])
	for id: String in ["leste", "sul", "sudeste"]:
		uma.reviver(id)
	todas.viver(["sul", "sudeste", "leste"])
	for id in uma.vivas:
		_certo(uma._sombra[id][3] == todas._sombra[id][3], "a sombra do chao e a mesma em " + id)
	_igual(uma.barreiras.size(), todas.barreiras.size(), "as mesmas barreiras")
	uma.queue_free()
	todas.queue_free()


## A cena da prova usa o mesmo cenario com outro mapa, sem terras.
func teste_mapa_sem_terras() -> void:
	var c := Cenario.new()
	add_child(c)
	c.montar()
	_certo(c.cercado().is_empty() and c.vivas.is_empty(), "sem terras nao ha cercado")
	_igual(c.passeio, Rect2(-9.5, -7, 19, 14), "o passeio e o que foi pedido")
	_certo(not c.plantas.is_empty() and not c.barreiras.is_empty(), "registrou plantas e barreiras")
	c.viver(["sul"])
	c.estacao(2)
	_certo(c.vivas.is_empty(), "reviver nao faz nada sem terras")
	c.queue_free()


static func _quadros(r: Rect2i) -> Array[Vector2i]:
	var l: Array[Vector2i] = []
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			l.append(Vector2i(x, y))
	return l


static func _alcance(m: Mundo, de: Vector2i) -> Dictionary[Vector2i, bool]:
	var visto: Dictionary[Vector2i, bool] = {de: true}
	var fila: Array[Vector2i] = [de]
	while not fila.is_empty():
		var q: Vector2i = fila.pop_back()
		for d in Obras.DIRECOES:
			if not visto.has(q + d) and m.pisa(q + d):
				visto[q + d] = true
				fila.append(q + d)
	return visto
