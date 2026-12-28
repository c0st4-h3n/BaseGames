class_name Mira
extends RefCounted
## Escolhe sozinha o que o botao grande faz: olha os quadrados perto do personagem e pega o mais a mao.
## Colher e regar valem com qualquer coisa escolhida na barra. Plantar e abrir dependem dela.

const ALCANCE := 1.45                           ## metros
const ENXADA := "enxada"

const NADA := &""
const COLHER := &"colher"
const REGAR := &"regar"
const PLANTAR := &"plantar"
const ABRIR := &"abrir"
const FECHAR := &"fechar"                        ## so parado em cima de um canteiro vazio, com a enxada


## Devolve {acao, q}. `onde` e `frente` em metros; `na_mao` e a enxada ou o nome da semente. `parado` libera o Tapar.
static func procurar(mundo: Mundo, onde: Vector2, frente: Vector2, na_mao: String, parado := false) -> Dictionary:
	var melhor := {acao = NADA, q = Vector2i(-1, -1)}
	var nota := INF
	var olho := onde + frente * 0.55
	var aqui := Grade.quadrado(onde)
	for y in range(-2, 3):
		for x in range(-2, 3):
			var q := aqui + Vector2i(x, y)
			var c := Grade.centro(q)
			if c.distance_to(onde) > ALCANCE:
				continue
			var acao := acao_em(mundo, q, na_mao)
			if acao == NADA or (acao == FECHAR and (not parado or c.distance_to(onde) > 0.45)):
				continue
			var n := c.distance_to(olho)
			if acao == ABRIR:
				# abre na frente, nunca embaixo do pe, e so se nao houver coisa melhor bem perto
				n += 0.35 + (1.0 if q == aqui else 0.0)
			elif acao == FECHAR:
				n = 0.6                         # ganha de abrir outro, perde de colher e regar o que esta na frente
			if n < nota:
				nota = n
				melhor = {acao = acao, q = q}
	return melhor


static func acao_em(mundo: Mundo, q: Vector2i, na_mao: String) -> StringName:
	if mundo.cultivos.pronto(q):
		return COLHER
	if mundo.cultivos.com_sede(q):
		return REGAR
	if na_mao == ENXADA:
		if mundo.cultivos.vazio(q):
			return FECHAR
		return ABRIR if mundo.pode_abrir(q) else NADA
	return PLANTAR if mundo.pode_plantar(q, na_mao) else NADA


static func fazer(mundo: Mundo, acao: StringName, q: Vector2i, na_mao: String) -> bool:
	match acao:
		COLHER: return mundo.colher(q)
		REGAR: return mundo.regar(q)
		PLANTAR: return mundo.plantar(q, na_mao)
		ABRIR: return mundo.abrir(q)
		FECHAR: return mundo.fechar(q)
	return false
