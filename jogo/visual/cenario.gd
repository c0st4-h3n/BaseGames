class_name Cenario
extends Node3D
## Monta o mapa parado: a fazenda e as oito terras em volta, vivas ou secas, na estacao do ano. Tudo em lotes (MultiMesh)
## por pedaco do mapa: no celular a Godot nao agrupa sozinha, e um lote so some da conta quando o pedaco inteiro sai da tela.
##
## montar(mapa, arquivos)   le as posicoes e monta: a fazenda viva, as terras secas em volta
## viver(ids)               estas terras estao vivas (ao abrir a partida salva); as que faltam trocam de seca para viva
## reviver(id)              uma terra so, na hora em que a pessoa revive
## reviver_com_festa(id)    o mesmo, como o momento mais bonito do jogo: monta tudo antes, em fatias, e a grama avanca em ondas a partir
##                          da divisa, com as arvores pulando do chao. Avisa `comecou_festa` (a camera vai) e `festejou` (acabou)
## estacao(qual)            0 a 3: troca a malha do mato, a cor da grama e quanta flor aparece. Na hora: ao abrir o jogo ou no escuro
## virar_estacao(qual)      a mesma troca, para ser vista: a grama muda de cor em 8 poses e as copas pulam uma turma de cada vez
## efeitos                  se alguem der (a oficina da), a festa e a virada soltam pedacinhos
## cercado()                por onde da para andar agora (a uniao das terras vivas)

const PEDACO := 9.0                             ## metros
const PEDACO_TERRA := Vector2(8, 12)            ## nas terras: casa com o tamanho delas
const PEDACO_CAPIM := Vector2(8, 6)
const RASTEIRAS: Array[String] = ["Caminho", "Pedras_caminho", "Caminho_fazenda", "Pedras_fazenda", "Lago", "Largo", "Lago_grande", "Poca", "Seco_rachado"]
const GRAMA := Color("8cc465")
const SECO := Color("d9c6ac")
const SECO_ESCURO := Color("c0a98a")
const DESBOTADO := Color(0.82, 1.05, 1.6)       ## madeira que ficou na terra seca: tira o laranja (e um fator, passa de 1)
const ESTACOES: Array[String] = ["primavera", "verao", "outono", "inverno"]
const SAZONAIS: Array[String] = ["Arvore", "Mangueira", "Ipe", "Arbusto", "Tufo"]
const COM_FLOR: Array[float] = [1.0, 0.75, 0.35, 0.12]      ## quanta flor do chao aparece em cada estacao
const DAS_TERRAS: Array[String] = ["estacoes", "terra_seca", "praca"]
const MEIO := Vector2(32, 24)                   ## metade do mapa inteiro
signal comecou_festa(id: String, area: Rect2)   ## a camera ja pode ir; a onda sai uns instantes depois
signal festejou(id: String)                     ## a terra esta viva e ja da para andar nela
signal mudou_estacao(qual: int, aos_poucos: bool)

const VIRADA := 8                               ## poses para a grama trocar de cor
const PULO_DA_COPA: Array[float] = [0.70, 1.30, 0.88, 1.07, 1.0] ## a copa murcha, troca e assenta
const ONDA := 22                                ## poses que a onda leva da divisa ate o outro lado da terra
const RABO := 21                                ## poses para a ultima arvore pular e assentar
const VIAGEM := 11                              ## poses que a camera leva para chegar
const FATIA := 4000                             ## microssegundos de montagem por quadro
const LONGE := 60.0                             ## ate onde vai o chao liso
const FUNDO_SECO := -0.035                      ## a terra seca fica um dedo abaixo da grama

var area := Rect2(-14, -12, 28, 22)             ## x, z: chao com sombra pintada, quando o mapa nao tem terras
var passeio := Rect2(-9.5, -7, 19, 14)          ## por onde o personagem anda (com terras, o retangulo em volta do cercado)
var dados: Dictionary
var plantas := PackedVector2Array()
var maquinas := PackedVector2Array()
var lampioes := PackedVector3Array()
var barreiras: Array[Dictionary] = []           ## {centro, meia, giro, peca}
var rasteiro: Array[GeometryInstance3D] = []    ## da para esconder para aliviar
var vivas: Dictionary[String, bool] = {}        ## id da terra -> true. Vazio quando o mapa nao tem terras
var _casas: Dictionary[Vector2i, Array] = {}    ## barreiras por pedaco de 2 m, para nao conferir o mapa inteiro a cada passo
var _mato: Dictionary[Vector2i, Array] = {}     ## quadrado -> [[lote, indice]], para tirar o mato onde abre canteiro
var _malha: Dictionary[String, Mesh] = {}
var _das_terras: Dictionary[String, Array] = {} ## "sul:viva" e "sul:seca" -> instancias
var _nos: Dictionary[String, Node3D] = {}       ## as mesmas chaves -> o que esta em cena
var _areas: Dictionary[String, Rect2] = {}      ## em metros
var _cercado: Array[Rect2] = []
var _troca: Array[Array] = []                   ## [lote, peca, no] que muda com a estacao
var _estacao := 0
var _grama := GRAMA
var _chao_vivo: ShaderMaterial
var _beira: Node3D
var efeitos: Efeitos
var _virada := {}                               ## {de, para, pose} enquanto a estacao vira
var _festa := {}                                ## {id, area, novos, velhos, pose, passo, bordas} enquanto uma terra revive
var _fatiado := false                           ## montando aos poucos
var _quadro_em := 0
var _sombra: Dictionary[String, Array] = {}     ## terra viva -> a sombra pintada do chao, para a beirada continuar


## `mapa` e o .json com as posicoes; as pecas vem dos .glb da lista.
func montar(mapa := "cenario", arquivos: Array[String] = ["cenario"]) -> void:
	dados = Mapa.ler("res://arte/%s.json" % mapa)
	for a in arquivos:
		_malha.merge(Materiais.malhas("res://arte/%s.glb" % a))
	_chao_vivo = Materiais.chao_vivo()
	Compasso.bateu.connect(_bateu)
	_chao_vivo.set_shader_parameter(&"grama", _grama)
	if (dados.instancias as Array).any(func(i: Dictionary) -> bool: return i.has("terra")):
		_montar_terras()
		return
	for i: Dictionary in dados.instancias:
		_registrar(i)
	_lotes(dados.instancias, Vector2(PEDACO, PEDACO), false, self)
	_chao(area, dados.instancias, false, self)
	# em volta, um chao simples ate perder de vista
	var a := area.position
	var b := area.end
	for r: Rect2 in [Rect2(-45, -50, 90, 50 + a.y), Rect2(-45, b.y, 90, 40 - b.y), Rect2(-45, a.y, 45 + a.x, area.size.y), Rect2(b.x, a.y, 45 - b.x, area.size.y)]:
		_chao_liso(r, false, self)


# ---------------------------------------------------------------- terras

## Separa as instancias por terra e poe em cena a fazenda viva, com tudo seco em volta.
func _montar_terras() -> void:
	for a in DAS_TERRAS:
		_malha.merge(Materiais.malhas("res://arte/%s.glb" % a))
	var t := Terras.new()
	for id: String in [Terras.FAZENDA] + t.todas():
		var r := t.area(id)
		_areas[id] = Rect2(Vector2(r.position) - Vector2(Grade.FAZENDA) * 0.5, r.size)
		_das_terras[id + ":viva"] = []
		_das_terras[id + ":seca"] = []
	for i: Dictionary in dados.instancias:
		if i.has("terra"):
			_das_terras["%s:%s" % [i.terra, i.quando]].append(i)
			continue
		var id := t.de(Grade.prender(Grade.quadrado(Vector2(i.x, i.z))))
		_das_terras[id + ":viva"].append(i)
		if id != Terras.FAZENDA:                # moldura: acompanha a terra que ela cerca
			var s := _secar(i)
			if not s.is_empty():
				_das_terras[id + ":seca"].append(s)
	viver([Terras.FAZENDA])


## O que uma peca da moldura vira enquanto a terra ao lado esta seca.
static func _secar(i: Dictionary) -> Dictionary:
	var k := absi(roundi(float(i.x) * 7.0 + float(i.z) * 13.0))
	var s := i.duplicate()
	match i.peca:
		"Arvore", "Mangueira", "Ipe":
			if k % 5 < 2:                       # mata seca e mais rala
				return {}
			s.peca = "Seco_tronco_%d" % (k % 4)
		"Arbusto":
			s.peca = "Seco_moita"
		"Pedra":
			s.peca = "Seco_pedra_%d" % (k % 3)
		_:
			return {}
	return s


## Estas terras estao vivas. O que ja estava continua como esta; terra viva nao volta a secar.
func viver(ids: Array) -> void:
	var novas := ids.filter(func(id: String) -> bool: return _areas.has(id) and not vivas.has(id))
	if novas.is_empty():
		return
	for id: String in novas:
		vivas[id] = true
	await _por_vivas(novas)
	if _festa.is_empty():
		_refazer_cercado()


## Sem festa, vai de uma vez. Com festa, para um pouco a cada quadro, e o que e novo nasce escondido.
func _por_vivas(novas: Array) -> void:
	for id in _areas:
		var encosta := novas.any(func(n: String) -> bool: return _areas[n].grow(1.0).intersects(_areas[id]))
		if id in novas:
			await _por_terra(id, true)
		elif not vivas.has(id) and (encosta or not _nos.has(id + ":seca")):
			await _por_terra(id, false)         # de novo: a seca recua um passo da grama nova
		if id in novas or not _nos.has(id + ":chao") or (encosta and not vivas.has(id)):
			await _por_chao_da_terra(id, vivas.has(id))
		elif encosta:
			await _emendar_chao(id, novas)
	await _refazer_beira()


func reviver(id: String) -> void:
	viver([id])


func _no_da_terra(chave: String) -> Node3D:
	if _nos.has(chave):
		_tirar(_nos[chave])
	var no := Node3D.new()
	no.name = "Terra_" + chave.replace(":", "_")
	no.set_meta(&"terra", chave.get_slice(":", 0))
	add_child(no)
	_nos[chave] = no
	_estrear(no)
	return no


# ---------------------------------------------------------------- a festa da terra que revive

## Uma de cada vez: se pedirem outra no meio, ela espera a vez.
func reviver_com_festa(id: String) -> void:
	while not _festa.is_empty():
		await festejou
	if not _areas.has(id) or vivas.has(id):
		festejou.emit(id)
		return
	var area_ := _areas[id]
	var bordas := _bordas(id)
	var ate := minf(minf(INF if bordas.x < -9000.0 and bordas.y > 9000.0 else area_.size.x * (0.5 if bordas.x > -9000.0 and bordas.y < 9000.0 else 1.0),
		INF if bordas.z < -9000.0 and bordas.w > 9000.0 else area_.size.y * (0.5 if bordas.z > -9000.0 and bordas.w < 9000.0 else 1.0)), 24.0)
	_festa = {id = id, area = area_, novos = [], velhos = [], pose = -1, beira = _beira, passo = ONDA / ate, bordas = bordas, longe = ate}
	comecou_festa.emit(id, area_)
	var saiu := Compasso.n
	_fatiado = true
	_quadro_em = Time.get_ticks_usec()
	await viver([id])
	_fatiado = false
	while Compasso.n - saiu < VIAGEM:           # a camera ainda esta chegando
		await Compasso.bateu
	_soltar_a_onda()
	while _festa.pose < ONDA + RABO:
		await Compasso.bateu
	_acabar_a_festa()


func festejando() -> bool:
	return not _festa.is_empty()


## De que lados a onda sai: os que encostam em terra que ja estava viva. x e z da esquerda, direita, cima e baixo.
func _bordas(id: String) -> Vector4:
	var r := _areas[id]
	var c := r.get_center()
	var v := Vector4(-10000, 10000, -10000, 10000)
	var viva_em := func(p: Vector2) -> bool: return absf(p.x) < MEIO.x and absf(p.y) < MEIO.y and vivas.has(terra_em(p))
	if viva_em.call(Vector2(r.position.x - 1.0, c.y)):
		v.x = r.position.x
	if viva_em.call(Vector2(r.end.x + 1.0, c.y)):
		v.y = r.end.x
	if viva_em.call(Vector2(c.x, r.position.y - 1.0)):
		v.z = r.position.y
	if viva_em.call(Vector2(c.x, r.end.y + 1.0)):
		v.w = r.end.y
	if v == Vector4(-10000, 10000, -10000, 10000):  # ilha: sai do lado da casa
		if c.y > 0.0:
			v.z = r.position.y
		else:
			v.w = r.end.y
	return v


## Tudo pronto e escondido: agora a massa seca racha, a grama sobe por cima dela e o mato pula.
func _soltar_a_onda() -> void:
	var id: String = _festa.id
	var agora := float(Compasso.n % 1024)
	_festa.pose = 0
	_festa.comeco = agora if agora > 0.0 else 1.0       # zero quer dizer parado
	for no: Node3D in _festa.novos:
		if not is_instance_valid(no) or not _da_festa(no):
			continue                            # a terra vizinha so troca no fim, quando a onda ja passou
		no.show()
		for g: GeometryInstance3D in no.find_children("*", "GeometryInstance3D", true, false):
			if no != _beira or _perto_da_festa(g):
				_ondular(g, _festa.comeco)
	for no: Node3D in _festa.velhos:
		if no == _festa.beira:
			no.hide()                           # o rolinho antigo vira a frente da onda
		elif _da_festa(no):
			for g: GeometryInstance3D in no.find_children("*", "GeometryInstance3D", true, false):
				_ondular(g, _festa.comeco if g is MeshInstance3D else -_festa.comeco)
	Som.tocar("terra_revive")


func _da_festa(no: Node3D) -> bool:
	return no == _beira or no.get_meta(&"terra", "") == _festa.id


func _perto_da_festa(g: GeometryInstance3D) -> bool:
	var c := g.get_aabb().get_center()
	return (_festa.area as Rect2).grow(2.0).has_point(Vector2(c.x, c.z))


func _ondular(g: GeometryInstance3D, comeco: float) -> void:
	g.set_instance_shader_parameter(&"festa", comeco)
	g.set_instance_shader_parameter(&"bordas", _festa.bordas)
	g.set_instance_shader_parameter(&"passo", _festa.passo)
	g.extra_cull_margin = 1.5                   # esticada, a peca passa da caixa dela


func _acabar_a_festa() -> void:
	var id: String = _festa.id
	for no: Node3D in _festa.velhos:
		if is_instance_valid(no):
			no.queue_free()
	for no: Node3D in _festa.novos:
		if not is_instance_valid(no):
			continue
		no.show()
		for g: GeometryInstance3D in no.find_children("*", "GeometryInstance3D", true, false):
			if g.extra_cull_margin > 0.0:
				g.set_instance_shader_parameter(&"festa", 0.0)
				g.extra_cull_margin = 0.0
	_festa = {}
	_refazer_cercado()
	festejou.emit(id)


## Os pedacinhos que voam por onde a onda esta passando.
func _espirrar() -> void:
	var r: Rect2 = _festa.area
	var b: Vector4 = _festa.bordas
	var longe: float = _festa.pose / _festa.passo
	if efeitos == null or longe > _festa.longe:
		return
	for i in 5:
		var p := Vector2(randf_range(r.position.x, r.end.x), randf_range(r.position.y, r.end.y))
		var lados := []
		if b.x > -9000.0: lados.append(Vector2(b.x + longe, p.y))
		if b.y < 9000.0: lados.append(Vector2(b.y - longe, p.y))
		if b.z > -9000.0: lados.append(Vector2(p.x, b.z + longe))
		if b.w < 9000.0: lados.append(Vector2(p.x, b.w - longe))
		p = lados.pick_random()
		if r.has_point(p):
			efeitos.soltar(["Lasca", "Petala", "Folha_cai", "Bolinha"][i % 4], Vector3(p.x, 0.25, p.y), 2, 1.1)


func _bateu(_n: int) -> void:
	if not _virada.is_empty():
		_virar_mais_um_pouco()
	if not _festa.is_empty() and _festa.pose >= 0:
		_festa.pose += 1
		_espirrar()


## Some com um no, ou guarda para sumir no fim da festa.
func _tirar(no: Node3D) -> void:
	if _festa.is_empty():
		no.queue_free()
	else:
		_festa.velhos.append(no)


func _estrear(no: Node3D) -> void:
	if not _festa.is_empty():
		no.hide()
		_festa.novos.append(no)


## Montando para a festa, devolve o quadro quando ja gastou a parte dele.
func _folga() -> void:
	if _fatiado and Time.get_ticks_usec() - _quadro_em > FATIA:
		await get_tree().process_frame
		_quadro_em = Time.get_ticks_usec()


# ---------------------------------------------------------------- pecas e chao de cada terra


## Poe em cena as pecas de um dos dois estados da terra e tira o outro.
func _por_terra(id: String, viva: bool) -> void:
	if viva and _nos.has(id + ":seca"):
		_tirar(_nos[id + ":seca"])
		_nos.erase(id + ":seca")
	var no := _no_da_terra(id + (":viva" if viva else ":seca"))
	var lista := _pecas_da_terra(id)
	if viva:
		for i: Dictionary in lista:
			_registrar(i)
	await _lotes(lista, PEDACO_TERRA, not viva, no)


## O que esta em pe na terra agora. Perto da grama nada seco: a beirada verde e que manda ali.
func _pecas_da_terra(id: String) -> Array:
	if vivas.has(id):
		return _das_terras[id + ":viva"]
	var frente: Array[Rect2] = []
	for v in vivas:
		if _areas[v].grow(1.0).intersects(_areas[id]):
			frente.append(_alcance(v))
	return _das_terras[id + ":seca"].filter(func(i: Dictionary) -> bool:
		if i.peca in RASTEIRAS:
			return true
		var folga := 1.9 if (i.peca as String).begins_with("Seco_tronco") else 1.25
		return not frente.any(func(r: Rect2) -> bool: return r.grow(folga).has_point(Vector2(i.x, i.z))))


func _por_chao_da_terra(id: String, viva: bool) -> void:
	var no := _no_da_terra(id + ":chao")
	var fora := _alcance(id)
	var r := _areas[id].grow(2.0).intersection(fora)       # passa 2 m do fim do mapa, para a sombra da mata nao cortar reto
	# a sombra de contato de quem esta logo do outro lado da divisa passa para ca
	var perto := _pecas_da_terra(id).duplicate()
	var fundo: Array[Dictionary] = []
	for v in _areas:
		if v == id or not _areas[v].grow(1.0).intersects(r):
			continue
		if vivas.has(v) == viva:
			for i: Dictionary in _pecas_da_terra(v):
				if r.grow(2.5).has_point(Vector2(i.x, i.z)):
					perto.append(i)
		elif not viva:                          # a grama e mais alta e escurece o pe dela
			fundo.append({centro = _areas[v].get_center(), meia = _areas[v].size * 0.5 + Vector2(0.55, 0.55), giro = 0.0})
	var sombra: Array = await _chao(r, perto, not viva, no, fundo)
	if viva:
		_sombra[id] = sombra
	# para fora do mapa, chao liso ate sumir
	for f: Rect2 in [Rect2(fora.position, Vector2(fora.size.x, r.position.y - fora.position.y)), Rect2(fora.position.x, r.end.y, fora.size.x, fora.end.y - r.end.y),
			Rect2(fora.position.x, r.position.y, r.position.x - fora.position.x, r.size.y), Rect2(r.end.x, r.position.y, fora.end.x - r.end.x, r.size.y)]:
		if f.has_area():
			_chao_liso(f, not viva, no)


## A terra viva ganhou vizinha viva: a sombra das arvores de la passa para ca. So refaz os pedacos perto da divisa.
func _emendar_chao(id: String, novas: Array) -> void:
	var s: Array = _sombra[id]
	var r: Rect2 = s[0]
	for n: String in novas:
		var divisa := _areas[n].grow(2.5)
		if not divisa.intersects(r):
			continue
		_sombrear(s, _pecas_da_terra(n).filter(func(i: Dictionary) -> bool: return r.grow(2.5).has_point(Vector2(i.x, i.z))), false)
		await _malhar_chao(s, false, _nos[id + ":chao"], divisa)


## A terra com o pedaco de moldura dela, ate perder de vista.
func _alcance(id: String) -> Rect2:
	var r := _areas[id]
	var a := r.position
	var b := r.end
	a.x = -LONGE if a.x <= -MEIO.x else a.x
	a.y = -LONGE if a.y <= -MEIO.y else a.y
	b.x = LONGE if b.x >= MEIO.x else b.x
	b.y = LONGE if b.y >= MEIO.y else b.y
	return Rect2(a, b - a)


## A terra que fica neste ponto, contando a moldura. Vazio quando o mapa nao tem terras.
func terra_em(p: Vector2) -> String:
	var q := p.clamp(-MEIO + Vector2(0.01, 0.01), MEIO - Vector2(0.01, 0.01))
	for id in _areas:
		if _areas[id].has_point(q):
			return id
	return ""


func cercado() -> Array[Rect2]:
	return _cercado


## Da para andar em toda terra viva, sem chegar na beirada da seca nem do fim do mapa.
func _refazer_cercado() -> void:
	_cercado.clear()
	for id in vivas:
		var r := _areas[id]
		var c := r.get_center()
		var viva_em := func(p: Vector2) -> bool: return absf(p.x) < MEIO.x and absf(p.y) < MEIO.y and vivas.has(terra_em(p))
		# nas terras vizinhas o retangulo entra um pouco, para passar de uma para a outra
		_cercado.append(r.grow_individual(
			0.5 if viva_em.call(Vector2(r.position.x - 1.0, c.y)) else -0.8, 0.5 if viva_em.call(Vector2(c.x, r.position.y - 1.0)) else -0.8,
			0.5 if viva_em.call(Vector2(r.end.x + 1.0, c.y)) else -0.8, 0.5 if viva_em.call(Vector2(c.x, r.end.y + 1.0)) else -1.0))
	passeio = _cercado[0]
	for r in _cercado:
		passeio = passeio.merge(r)


func _prender(p: Vector2) -> Vector2:
	if _cercado.is_empty():
		return p.clamp(passeio.position, passeio.end)
	var melhor := p
	var perto := INF
	for r in _cercado:
		var c := p.clamp(r.position, r.end)
		var d := c.distance_squared_to(p)
		if d < perto:
			perto = d
			melhor = c
	return melhor


# ---------------------------------------------------------------- estacao

## 0 primavera, 1 verao, 2 outono, 3 inverno. As arvores tem o mesmo tronco nas quatro, entao basta trocar a malha do lote.
func estacao(qual: int) -> void:
	_estacao = clampi(qual, 0, ESTACOES.size() - 1)
	_virada = {}
	grama(grama_de(_estacao))
	for x in _troca:
		_vestir(x[0], x[1])
		_apertar(x[2], 1.0)
	mudou_estacao.emit(_estacao, false)


func qual_estacao() -> int:
	return _estacao


## A estacao vira na frente da pessoa.
func virar_estacao(qual: int) -> void:
	qual = clampi(qual, 0, ESTACOES.size() - 1)
	if qual == _estacao or _troca.is_empty():
		estacao(qual)
		return
	if not _virada.is_empty():
		estacao(_estacao)                       # a de antes nem tinha acabado
	_estacao = qual
	_virada = {de = _grama, para = grama_de(qual), pose = 0}
	Som.tocar("estacao")
	mudou_estacao.emit(qual, true)


func _virar_mais_um_pouco() -> void:
	_virada.pose += 1
	var k: int = _virada.pose
	if k <= VIRADA:
		grama((_virada.de as Color).lerp(_virada.para, float(k) / VIRADA))
	for i in _troca.size():
		var x := _troca[i]
		var vez := k - 1 - i * 5 % 7            # as copas iguais de um pedaco vao juntas, as outras esperam a vez
		if vez < 0 or vez >= PULO_DA_COPA.size() or x[1] == "Barranco_capa":
			continue
		_apertar(x[2], PULO_DA_COPA[vez])
		if vez == 1:
			_vestir(x[0], x[1])
			_soltar_da_copa(x)
	if k > VIRADA + 6 + PULO_DA_COPA.size():
		_virada = {}


## Da copa que trocou caem umas folhas, se a camera estiver vendo.
func _soltar_da_copa(x: Array) -> void:
	var mm: MultiMesh = x[0]
	var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
	if efeitos == null or cam == null or x[1] not in ["Arvore", "Mangueira", "Ipe"]:
		return
	for k in mini(mm.instance_count, 3):
		var o := mm.get_instance_transform(k).origin + Vector3(0, 2.0, 0)
		if cam.is_position_in_frustum(o):
			efeitos.soltar(["Petala", "Folha_cai", "Folha_cai", "Petala"][_estacao], o, 3, 0.8)


func _apertar(no: Variant, quanto: float) -> void:
	if is_instance_valid(no):
		(no as GeometryInstance3D).set_instance_shader_parameter(&"aperta", quanto)


static func grama_de(qual: int) -> Color:
	for e: Dictionary in Ajustes.calendario().get("estacoes", []):
		if e.id == ESTACOES[qual]:
			return Color(e.grama)
	return GRAMA


## So a cor da grama, para quem quiser passar de uma estacao para a outra em poses.
func grama(cor: Color) -> void:
	_grama = cor
	_chao_vivo.set_shader_parameter(&"grama", cor)
	for x in _troca:
		if x[1] == "Barranco_capa":
			_vestir(x[0], x[1])


func _vestir(mm: MultiMesh, peca: String) -> void:
	if peca in SAZONAIS:
		mm.mesh = _malha.get("%s_%s" % [peca, ESTACOES[_estacao]], _malha.get(peca))
	elif peca.begins_with("Flor_leve"):
		mm.visible_instance_count = ceili(mm.instance_count * COM_FLOR[_estacao])
	elif peca == "Barranco_capa":
		for k in mm.instance_count:
			mm.set_instance_color(k, _grama.srgb_to_linear())


# ---------------------------------------------------------------- andar

## Para onde da para andar: escorrega na beirada das coisas e, num canto apertado, fica onde estava.
func andar(de: Vector2, para: Vector2) -> Vector2:
	var p := livre(para)
	return de if dentro(p) else p


## O ponto livre mais perto, saindo de cada barreira pelo lado mais curto.
func livre(p: Vector2, raio := 0.3) -> Vector2:
	for vez in 3:
		p = _prender(p)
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


## O meio do quadrado vazio mais perto. Para quando construiram em cima da pessoa, com tudo em volta ocupado.
func vaga(p: Vector2) -> Vector2:
	var melhor := p
	var perto := INF
	for y in range(Grade.ORIGEM.y, Grade.FIM.y):
		for x in range(Grade.ORIGEM.x, Grade.FIM.x):
			var c := Grade.centro(Vector2i(x, y))
			var d := c.distance_squared_to(p)
			if d < perto and _prender(c).is_equal_approx(c) and not dentro(c):
				perto = d
				melhor = c
	return melhor


func dentro(p: Vector2, folga := 0.25) -> bool:
	for b: Dictionary in _perto(p):
		var l: Vector2 = (p - b.centro).rotated(b.giro)
		if absf(l.x) < b.meia.x + folga and absf(l.y) < b.meia.y + folga:
			return true
	return false


## Poe uma coisa que barra o caminho.
func barrar(peca: String, centro: Vector2, meia: Vector2, giro: float, dono := Grade.NADA) -> void:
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
	var fica := func(x: Dictionary) -> bool: return x.dono == Grade.NADA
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


## A altura da estrada ou do largo neste ponto: ladrilho posto ali tem que ficar por cima. Zero na grama.
## Caro: olha os triangulos da peca. Perguntar so quando alguem constroi.
func piso(p: Vector2) -> float:
	var alto := 0.0
	for i: Dictionary in dados.instancias:
		if i.peca not in ["Caminho_fazenda", "Largo", "Pedras_fazenda"] or (i.has("terra") and (i.quando == "seca") == vivas.has(i.terra)):
			continue
		var malha: Mesh = _malha.get(i.peca)
		var t := Transform3D(Basis(Vector3.UP, i.giro).scaled(Vector3.ONE * float(i.escala)), Vector3(i.x, i.y, i.z))
		var de := t.affine_inverse() * Vector3(p.x, 3.0, p.y)
		if malha == null or not malha.get_aabb().grow(0.1).has_point(Vector3(de.x, malha.get_aabb().get_center().y, de.z)):
			continue
		var onde := malha.generate_triangle_mesh().intersect_ray(de, Vector3.DOWN)
		if not onde.is_empty():
			alto = maxf(alto, (t * (onde.position as Vector3)).y)
	return alto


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
	for b in Mapa.barras_de(i):
		barrar(peca, b.centro, b.meia, b.giro)


# ---------------------------------------------------------------- lotes

func _lotes(instancias: Array, pedaco: Vector2, seca: bool, pai: Node3D) -> void:
	var lotes := {}
	for i: Dictionary in instancias:
		var t := Transform3D(Basis(Vector3.UP, i.giro).scaled(Vector3.ONE * float(i.escala)), Vector3(i.x, i.y, i.z))
		# capim tem em toda parte: em pedaco menor, menos capim fora da tela e desenhado junto
		var chave := [i.peca, Vector2i((Vector2(i.x, i.z) / (pedaco if i.peca != "Tufo" else PEDACO_CAPIM)).floor())]
		if not lotes.has(chave):
			lotes[chave] = []
		lotes[chave].append(t)
	for chave: Array in lotes:
		_lote(chave[0], lotes[chave], seca, pai)
		await _folga()


func _lote(peca: String, lista: Array, seca: bool, pai: Node3D) -> void:
	var de_epoca := not seca and not _areas.is_empty() and (peca in SAZONAIS or peca.begins_with("Flor_leve") or peca == "Barranco_capa")
	if de_epoca and peca.begins_with("Flor_leve"):
		# embaralha sempre do mesmo jeito: quando a estacao tira flor, some um pouco de cada canto
		lista.sort_custom(func(a: Transform3D, b: Transform3D) -> bool: return fposmod(a.origin.x * 7.31 + a.origin.z * 3.77, 1.0) < fposmod(b.origin.x * 7.31 + b.origin.z * 3.77, 1.0))
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	var tinta := Color.WHITE
	if peca == "Barranco_capa":
		tinta = SECO.srgb_to_linear()
	elif seca and not peca.begins_with("Seco_") and peca != "Largo":
		tinta = DESBOTADO if peca != "Barranco" else Color(1.0, 1.12, 1.3)
	mm.use_colors = tinta != Color.WHITE
	mm.mesh = _malha[peca] if _malha.has(peca) else _malha[peca + "_primavera"]
	mm.instance_count = lista.size()
	for k in lista.size():
		mm.set_instance_transform(k, lista[k])
		if mm.use_colors:
			mm.set_instance_color(k, tinta)
	var no := MultiMeshInstance3D.new()
	no.name = peca
	no.multimesh = mm
	no.material_override = Materiais.seca() if seca and peca != "Largo" else Materiais.fresca()      # a estrada e terra batida: continua lisa
	var mato := peca.begins_with("Tufo") or peca.begins_with("Flor")
	if mato or peca in RASTEIRAS:
		no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if mato and not seca:
		_por_rasteiro(no)
		for k in lista.size():
			var o: Vector3 = lista[k].origin
			_mato.get_or_add(Grade.quadrado(Vector2(o.x, o.z)), []).append([mm, k])
	if de_epoca:
		_troca.append([mm, peca, no])
		_vestir(mm, peca)
	pai.add_child(no, true)


func _por_rasteiro(no: GeometryInstance3D) -> void:
	no.visible = rasteiro.is_empty() or not is_instance_valid(rasteiro[0]) or rasteiro[0].visible
	rasteiro.append(no)


# ---------------------------------------------------------------- chao

## O chao de um retangulo, com manchas e a sombra de contato pintada: o celular nao tem sombra de contato automatica.
## Devolve a sombra: [retangulo, pontos por linha, passo, quanto escurece em cada ponto].
func _chao(r: Rect2, instancias: Array, seca: bool, pai: Node3D, fundo: Array[Dictionary] = []) -> Array:
	var p := 0.5 if seca else 0.25
	var nx := int(r.size.x / p) + 1
	var escuro := PackedFloat32Array()
	escuro.resize(nx * (int(r.size.y / p) + 1))
	for m in fundo:
		_manchar(escuro, r, nx, p, m, 0.42)
	var s := [r, nx, p, escuro]
	await _folga()
	_sombrear(s, instancias, seca)
	await _malhar_chao(s, seca, pai, r)
	return s


func _sombrear(s: Array, instancias: Array, seca: bool) -> void:
	var escuro: PackedFloat32Array = s[3]
	for i: Dictionary in instancias:
		var peca: String = i.peca
		if peca in RASTEIRAS or peca in ["Milho", "Repolho", "Abobora", "Ponte"] or float(i.y) > 0.5:
			continue
		var forca := 0.5
		var manchas: Array[Dictionary] = Mapa.barras_de(i)
		if peca == "Canteiro":
			manchas = [{centro = Vector2(i.x, i.z), meia = Vector2(2.35, 0.3), giro = float(i.giro)}]
		elif manchas.is_empty():
			manchas = [{centro = Vector2(i.x, i.z), meia = Vector2.ONE * (0.24 if seca else 0.12) * float(i.escala), giro = float(i.giro)}]
		if peca.begins_with("Tufo") or peca.begins_with("Flor"):
			forca = 0.16
		for m in manchas:
			_manchar(escuro, s[0], s[1], s[2], m, forca)
	s[3] = escuro


## Dividido em pedacos, porque o Mobile aceita 8 luzes por malha. So os que encostam em `onde`; o que ja estava la sai.
func _malhar_chao(s: Array, seca: bool, pai: Node3D, onde: Rect2) -> void:
	var r: Rect2 = s[0]
	var p: float = s[2]
	var nx: int = s[1]
	var nz := int(r.size.y / p) + 1
	var passo := int((8.0 if not _areas.is_empty() else 7.0) / p)
	for z0 in range(0, nz - 1, passo):
		for x0 in range(0, nx - 1, passo):
			var x1 := mini(x0 + passo, nx - 1)
			var z1 := mini(z0 + passo, nz - 1)
			if not onde.intersects(Rect2(r.position + Vector2(x0, z0) * p, Vector2(x1 - x0, z1 - z0) * p)):
				continue
			var nome := "Pedaco_%d_%d" % [x0, z0]
			var velho := pai.get_node_or_null(nome)
			if velho:
				if _festa.is_empty():
					pai.remove_child(velho)
				else:
					velho.name = "Velho"
				_tirar(velho)
			var novo := _pedaco_de_chao(r, x0, z0, x1, z1, nx, p, s[3], seca, pai)
			novo.name = nome
			if velho:
				_estrear(novo)
			await _folga()


static func _manchar(escuro: PackedFloat32Array, r: Rect2, nx: int, p: float, m: Dictionary, forca: float) -> void:
	var nz := escuro.size() / nx
	var c: Vector2 = m.centro
	var meia: Vector2 = m.meia
	var alcance := meia.length() + 0.7
	for zi in range(maxi(0, floori((c.y - alcance - r.position.y) / p)), mini(nz, ceili((c.y + alcance - r.position.y) / p))):
		for xi in range(maxi(0, floori((c.x - alcance - r.position.x) / p)), mini(nx, ceili((c.x + alcance - r.position.x) / p))):
			var l := (r.position + Vector2(xi, zi) * p - c).rotated(m.giro).abs() - meia
			var e := forca * (1.0 - smoothstep(0.0, 0.6, l.max(Vector2.ZERO).length()))
			var k := zi * nx + xi
			escuro[k] = maxf(escuro[k], e)


func _pedaco_de_chao(r: Rect2, x0: int, z0: int, x1: int, z1: int, nx: int, p: float, escuro: PackedFloat32Array, seca: bool, pai: Node3D) -> MeshInstance3D:
	var larg := x1 - x0 + 1
	var lugar := PackedVector3Array()
	var cor := PackedColorArray()
	var uv := PackedVector2Array()
	for zi in range(z0, z1 + 1):
		for xi in range(x0, x1 + 1):
			var v := r.position + Vector2(xi, zi) * p
			lugar.append(Vector3(v.x, FUNDO_SECO if seca else 0.0, v.y))
			uv.append(v * (0.42 if seca else 0.6))
			cor.append(_cor_do_chao(v, seca, escuro[zi * nx + xi]))
	var ordem := PackedInt32Array()
	for z in z1 - z0:
		for x in x1 - x0:
			var a := z * larg + x
			ordem.append_array([a, a + 1, a + larg, a + 1, a + larg + 1, a + larg])
	return _por_chao(lugar, cor, uv, ordem, seca, pai)


## No chao vivo a cor e so claro e escuro, que a grama entra no material.
func _cor_do_chao(v: Vector2, seca: bool, escuro: float) -> Color:
	var tom := 1.0 + 0.07 * sin(v.x * 0.9 + 1.7 * sin(v.y * 0.6)) * sin(v.y * 0.8 + 0.4)
	var c := Color.WHITE
	if seca:
		c = SECO.lerp(SECO_ESCURO, 0.5 + 0.5 * sin(v.x * 0.31 + 2.0 * sin(v.y * 0.23)) * sin(v.y * 0.37 + 1.1)).srgb_to_linear()
	c *= tom * (1.0 - escuro)
	c.a = 1.0
	return c


func _chao_liso(r: Rect2, seca: bool, pai: Node3D) -> void:
	var lugar := PackedVector3Array()
	var cor := PackedColorArray()
	var uv := PackedVector2Array()
	for q: Vector2 in [r.position, r.position + Vector2(r.size.x, 0), r.position + Vector2(0, r.size.y), r.end]:
		lugar.append(Vector3(q.x, FUNDO_SECO if seca else 0.0, q.y))
		uv.append(q * (0.42 if seca else 0.6))
		cor.append(SECO.lerp(SECO_ESCURO, 0.5).srgb_to_linear() if seca else Color.WHITE)
	_por_chao(lugar, cor, uv, PackedInt32Array([0, 1, 2, 1, 3, 2]), seca, pai)


func _por_chao(lugar: PackedVector3Array, cor: PackedColorArray, uv: PackedVector2Array, ordem: PackedInt32Array, seca: bool, pai: Node3D, normal := PackedVector3Array()) -> MeshInstance3D:
	if normal.is_empty():
		normal.resize(lugar.size())
		normal.fill(Vector3.UP)
	var tangente := PackedFloat32Array()        # a UV anda com x e z do mundo, entao a tangente e sempre a mesma
	tangente.resize(lugar.size() * 4)
	for k in lugar.size():
		tangente[k * 4] = 1.0
		tangente[k * 4 + 3] = 1.0
	var partes := []
	partes.resize(Mesh.ARRAY_MAX)
	partes[Mesh.ARRAY_VERTEX] = lugar
	partes[Mesh.ARRAY_NORMAL] = normal
	partes[Mesh.ARRAY_TANGENT] = tangente
	partes[Mesh.ARRAY_COLOR] = cor
	partes[Mesh.ARRAY_TEX_UV] = uv
	partes[Mesh.ARRAY_INDEX] = ordem
	var malha := ArrayMesh.new()
	malha.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, partes)
	var no := MeshInstance3D.new()
	no.name = "Chao"
	no.mesh = malha
	no.material_override = Materiais.chao_seco() if seca else _chao_vivo
	no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	pai.add_child(no, true)
	return no


# ---------------------------------------------------------------- a beirada verde

## Onde a terra viva encosta na seca, a grama vira um rolinho de massa que avanca ondulado por cima do chao rachado,
## com capim em cima e uma sombra embaixo. E por aqui que se ve a ilha verde crescer.
func _refazer_beira() -> void:
	if _beira:
		rasteiro.assign(rasteiro.filter(func(n: GeometryInstance3D) -> bool: return not _beira.is_ancestor_of(n)))
		_troca.assign(_troca.filter(func(x: Array) -> bool: return x[1] != "Tufo" or not _beira.get_meta(&"lotes").has(x[0])))
		_tirar(_beira)
	_beira = Node3D.new()
	_beira.name = "Beira"
	add_child(_beira)
	_estrear(_beira)
	var capim := []
	var xs: Array[float] = [-LONGE, -MEIO.x * 0.5, MEIO.x * 0.5, LONGE]
	var zs: Array[float] = [-LONGE, -MEIO.y * 0.5, MEIO.y * 0.5, LONGE]
	var viva := func(c: int, l: int) -> bool: return c >= 0 and l >= 0 and c < 3 and l < 3 and vivas.has(terra_em(Vector2((c - 1) * 24.0, (l - 1) * 18.0)))
	for l in 3:
		for c in 3:
			if not viva.call(c, l):
				continue
			for d: Vector2i in [Vector2i.UP, Vector2i.RIGHT, Vector2i.DOWN, Vector2i.LEFT]:
				var v := Vector2i(c, l) + d
				if v.x < 0 or v.y < 0 or v.x > 2 or v.y > 2 or viva.call(v.x, v.y):
					continue
				var canto := Vector2(xs[c + maxi(d.x, 0)], zs[l + maxi(d.y, 0)])
				var a := canto
				var b := canto
				if d.x != 0:
					a.y = zs[l]; b.y = zs[l + 1]
				else:
					a.x = xs[c]; b.x = xs[c + 1]
				# quina para fora: os dois lados desta terra dao na seca, e o rolinho faz a curva
				var lado := Vector2i(d.y, -d.x).abs()
				var curva_a: bool = Rect2i(0, 0, 3, 3).has_point(Vector2i(c, l) - lado) and not viva.call(c - lado.x, l - lado.y)
				var curva_b: bool = Rect2i(0, 0, 3, 3).has_point(Vector2i(c, l) + lado) and not viva.call(c + lado.x, l + lado.y)
				_rolinho(a, b, Vector2(d), curva_a, curva_b, capim)
				await _folga()
	var guardar := {}
	var antes := _troca.size()
	await _lotes(capim, PEDACO_TERRA, false, _beira)
	for k in range(antes, _troca.size()):
		guardar[_troca[k][0]] = true
	_beira.set_meta(&"lotes", guardar)


## Quanto a grama avanca neste ponto, em metros: gomos redondos de tamanhos diferentes, como massa apertada com o dedo.
static func _avanco(p: Vector2) -> float:
	var s := p.x + p.y
	var gomo := absf(sin(s * 1.55 + 0.9 * sin(s * 0.53 + 1.0)))
	return 0.40 + 0.30 * sqrt(gomo) + 0.13 * sin(s * 0.71 + 2.0)


## A sombra pintada do chao vivo neste ponto.
func _sombra_em(p: Vector2) -> float:
	var id := terra_em(p)
	if not _sombra.has(id):
		return 0.0
	var x: Array = _sombra[id]
	var r: Rect2 = x[0]
	if not r.grow(0.3).has_point(p):
		return 0.0
	var q := ((p - r.position) / float(x[2])).round().clamp(Vector2.ZERO, r.size / float(x[2]))
	return x[3][int(q.y) * int(x[1]) + int(q.x)]


func _rolinho(a: Vector2, b: Vector2, fora: Vector2, curva_a: bool, curva_b: bool, capim: Array) -> void:
	# [quanto avanca, altura, claro]
	var perfil: Array[Vector3] = [Vector3(0, 0, 1.0), Vector3(0.40, 0.045, 1.03), Vector3(0.72, 0.058, 1.05), Vector3(0.92, 0.030, 0.94), Vector3(1.0, -0.015, 0.74), Vector3(0.97, -0.075, 0.55)]
	var linhas: Array[Array] = []               # [ponto na divisa, para fora]
	var rumo := (b - a).normalized()
	if curva_a:
		for k in 4:
			linhas.append([a, (-rumo).lerp(fora, 0.5 + k / 8.0).normalized()])
	var de := maxf(-MEIO.x - 13.0 if rumo.x != 0.0 else -MEIO.y - 13.0, a.dot(rumo))
	var ate := minf(MEIO.x + 13.0 if rumo.x != 0.0 else MEIO.y + 13.0, b.dot(rumo))
	var n := maxi(1, roundi((ate - de) / 0.125))
	for k in n + 1:
		linhas.append([a + rumo * (lerpf(de, ate, float(k) / n) - a.dot(rumo)), fora])
	if curva_b:
		for k in range(3, -1, -1):
			linhas.append([b, rumo.lerp(fora, 0.5 + k / 8.0).normalized()])
	const PEDACOS := 64                         # em pedacos de 8 m, como o chao
	var sorte := RandomNumberGenerator.new()
	sorte.seed = hash(a) ^ hash(fora)
	for inicio in range(0, linhas.size() - 1, PEDACOS):
		var lugar := PackedVector3Array()
		var cor := PackedColorArray()
		var uv := PackedVector2Array()
		var normal := PackedVector3Array()
		var ordem := PackedInt32Array()
		var fim := mini(inicio + PEDACOS, linhas.size() - 1)
		for k in range(inicio, fim + 1):
			var p: Vector2 = linhas[k][0]
			var para: Vector2 = linhas[k][1]
			var w := _avanco(p + para * 0.5)
			var sombra := _sombra_em(p - fora * 0.05)
			# onde o caminho atravessa a divisa, a grama fica rente
			var alto := 0.0 if absf(p.y - 12.0) < 0.1 and absf(p.x + 0.2) < 1.5 else 1.0
			for j in perfil.size():
				var q := p + para * w * perfil[j].x
				lugar.append(Vector3(q.x, perfil[j].y * (alto if perfil[j].y > 0.0 else 1.0), q.y))
				uv.append(q * 0.6)
				var c := _cor_do_chao(q, false, sombra * (1.0 - 0.8 * perfil[j].x)) * perfil[j].z
				c.a = 1.0
				cor.append(c)
				var e := perfil[mini(j + 1, perfil.size() - 1)] - perfil[maxi(j - 1, 0)]
				var up := Vector3(para.x * -e.y, e.x * w, para.y * -e.y)
				normal.append(up.normalized() if j < perfil.size() - 1 else Vector3(para.x, -0.2, para.y).normalized())
			if k > inicio:
				var m := perfil.size()
				for j in m - 1:
					var x := (k - inicio - 1) * m + j
					var i0 := [x, x + m, x + m + 1, x, x + m + 1, x + 1]
					# o lado de cima e o que olha para o ceu, seja qual for o rumo da divisa
					if rumo.cross(fora) < 0.0:
						i0.reverse()
					ordem.append_array(i0)
			if alto > 0.0 and sorte.randf() < 0.2:
				var q := p + para * w * sorte.randf_range(0.25, 0.8)
				capim.append({peca = "Tufo", x = q.x, y = 0.03, z = q.y, giro = sorte.randf() * TAU, escala = sorte.randf_range(0.8, 1.35)})
		_por_chao(lugar, cor, uv, ordem, false, _beira, normal)
