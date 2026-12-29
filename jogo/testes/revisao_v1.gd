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
	m.carinho(q)                                # guardada de um dia para o outro: o carinho de ontem nao conta
	m.retirar(q)
	m.dormir()
	_certo(m.construir("galinheiro", q) and m.pode_carinho(q), "guardada ontem, hoje ela pode de novo")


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


## O Quati vende so o que sobra: o que um vizinho ou a cidade ja pediu fica guardado, mesmo com a mochila cheia.
func teste_quati_guarda_o_que_pediram() -> void:
	for lista: String in ["pedidos", "encomendas", ""]:
		var m := _novo({"capivara": 1, "quati": 3})
		m.economia.mochila.repolho = 40
		m.vila.estado.quati.comeu = true
		m.vila.pedidos = []
		m.vila.encomendas = []
		if lista != "":
			m.vila.get(lista).append({de = "capivara", item = "repolho", n = 20, prazo = 3, moedas = 100, ate = 9})
		var v := m.vila._vender_sobra()
		_igual(m.economia.mochila.repolho, 40 if lista != "" else 35, "com repolho em %s: %s" % [lista if lista != "" else "nada", v])


## Quantas maquinas rachadas seguem rachadas depois de dormir.
func _rachar_e_dormir(m: Mundo, quantas: int) -> int:
	var viz := Vizinhanca.new(m)
	m.economia.pecas.moinho = quantas
	for i in quantas:
		m.construir("moinho", viz.lote(m.ajustes.construcao("moinho").lado))
	var moinhos := m.obras.todas("moinho")
	_igual(moinhos.size(), quantas, "moinhos no lugar")
	for o in moinhos:
		o.rachada = true
	m.dormir()
	return m.obras.todas("moinho").filter(func(o: Dictionary) -> bool: return o.rachada).size()


## Os vizinhos consertam mesmo, nao so contam que consertaram: o Tatu uma por manha, e depois do ataque um conserto para cada dois vizinhos.
func teste_vizinhos_consertam_de_verdade() -> void:
	_igual(_rachar_e_dormir(_novo({"capivara": 1}), 3), 3, "sem o Tatu, em noite calma, ninguem conserta")
	_igual(_rachar_e_dormir(_novo({"tatu": 1}), 3), 2, "o Tatu conserta uma por manha")
	var m := _novo({"capivara": 1, "angola": 1, "arara": 1, "sapo": 1})
	m.com_ataques = true
	while m.sinal().get("quando", "") != "hoje":
		m.dormir()
	_igual(_rachar_e_dormir(m, 4), 2, "depois do ataque, quatro vizinhos consertam duas")


## O Tamandua rega tres canteiros com sede, e a planta deles cresce no dia seguinte.
func teste_tamandua_rega_de_verdade() -> void:
	for nivel: int in [0, 1]:
		var m := _novo({"tamandua": nivel})
		var sede := 0
		m.comecar(COMECO, "milho")
		for q in COMECO:                        # comeca pronto: volta a ser broto
			m.cultivos.canteiros[q].idade = 0
		m.dormir()
		for q in m.cultivos.canteiros:
			sede += int(m.cultivos.com_sede(q))
		_igual(sede, COMECO.size() - 3 * nivel, "com sede de manha, Tamandua no nivel %d" % nivel)
