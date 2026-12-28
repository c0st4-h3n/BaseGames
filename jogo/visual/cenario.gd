class_name Cenario
extends Node3D
## Monta a fazenda parada. Tudo em lotes (MultiMesh) por pedaco do mapa: no celular a Godot nao agrupa sozinha,
## e um lote so some da conta quando o pedaco inteiro sai da tela.

const PEDACO := 9.0                             ## metros
const RASTEIRAS: Array[String] = ["Caminho", "Pedras_caminho", "Caminho_fazenda", "Pedras_fazenda", "Lago"]
const GRAMA := Color("8cc465")

## Meia largura e meia profundidade do que barra o personagem.
const BARRA := {
	"Casa": Vector2(2.15, 1.6), "Moinho": Vector2(0.6, 0.55), "Torre": Vector2(0.75, 0.75), "Esteira": Vector2(2.0, 0.4),
	"Ipe": Vector2(0.3, 0.3), "Mangueira": Vector2(0.3, 0.3), "Arvore": Vector2(0.3, 0.3), "Arbusto": Vector2(0.45, 0.45),
	"Pedra": Vector2(0.3, 0.3), "Cerca": Vector2(0.65, 0.12), "Lampiao": Vector2(0.12, 0.12), "Lago": Vector2(1.9, 1.05),
	"Caixote": Vector2(0.95, 0.42), "Laboratorio": Vector2(0.88, 0.8),
}
## A origem da esteira fica na ponta, nao no meio.
const CENTRO := {"Esteira": Vector2(2.0, 0.0), "Cerca": Vector2(0.6, 0.0)}

var area := Rect2(-14, -12, 28, 22)             ## x, z: chao com sombra pintada
var passeio := Rect2(-9.5, -7, 19, 14)          ## por onde o personagem anda
var dados: Dictionary
var plantas := PackedVector2Array()
var maquinas := PackedVector2Array()
var lampioes := PackedVector3Array()
var barreiras: Array[Dictionary] = []           ## {centro, meia, giro, peca}
var rasteiro: Array[GeometryInstance3D] = []    ## da para esconder para aliviar
var _casas: Dictionary[Vector2i, Array] = {}    ## barreiras por pedaco de 2 m, para nao conferir o mapa inteiro a cada passo
var _mato: Dictionary[Vector2i, Array] = {}     ## quadrado -> [[lote, indice]], para tirar o mato onde abre canteiro


## `mapa` e o .json com as posicoes; as pecas vem dos .glb da lista.
func montar(mapa := "cenario", arquivos: Array[String] = ["cenario"]) -> void:
	dados = JSON.parse_string(FileAccess.get_file_as_string("res://arte/%s.json" % mapa))
	var malha: Dictionary[String, Mesh] = {}
	for a in arquivos:
		malha.merge(Materiais.malhas("res://arte/%s.glb" % a))
	var lotes := {}
	for i: Dictionary in dados.instancias:
		var t := Transform3D(Basis(Vector3.UP, i.giro).scaled(Vector3.ONE * float(i.escala)), Vector3(i.x, i.y, i.z))
		var onde := Vector2i(floori(i.x / PEDACO), floori(i.z / PEDACO))
		var chave := [i.peca, onde]
		if not lotes.has(chave):
			lotes[chave] = []
		lotes[chave].append(t)
		_registrar(i)
	for chave: Array in lotes:
		_lote(malha[chave[0]], chave[0], lotes[chave])
	_chao()


## Para onde da para andar: escorrega na beirada das coisas e, num canto apertado, fica onde estava.
func andar(de: Vector2, para: Vector2) -> Vector2:
	var p := livre(para)
	return de if dentro(p) else p


## O ponto livre mais perto, saindo de cada barreira pelo lado mais curto.
func livre(p: Vector2, raio := 0.3) -> Vector2:
	for vez in 3:
		p = p.clamp(passeio.position, passeio.end)
		var mexeu := false
		for b: Dictionary in _perto(p):
			var l: Vector2 = (p - b.centro).rotated(b.giro)
			var m: Vector2 = b.meia + Vector2(raio, raio)
			if absf(l.x) >= m.x or absf(l.y) >= m.y:
				continue
			if m.x - absf(l.x) < m.y - absf(l.y):
				l.x = m.x if l.x >= 0.0 else -m.x
			else:
				l.y = m.y if l.y >= 0.0 else -m.y
			p = b.centro + l.rotated(-b.giro)
			mexeu = true
		if not mexeu:
			break
	return p


func dentro(p: Vector2, folga := 0.25) -> bool:
	for b: Dictionary in _perto(p):
		var l: Vector2 = (p - b.centro).rotated(b.giro)
		if absf(l.x) < b.meia.x + folga and absf(l.y) < b.meia.y + folga:
			return true
	return false


## Poe uma coisa que barra o caminho.
func barrar(peca: String, centro: Vector2, meia: Vector2, giro: float, dono := Vector2i(-1, -1)) -> void:
	var b := {centro = centro, meia = meia, giro = giro, peca = peca, dono = dono}
	barreiras.append(b)
	var alcance := Vector2.ONE * (meia.length() + 0.5)
	var de := Vector2i(((centro - alcance) / 2.0).floor())
	var ate := Vector2i(((centro + alcance) / 2.0).floor())
	for y in range(de.y, ate.y + 1):
		for x in range(de.x, ate.x + 1):
			_casas.get_or_add(Vector2i(x, y), []).append(b)


## Tira tudo que as obras barravam.
func desbarrar_obras() -> void:
	var fica := func(x: Dictionary) -> bool: return x.dono.x < 0
	barreiras.assign(barreiras.filter(fica))
	for c in _casas:
		_casas[c] = _casas[c].filter(fica)


func _perto(p: Vector2) -> Array:
	return _casas.get(Vector2i((p / 2.0).floor()), [])


## Tira o mato de um quadrado, porque ali agora tem canteiro.
func limpar_mato(q: Vector2i) -> void:
	for x: Array in _mato.get(q, []):
		(x[0] as MultiMesh).set_instance_transform(x[1], Transform3D(Basis.from_scale(Vector3.ONE * 0.001), Vector3(0, -5, 0)))
	_mato.erase(q)


## Onde esta a primeira peca com este nome, em metros.
func lugar(peca: String) -> Vector2:
	for i: Dictionary in dados.instancias:
		if i.peca == peca:
			return Vector2(i.x, i.z)
	return Vector2.ZERO


func _registrar(i: Dictionary) -> void:
	var p := Vector2(i.x, i.z)
	var peca: String = i.peca
	if peca in ["Milho", "Repolho", "Abobora"]:
		plantas.append(p)
	elif peca == "Moinho":
		maquinas.append(p + Vector2(0.0, 0.4))
	elif peca == "Torre":
		maquinas.append(p + Vector2(0.0, 0.4))
	elif peca == "Casa":
		maquinas.append(p + Vector2(1.2, 1.5))
	elif peca == "Lampiao":
		lampioes.append(Transform3D(Basis(Vector3.UP, i.giro), Vector3(i.x, i.y, i.z)) * Vector3(0.28, 1.1, 0.0))
	if BARRA.has(peca):
		var giro: float = i.giro
		barrar(peca, p + (CENTRO.get(peca, Vector2.ZERO) as Vector2).rotated(-giro), BARRA[peca] * float(i.escala), giro)


func _lote(malha: Mesh, peca: String, lista: Array) -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = malha
	mm.instance_count = lista.size()
	for k in lista.size():
		mm.set_instance_transform(k, lista[k])
	var no := MultiMeshInstance3D.new()
	no.name = peca
	no.multimesh = mm
	no.material_override = Materiais.fresca()
	var mato := peca == "Tufo" or peca.begins_with("Flor")
	if mato or peca in RASTEIRAS:
		no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if mato:
		rasteiro.append(no)
		for k in lista.size():
			var o: Vector3 = lista[k].origin
			var q := Grade.quadrado(Vector2(o.x, o.z))
			if not _mato.has(q):
				_mato[q] = []
			_mato[q].append([mm, k])
	add_child(no, true)


## O celular nao tem sombra de contato automatica, entao ela vai pintada no proprio chao.
func _chao() -> void:
	const P := 0.25
	var nx := int(area.size.x / P) + 1
	var nz := int(area.size.y / P) + 1
	var escuro := PackedFloat32Array()
	escuro.resize(nx * nz)
	for i: Dictionary in dados.instancias:
		var peca: String = i.peca
		if peca in RASTEIRAS:
			continue
		var meia: Vector2 = BARRA.get(peca, Vector2(0.12, 0.12)) * float(i.escala)
		var forca := 0.5
		if peca == "Canteiro":
			meia = Vector2(2.35, 0.3)
		elif peca == "Tufo" or peca.begins_with("Flor"):
			forca = 0.16
		elif peca in ["Milho", "Repolho", "Abobora"]:
			continue
		var giro: float = i.giro
		var c := Vector2(i.x, i.z) + (CENTRO.get(peca, Vector2.ZERO) as Vector2).rotated(-giro)
		var alcance := meia.length() + 0.7
		for zi in range(maxi(0, floori((c.y - alcance - area.position.y) / P)), mini(nz, ceili((c.y + alcance - area.position.y) / P))):
			for xi in range(maxi(0, floori((c.x - alcance - area.position.x) / P)), mini(nx, ceili((c.x + alcance - area.position.x) / P))):
				var l := (area.position + Vector2(xi, zi) * P - c).rotated(giro).abs() - meia
				var fora := l.max(Vector2.ZERO).length()
				var e := forca * (1.0 - smoothstep(0.0, 0.6, fora))
				var k := zi * nx + xi
				escuro[k] = maxf(escuro[k], e)
	# o chao tambem e dividido em pedacos, porque o Mobile aceita 8 luzes por malha
	var passo := int(7.0 / P)
	for z0 in range(0, nz - 1, passo):
		for x0 in range(0, nx - 1, passo):
			_pedaco_de_chao(x0, z0, mini(x0 + passo, nx - 1), mini(z0 + passo, nz - 1), nx, P, escuro)
	# em volta, um chao simples ate perder de vista
	var a := area.position
	var b := area.end
	for r: Rect2 in [Rect2(-45, -50, 90, 50 + a.y), Rect2(-45, b.y, 90, 40 - b.y), Rect2(-45, a.y, 45 + a.x, area.size.y), Rect2(b.x, a.y, 45 - b.x, area.size.y)]:
		_chao_liso(r)


func _pedaco_de_chao(x0: int, z0: int, x1: int, z1: int, nx: int, p: float, escuro: PackedFloat32Array) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var base := GRAMA.srgb_to_linear()
	var larg := x1 - x0 + 1
	for zi in range(z0, z1 + 1):
		for xi in range(x0, x1 + 1):
			var v := area.position + Vector2(xi, zi) * p
			var tom := 1.0 + 0.07 * sin(v.x * 0.9 + 1.7 * sin(v.y * 0.6)) * sin(v.y * 0.8 + 0.4)
			var c := base * tom * (1.0 - escuro[zi * nx + xi])
			c.a = 1.0
			st.set_color(c)
			st.set_normal(Vector3.UP)
			st.set_uv(v * 0.6)
			st.add_vertex(Vector3(v.x, 0.0, v.y))
	for z in z1 - z0:
		for x in x1 - x0:
			var a := z * larg + x
			for k: int in [a, a + 1, a + larg, a + 1, a + larg + 1, a + larg]:
				st.add_index(k)
	st.generate_tangents()
	_por_chao(st.commit())


func _chao_liso(r: Rect2) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for q: Vector2 in [r.position, r.position + Vector2(r.size.x, 0), r.position + Vector2(0, r.size.y), r.end]:
		st.set_color(GRAMA.srgb_to_linear()); st.set_normal(Vector3.UP); st.set_uv(q * 0.6); st.add_vertex(Vector3(q.x, 0, q.y))
	for k: int in [0, 1, 2, 1, 3, 2]:
		st.add_index(k)
	st.generate_tangents()
	_por_chao(st.commit())


func _por_chao(malha: Mesh) -> void:
	var no := MeshInstance3D.new()
	no.mesh = malha
	no.material_override = Materiais.fresca()
	no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(no)
