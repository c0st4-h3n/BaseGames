class_name TrabalhoVivo
extends RefCounted
## Granja, leiteria e fiacao trabalhando: a parte que gira, o som baixinho e a placa de quem ainda nao chegou.
## Quem trabalha la dentro e gente (`VizinhoRoteiro.trabalhar_la`); aqui fica so o que e da casa. A `Oficina` chama.
##
## encaixe(o, anda, n)    onde esta a parte que gira nesta batida
## espera(o, mundo)       id do vizinho dono deste lugar, se ele ainda nao mora aqui. Vazio se ja mora
## placa(o)                onde a placa de espera fica em pe, na beira da frente
## retratar(em, quem)      cola na placa o retrato de quem falta: a pessoa ve por quem o lugar espera sem ler nada
## escutar(...)           liga e desliga os lacos, pela distancia ao meio da tela

const PARTE := {granja = "prato", leiteria = "batedeira", fiacao = "roda"}
const LACO := {granja = "granja_laco", leiteria = "leiteria_laco", fiacao = "fiacao_laco"}
const EIXO := {x = Vector3.RIGHT, y = Vector3.UP, z = Vector3.BACK}
## Quanto cada uma anda em cada pose. Nenhuma gira lisa: o prato vai de ovo em ovo, a manivela pesa embaixo, a roda vai no pedal.
const PRATO := [0.0, 0.0, 0.0, 0.0, 0.0, -0.06, 0.42, 0.32, 0.16, 0.0]
const MANIVELA := [0.30, 0.42, 0.52, 0.56, 0.48, 0.36, 0.26, 0.24, 0.30, 0.42, 0.52, 0.56, 0.48, 0.36, 0.0, 0.0]
const RODA := [0.36, 0.44, 0.40, 0.32, 0.26, 0.30]
const PERTO := 9.0
const NA_PLACA := Vector3(-0.17, 0.672, 0.049)  ## o meio do pedaco branco da Placa_madeira, que e um pouco deitada
const DEITADA := -0.274

var _andou: Dictionary[Vector2i, float] = {}
var _retratos: Dictionary[Vector2i, MeshInstance3D] = {}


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
	return mundo.vila.da_especie(especie) if especie != "" else ""


static func placa(o: Dictionary) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, 0.06), Vector3(0, 0, o.lado.y * 0.5 - 0.12))


## `quem`: quadrado -> [morador, lugar da placa no mundo].
func retratar(em: Node3D, quem: Dictionary[Vector2i, Array]) -> void:
	for q: Vector2i in _retratos.keys():
		if not quem.has(q):
			_retratos[q].queue_free()
			_retratos.erase(q)
	for q in quem:
		if not _retratos.has(q):
			var no := MeshInstance3D.new()
			var foto := QuadMesh.new()
			foto.size = Vector2.ONE * 0.4
			var m := StandardMaterial3D.new()
			m.albedo_texture = load("res://interface/fotos/%s.png" % quem[q][0])
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
			m.albedo_color = Color(1.35, 1.35, 1.3)     # a placa olha para cima e a foto ja veio com a sombra dela
			m.roughness = 0.9
			foto.material = m
			no.mesh = foto
			no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			em.add_child(no)
			_retratos[q] = no
		_retratos[q].transform = quem[q][1] * Transform3D(Basis(Vector3.RIGHT, DEITADA), NA_PLACA)


func escutar(obras: Array[Dictionary], andando: Dictionary[Vector2i, bool], meio: Vector2) -> void:
	for id: String in LACO:
		var perto := INF
		for o in obras:
			if o.id == id and andando.get(o.q, false):
				perto = minf(perto, Obras.meio(o).distance_to(meio))
		Som.laco(LACO[id], perto < PERTO, -8.0 - minf(perto, PERTO) * 1.8)
