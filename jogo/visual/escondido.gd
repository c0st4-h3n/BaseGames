class_name Escondido
extends RefCounted
## Quanto de uma pessoa a camera nao ve porque uma casa, uma maquina ou outra coisa grande esta na frente. So faz conta: um risco de cada
## ponto do corpo ate a camera, contra a malha simples das pecas em volta (a mesma da sombra junta). Uma vez por pose, nunca por quadro.
##
## por(peca, malha, lugar)   mais uma coisa que tampa. O que e baixo fica de fora sozinho
## limpar()                  esquece as obras; o que e do mapa (`fixa`) fica
## tirar(dono)               o que tinha este dono caiu
## quanto(pes, olho)         0 a 1: os pes da pessoa e onde esta a camera
##
## Arvore nao entra, porque se abaixa (Cenario.abrir_para). Capim, planta, cerca e movel tambem nao: a pessoa continua aparecendo.

const CORPO: Array[Vector2] = [                 ## para o lado e para cima, em metros. A cabeca e metade do corpo, e metade dos pontos
	Vector2(0, 1.42), Vector2(-0.3, 1.12), Vector2(0.3, 1.12), Vector2(0, 0.95), Vector2(-0.18, 0.62), Vector2(0.18, 0.62), Vector2(-0.14, 0.2), Vector2(0.14, 0.2),
]
const BAIXO := 0.9                              ## metros: menor que isto nao esconde ninguem
const LONGE := 6.0                              ## metros na frente em que a peca mais alta ainda tampa
const FOLGA := 0.35                             ## o que encosta no corpo nao conta (a mesma de silhueta.gdshader)

var _pecas: Array[Dictionary] = []              ## {onde: Vector2, raio, lugar (do mundo para a peca), caixa, corpo, fixa}

static var _corpos: Dictionary[String, TriangleMesh] = {}


func por(peca: String, malha: Mesh, lugar: Transform3D, fixa := false, dono := Grade.NADA) -> void:
	var caixa := malha.get_aabb()
	if (lugar * caixa).end.y < BAIXO:
		return
	if not _corpos.has(peca):
		var x := Lotes.contorno(peca, malha)
		var pontos: PackedVector3Array = x[0]
		var faces := PackedVector3Array()
		for v: int in x[1]:
			faces.append(pontos[v])
		_corpos[peca] = TriangleMesh.new()
		_corpos[peca].create_from_faces(faces)
	var no_chao := lugar * caixa
	_pecas.append({onde = Vector2(no_chao.get_center().x, no_chao.get_center().z), raio = Vector2(no_chao.size.x, no_chao.size.z).length() * 0.5,
		lugar = lugar.affine_inverse(), caixa = caixa, corpo = _corpos[peca], fixa = fixa, dono = dono})


func limpar() -> void:
	_pecas.assign(_pecas.filter(func(x: Dictionary) -> bool: return x.fixa))


func tirar(dono: Vector2i) -> void:
	if dono != Grade.NADA:
		_pecas.assign(_pecas.filter(func(x: Dictionary) -> bool: return x.dono != dono))


func quanto(pes: Vector3, olho: Vector3, altura := 1.0) -> float:
	var para := (olho - pes).normalized()
	var chao := Vector2(pes.x, pes.z)
	var frente := Vector2(para.x, para.z)
	if frente.length() < 0.1:                   # olhando de cima: nada tampa
		return 0.0
	var lado := Vector3(para.z, 0, -para.x).normalized()
	var perto: Array[Dictionary] = []
	for x in _pecas:
		var d: Vector2 = x.onde - chao
		if d.length() < LONGE + x.raio and d.dot(frente) > -x.raio:
			perto.append(x)
	if perto.is_empty():
		return 0.0
	var tampados := 0
	for c in CORPO:
		var de := pes + (lado * c.x + Vector3.UP * c.y) * altura + para * FOLGA
		for x in perto:
			if _corta(x, de, de + para * LONGE * 1.6):
				tampados += 1
				break
	return float(tampados) / CORPO.size()


static func _corta(x: Dictionary, de: Vector3, ate: Vector3) -> bool:
	var a: Vector3 = (x.lugar as Transform3D) * de
	var b: Vector3 = (x.lugar as Transform3D) * ate
	return (x.caixa as AABB).intersects_segment(a, b) != null and not (x.corpo as TriangleMesh).intersect_segment(a, b).is_empty()
