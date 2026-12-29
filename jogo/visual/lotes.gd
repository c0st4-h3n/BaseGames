class_name Lotes
extends Node3D
## Um lote (MultiMesh) por peca. Quem usa diz tudo de novo a cada vez, e so vai para a placa de video o que mudou de lugar ou de cor.
##
## comecar()                    vai dizer tudo de novo
## por(peca, lugar, cor)        mais uma copia. `cor` pinta a parte marcada da malha (UV2.x = 1); sem ela a peca sai como veio
## terminar()                   pronto: o que ninguem disse some
## trocar(peca, malha)          as mesmas copias com outra malha: e assim que a esteira anda, em poses
## pedaco                       metros de cada pedaco do mapa. 0 = um lote so por peca. Com pedacos, o que esta longe da camera nem e desenhado
##
## A cor viaja no dado de cada copia (INSTANCE_CUSTOM em massa.gdshader): alfa 1 = pintada, 2 = pintada e com a janela apagada, 0 = sem cor.
## Nao da para usar a cor do MultiMesh: ela multiplicaria a peca inteira e estragaria o alfa, que aqui diz se a massa e fosca, polida ou brilha.

const SEM_COR := Color(0, 0, 0, 0)

var malhas: Dictionary[String, Mesh] = {}
var sombra := true
var sem_sombra := {}                            ## pecas deste conjunto que nao fazem sombra (o que e rente ao chao)
var material: Material = Materiais.fresca()
var vivo := 0.0                                 ## quanto a massa se mexe de uma pose para outra
var pedaco := 0.0
var _casas: Dictionary[Vector2i, Dictionary] = {} ## pedaco -> {peca: Lote}
var _trocas: Dictionary[String, String] = {}    ## peca -> a malha que ela mostra agora


class Lote:
	var no := MultiMeshInstance3D.new()
	var mm := MultiMesh.new()
	var lugares: Array[Transform3D] = []
	var cores := PackedColorArray()
	var n := 0                                  ## quantas copias ja foram ditas nesta volta
	var antes := 0                              ## quantas estao na tela
	var cresce := false


func comecar() -> void:
	for c in _casas:
		for peca: String in _casas[c]:
			(_casas[c][peca] as Lote).n = 0


func por(peca: String, t: Transform3D, cor := SEM_COR) -> void:
	var c := Vector2i.ZERO if pedaco <= 0.0 else Vector2i(floori(t.origin.x / pedaco), floori(t.origin.z / pedaco))
	var casa: Dictionary = _casas.get_or_add(c, {})
	var l: Lote = casa.get(peca)
	if l == null:
		if not malhas.has(peca):
			return
		l = _fazer(peca, c)
		casa[peca] = l
	var k := l.n
	l.n += 1
	if k >= l.lugares.size():
		l.lugares.append(t)
		l.cores.append(cor)
		l.cresce = true
	elif l.lugares[k] != t or l.cores[k] != cor:
		l.lugares[k] = t
		l.cores[k] = cor
		if not l.cresce:
			_enviar(l, k)


func terminar() -> void:
	for c: Vector2i in _casas.keys():
		var casa := _casas[c]
		for peca: String in casa.keys():
			var l: Lote = casa[peca]
			if l.cresce:
				l.cresce = false
				if l.lugares.size() > l.mm.instance_count:
					l.mm.instance_count = maxi(l.lugares.size(), 4 if pedaco > 0.0 else 16) if l.mm.instance_count == 0 else l.lugares.size() * 2
				for k in l.lugares.size():
					_enviar(l, k)
			if l.n != l.antes:
				l.antes = l.n
				l.mm.visible_instance_count = l.n
				l.no.visible = l.n > 0
			if l.n == 0 and pedaco > 0.0:       # tiraram a ultima daqui
				l.no.queue_free()
				casa.erase(peca)
		if casa.is_empty():
			_casas.erase(c)


func trocar(peca: String, malha: String) -> void:
	if not malhas.has(malha) or _trocas.get(peca, peca) == malha:
		return
	_trocas[peca] = malha
	for c in _casas:
		if _casas[c].has(peca):
			(_casas[c][peca] as Lote).mm.mesh = malhas[malha]


## Quantas copias desta peca estao na tela, em todos os pedacos.
func quantas(peca: String) -> int:
	var r := 0
	for c in _casas:
		if _casas[c].has(peca):
			r += (_casas[c][peca] as Lote).antes
	return r


## [lugar, cor] de cada copia desta peca que esta na tela.
func copias(peca: String) -> Array:
	var r := []
	for c in _casas:
		if _casas[c].has(peca):
			var l: Lote = _casas[c][peca]
			for k in l.antes:
				r.append([l.lugares[k], l.cores[k]])
	return r


func _enviar(l: Lote, k: int) -> void:
	l.mm.set_instance_transform(k, l.lugares[k])
	l.mm.set_instance_custom_data(k, l.cores[k].srgb_to_linear())


func _fazer(peca: String, c: Vector2i) -> Lote:
	var l := Lote.new()
	l.mm.transform_format = MultiMesh.TRANSFORM_3D
	l.mm.use_custom_data = true                 # so da para ligar antes de ter copias
	l.mm.mesh = malhas[_trocas.get(peca, peca)]
	l.no.name = peca if pedaco <= 0.0 else "%s_%d_%d" % [peca, c.x, c.y]
	l.no.multimesh = l.mm
	l.no.material_override = material
	l.no.visible = false
	if vivo > 0.0:
		l.no.set_instance_shader_parameter(&"vivo", vivo)
	if not sombra or sem_sombra.has(peca):
		l.no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(l.no)
	return l
