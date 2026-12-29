class_name Lotes
extends Node3D
## Um lote (MultiMesh) por peca. Quem usa diz tudo de novo a cada vez, e so vai para a placa de video o que mudou de lugar ou de cor.
##
## comecar()                    vai dizer tudo de novo
## por(peca, lugar, cor)        mais uma copia. `cor` pinta a parte marcada da malha (UV2.x = 1); sem ela a peca sai como veio
## terminar()                   pronto: o que ninguem disse some
## preparar(pecas)              cria os lotes antes da hora, para quem sabe que vai usar (so sem `pedaco`)
## trocar(peca, malha)          as mesmas copias com outra malha: e assim que a esteira anda, em poses
## quantas(peca), copias(peca), acesos()   o que esta na tela, para teste e medida
## pedaco                       metros de cada pedaco do mapa. 0 = um lote so por peca. Com pedacos, o que esta longe da camera nem e desenhado
## juntar_sombra                para o que quase nunca muda: a sombra de cada quatro pedacos vira uma malha so, sem cor e com metade dos triangulos.
##                              Cinquenta enfeites diferentes na tela fazem sombra em um desenho, em vez de cinquenta. Pede `assentar()` a cada pose
##
## A cor viaja no dado de cada copia (INSTANCE_CUSTOM em massa.gdshader): alfa 1 = pintada, 2 = pintada e com a janela apagada, 0 = sem cor.
## Nao da para usar a cor do MultiMesh: ela multiplicaria a peca inteira e estragaria o alfa, que aqui diz se a massa e fosca, polida ou brilha.

const SEM_COR := Color(0, 0, 0, 0)
const ERRO_DA_SOMBRA := 0.6                     ## ate onde a malha da sombra pode ser simplificada
const SOMBRA_GRANDE := 300                      ## casa e mesa podem ir alem do erro, se ainda sobrar isto de triangulos

var malhas: Dictionary[String, Mesh] = {}
var sombra := true
var sem_sombra := {}                            ## pecas deste conjunto que nao fazem sombra (o que e rente ao chao)
var material: Material = Materiais.fresca()
var vivo := 0.0                                 ## quanto a massa se mexe de uma pose para outra
var pedaco := 0.0
var juntar_sombra := false
var enxuto := 0.0                               ## ate este erro, em metros, a versao mais simples da malha ja serve na distancia do jogo
var refeitas := 0                               ## quantas sombras juntas ja foram feitas, para medir
var _sombras: Dictionary[Vector2i, MeshInstance3D] = {} ## quadra (dois por dois pedacos) -> a sombra dela
var _mudou: Dictionary[Vector2i, int] = {}      ## quadra que mudou -> poses ate refazer a sombra dela

static var _contornos: Dictionary[String, Array] = {} ## peca -> [pontos, triangulos] da malha simplificada
static var _preto: StandardMaterial3D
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
		_marcar(c)
	elif l.lugares[k] != t or l.cores[k] != cor:
		if l.lugares[k] != t:
			_marcar(c)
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
				_marcar(c)
				l.antes = l.n
				l.mm.visible_instance_count = l.n
				l.no.visible = l.n > 0
			if l.n == 0 and pedaco > 0.0:       # tiraram a ultima daqui
				l.no.queue_free()
				casa.erase(peca)
		if casa.is_empty():
			_casas.erase(c)
	if juntar_sombra and _sombras.is_empty():   # acabou de abrir: ninguem quer ver a sombra chegar depois
		_mudou.keys().map(_fazer_sombra)
		_mudou.clear()


## Deixa os lotes destas pecas prontos e vazios: as poses de um bicho, a fumaca, o confete. Assim nada nasce no meio do jogo.
func preparar(pecas: Array) -> void:
	var casa: Dictionary = _casas.get_or_add(Vector2i.ZERO, {})
	for peca: String in pecas:
		if malhas.has(peca) and not casa.has(peca):
			casa[peca] = _fazer(peca, Vector2i.ZERO)


func _marcar(c: Vector2i) -> void:
	if juntar_sombra:
		_mudou[Vector2i(c.x >> 1, c.y >> 1)] = 2


## Uma vez por pose. A quadra que parou de mudar ganha a sombra nova, uma por pose para nao pesar.
func assentar() -> void:
	var feita := false
	for q: Vector2i in _mudou.keys():
		_mudou[q] -= 1
		if _mudou[q] <= 0 and not feita:
			feita = true
			_mudou.erase(q)
			_fazer_sombra(q)


func _fazer_sombra(q: Vector2i) -> void:
	refeitas += 1
	var pontos := PackedVector3Array()
	var ordem := PackedInt32Array()
	for d: Vector2i in [Vector2i.ZERO, Vector2i.RIGHT, Vector2i.DOWN, Vector2i.ONE]:
		var c := q * 2 + d
		for peca: String in _casas.get(c, {}):
			if sem_sombra.has(peca):
				continue
			var l: Lote = _casas[c][peca]
			var x := _contorno(peca, malhas[peca])
			for k in l.n:
				var de := pontos.size()
				pontos.append_array(l.lugares[k] * (x[0] as PackedVector3Array))
				var i := ordem.size()
				ordem.append_array(x[1])
				for j in range(i, ordem.size()):
					ordem[j] += de
	if pontos.is_empty():
		if _sombras.has(q):
			_sombras[q].queue_free()
			_sombras.erase(q)
		return
	if not _sombras.has(q):
		var no := MeshInstance3D.new()
		no.name = "Sombra_%d_%d" % [q.x, q.y]
		no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		if _preto == null:
			_preto = StandardMaterial3D.new()
		no.material_override = _preto
		add_child(no)
		_sombras[q] = no
	var partes := []
	partes.resize(Mesh.ARRAY_MAX)
	partes[Mesh.ARRAY_VERTEX] = pontos
	partes[Mesh.ARRAY_INDEX] = ordem
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, partes)
	_sombras[q].mesh = m


## Tira a sombra do lote e poe outro no igual so para ela, com a malha bem mais simples: na sombra ninguem conta triangulos.
## As copias sao as mesmas (o MultiMesh e um so) e o numero de desenhos nao muda.
static func sombrear(no: MultiMeshInstance3D) -> void:
	no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var s := MultiMeshInstance3D.new()
	s.name = "Sombra"
	s.multimesh = no.multimesh
	s.material_override = no.material_override
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	s.lod_bias = folga(0.35)
	no.add_child(s)


## O `lod_bias` que faz a versao com este erro entrar quando a tela mostra uns 16 m de largura (Ambiente.LARGURA; ele acerta o limite pela tela).
## Bem de perto, na visita e na foto, a malha inteira volta sozinha.
static func folga(erro: float) -> float:
	return 1.0 if erro <= 0.0 else minf(1.0, 0.01 / erro)


## As versoes mais simples que a importacao deixou prontas, da melhor para a pior: erro em metros -> triangulos.
static func simples(malha: Mesh) -> Dictionary:
	var r := {}
	var s := RenderingServer.mesh_get_surface(malha.get_rid(), 0)
	for x: Dictionary in s.get("lods", []):
		var bytes: PackedByteArray = x.index_data
		var ordem := PackedInt32Array()
		if int(s.vertex_count) > 65536:
			ordem = bytes.to_int32_array()
		else:
			ordem.resize(bytes.size() / 2)
			for k in ordem.size():
				ordem[k] = bytes.decode_u16(k * 2)
		r[float(x.edge_length)] = ordem
	return r


## A malha da peca so com os pontos, na versao mais simples que ainda tem a mesma silhueta (a importacao ja a deixou pronta).
## Ler da placa de video custa: uma vez por peca, e fica guardado.
static func _contorno(peca: String, malha: Mesh) -> Array:
	if _contornos.has(peca):
		return _contornos[peca]
	var partes := malha.surface_get_arrays(0)
	var todos: PackedVector3Array = partes[Mesh.ARRAY_VERTEX]
	var ordem: PackedInt32Array = partes[Mesh.ARRAY_INDEX]
	var versoes := simples(malha)
	for erro: float in versoes:
		if erro <= ERRO_DA_SOMBRA or versoes[erro].size() >= SOMBRA_GRANDE * 3:
			ordem = versoes[erro]
	# so os pontos que sobraram
	var novo := {}
	var pontos := PackedVector3Array()
	for k in ordem.size():
		var v := ordem[k]
		if not novo.has(v):
			novo[v] = pontos.size()
			pontos.append(todos[v])
		ordem[k] = novo[v]
	_contornos[peca] = [pontos, ordem]
	return _contornos[peca]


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


## Quantos lotes tem alguma copia: no maximo um desenho para cada um.
func acesos() -> int:
	var r := 0
	for c in _casas:
		for peca: String in _casas[c]:
			r += 1 if (_casas[c][peca] as Lote).antes > 0 else 0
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
	l.no.lod_bias = folga(enxuto)
	if vivo > 0.0:
		l.no.set_instance_shader_parameter(&"vivo", vivo)
	if not sombra or juntar_sombra or sem_sombra.has(peca):
		l.no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	else:
		sombrear(l.no)
	add_child(l.no)
	return l
