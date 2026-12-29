extends "res://testes/base.gd"
## O que a revisao da V1 quebrou. Cada teste e um defeito que ja existiu.

const AMIGOS := preload("res://testes/amigos.gd")
const COMECO: Array[Vector2i] = [Vector2i(17, 12), Vector2i(18, 12), Vector2i(19, 12), Vector2i(17, 13), Vector2i(18, 13), Vector2i(19, 13)]
var ajustes: Ajustes = load("res://dados/ajustes.tres")
var mapa := Mapa.new()


func _novo(quem := {}) -> Mundo:
	var m := mapa.mundo(ajustes)
	m.com_ataques = false
	AMIGOS.sozinho(m)
	for id: String in quem:
		AMIGOS.ensinar(m, id, quem[id])
	m.economia.pecas.mesa = 1
	m.economia.pecas.banca = 1
	var viz := Vizinhanca.new(m)
	viz._por("mesa")
	viz._por("banca")
	return m


func _copia(m: Mundo) -> Mundo:
	var n := mapa.mundo(ajustes)
	n.com_ataques = m.com_ataques
	_certo(n.de_dados(JSON.parse_string(JSON.stringify(m.para_dados()))), "a partida abre")
	return n


## A Poeira leva o prato que estava pela metade: o proximo prato igual vem inteiro, e abrir a partida de novo nao muda nada.
func teste_prato_pela_metade_roubado() -> void:
	var m := _novo({"capivara": 1})
	m.economia.mochila.torta = 1
	_certo(m.vila.por_na_mesa("torta", 1), "torta na mesa")
	m.vila.abertas = {"torta": 1} as Dictionary[String, int]
	m._vir({lados = [0], farelos = 0, torroes = 0, cascas = 0, poeiras = 1, grandao = "", qual = 3, semente = 1})
	m._estragar({nome = &"pegou", quem = 0, de = "mesa"})
	m._estragar({nome = &"levou", quem = 0})
	m._amanhecer()
	_igual([m.vila.mesa.size(), m.vila.abertas.size()], [0, 0], "nao sobrou nem o prato nem a fatia comida dele")
	m.economia.mochila.torta = 1
	m.vila.por_na_mesa("torta", 1)
	_igual(m.vila.porcoes_na_mesa(), ajustes.itens().torta.porcoes, "a torta nova vem inteira")


## Se ela soltar o prato, ele volta como estava.
func teste_prato_pela_metade_devolvido() -> void:
	var m := _novo({"capivara": 1})
	m.economia.mochila.torta = 1
	m.vila.por_na_mesa("torta", 1)
	m.vila.abertas = {"torta": 1} as Dictionary[String, int]
	m._vir({lados = [0], farelos = 0, torroes = 0, cascas = 0, poeiras = 1, grandao = "", qual = 3, semente = 1})
	m._estragar({nome = &"pegou", quem = 0, de = "mesa"})
	m._estragar({nome = &"soltou", quem = 0})
	m._amanhecer()
	_igual([m.vila.mesa.get("torta", 0), m.vila.abertas.get("torta", 0)], [1, 1], "a mesma torta, com a mesma fatia a menos")
