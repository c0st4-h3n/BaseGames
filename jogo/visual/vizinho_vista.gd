class_name VizinhoVista
extends RefCounted
## Abre a vista da conversa: a camera chega perto e baixa, e o que ficou entre ela e os dois tampava o rosto.
## Copa de arvore encolhe em tres poses e volta quando a conversa acaba; casa nao some: a camera e que olha mais de cima.

const DE_LADO := 1.7                            ## metros para cada lado dos dois que precisam ficar limpos
const ATE := 5.5                                ## daqui para a frente nada mais tampa
const BAIXA := 30.0
const ALTA := 50.0
const POSES := [0.62, 0.22, 0.0]

var _cenario: Cenario
var _mundo: Mundo
var _fora: Array[Array] = []                    ## [lote, indice, lugar de sempre]
var _k := 0
var _volta := false


func montar(mundo: Mundo, cenario: Cenario) -> void:
	_mundo = mundo
	_cenario = cenario


## Quantos graus a camera precisa ter para ver este ponto por cima das casas da frente.
func graus(onde: Vector2) -> float:
	return clampf(rad_to_deg(atan(_precisa(onde, DE_LADO * 0.8))), BAIXA, ALTA)


## Nem a camera alta ve quem ficar aqui: tem casa logo na frente.
func tampado(p: Vector2) -> bool:
	return rad_to_deg(atan(_precisa(p, 0.35))) > ALTA


func _precisa(onde: Vector2, de_lado: float) -> float:
	var precisa := tan(deg_to_rad(BAIXA))
	for q in _mundo.obras.feitas:
		var o := _mundo.obras.feitas[q]
		var meio := Obras.meio(o)
		var d := meio - onde
		if d.y < 0.4 or d.y > ATE + 2.0 or absf(d.x) > de_lado + o.lado.x * 0.5:
			continue
		var m := Acervo.malha(Acervo.peca_de(o.id))
		if m == null:
			continue
		var alto := m.get_aabb().end.y * 0.92
		if alto > 0.9:
			precisa = maxf(precisa, (alto - 0.35) / maxf(d.y - o.lado.y * 0.25, 0.3))
	return precisa


## Tira da frente as copas que tampam este ponto.
func abrir(onde: Vector2) -> void:
	fechar(true)
	var sobe := tan(deg_to_rad(graus(onde)))
	for no: MultiMeshInstance3D in _cenario.find_children("*", "MultiMeshInstance3D", true, false):
		var mm := no.multimesh
		if mm == null or mm.mesh == null or not no.is_visible_in_tree():
			continue
		var caixa := mm.mesh.get_aabb()
		if caixa.end.y < 0.8 or caixa.size.x > 6.0:
			continue
		for k in mm.instance_count:
			var t := mm.get_instance_transform(k)
			var e := t.basis.get_scale()
			var r := caixa.size.x * 0.5 * e.x
			var d := Vector2(t.origin.x, t.origin.z) - onde
			if d.y > 0.1 and d.y - r < ATE and absf(d.x) < DE_LADO + r and caixa.end.y * e.y > 0.3 + maxf(d.y - r * 0.6, 0.0) * sobe:
				_fora.append([mm, k, t])
	_k = 0
	_volta = false


func fechar(ja := false) -> void:
	_volta = true
	_k = 0
	if ja:
		for x in _fora:
			_por(x, 1.0)
		_fora.clear()


## Uma pose por batida, enquanto houver o que mexer.
func bateu() -> void:
	if _fora.is_empty() or _k >= POSES.size():
		return
	for x in _fora:
		_por(x, POSES[_k] if not _volta else [0.35, 1.08, 1.0][_k])
	_k += 1
	if _volta and _k >= POSES.size():
		_fora.clear()


static func _por(x: Array, quanto: float) -> void:
	var t: Transform3D = x[2]
	if x[1] < (x[0] as MultiMesh).instance_count:
		(x[0] as MultiMesh).set_instance_transform(x[1], Transform3D(t.basis.scaled(Vector3(lerpf(0.6, 1.0, minf(quanto, 1.0)), quanto, lerpf(0.6, 1.0, minf(quanto, 1.0))) if quanto > 0.0 else Vector3.ONE * 0.001), t.origin if quanto > 0.0 else Vector3(t.origin.x, -5, t.origin.z)))
