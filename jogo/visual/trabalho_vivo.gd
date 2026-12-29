class_name TrabalhoVivo
extends RefCounted
## Granja, leiteria e fiacao trabalhando: a parte que gira, o som baixinho e a placa de quem ainda nao chegou.
## Quem trabalha la dentro e gente (`VizinhoRoteiro.trabalhar_la`); aqui fica so o que e da casa. A `Oficina` chama.
##
## encaixe(o, anda, n)    onde esta a parte que gira nesta batida
## espera(o, mundo)       id do vizinho dono deste lugar, se ele ainda nao mora aqui. Vazio se ja mora
## escutar(...)           liga e desliga os lacos, pela distancia ao meio da tela

const PARTE := {granja = "prato", leiteria = "batedeira", fiacao = "roda"}
const LACO := {granja = "granja_laco", leiteria = "leiteria_laco", fiacao = "fiacao_laco"}
const EIXO := {x = Vector3.RIGHT, y = Vector3.UP, z = Vector3.BACK}
## Quanto cada uma anda em cada pose. Nenhuma gira lisa: o prato vai de ovo em ovo, a manivela pesa embaixo, a roda vai no pedal.
const PRATO := [0.0, 0.0, 0.0, 0.0, 0.0, -0.06, 0.42, 0.32, 0.16, 0.0]
const MANIVELA := [0.30, 0.42, 0.52, 0.56, 0.48, 0.36, 0.26, 0.24, 0.30, 0.42, 0.52, 0.56, 0.48, 0.36, 0.0, 0.0]
const RODA := [0.36, 0.44, 0.40, 0.32, 0.26, 0.30]
const PERTO := 9.0

var _andou: Dictionary[Vector2i, float] = {}


func esquecer() -> void:
	_andou.clear()


static func e(o: Dictionary) -> bool:
	return PARTE.has(o.id)


static func peca_que_gira(o: Dictionary) -> String:
	return "%s_%s" % [Acervo.peca_de(o.id), PARTE[o.id]]


func encaixe(o: Dictionary, anda: bool, n: int) -> Transform3D:
	var x: Dictionary = Oficina.tabela("trabalho")[Acervo.peca_de(o.id)]
	if anda:
		var ritmo: Array = {granja = PRATO, leiteria = MANIVELA, fiacao = RODA}[o.id]
		_andou[o.q] = fposmod(_andou.get(o.q, 0.0) + float(ritmo[(n + absi(hash(o.q)) % 7) % ritmo.size()]), TAU)
	return Transform3D(Basis(EIXO[x.gira], _andou.get(o.q, 0.0)), Oficina.vetor(x[PARTE[o.id]]))


static func espera(o: Dictionary, mundo: Mundo) -> String:
	var dono := de_quem(o, mundo)
	return "" if dono == "" or mundo.vila.chegou(dono) else dono


static func de_quem(o: Dictionary, mundo: Mundo) -> String:
	var especie := mundo.producao.trabalho(o)
	for m in mundo.ajustes.moradores:
		if especie != "" and m.especie == especie:
			return m.id
	return ""


func escutar(obras: Array[Dictionary], andando: Dictionary[Vector2i, bool], meio: Vector2) -> void:
	for id: String in LACO:
		var perto := INF
		for o in obras:
			if o.id == id and andando.get(o.q, false):
				perto = minf(perto, Obras.meio(o).distance_to(meio))
		Som.laco(LACO[id], perto < PERTO, -8.0 - minf(perto, PERTO) * 1.8)
