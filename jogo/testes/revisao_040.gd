extends "res://testes/base.gd"
## O que a revisao da 0.4 achou, um teste para cada conserto. Ver tambem revisao_040_longa.gd.

const AMIGOS := preload("res://testes/amigos.gd")
const CAOS := preload("res://testes/caos.gd")
var ajustes: Ajustes = load("res://dados/ajustes.tres")
var mapa := Mapa.new()


func _fazenda(joao := 1) -> Mundo:
	var m := mapa.mundo(ajustes)
	m.com_ataques = false
	m.semente = 7
	m.economia.moedas = 99999
	m.relogio.dia = 3                           # longe de festa
	AMIGOS.sozinho(m)
	if joao > 0:
		AMIGOS.ensinar(m, "joao", joao)
	return m


func _copia(m: Mundo) -> Mundo:
	var n := mapa.mundo(ajustes)
	n.com_ataques = m.com_ataques
	_certo(n.de_dados(JSON.parse_string(JSON.stringify(m.para_dados()))), "abre")
	return n


func _iguais(a: Mundo, b: Mundo, aviso: String) -> void:
	var ruim: String = CAOS._diferenca(a.para_dados(), b.para_dados())
	_certo(ruim == "", "%s: %s" % [aviso, ruim])


## O Joao ja juntou trabalho na coisa grande da vez e a pessoa a derruba antes: o que ele juntou passa para as pequenas, e guardar nao pode comer isso.
func teste_o_que_o_joao_juntou_volta_do_arquivo() -> void:
	var pior := 0
	for joao: int in [1, 5]:
		var m := _fazenda(joao)
		for id: String in ["madeira", "pedra", "muda", "ferragem", "tijolo"]:
			m.economia.mochila[id] = 200
		_certo(m.chamar("sul"), "chamou")
		for i in 6000:
			if not m.terras.em_obra.has("sul"):
				break
			var k := m.objetos.proximo("sul")
			if m.empreitada.feito > 0 and m.pode_golpear(k) and i % 40 == 0:
				while m.objetos.de_pe(k):       # tira a que ele quase acabou
					m.golpear(k)
				if m.objetos.proximo("sul") == Grade.NADA:
					break
				var n := _copia(m)
				pior = maxi(pior, m.empreitada.feito - n.empreitada.feito)
				_iguais(n, m, "joao %d, faltam %s" % [joao, m.objetos.contagem("sul")])
			if m.relogio.passos >= m.relogio.duracao_dia - 1:
				m.dormir()
			else:
				m.adiantar(1)
	print("       perdia ate %d" % pior)


## A tela pergunta a rotina de oito vizinhos por batida, e cada pergunta passa por aqui: sem as contas de dias, 45 vezes mais barato. O lugar e o mesmo.
func teste_o_alvo_e_o_de_agora() -> void:
	var m := _fazenda(3)
	for id: String in ["madeira", "pedra", "muda", "ferragem", "tijolo"]:
		m.economia.mochila[id] = 200
	AMIGOS.ensinar(m, "galinha", 3)
	var casa := Vector2i(-1, -1)
	for y in range(8, 22):
		for x in range(2, 28):
			if casa.x < 0 and m.impede("casa_galinha", Vector2i(x, y)) == "":
				casa = Vector2i(x, y)
	m.economia.pecas["casa_galinha"] = 1
	_certo(m.construir("casa_galinha", casa) and m.aumentar("galinha") and m.chamar("sul"), "duas obras: %s" % m.por_que_nao_aumentar("galinha"))
	var fitas := 0
	for k in m.objetos.lista:
		if fitas < 5 and m.marcar(k):
			fitas += 1
	var tipos := {}
	for dia in 5:
		while m.relogio.passos < m.relogio.duracao_dia - 60:
			m.adiantar(50)
			var a := m.empreitada.agora()
			var quer := Grade.quadrado(a.alvo) if not a.is_empty() and m.empreitada.luz() > 0 and m.empreitada.trabalha() else Grade.NADA
			if m.empreitada.alvo() != quer:
				_certo(false, "dia %d, passo %d: %s e %s" % [dia, m.relogio.passos, m.empreitada.alvo(), a])
				return
			tipos[a.get("tipo", &"")] = true
		m.dormir()
	_certo(tipos.has_all([&"fita", &"casa", &"terra"]), "passou por tudo: %s" % [tipos.keys()])


## "Faltam 3 dias", "Acaba amanha": o dia dito tem de ser o dia em que acaba, em qualquer hora, e com festa no meio (nela ele nao trabalha).
func teste_o_dia_que_a_tela_promete() -> void:
	for dia: int in [3, 11, 12, 13]:            # a primeira festa e no dia 14
		var m := _fazenda(1)
		m.relogio.dia = dia
		m.relogio.passos = 700
		for id: String in ["madeira", "pedra", "muda", "ferragem", "tijolo"]:
			m.economia.mochila[id] = 200
		_certo(m.chamar("sul") and m.chamar("leste"), "duas terras")
		var disse: Array[Array] = []
		var acabou := {}
		m.fato.connect(func(n: StringName, d: Dictionary) -> void:
			if n == &"reviveu":
				acabou[d.terra] = m.relogio.dia)
		for noite in 12:
			while m.relogio.passos < m.relogio.duracao_dia - 200:
				for i in m.empreitada.fila.size():
					var s := m.empreitada.servico(i)
					disse.append([s.id, m.relogio.dia, m.relogio.passos, m.relogio.dia + s.dias])
				m.adiantar(190)
			m.dormir()
		_igual(acabou.size(), 2, "as duas reviveram")
		var errou := disse.filter(func(x: Array) -> bool: return acabou.get(x[0], -1) != x[3])
		_igual(errou.size(), 0, "comecou no dia %d, acabou em %s; prometeu outro dia em %s" % [dia, acabou, errou.slice(0, 2)])


## O replay da noite refaz a fazenda pela foto do anoitecer. Na vila pronta a roca passava do tamanho comprado, e 24 canteiros sumiam da foto: era outra noite.
## E os irrigadores dela nao regavam nada, porque os canteiros eram abertos por fora do mundo.
func teste_o_replay_da_vila_pronta() -> void:
	for estacao in 4:
		var m := mapa.mundo(ajustes)
		Amostra.montar(m, estacao)
		_certo(m.cultivos.canteiros.size() <= m.economia.terra, "cabe na terra que tem")
		_certo(m.cobertos.size() >= 12, "os irrigadores regam a roca: %d" % m.cobertos.size())
		while m.ataque == null or not m.ataque.acabou:
			if m.relogio.passos < m.relogio.duracao_dia - 100:
				m.adiantar(100)
			else:
				m.passo()
		var foto: Dictionary = JSON.parse_string(JSON.stringify(m.foto))
		foto.ate = m.relogio.duracao_dia
		var r := mapa.mundo(ajustes)
		_certo(r.de_dados(foto), "abre a foto")
		while not r.ataque.acabou:
			r.passo()
		_igual(r.cultivos.canteiros.size(), m.cultivos.canteiros.size(), "canteiros na estacao %d" % estacao)
		_certo(m.cultivos.canteiros.values().all(func(c: Dictionary) -> bool: return c.idade >= 0), "planta nenhuma com idade abaixo de zero")
		_igual(str(r.estrago), str(m.estrago), "a mesma noite na estacao %d" % estacao)
