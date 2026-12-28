extends "res://testes/base.gd"
## Receitas de varios ingredientes, bichos, carinho e o dia da cancao.

const CX := Vector2i(13, 8)
const DUBLE := preload("res://testes/duble_vila.gd")
var ajustes: Ajustes = load("res://dados/ajustes.tres")
var m: Mundo
var vila: Vila


func _novo() -> Mundo:
	m = Mundo.new(ajustes, Grade.new())
	m.com_ataques = false
	m.por_fixa(Obras.CAIXOTE, CX, Vector2i(2, 1))
	for id in m.economia.pecas:
		m.economia.pecas[id] = 99
	vila = DUBLE.por(m)
	vila.set(&"produz", false)
	return m


func _linha(quadrados: Array[Vector2i], ultimo: int) -> void:
	for i in quadrados.size():
		var g := Obras.DIRECOES.find(quadrados[i + 1] - quadrados[i]) if i + 1 < quadrados.size() else ultimo
		_certo(m.construir("esteira", quadrados[i], g), "esteira em %s: %s" % [quadrados[i], m.impede("esteira", quadrados[i])])


## Uma volta: caixote, as maquinas em fila com um quadrado de esteira entre elas, e de volta por baixo.
func _volta(maquinas: Array[String]) -> void:
	_linha([Vector2i(15, 8)], 0)
	var x := 16
	for id in maquinas:
		_certo(m.construir(id, Vector2i(x, 7)), "%s em %d" % [id, x])
		x += ajustes.construcao(id).lado
		_linha([Vector2i(x, 8)], 0)
		x += 1
	var volta: Array[Vector2i] = []
	for y in [8, 9, 10, 11]:
		volta.append(Vector2i(x, y))
	for i in range(x - 1, 12, -1):
		volta.append(Vector2i(i, 11))
	volta.append(Vector2i(13, 10))
	volta.append(Vector2i(13, 9))
	_linha(volta, 3)


func _tem(id: String) -> int:
	var n := m.economia.total(id)
	for o in m.obras.feitas.values():
		n += o.entrada.get(id, 0) + o.saida.get(id, 0) + o.itens.filter(func(x: Array) -> bool: return x[0] == id).size()
		if o.receita >= 0:
			n += m.producao.receita(o).entra.get(id, 0)
	return n


func teste_receitas_da_tabela() -> void:
	var vistas := {}
	for r in ajustes.receitas:
		var k := r.maquina + ":" + Producao.chave(r)
		_certo(not vistas.has(k), "duas receitas iguais: %s" % k)
		vistas[k] = true
		_certo(ajustes.construcao(r.maquina) != null and ajustes.itens().has(r.sai) and ajustes.itens().has_all(r.entra.keys()), "receita com nome errado: %s" % k)
		_certo(r.segundos > 0 and r.quantos_sai > 0 and not r.entra.is_empty(), "receita torta: %s" % k)


## So faz o que aprendeu: o forno nem puxa farinha antes de a Capivara ensinar.
func teste_so_o_que_aprendeu() -> void:
	_novo()
	_volta(["forno"])
	for id: String in ["farinha", "ovo", "leite"]:
		m.economia.caixote[id] = 6
	var bolo: Receita = m.producao.receitas_de("forno")[m.producao.achar("forno", "farinha+leite+ovo")]
	_certo(not m.aprendeu(bolo), "ainda nao")
	_certo(not m.escolher(Vector2i(16, 7), "farinha+leite+ovo"), "nem da para escolher")
	m.producao.correr(3000)
	_igual([m.economia.caixote.farinha, m.economia.caixote.bolo], [6, 0], "nada saiu do caixote")
	m.economia.mochila.farinha = 3; m.economia.mochila.ovo = 3; m.economia.mochila.leite = 3
	_igual(m.abastecer(Vector2i(16, 7)), 0, "nem a mao")
	var fatos := []
	m.fato.connect(func(n: StringName, d: Dictionary) -> void: if n == &"aprendeu": fatos.append(d.item))
	vila.call(&"ensinar", "capivara", 1)
	_igual(fatos, ["bolo"], "amizade 1: aprendeu bolo, e so ele")
	_certo(m.aprendeu(bolo), "agora sabe")
	m.producao.correr(6000)
	_igual([m.economia.caixote.farinha, m.economia.caixote.bolo], [0, 6], "e as esteiras fazem sozinhas")
	vila.call(&"ensinar", "capivara", 5)
	fatos.sort()
	_igual(fatos, ["bolo", "bolo_cenoura", "pao_de_queijo", "pizza", "torta"], "as cinco da Capivara, cada uma avisa uma vez")


## Falta um ingrediente: a linha nao se enche do que sobra, e quando ele chega tudo anda.
func teste_ingrediente_que_falta_nao_entope() -> void:
	_novo()
	vila.call(&"ensinar", "capivara", 5)
	_volta(["moinho", "forno"])
	m.economia.caixote.farinha = 50
	m.economia.caixote.leite = 50
	m.producao.correr(3000)
	_igual([m.economia.caixote.farinha, m.economia.caixote.leite], [50, 50], "sem ovo, ninguem sai do caixote")
	_certo(m.producao.parada(), "e a fazenda descansa")
	m.economia.caixote.milho = 8                # o resto da linha continua trabalhando
	m.producao.correr(6000)
	_igual(m.economia.caixote.broa, 4, "a broa nao espera o bolo")
	m.economia.caixote.ovo = 5
	m.producao.correr(12000)
	_igual([m.economia.caixote.bolo, m.economia.caixote.ovo], [5, 0], "chegou ovo, saiu bolo")
	_igual([_tem("farinha"), _tem("leite")], [45, 45], "e nada sumiu")
	m.economia.caixote.abobora = 3              # sobra na maquina nao fecha o caminho de quem vem depois
	m.producao.correr(6000)
	_igual(m.economia.caixote.doce, 3, "doce passou")


## Forno sem esteira para sair: junta o que da, separa o que nao fecha, e nunca trava.
func teste_forno_no_fim_da_linha() -> void:
	_novo()
	vila.call(&"ensinar", "capivara", 5)
	m.construir("forno", Vector2i(17, 7))
	_linha([Vector2i(15, 8), Vector2i(16, 8)], 0)
	for id: String in ["farinha", "ovo", "leite", "queijo", "cenoura", "molho", "geleia", "fuba", "abobora"]:
		m.economia.caixote[id] = 7
	m.producao.correr(40000)
	var o := m.obras.em(Vector2i(17, 7))
	_certo(m.producao.parada(), "chegou ao fim: %s" % [o])
	var fez := 0
	for r: Receita in m.producao.receitas_de("forno"):
		fez += o.saida.get(r.sai, 0)
	_certo(fez >= 12, "fez bastante coisa: %s" % [o.saida])
	m.pegar(Vector2i(17, 7))
	_certo(o.saida.is_empty() and m.economia.mochila.doce == 7, "e a pessoa leva")
	for r: Receita in m.producao.receitas_de("forno"): # com o que sobrou nao se fecha mais nada
		var da := true
		for id in r.entra:
			da = da and m.economia.caixote[id] + o.entrada.get(id, 0) >= r.entra[id]
		_certo(not da, "sobrou ingrediente para %s" % r.sai)


func teste_revezamento_e_escolha() -> void:
	_novo()
	_volta(["forno"])
	m.economia.caixote.fuba = 40
	m.economia.caixote.abobora = 40
	m.producao.correr(3000)
	_certo(absi(m.economia.caixote.broa - m.economia.caixote.doce) <= 1 and m.economia.caixote.doce > 3, "metade broa, metade doce: %d e %d" % [m.economia.caixote.broa, m.economia.caixote.doce])
	_certo(m.escolher(Vector2i(16, 7), "abobora"), "so doce")
	_certo(not m.escolher(Vector2i(16, 7), "abobora") and not m.escolher(Vector2i(16, 7), "pedra") and not m.escolher(CX, "abobora"), "escolha repetida, inventada ou fora de maquina")
	m.producao.correr(1000)
	var broa: int = m.economia.caixote.broa
	var doce: int = m.economia.caixote.doce
	m.producao.correr(3000)
	_igual(m.economia.caixote.broa, broa, "parou a broa")
	_certo(m.economia.caixote.doce > doce + 8, "e o doce anda o dobro")
	_certo(m.escolher(Vector2i(16, 7), "") and not m.obras.em(Vector2i(16, 7)).has("so"), "volta a fazer de tudo")
	m.producao.correr(1000)
	_certo(m.economia.caixote.broa > broa, "e a broa volta")


## O que sai em mais de um, e a cadeia inteira de um milho ate o pao de queijo, sem ninguem carregar nada.
func teste_do_milho_ao_pao_de_queijo() -> void:
	_novo()
	vila.call(&"ensinar", "capivara", 2)
	m.construir("forno", Vector2i(20, 15))
	m.economia.mochila.queijo = 1; m.economia.mochila.ovo = 1
	_igual(m.abastecer(Vector2i(20, 15)), 2, "a mao, um de cada")
	m.producao.correr(301)
	_igual(m.obras.em(Vector2i(20, 15)).saida, {"pao_de_queijo": 2}, "saem dois")
	m.retirar(Vector2i(20, 15))
	_volta(["galinheiro", "curral", "queijeira"])
	m.construir("forno", Vector2i(26, 16))
	m.economia.caixote.milho = 40
	m.producao.correr(30000)
	_igual(_tem("milho"), 0, "comeram o milho todo")
	_certo(m.economia.caixote.ovo > 10 and m.economia.caixote.queijo > 4, "ovo %d, queijo %d" % [m.economia.caixote.ovo, m.economia.caixote.queijo])


func teste_carinho() -> void:
	_novo()
	var q := Vector2i(17, 7)
	m.construir("galinheiro", q); m.construir("moinho", Vector2i(20, 7))
	_certo(m.producao.bicho(m.obras.em(q)) == "galinha" and m.producao.bicho(m.obras.em(Vector2i(20, 7))) == "", "galinheiro tem bicho, moinho nao")
	_certo(not m.carinho(Vector2i(20, 7)) and not m.carinho(CX) and not m.carinho(Vector2i(1, 1)), "carinho so em bicho")
	m.economia.mochila.milho = 6
	_igual(m.abastecer(q), 6, "comida")
	m.producao.correr(601)
	_igual(m.obras.em(q).saida, {"ovo": 2}, "um milho, dois ovos")
	_certo(m.pode_carinho(q) and m.carinho(q + Vector2i.ONE), "carinho, de qualquer canto da casa")
	_certo(not m.pode_carinho(q) and not m.carinho(q), "um por dia")
	m.producao.correr(1210)
	_igual(m.obras.em(q).saida, {"ovo": 8}, "a seguinte em dobro, e so ela")
	m.dormir()
	_certo(m.carinho(q), "no outro dia, de novo")
	vila.set(&"cancao", true)
	m._mudou_vila()
	_certo(m.dia_de_cancao(), "o Sapo cantou")
	m.pegar(q)
	m.economia.mochila.milho = 2
	m.abastecer(q)
	m.producao.correr(1210)
	_igual(m.obras.em(q).saida, {"ovo": 12}, "cancao e carinho: 8, depois 4")
	m.construir("forno", Vector2i(23, 7))
	m.economia.mochila.abobora = 1
	m.abastecer(Vector2i(23, 7))
	m.producao.correr(300)
	_igual(m.obras.em(Vector2i(23, 7)).saida, {"doce": 1}, "a cancao nao mexe com o forno")
	m.dormir()
	_certo(not m.dia_de_cancao(), "e acaba no fim do dia")


## Sem comida nao rende, com fome nao perde nada, e o que nao comem nao entra.
func teste_fome() -> void:
	_novo()
	var q := Vector2i(17, 7)
	m.construir("curral", q)
	m.dormir(); m.dormir()
	_certo(m.obras.em(q).saida.is_empty(), "sem comida, sem leite")
	m.economia.mochila.abobora = 5; m.economia.mochila.repolho = 3
	_igual(m.abastecer(q), 2, "so repolho, e so o par")
	_igual([m.economia.mochila.abobora, m.economia.mochila.repolho], [5, 1], "o resto fica na mao")
	m.dormir()
	_igual(m.obras.em(q).saida, {"leite": 1}, "de manha tem leite")
	m.obras.em(q).rachada = true
	m.economia.mochila.repolho = 4
	_igual(m.abastecer(q), 0, "rachado nao recebe")
	m.dormir()
	_igual(m.obras.em(q).saida, {"leite": 1}, "nem trabalha")
	_igual(m.pegar(q), 1, "mas o que ja estava pronto se pega")


## A mao vai so o que fecha receita, a que mais rende primeiro, e o que ficou sozinho volta.
func teste_a_mao() -> void:
	_novo()
	vila.call(&"ensinar", "capivara", 5)
	var q := Vector2i(17, 7)
	m.construir("forno", q)
	m.economia.mochila.farinha = 9; m.economia.mochila.ovo = 2; m.economia.mochila.leite = 2
	_igual(m.abastecer(q), 6, "dois bolos")
	_igual(m.economia.mochila.farinha, 7, "o resto da farinha fica na mochila")
	m.economia.mochila.abobora = 200
	m.abastecer(q)
	_certo(m.obras.em(q).entrada.abobora <= ajustes.fila, "no maximo a fila")
	m.obras.em(q).entrada = {farinha = 1, molho = 1}
	m.obras.em(q).receita = -1
	_certo(m.producao.esquecido(m.obras.em(q)) and m.acao_na_obra(m.obras.em(q)) in [&"pegar", &"abastecer"], "sobra sem par: %s" % m.acao_na_obra(m.obras.em(q)))
	m.economia.mochila.abobora = 0
	var antes: int = m.economia.mochila.molho
	m.pegar(q)
	_igual(m.economia.mochila.molho, antes + 1, "volta para a mao")
