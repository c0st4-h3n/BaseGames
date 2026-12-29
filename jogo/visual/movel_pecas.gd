class_name MovelPecas
extends Node3D
## Os moveis em cena: um no por peca, com a cor dela, o que se mexe e o que mora em cima da estante. So le a `Casa`.
##
## refazer()         confere a casa e so toca no que mudou. Peca nova entra com um pulinho, em poses
## mexer(n)          uma pose: pendulo, peixe, nota do radio
## usar(m)           a peca reage a quem mexe nela (abre, apita, borbulha)
## lampadas()        [lugar, alcance] do que ilumina

const PULO: Array[float] = [0.72, 1.16, 0.94, 1.04, 1.0]
const VAO := Vector3(0.24, 0.27, 0.24)         ## o que cabe em cada lugar da estante

static var _tabela := {}                        ## arte/enfeites.json
static var _minhas: Dictionary[String, Mesh] = {}       ## arte/movel_casa.glb: o que so existe aqui dentro

var mundo: Mundo
var lembrancas: Array[String] = []              ## as malhas do que vai na estante, na ordem
var _nos: Dictionary[String, Dictionary] = {}   ## "id:x,y" -> {no, corpo, mexe, ficha, m, pulo, usa}
var tocando := false                            ## o radio esta ligado
var apagadas: Dictionary[Vector2i, bool] = {}   ## luminarias que a pessoa desligou


func montar(de: Mundo) -> void:
	mundo = de


static func minha(peca: String) -> Mesh:
	if _minhas.is_empty():
		_minhas = Materiais.malhas("res://arte/movel_casa.glb")
	return _minhas[peca]


## Os 9 lugares de lembranca: tres em cima e tres em cada prateleira livre, no espaco da estante.
static func vaga(i: int) -> Vector3:
	return Vector3((i % 3 - 1) * 0.262, [1.160, 0.812, 0.462][i / 3], -0.19)


static func ficha(id: String) -> Dictionary:
	if _tabela.is_empty():
		_tabela = JSON.parse_string(FileAccess.get_file_as_string("res://arte/enfeites.json"))
	return _tabela.get(Acervo.peca_de(id), {})


## O meio de um quadrado do quarto, em metros.
static func meio(q: Vector2i) -> Vector2:
	return Vector2(q) + Vector2(0.5, 0.5) - MovelQuarto.TAMANHO * 0.5


static func quadrado(p: Vector2) -> Vector2i:
	return Vector2i((p + MovelQuarto.TAMANHO * 0.5).floor())


static func cor_de(id: String, cor: int) -> Color:
	return Color(Ajustes.aparencias().cores[cor]) if cor >= 0 else Color(ficha(id).get("cor", "#ffffff"))


## Uma peca solta, com a cor: serve ao quarto e a previa de arrumar.
static func fazer(id: String, cor: int, material: Material = null) -> Node3D:
	var no := Node3D.new()
	var f := ficha(id)
	var malhas: Array = [[Acervo.peca_de(id), Vector3.ZERO]]
	if f.has("mexe") and f.mexe.peca != "Radio_nota":
		if f.mexe.peca == Acervo.peca_de(id):   # a cadeira de balanco inteira se mexe
			malhas.clear()
		malhas.append([f.mexe.peca, Vector3(f.mexe.ponto[0], f.mexe.ponto[1], f.mexe.ponto[2])])
	for x: Array in malhas:
		var m := MeshInstance3D.new()
		m.name = x[0]
		m.mesh = Acervo.malha(x[0])
		m.position = x[1]
		m.material_override = material if material != null else Materiais.fresca()
		if material == null:
			m.set_instance_shader_parameter(&"tom", cor_de(id, cor))
		no.add_child(m)
	return no


static func girado(giro: int) -> float:
	return -giro * PI / 2


func refazer(sem_pulo := false) -> void:
	var tem := {}
	for m in mundo.casa.todos():
		var chave := "%s:%d,%d" % [m.id, m.q.x, m.q.y]
		tem[chave] = true
		if not _nos.has(chave):
			_por(chave, m, sem_pulo)
		var x := _nos[chave]
		x.m = m
		(x.no as Node3D).rotation.y = girado(m.giro)
		for f in (x.no as Node3D).get_children():
			if f is MeshInstance3D and not f.has_meta(&"solta"):
				f.set_instance_shader_parameter(&"tom", cor_de(m.id, m.cor))
	for chave: String in _nos.keys():
		if not tem.has(chave):
			(_nos[chave].no as Node3D).free()
			_nos.erase(chave)
	_encher_estantes()


func _por(chave: String, m: Dictionary, sem_pulo: bool) -> void:
	var no := fazer(m.id, m.cor)
	var c := meio(m.q)
	if m.id == "bau" and m.q.y == 0:
		c.y += 0.15                             # a tampa aberta nao entra na janela nem na cortina
	no.position = Vector3(c.x, 0.018, c.y)
	add_child(no)
	_nos[chave] = {no = no, m = m, ficha = ficha(m.id), pulo = PULO.size() if sem_pulo else 0, usa = 0}
	if m.id == "radio":
		var nota := MeshInstance3D.new()
		nota.name = "Nota"
		nota.mesh = Acervo.malha("Radio_nota")
		nota.material_override = Materiais.fresca()
		nota.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		nota.set_meta(&"solta", true)
		nota.visible = false
		no.add_child(nota)


## Presente de vizinho, premio de festa e trofeu, em miniatura. Com lembranca para mostrar, a estante troca os livros por espaco.
func _encher_estantes() -> void:
	var k := 0
	for chave in _nos:
		if _nos[chave].m.id != "estante":
			continue
		var no: Node3D = _nos[chave].no
		var quero := lembrancas.slice(k, k + 9)
		k += 9
		(no.get_node(^"Estante") as MeshInstance3D).mesh = minha("Estante_livre") if not quero.is_empty() else Acervo.malha("Estante")
		var tem := no.find_children("Lembranca*", "MeshInstance3D", false, false)
		for i in maxi(tem.size(), quero.size()):
			if i >= quero.size():
				tem[i].free()
				continue
			var l: MeshInstance3D = tem[i] if i < tem.size() else MeshInstance3D.new()
			l.mesh = Acervo.malha(quero[i])
			var caixa := l.mesh.get_aabb()
			var e := minf(minf(VAO.x / caixa.size.x, VAO.y / caixa.size.y), VAO.z / caixa.size.z)
			l.scale = Vector3.ONE * e
			l.position = vaga(i) - Vector3(caixa.get_center().x, caixa.position.y, caixa.get_center().z) * e
			if i >= tem.size():
				l.name = "Lembranca%d" % i
				l.material_override = Materiais.fresca()
				l.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				l.set_meta(&"solta", true)
				no.add_child(l)


func no_de(m: Dictionary) -> Node3D:
	return _nos.get("%s:%d,%d" % [m.id, m.q.x, m.q.y], {}).get("no")


func usar(m: Dictionary) -> void:
	var x: Dictionary = _nos.get("%s:%d,%d" % [m.id, m.q.x, m.q.y], {})
	if not x.is_empty():
		x.usa = 1


func pular(m: Dictionary) -> void:
	var x: Dictionary = _nos.get("%s:%d,%d" % [m.id, m.q.x, m.q.y], {})
	if not x.is_empty():
		x.pulo = 1


func mexer(n: int) -> void:
	for chave in _nos:
		var x := _nos[chave]
		var no: Node3D = x.no
		if x.pulo < PULO.size():
			no.scale = Vector3(2.0 - PULO[x.pulo], PULO[x.pulo], 2.0 - PULO[x.pulo]) if PULO[x.pulo] > 0.8 else Vector3.ONE * PULO[x.pulo]
			x.pulo += 1
		if x.usa > 0:                           # treme e volta: alguem mexeu
			no.scale = Vector3.ONE + Vector3(0.05, -0.07, 0.05) * (sin(x.usa * 2.2) * (1.0 - x.usa / 7.0))
			x.usa = x.usa + 1 if x.usa < 7 else 0
			if x.usa == 0:
				no.scale = Vector3.ONE
		if x.m.id == "radio":
			_dancar(no, n)
			continue
		var f: Dictionary = x.ficha.get("mexe", {})
		if f.is_empty():
			continue
		var peca := no.get_node(NodePath(f.peca)) as Node3D
		match f.jeito:
			"balanca":
				var v := sin(n * (0.52 if x.m.id != "aquario" else 0.16)) * 0.5 + 0.5
				var g := deg_to_rad(lerpf(f.graus[0], f.graus[1], v))
				peca.rotation = Vector3(g if f.eixo == "x" else 0.0, g if f.eixo == "y" else 0.0, g if f.eixo == "z" else 0.0)
			"gira":
				peca.rotation.y = n * 0.22
			"treme":
				peca.position.y = float(f.ponto[1]) + (0.03 if n / 4 % 2 == 0 else 0.0)


## O radio ligado balanca no ritmo e solta uma nota atras da outra.
func _dancar(no: Node3D, n: int) -> void:
	var nota := no.get_node(^"Nota") as Node3D
	nota.visible = tocando
	if not tocando:
		no.rotation.z = 0.0
		return
	var k := n % 16
	no.rotation.z = 0.045 if n / 4 % 2 == 0 else -0.045
	var lado := 1.0 if n / 16 % 2 == 0 else -1.0
	nota.position = Vector3(0.1 + lado * (0.05 + 0.022 * k), 0.86 + 0.055 * k + (0.05 if k / 2 % 2 == 0 else 0.0), 0.05)
	nota.rotation = Vector3(0, 0, 0.3 if k / 2 % 2 == 0 else -0.3)
	nota.scale = Vector3.ONE * (0.6 if k == 0 or k > 13 else 1.25)


func lampadas() -> Array:
	var r := []
	for chave in _nos:
		var x := _nos[chave]
		if x.ficha.has("luz") and not apagadas.has(x.m.q):
			var l: Array = x.ficha.luz
			r.append([(x.no as Node3D).transform * Vector3(l[0], l[1] + 0.12, l[2]), 3.6 if x.m.id == "luminaria" else 2.8])
	return r
