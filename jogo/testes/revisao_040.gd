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
