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
