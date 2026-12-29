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


## Entre dois pratos que custam o mesmo, a ordem em que a pessoa os pos nao decide: ela se perde no arquivo, e fechar o jogo mudaria o jantar.
func teste_jantar_nao_depende_da_ordem() -> void:
	var itens := ajustes.itens()
	var comida := itens.keys().filter(func(id: String) -> bool: return itens[id].porcoes > 0)
	var ruins := []
	for quem in ajustes.moradores:
		var m := _novo({quem.id: 2})
		for a: String in comida:
			for b: String in comida:
				if a >= b:
					continue
				var comeu := []
				for ordem: Array in [[a, b], [b, a]]:
					m.vila.abertas.clear()
					m.vila.mesa.clear()
					for x: String in ordem:
						m.vila.mesa[x] = 1
					comeu.append(m.vila._jantar()[0].item)
				if comeu[0] != comeu[1]:
					ruins.append("%s: %s ou %s" % [quem.id, a, b])
	_igual(ruins, [], "jantares em que a ordem decide")


## Um carinho por dia: guardar a criacao e por de novo nao da outro, nem fechando o jogo no meio.
func teste_um_carinho_por_dia() -> void:
	var m := _novo()
	var q := Vizinhanca.new(m).lote(ajustes.construcao("galinheiro").lado)
	m.economia.pecas.galinheiro = 2
	_certo(m.construir("galinheiro", q) and m.carinho(q), "o primeiro vale")
	m.retirar(q)
	for n: Mundo in [m, _copia(m)]:
		_certo(n.construir("galinheiro", q) and not n.pode_carinho(q), "a mesma criacao ja ganhou o de hoje")
		var outro := Vizinhanca.new(n).lote(ajustes.construcao("galinheiro").lado)
		_certo(n.construir("galinheiro", outro) and n.pode_carinho(outro), "a segunda ainda nao")
		n.dormir()
		_certo(n.pode_carinho(q), "e amanha todas podem")


## O que a tela diz que cada item faz tem de ser verdade: quem le "conserta" e tem ferragem na mao espera consertar.
func teste_ferragem_faz_o_que_diz() -> void:
	var m := _novo()
	var q := Vizinhanca.new(m).lote(ajustes.construcao("moinho").lado)
	m.economia.pecas.moinho = 1
	m.construir("moinho", q)
	m.obras.em(q).rachada = true
	m.economia.moedas = 0
	m.economia.mochila.ferragem = 5
	var conserta := m.consertar(q)
	_igual("conserta" in ajustes.itens().ferragem.para, conserta, "o texto fala em consertar so se a ferragem conserta")
	_certo(ajustes.construcoes.any(func(c: Construcao) -> bool: return c.tipo == "producao" and c.custa.has("ferragem")), "e maquina pede ferragem")
