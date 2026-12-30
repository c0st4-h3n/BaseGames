class_name TerrenoGolpe
extends Node3D
## O que a massinha do chao faz quando apanha: treme, amassa, mostra a marca do golpe e solta lasca. No ultimo, a arvore tomba e vira toco,
## a pedra e o tronco racham em pedacos e a moita achata. Tudo em poses. Enquanto so treme, mexe na propria copia do lote; o que cai e uma
## peca solta que existe por dois segundos. Nenhuma regra mora aqui: quem diz que caiu e o Mundo.
##
## alvo(chave, de, com)       onde a ferramenta encosta, no chao, para quem esta em `de`
## bater(chave, de, baixo)    um golpe que nao derruba. `baixo` = decibeis a menos; MUDO se quem bate ja faz o som
## derrubar(chave, de, para)  o ultimo golpe. `para` = Callable com o destino dos pedacos; vazio = a pessoa
## sumir(chave)               saiu sem ninguem ver
## a_vista(chave)             a camera esta olhando para la?
## caindo()                   ainda tem coisa no ar: a festa espera
## limpar_tocos(), limpar_em(retangulo)   amanheceu, ou construiram em cima
## pisar(onde)                onde esta a pessoa: o toco amassa embaixo do pe
## fitar()                    a fita do Joao mudou de lugar

const TREME := {                                ## [graus para longe de quem bate, altura] em cada pose
	arvore = [[6.5, 0.94], [-4.5, 1.05], [2.6, 0.98], [-1.1, 1.01], [0.0, 1.0]],
	pedra = [[3.0, 0.84], [-3.5, 1.08], [1.6, 0.96], [0.0, 1.02], [0.0, 1.0]],
	moita = [[9.0, 0.72], [-9.0, 1.2], [5.0, 0.9], [-3.0, 1.06], [0.0, 1.0]]}
const MUDO := 99.0
const INCLINA := 1.3                            ## graus que cada golpe deixa na arvore, ate ela cair
## O tombo acompanha `arvore_cai`: o estalo, a demora, a descida e o baque na pose 17, com um segundo baque na 19.
const TOMBO: Array[float] = [0.075, 0.03, 0.05, 0.06, 0.06, 0.06, 0.08, 0.10, 0.10, 0.13, 0.17, 0.22, 0.29, 0.38, 0.50, 0.65, 0.83, 1.02, 0.90, 1.0, 0.97, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0]
const TOMBO_ALTO := {0: 0.95, 1: 1.03, 17: 0.80, 18: 1.10, 19: 0.92, 20: 1.03, 23: 1.08, 24: 0.62, 25: 0.34, 26: 0.12}
const BAQUE := 17
const ENTREGA := 24                             ## a copa amassa e os pedacos saltam
const ACHATA: Array[Vector2] = [Vector2(1.1, 0.78), Vector2(0.88, 1.22), Vector2(1.28, 0.46), Vector2(1.46, 0.2), Vector2(1.38, 0.3), Vector2(1.5, 0.13), Vector2(1.1, 0.05)] ## largura e altura da moita
## Os cacos: quanto abrem (em metros), quanto pulam, quanto viram (em graus) e a altura.
const ABRE: Array[float] = [0.02, 0.05, 0.05, 0.20, 0.34, 0.42, 0.45, 0.46, 0.46, 0.46, 0.46, 0.46]
const PULA: Array[float] = [0.0, 0.02, 0.02, 0.20, 0.16, 0.0, 0.07, 0.0, 0.0, 0.0, 0.0, 0.0]
const VIRA: Array[float] = [2.0, 5.0, 5.0, 18.0, 34.0, 46.0, 40.0, 44.0, 44.0, 44.0, 44.0, 44.0]
const CACO_ALTO: Array[float] = [0.9, 1.05, 1.0, 1.06, 1.0, 0.8, 1.05, 1.0, 1.0, 1.08, 0.5, 0.18]
const VIRA_A_MORDIDA := 0.9                     ## radianos que ela anda em volta do tronco, para o lado da camera, se quem bate esta de lado
const MOSTRA := 6                               ## pedacos voando de uma vez, no maximo: o resto vai junto neles
const DO_CHAO: Array[String] = ["Seco_tronco_2"] ## ja e um toco: nao deixa outro
const ALTO_DO_GOLPE := {machado = 0.39, picareta = 0.31}
const FITAS := {Arvore = "Fita", Ipe = "Fita", Mangueira = "Fita", Tronco_caido = "Fita_Tronco_caido", Rochedo = "Fita_Rochedo"}

var _mundo: Mundo
var _cenario: Cenario
var _efeitos: Efeitos
var _tremores: Dictionary[Vector2i, Dictionary] = {}
var _marcas: Dictionary[Vector2i, Dictionary] = {} ## a mordida em cada um: {lugar, vezes, peca}
var _torto: Dictionary[Vector2i, Array] = {}    ## [eixo, graus] que a arvore ja nao volta
var _quedas: Array[Dictionary] = []
var _tocos: Array[Dictionary] = []              ## {onde, lugar, seco, alto, dono}
var _pessoa := Vector2.INF
var _presas := Lotes.new()                      ## mordidas e fitas: andam com a peca delas
var _presas_velhas := true
var _troncos := Lotes.new()                     ## os tocos vivos
var _troncos_secos := Lotes.new()
var _por_ler: Array[String] = []                ## pecas que ainda nao foram lidas nesta estacao


func montar(mundo: Mundo, cenario: Cenario, efeitos: Efeitos) -> void:
	_mundo = mundo
	_cenario = cenario
	_efeitos = efeitos
	_presas.malhas = {"Talho": TerrenoCacos.talho(), "Racha": TerrenoCacos.racha()}
	for f: String in FITAS.values():
		_presas.malhas[f] = Acervo.malha(f)
	_presas.enxuto = 0.06
	add_child(_presas)
	_presas.preparar(_presas.malhas.keys())
	for no: GeometryInstance3D in _presas.find_children("Fita*", "GeometryInstance3D", true, false):
		no.set_instance_shader_parameter(&"cede", 1.0)
	_troncos_secos.material = Materiais.seca()
	for t: Lotes in [_troncos, _troncos_secos]:
		t.malhas = {"Toco": Acervo.malha("Toco") if t == _troncos else TerrenoCacos.desbotar(Acervo.malha("Toco"))}
		add_child(t)
		t.preparar(["Toco"])
	_ler_tudo()
	while not _por_ler.is_empty():              # ao abrir, de uma vez; quando a estacao vira, uma por pose
		_ler_uma()
	_cenario.mudou_estacao.connect(func(_qual: int, _aos_poucos: bool) -> void: _ler_tudo())
	Compasso.bateu.connect(_bateu)
	fitar()


func _ler_tudo() -> void:
	_por_ler.assign(Ajustes.objetos().keys())


func _ler_uma() -> void:
	var peca: String = _por_ler.pop_back()
	TerrenoCacos.preparar(peca, _cenario.malha_agora(peca))


# ---------------------------------------------------------------- perguntas

func alvo(chave: Vector2i, de: Vector2) -> Vector2:
	var c := _contato(chave, de)
	return Vector2(c.onde.x, c.onde.z) if not c.is_empty() else _mundo.objetos.lista[chave].onde


func _contato(chave: Vector2i, de: Vector2) -> Dictionary:
	var pecas := _cenario.pecas_de(chave)
	if pecas.is_empty():
		return {}
	var x: Array = pecas[0]
	return TerrenoCacos.contato(x[3], _cenario.malha_agora(x[3]), x[4], de, ALTO_DO_GOLPE[String(_mundo.objetos.lista[chave].com)])


func a_vista(chave: Vector2i) -> bool:
	var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
	if cam == null or not _cenario.is_visible_in_tree():
		return false
	var o: Vector2 = _mundo.objetos.lista[chave].onde
	for alto: float in [0.0, 1.0, 2.0]:
		if cam.is_position_in_frustum(Vector3(o.x, alto, o.y)):
			return true
	return false


func caindo() -> bool:
	return not _quedas.is_empty()


static func _tipo(peca: String) -> String:
	if "moita" in peca or peca == "Arbusto":
		return "moita"
	return "arvore" if peca in ["Arvore", "Ipe", "Mangueira", "Seco_tronco_0", "Seco_tronco_1"] else "pedra"


# ---------------------------------------------------------------- um golpe

func bater(chave: Vector2i, de: Vector2, baixo := 0.0) -> void:
	var c := _contato(chave, de)
	if c.is_empty():
		return
	var o := _mundo.objetos.lista[chave]
	var tipo := _tipo(o.peca)
	if baixo < MUDO:
		Som.tocar(String(o.com), -baixo)
	_lascas(o, c, 8)
	var eixo := _eixo(o.onde - de)
	_tremores[chave] = {pose = -1, eixo = eixo, tipo = tipo, onde = o.onde, desde = Compasso.n}
	if tipo == "arvore":
		_torto[chave] = [eixo, minf(float(_torto.get(chave, [eixo, 0.0])[1]) + INCLINA, INCLINA * 5.0)]
	if tipo != "moita" and c.achou:
		_morder(chave, o, de)
	_mostrar_tremor(chave)


func _morder(chave: Vector2i, o: Dictionary, de: Vector2) -> void:
	if not _marcas.has(chave):
		var d: Vector2 = de - o.onde
		var c := _contato(chave, o.onde + d.rotated(clampf(d.angle_to(Vector2.DOWN), -VIRA_A_MORDIDA, VIRA_A_MORDIDA)))
		if _tipo(o.peca) != "arvore":
			var x: Array = _cenario.pecas_de(chave)[0]
			var perto := _contato(chave, de)
			var em := TerrenoCacos._meio(x[3], x[4], de).lerp(Vector2(perto.onde.x, perto.onde.z), 0.45)
			c.merge(TerrenoCacos.a_mostra(_cenario.malha_agora(x[3]), x[4], em), true)
		var n: Vector3 = c.normal
		if n.y > 0.9:
			n = (n + Vector3(0, 0, 0.3)).normalized()
		var b := Basis.looking_at(-n, Vector3.UP)   # +Z para fora
		_marcas[chave] = {lugar = Transform3D(b, c.onde + n * 0.004), vezes = 0, peca = "Talho" if o.com == &"machado" else "Racha", tomba = _tipo(o.peca) == "arvore"}
	_marcas[chave].vezes += 1
	_presas_velhas = true


func _lascas(o: Dictionary, c: Dictionary, quantas: int) -> void:
	var cor: Color = c.cor
	var dentro := TerrenoCacos.miolo(o.peca, cor, o.seco)
	var n: Vector3 = c.normal
	_efeitos.lascar(c.onde + n * 0.06, Vector3(n.x, 0.0, n.z).normalized(), [dentro, cor, dentro.lerp(cor, 0.4)], quantas)
	if _tipo(o.peca) != "pedra":                # a copa balanca e solta folha
		_folhas(o, 3 if _tipo(o.peca) == "arvore" else 2, Vector3(o.onde.x, 2.1 if _tipo(o.peca) == "arvore" else 0.5, o.onde.y))


func _folhas(o: Dictionary, quantas: int, onde: Vector3) -> void:
	if o.seco:
		return
	for k in quantas:
		_efeitos.soltar(["Petala", "Folha_cai", "Folha_cai", "Petala"][_cenario.qual_estacao()], onde + Vector3(randf_range(-0.7, 0.7), randf_range(-0.2, 0.4), randf_range(-0.6, 0.6)), 1, 0.7)


static func _eixo(para: Vector2) -> Vector3:
	var d := para.normalized() if para.length() > 0.01 else Vector2.UP
	return Vector3(d.y, 0.0, -d.x)


## Girar em volta do pe e amassar para baixo, sem perder volume.
static func _torcer(pe: Vector3, eixo: Vector3, angulo: float, alto: float) -> Transform3D:
	var largo := 1.0 / sqrt(maxf(alto, 0.4))
	return Transform3D(Basis.IDENTITY, pe) * Transform3D(Basis(eixo, angulo) * Basis.from_scale(Vector3(largo, alto, largo)), Vector3.ZERO) * Transform3D(Basis.IDENTITY, -pe)


func _agora(chave: Vector2i) -> Transform3D:
	var o := _mundo.objetos.lista[chave]
	var pe := Vector3(o.onde.x, 0.0, o.onde.y)
	var fica: Array = _torto.get(chave, [Vector3.RIGHT, 0.0])
	var t := _torcer(pe, fica[0], deg_to_rad(fica[1]), 1.0)
	if _tremores.has(chave):
		var x := _tremores[chave]
		var p: Array = TREME[x.tipo][clampi(x.pose, 0, TREME[x.tipo].size() - 1)]
		t = _torcer(pe, x.eixo, deg_to_rad(p[0]), p[1]) * t
	return t


func _mostrar_tremor(chave: Vector2i) -> void:
	_tremores[chave].pose += 1
	if _tremores[chave].pose >= TREME[_tremores[chave].tipo].size():
		_tremores.erase(chave)
	if not _cenario.sumiu(chave):
		_cenario.mexer(chave, _agora(chave))
	if _marcas.has(chave) or _mundo.objetos.marcados.has(chave):
		_presas_velhas = true


# ---------------------------------------------------------------- o ultimo golpe

func derrubar(chave: Vector2i, de: Vector2, para := Callable(), baixo := 0.0) -> void:
	var o := _mundo.objetos.lista[chave]
	var pecas := _cenario.pecas_de(chave)
	if pecas.is_empty() or _cenario.sumiu(chave):
		sumir(chave)
		return
	var c := _contato(chave, de)
	_lascas(o, c, 10)
	Som.tocar(String(o.com), -baixo)
	var q := {o = o, pose = -1, desde = Compasso.n, nos = [], lugares = [], tipo = _tipo(o.peca), para = para, pe = Vector3(o.onde.x, 0.0, o.onde.y), de = de, baixo = baixo, torto = _torto.get(chave, [Vector3.RIGHT, 0.0]), com_cacos = false, cor = TerrenoCacos.miolo(o.peca, c.cor, o.seco)}
	for x: Array in pecas:
		var malha := _cenario.malha_agora(x[3])
		if TerrenoCacos.PARTES.has(x[3]):
			q.com_cacos = true
			for k: Dictionary in TerrenoCacos.cacos(x[3], malha):
				_soltar(q, k.malha, x[4], o.seco, (x[4] as Transform3D) * (k.centro as Vector3))
		else:
			_soltar(q, malha, x[4], o.seco, Vector3.INF)
	match q.tipo:
		"arvore":
			_preparar_tombo(q, pecas[0])
			Som.tocar("arvore_cai", -1.0 - baixo)
		"moita":
			Som.tocar("moita_sai", -baixo)
		_:
			Som.tocar("pedra_quebra" if o.com == &"picareta" else "moita_sai", -baixo)
	_esquecer(chave)
	_cenario.tirar(chave)
	_quedas.append(q)
	_andar_queda(q)


func sumir(chave: Vector2i) -> void:
	_esquecer(chave)
	_cenario.tirar(chave)


func _esquecer(chave: Vector2i) -> void:
	_tremores.erase(chave)
	_torto.erase(chave)
	_marcas.erase(chave)
	_presas_velhas = true


func _soltar(q: Dictionary, malha: Mesh, lugar: Transform3D, seco: bool, centro: Vector3) -> void:
	var no := MultiMeshInstance3D.new()         # um lote de uma copia so: a placa ja sabe desenhar assim. Malha avulsa saia escura nas primeiras poses
	no.multimesh = MultiMesh.new()
	no.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	no.multimesh.mesh = malha
	no.multimesh.instance_count = 1
	no.multimesh.set_instance_transform(0, Transform3D.IDENTITY)
	no.material_override = Materiais.seca() if seco else Materiais.fresca()
	no.transform = lugar
	if q.tipo == "arvore":
		no.set_instance_shader_parameter(&"cede", 1.0)
	add_child(no)
	q.nos.append(no)
	q.lugares.append([lugar, centro])


## Para onde ela cai: para longe de quem bateu, desviando de casa e de maquina se der. E ate onde: a copa encosta no chao.
func _preparar_tombo(q: Dictionary, x: Array) -> void:
	var longe: Vector2 = (q.o.onde - q.de).normalized()
	var melhor := longe
	var menos := 99
	for a: float in [0.0, 0.5, -0.5, 1.0, -1.0, 1.4, -1.4]:
		var d := longe.rotated(a)
		var bate := 0
		for r: float in [0.9, 1.6, 2.3, 2.9]:
			bate += 1 if _cenario.dentro(q.o.onde + d * r, 0.1) else 0
			bate += 2 if _pessoa.distance_to(q.o.onde + d * r) < 0.7 else 0     # o Joao nao derruba em cima de ninguem
		if bate < menos:
			menos = bate
			melhor = d
	q.rumo = melhor
	q.eixo = _eixo(melhor)
	var e := (x[4] as Transform3D).basis.get_scale().x
	q.quina = q.pe + Vector3(melhor.x, 0.0, melhor.y) * 0.13 * e + Vector3(0, 0.24 * e, 0)
	var tronco := _cenario.malha_agora(x[3])
	var largo := TerrenoCacos.grossura(tronco) * 1.9
	_soltar(q, TerrenoCacos.tampa(q.o.seco), (x[4] as Transform3D) * Transform3D(Basis(Vector3.RIGHT, PI * 0.5) * Basis.from_scale(Vector3(largo, largo, 1.0)), Vector3(0, 0.03, 0)), false, Vector3.INF)
	q.ate = TerrenoCacos.deitar(_cenario.malha_agora(x[3]), x[4], q.eixo, q.quina)
	if q.o.peca in DO_CHAO:
		return
	var t := {onde = q.o.onde, lugar = Transform3D(Basis(Vector3.UP, q.o.onde.x * 7.0).scaled(Vector3.ONE * 0.82 * e), q.pe), seco = q.o.seco, alto = 0.7, chave = q.o.chave}
	_tocos.append(t)
	_cenario.por_sombra(q.o.chave, [{centro = q.o.onde, meia = Vector2(0.24, 0.24) * e, giro = 0.0, forca = 0.45}])


func _andar_queda(q: Dictionary) -> bool:
	q.pose += 1
	match q.tipo:
		"arvore": return _tombar(q)
		"moita": return _achatar(q)
	return _rachar(q) if q.com_cacos else _achatar(q)


func _tombar(q: Dictionary) -> bool:
	var k: int = q.pose
	if k >= TOMBO.size():
		return _acabou(q)
	var a: float = q.ate * TOMBO[k]
	# amassa no comprido da arvore enquanto ela esta em pe, e contra o chao quando ja deitou
	var alto: float = TOMBO_ALTO.get(k, 1.0)
	var t := _torcer(q.pe, q.torto[0], deg_to_rad(q.torto[1]) * maxf(0.0, 1.0 - k / 8.0), 1.0)
	if k < BAQUE:
		t = _torcer(q.quina, q.eixo, a, alto) * t
	else:
		t = _torcer(Vector3(q.quina.x, 0.0, q.quina.z), q.eixo, 0.0, alto) * _torcer(q.quina, q.eixo, a, 1.0) * t
	var rumo := Vector3(q.rumo.x, 0.0, q.rumo.y)
	if k >= ENTREGA:                            # ao achatar, escorrega para longe do toco: senao ele fura o tronco
		t = Transform3D(Basis.IDENTITY, rumo * 0.55) * t
	var cede := 1.0 - smoothstep(0.12, 0.45, TOMBO[k])
	for i in q.nos.size():
		var no: MultiMeshInstance3D = q.nos[i]
		no.transform = t * (q.lugares[i][0] as Transform3D)
		no.set_instance_shader_parameter(&"cede", cede)
	match k:
		7, 10, 12:
			_folhas(q.o, 2, q.pe + rumo * 0.5 + Vector3(0, 1.9, 0))
		BAQUE:
			_efeitos.poeira(q.pe + rumo * 1.9 + Vector3(0, 0.12, 0), 9, 1.2)
			_efeitos.poeira(q.pe + rumo * 1.0 + Vector3(0, 0.1, 0), 5, 0.8)
			_folhas(q.o, 9, q.pe + rumo * 1.9 + Vector3(0, 0.6, 0))
			_efeitos.soltar("Bolinha", q.pe + rumo * 1.5 + Vector3(0, 0.15, 0), 6, 1.1)
		BAQUE + 2:
			_efeitos.poeira(q.pe + rumo * 2.1 + Vector3(0, 0.1, 0), 5, 0.7)
		ENTREGA:
			_entregar(q, q.pe + rumo * 0.7, q.pe + rumo * 2.0)
	return true


func _achatar(q: Dictionary) -> bool:
	var k: int = q.pose
	if k == 2:
		_entregar(q, q.pe, q.pe)
		_efeitos.poeira(q.pe + Vector3(0, 0.1, 0), 4, 0.6)
		if not q.o.seco:
			_folhas(q.o, 5, q.pe + Vector3(0, 0.4, 0))
		else:
			_efeitos.lascar(q.pe + Vector3(0, 0.25, 0), Vector3.ZERO, [Color("b98f5f"), Color("d9b98a"), Color("9a744c")], 6, 0.9)
	if k >= ACHATA.size():
		return _acabou(q)
	var v := ACHATA[k]
	for i in q.nos.size():
		(q.nos[i] as MultiMeshInstance3D).transform = Transform3D(Basis.IDENTITY, q.pe) * Transform3D(Basis.from_scale(Vector3(v.x, v.y, v.x)), Vector3.ZERO) * Transform3D(Basis.IDENTITY, -(q.pe as Vector3)) * (q.lugares[i][0] as Transform3D)
	return true


func _rachar(q: Dictionary) -> bool:
	var k: int = q.pose
	if k == 3:
		var c: Color = q.cor
		_efeitos.lascar(q.pe + Vector3(0, 0.35, 0), Vector3.ZERO, [c, c.lightened(0.2), c.darkened(0.25)], 9 if q.o.grande else 6, 1.0 if q.o.grande else 0.75)
		_efeitos.poeira(q.pe + Vector3(0, 0.1, 0), 5, 0.8)
	if k == ABRE.size() - 2:
		_entregar(q, q.pe, q.pe)
	if k >= ABRE.size():
		return _acabou(q)
	var longe := Vector3(q.o.onde.x - q.de.x, 0.0, q.o.onde.y - q.de.y).normalized()
	var grande := 1.45 if q.o.peca == "Rochedo" else 1.0
	for i in q.nos.size():
		var lugar: Transform3D = q.lugares[i][0]
		var c: Vector3 = q.lugares[i][1]
		var fora := Vector3(c.x - q.pe.x, 0.0, c.z - q.pe.z)
		fora = longe if fora.length() < 0.12 else fora.normalized()
		var eixo := Vector3(fora.z, 0.0, -fora.x)
		var baixo := Vector3(c.x, 0.0, c.z)
		var anda := fora * ABRE[k] * grande + Vector3(0, PULA[k] * (1.0 + 0.4 * (i % 2)), 0)
		var alto := CACO_ALTO[k]
		(q.nos[i] as MultiMeshInstance3D).transform = _torcer(baixo + anda, Vector3.RIGHT, 0.0, alto) * Transform3D(Basis.IDENTITY, anda) \
			* Transform3D(Basis.IDENTITY, c) * Transform3D(Basis(eixo, deg_to_rad(VIRA[k] * (0.7 + 0.25 * (i % 3)))), Vector3.ZERO) * Transform3D(Basis.IDENTITY, -c) * lugar
	return true


func _acabou(q: Dictionary) -> bool:
	for no: Node in q.nos:
		no.queue_free()
	return false


## Os pedacos saltam ao longo de onde a coisa caiu e vao para quem ganhou.
func _entregar(q: Dictionary, de: Vector3, ate: Vector3) -> void:
	var dele: bool = (q.para as Callable).is_valid()
	for id: String in q.o.da:
		var n: int = q.o.da[id]
		var voam := mini(n, MOSTRA)
		var peca: String = _mundo.ajustes.itens()[id].peca
		for k in voam:
			var vale := n / voam + (1 if k < n % voam else 0)
			var onde := de.lerp(ate, (k + 0.5) / voam) + Vector3(randf_range(-0.15, 0.15), 0.25, randf_range(-0.15, 0.15))
			_efeitos.trazer(peca, onde, 7 + k * 2, func() -> void:
				Som.tocar("madeira_pega", -3.0 - q.baixo)
				if not dele:
					_efeitos.contar(vale, id), q.para)


# ---------------------------------------------------------------- tocos

## Amanheceu: o que ainda caia ja caiu. Dentro de casa la fora para, e a arvore de ontem ficava no ar.
func limpar_tocos() -> void:
	for q in _quedas:
		_acabou(q)
	_quedas.clear()
	for t in _tocos:
		_cenario.por_sombra(t.chave, [])
	_tocos.clear()
	_por_tocos()


## Construiram, abriram canteiro ou a grama vai passar: o toco sai do caminho.
func limpar_em(r: Rect2) -> void:
	for t in _tocos.filter(func(x: Dictionary) -> bool: return r.has_point(x.onde)):
		_efeitos.soltar("Bolinha", Vector3(t.onde.x, 0.2, t.onde.y), 4, 0.8)
		_cenario.por_sombra(t.chave, [])
		_tocos.erase(t)
	_por_tocos()


func pisar(onde: Vector2) -> void:
	_pessoa = onde


func tocos() -> int:
	return _tocos.size()


func _por_tocos() -> void:
	_troncos.comecar()
	_troncos_secos.comecar()
	for t in _tocos:
		var l: Transform3D = t.lugar
		var x := _torcer(l.origin, Vector3.RIGHT, 0.0, t.alto) * l
		(_troncos_secos if t.seco else _troncos).por("Toco", x)
	_troncos.terminar()
	_troncos_secos.terminar()


# ---------------------------------------------------------------- mordida e fita

func fitar() -> void:
	_presas_velhas = true


## A arvore que se abaixa na frente da pessoa (a conta de massa.gdshaderinc). A mordida nao abaixa junto: some enquanto isso.
func _abaixada(onde: Vector2) -> bool:
	var d := onde - _pessoa
	return absf(d.x) < 1.9 and d.y > 0.25 and d.y < 3.6


func _por_presas() -> void:
	_presas_velhas = false
	_presas.comecar()
	for chave in _marcas:
		var m := _marcas[chave]
		if not _mundo.objetos.de_pe(chave) or (m.tomba and _abaixada(_mundo.objetos.lista[chave].onde)):
			continue
		var e := 0.2 + 0.05 * minf(m.vezes, 4.0) if m.peca == "Talho" else 0.2 + 0.09 * minf(m.vezes, 5.0)
		_presas.por(m.peca, _agora(chave) * (m.lugar as Transform3D) * Transform3D(Basis.from_scale(Vector3(e, e * 1.1, 0.5)), Vector3.ZERO))
	for chave in _mundo.objetos.marcados:
		var o := _mundo.objetos.lista[chave]
		var pecas := _cenario.pecas_de(chave)
		if FITAS.has(o.peca) and not pecas.is_empty() and not _cenario.sumiu(chave):
			_presas.por(FITAS[o.peca], _agora(chave) * (pecas[0][4] as Transform3D))
	_presas.terminar()


func _bateu(n: int) -> void:
	if not _por_ler.is_empty() and n % 2 == 0:
		_ler_uma()
	for chave: Vector2i in _tremores.keys():
		if _tremores[chave].desde != n:         # bateu nesta mesma pose: a primeira ja esta na tela
			_mostrar_tremor(chave)
	if not _quedas.is_empty():
		_quedas = _quedas.filter(func(q: Dictionary) -> bool: return q.desde == n or _andar_queda(q))
	var mexeu := false
	for t in _tocos:                            # o pe amassa o toco, e ele volta
		var quer := 0.3 if _pessoa.distance_to(t.onde) < 0.42 else 1.0
		if t.alto != quer:
			t.alto = quer if absf(t.alto - quer) < 0.12 else lerpf(t.alto, quer, 0.6)
			mexeu = true
	if mexeu:
		_por_tocos()
	if _presas_velhas or not _marcas.is_empty():
		_por_presas()
