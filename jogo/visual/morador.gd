class_name Vizinho
extends Node3D
## O corpo de um vizinho: as poses, os passos, o olhar e a cara. Nada sabe de regra: quem manda e a `VilaViva`.
##
## Tudo muda junto com o `Compasso`, ate o lugar: entre uma batida e outra o boneco esta parado de verdade, como na mesa de quem anima.
## Andando, quem leva o corpo e o pe que esta no chao: ele fica cravado e o resto passa por cima. Por isso nunca escorrega, nem na curva.
##
## mandar(acoes)     troca a fila do que fazer: ir, virar, pular, clipe, ficar, sumir (ver `_agir`)
## passo(ve)         uma pose. Sem `ve` so faz a conta de onde estaria
## gesto(nome)       um gesto por cima do que estiver fazendo, uma vez
## olhar(ponto)      a cabeca segue. `Vector2.INF` solta

const PASTA := "res://arte/moradores/%s.glb"
const FICHA := "res://arte/moradores/moradores.json"
const PARTES: Array[String] = ["Corpo", "Olhos_abertos", "Olhos_fechados", "Boca_sorriso", "Boca_aberta", "Oficio"]
const DE_CIMA: Array[String] = ["cabeca", "chapeu", "orelha_E", "orelha_D", "braco_E", "antebraco_E", "mao_E", "braco_D", "antebraco_D", "mao_D"] ## o que troca quando o gesto e so da cintura para cima
const INVENTADOS: Array[StringName] = [&"palma", &"rir", &"martelo", &"carrega"]
const GOLPES: Array[StringName] = [&"machado", &"picareta"] ## do corpo inteiro: ver `VizinhoGolpe`
const TIJOLOS := [11, 13, 15]                   ## no `trabalhar` do Joao, as poses em que o martelo encosta no tijolo
const GIRA := 0.42                              ## quanto vira numa pose, andando
const RODA := 0.62                              ## e parado no lugar
const NO_CHAO := 0.02                           ## pe mais baixo que isto esta apoiado
const CAIXA := AABB(Vector3(-1.1, -0.2, -1.1), Vector3(2.2, 2.9, 2.6))

static var _fichas := {}
static var _moldes: Dictionary[String, Dictionary] = {}

var id := ""
var ficha := {}
var tamanho := 1.0                              ## parente e o mesmo bicho, menor
var cabeca := 1.0                               ## e com a cabeca um pouco maior que a conta: a crianca de gente e assim
var no_lugar := false                           ## no lugar de trabalho a ferramenta ja esta la: a que ele leva fica escondida
var giro := 0.0
var _recorte: Silhueta                          ## so em quem ja esperou no portao
var chao := 0.0                                 ## altura de onde ele pisa ou senta
var fila: Array[Dictionary] = []
var sentado := false
var dorme := false                              ## olho fechado
var fala := false                               ## a boca bate com a voz
var carrega := false                            ## anda com as duas maos na frente, segurando o item
var _lento := false                             ## preguica e jabuti: com pressa dao dois passos onde os outros dao um e meio
var pressa := false                             ## corre: tres poses em cada duas batidas
var inclina := 0.0                              ## tombado para a frente, na janela
var _vistos: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO]
var _largo_visto := 1.0
var embalo := Transform3D.IDENTITY              ## o balanco leva quem esta sentado nele
var desvio := Vector2.ZERO                      ## para que lado sair do caminho de outro vizinho
var espera := 0                                 ## poses em que fica parado, dando passagem
var _lugar := Vector2.ZERO
var _molde := {}
var _esqueleto := Skeleton3D.new()
var _corpo := MeshInstance3D.new()
var _item := MeshInstance3D.new()               ## o que leva na mao: presente, martelo ou malinha
var _chegou := 0.001
var _na_mao := &"maos"
var _nome := &""                                ## o clipe de agora e a pose
var _c := {}
var _k := 0
var _de := []                                   ## a pose de onde vem, enquanto passa de um gesto para outro
var _passagem := 0                              ## 1 = esta e a pose do meio; 3 = no ar
var _segura := false                            ## a primeira pose do clipe novo vem depois da do meio
var _batendo := false
var _cima := &""                                ## o gesto da cintura para cima
var _kc := 0
var _cima_vezes := 0
var _fase_cima := Callable()                    ## quem marca o tempo do gesto de cima: a musica da festa
var _pe := -1                                   ## o pe que esta cravado: 0 esquerdo, 1 direito, 2 os dois
var _cravo := Vector2.ZERO                      ## e onde
var _solto := -1                                ## o pe que esta no ar por conta de virar
var _achata := 1.0                              ## 1 = normal, menos = achatado
var _salto := 0.0
var _olhar := Vector2.ZERO                      ## para que lado a cabeca esta virada: lado, cima
var _alvo := Vector2.INF
var _alto_do_alvo := 0.9
var _balanca := &""                             ## sim ou nao com a cabeca
var _kb := 0
var _no_alto := -1                              ## o pe que ficou no ar na ultima pose de virar
var _pisca := 20
var _olhos := -1
var _boca := -1
var _oficio := -1
var _k_da_fala := 0
var _pousado := true
var _cabo := Transform3D.IDENTITY               ## onde esta o machado ou a picareta, no espaco do corpo
var _item_de := Transform3D.IDENTITY            ## e onde estava, enquanto passa de um gesto para outro


# ------------------------------------------------------------------ o molde de cada bicho
static func ficha_de(quem: String) -> Dictionary:
	if _fichas.is_empty():
		_fichas = JSON.parse_string(FileAccess.get_file_as_string(FICHA))
	return _fichas.get(quem, {})


## Junta as seis malhas numa so. Olho, boca e bancada ganham osso proprio: para trocar de cara basta encolher um osso a zero,
## e cada vizinho custa um desenho em vez de cinco.
static func molde(quem: String) -> Dictionary:
	if _moldes.has(quem):
		return _moldes[quem]
	var cena: Node = (load(PASTA % quem) as PackedScene).instantiate()
	var e: Skeleton3D = cena.find_children("*", "Skeleton3D", true, false)[0]
	var ap: AnimationPlayer = cena.find_children("*", "AnimationPlayer", true, false)[0]
	var m := {ossos = PackedStringArray(), pais = PackedInt32Array(), repouso = [], n = e.get_bone_count(), indice = {}, anim = {}, clipes = {}, grupos = {}}
	for i in e.get_bone_count():
		m.ossos.append(e.get_bone_name(i))
		m.pais.append(e.get_bone_parent(i))
		m.repouso.append(e.get_bone_rest(i))
		m.indice[e.get_bone_name(i)] = i
	for a in ap.get_animation_list():
		m.anim[StringName(a)] = ap.get_animation(a)
	_juntar(m, cena, quem)
	cena.free()
	m.cima = PackedInt32Array()
	for o in DE_CIMA:
		if m.indice.has(o):
			m.cima.append(m.indice[o])
	_moldes[quem] = m
	return m


static func _juntar(m: Dictionary, cena: Node, quem: String) -> void:
	var de: Skin = (cena.find_child("Corpo", true, false) as MeshInstance3D).skin
	var pele := Skin.new()
	for i in de.get_bind_count():
		pele.add_named_bind(de.get_bind_name(i), de.get_bind_pose(i))
	var v := PackedVector3Array()
	var nor := PackedVector3Array()
	var tan := PackedFloat32Array()
	var cor := PackedColorArray()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()
	var osso := PackedInt32Array()
	var peso := PackedFloat32Array()
	var ordem := PackedInt32Array()
	var resto := PackedInt32Array()             # os triangulos que nao sao do corpo: entram inteiros em todo nivel de detalhe
	var niveis := {}
	for nome in PARTES:
		var no: MeshInstance3D = cena.find_child(nome, true, false)
		if no == null:
			continue
		var a := no.mesh.surface_get_arrays(0)
		var base := v.size()
		v.append_array(a[Mesh.ARRAY_VERTEX])
		nor.append_array(a[Mesh.ARRAY_NORMAL])
		tan.append_array(a[Mesh.ARRAY_TANGENT])
		cor.append_array(a[Mesh.ARRAY_COLOR])
		uv.append_array(a[Mesh.ARRAY_TEX_UV])
		if a[Mesh.ARRAY_TEX_UV2] != null:
			uv2.resize(base)
			uv2.append_array(a[Mesh.ARRAY_TEX_UV2])
		uv2.resize(v.size())
		peso.append_array(a[Mesh.ARRAY_WEIGHTS])
		var juntas: PackedInt32Array = a[Mesh.ARRAY_BONES]
		if nome != "Corpo":
			var troca := {}
			m.grupos[nome] = PackedInt32Array()
			for i in range(0, juntas.size(), 4):
				var j := juntas[i]
				if not troca.has(j):
					var pai: int = m.indice[String(de.get_bind_name(j))]
					troca[j] = pele.get_bind_count()
					pele.add_named_bind(nome + "_" + m.ossos[pai], de.get_bind_pose(j))
					m.grupos[nome].append(m.ossos.size())
					m.ossos.append(nome + "_" + m.ossos[pai])
					m.pais.append(pai)
					m.repouso.append(Transform3D.IDENTITY)
				for k in 4:
					juntas[i + k] = troca[j]
		osso.append_array(juntas)
		if nome == "Corpo" or nome == "Oficio":
			_contornar(m, a, juntas, pele, RenderingServer.mesh_get_surface(no.mesh.get_rid(), 0).get("lods", []), 200 if nome == "Corpo" else 60)
		var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		if nome == "Corpo":
			ordem.append_array(ix)
			for l: Dictionary in RenderingServer.mesh_get_surface(no.mesh.get_rid(), 0).get("lods", []):
				niveis[l.edge_length] = _indices(l.index_data, v.size())
		else:
			for i in ix:
				resto.append(i + base)
	ordem.append_array(resto)
	for l: float in niveis:
		var x: PackedInt32Array = niveis[l]
		x.append_array(resto)
		niveis[l] = x
	var tudo := []
	tudo.resize(Mesh.ARRAY_MAX)
	tudo[Mesh.ARRAY_VERTEX] = v
	tudo[Mesh.ARRAY_NORMAL] = nor
	tudo[Mesh.ARRAY_TANGENT] = tan
	tudo[Mesh.ARRAY_COLOR] = cor
	tudo[Mesh.ARRAY_TEX_UV] = uv
	tudo[Mesh.ARRAY_TEX_UV2] = uv2
	tudo[Mesh.ARRAY_BONES] = osso
	tudo[Mesh.ARRAY_WEIGHTS] = peso
	tudo[Mesh.ARRAY_INDEX] = ordem
	var malha := ArrayMesh.new()
	malha.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, tudo, [], niveis)
	malha.resource_name = quem
	m.malha = malha
	m.pele = pele
	_fechar_contorno(m)


## A silhueta que faz a sombra: a versao mais simples da malha, com cada ponto entregue ao osso que mais manda nele.
static func _contornar(m: Dictionary, a: Array, juntas: PackedInt32Array, pele: Skin, versoes: Array, minimo: int) -> void:
	var ordem: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var peso: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
	for l: Dictionary in versoes:
		var x := _indices(l.index_data, v.size())
		if x.size() < ordem.size() and x.size() >= minimo * 3:
			ordem = x
	var porossos: Dictionary = m.get_or_add("contorno", {})     # osso -> pontos, no espaco do osso
	var cantos: Array = m.get_or_add("cantos", [])              # [osso, qual ponto], tres por triangulo
	var feitos := {}
	for i in ordem:
		if not feitos.has(i):
			var maior := 0
			for k in 4:
				if peso[i * 4 + k] > peso[i * 4 + maior]:
					maior = k
			var liga := juntas[i * 4 + maior]
			var o := m.ossos.find(String(pele.get_bind_name(liga))) as int
			if not porossos.has(o):
				porossos[o] = PackedVector3Array()
			var lista: PackedVector3Array = porossos[o]
			feitos[i] = [o, lista.size()]
			lista.append(pele.get_bind_pose(liga) * v[i])
			porossos[o] = lista
		cantos.append(feitos[i])


static func _fechar_contorno(m: Dictionary) -> void:
	var comeca := {}
	var n := 0
	for o: int in m.contorno:
		comeca[o] = n
		n += (m.contorno[o] as PackedVector3Array).size()
	var ordem := PackedInt32Array()
	for c: Array in m.cantos:
		ordem.append(comeca[c[0]] + c[1])
	m.erase("cantos")
	m.ordem_do_contorno = ordem
	m.pontos_do_contorno = n


static func _indices(b: PackedByteArray, vertices: int) -> PackedInt32Array:
	if vertices > 65535:
		return b.to_int32_array()
	var r := PackedInt32Array()
	r.resize(b.size() / 2)
	for i in r.size():
		r[i] = b.decode_u16(i * 2)
	return r


## Le o clipe uma vez e guarda cada pose pronta: {n, p, r, e: osso a osso; olhos, boca; pes: onde cada pe encosta}.
## Trocar de pose vira 20 atribuicoes, sem procurar chave.
static func clipe(m: Dictionary, quem: String, nome: StringName) -> Dictionary:
	if m.clipes.has(nome):
		return m.clipes[nome]
	if nome in INVENTADOS or nome in GOLPES:
		m.clipes[nome] = _inventar(m, quem, nome) if nome in INVENTADOS else VizinhoGolpe.clipe(m, quem, nome)
		return m.clipes[nome]
	var a: Animation = m.anim[nome]
	var n := maxi(roundi(a.length * 12.0), 1)
	var ossos: int = m.n
	var p := PackedVector3Array()
	var e := PackedVector3Array()
	var r: Array[Quaternion] = []
	p.resize(n * ossos)
	e.resize(n * ossos)
	r.resize(n * ossos)
	for i in ossos:
		var t: Transform3D = m.repouso[i]
		for k in n:
			p[k * ossos + i] = t.origin
			r[k * ossos + i] = t.basis.get_rotation_quaternion()
			e[k * ossos + i] = Vector3.ONE
	for f in a.get_track_count():
		var i: int = m.indice.get(String(a.track_get_path(f).get_concatenated_subnames()), -1)
		if i < 0:
			continue
		var tipo := a.track_get_type(f)
		var fixa := a.track_get_key_count(f) == 1
		for k in n:
			var de := i if fixa and k > 0 else -1   # uma chave so: vale para o clipe inteiro
			var t := (k + 0.5) / 12.0
			match tipo:
				Animation.TYPE_POSITION_3D: p[k * ossos + i] = p[de] if de >= 0 else a.position_track_interpolate(f, t)
				Animation.TYPE_ROTATION_3D: r[k * ossos + i] = r[de] if de >= 0 else a.rotation_track_interpolate(f, t)
				Animation.TYPE_SCALE_3D: e[k * ossos + i] = e[de] if de >= 0 else a.scale_track_interpolate(f, t)
	var cara: Dictionary = (ficha_de(quem).rosto as Dictionary).get(String(nome), {})
	var c := {nome = nome, n = n, p = p, r = r, e = e, olhos = PackedByteArray(), boca = PackedByteArray(), pes = PackedVector3Array()}
	var tronco: int = m.indice.corpo
	for k in n:
		c.olhos.append(1 if (cara.get("olhos", "") as String).substr(k, 1) == "1" else 0)
		c.boca.append(1 if (cara.get("boca", "") as String).substr(k, 1) == "1" else 0)
		var o := k * ossos
		var t := Transform3D(Basis(r[o + tronco]).scaled_local(e[o + tronco]), p[o + tronco])
		c.pes.append(t * p[o + int(m.indice.pe_E)])
		c.pes.append(t * p[o + int(m.indice.pe_D)])
	if nome == &"andar":
		_medir_passo(c, float(ficha_de(quem).passada))
	m.clipes[nome] = c
	return c


## Gestos da cintura para cima que o Blender nao fez, montados com poses que ele fez: palma, rir, martelo e carregar.
static func _inventar(m: Dictionary, quem: String, nome: StringName) -> Dictionary:
	var ossos: int = m.n
	var pr := clipe(m, quem, &"presente")
	var alto := clipe(m, quem, &"comemorar")
	var solto := clipe(m, quem, &"parado")
	var ix: Dictionary = m.indice
	var junta := 0
	var aberta := 0
	var menor := INF
	var maior := 0.0
	for k: int in pr.n:                         # as maos mais juntas e as mais abertas, sempre na frente do corpo
		var a: Vector3 = pr.p[k * ossos + int(ix.mao_E)]
		var b: Vector3 = pr.p[k * ossos + int(ix.mao_D)]
		if minf(a.z, b.z) < 0.2:
			continue
		var d := a.distance_to(b)
		if d < menor:
			menor = d
			junta = k
		if d > maior:
			maior = d
			aberta = k
	var topo := 0
	for k: int in alto.n:
		if alto.p[k * ossos + int(ix.mao_D)].y > alto.p[topo * ossos + int(ix.mao_D)].y:
			topo = k
	var poses := []                             # [clipe, pose, clipe, pose, quanto do segundo]
	match nome:
		&"palma": poses = [[pr, junta, pr, aberta, 0.0], [pr, junta, pr, aberta, 0.12], [pr, junta, pr, aberta, 0.6], [pr, junta, pr, aberta, 1.0], [pr, junta, pr, aberta, 1.0], [pr, junta, pr, aberta, 0.5]]
		&"martelo":
			for x: float in [0.0, 0.0, 0.1, 0.6, 1.0, 1.0, 0.85, 0.35]:
				poses.append([alto, topo, pr, junta, x])
		&"rir":
			for x: float in [0.0, 0.5, 1.0, 0.5]:
				poses.append([solto, 0, pr, aberta, 0.25 + 0.2 * x])
		_: poses = [[pr, junta, pr, junta, 0.0]]
	var c := {nome = nome, n = poses.size(), p = PackedVector3Array(), r = [] as Array[Quaternion], e = PackedVector3Array(), olhos = PackedByteArray(), boca = PackedByteArray(), item = PackedFloat32Array()}
	for k in poses.size():
		var x: Array = poses[k]
		for i in ossos:
			var f: Dictionary = x[0]
			var g: Dictionary = x[2]
			var a: int = int(x[1]) * ossos + i
			var b: int = int(x[3]) * ossos + i
			var q: float = x[4]
			if nome == &"martelo" and not (m.ossos[i] as String).ends_with("_D") or i == ix.cabeca or i == ix.chapeu:
				f = solto
				g = solto
				a = i
				b = i
			c.p.append((f.p[a] as Vector3).lerp(g.p[b], q))
			var giro := (f.r[a] as Quaternion).slerp(g.r[b], q)
			if nome == &"rir" and i == ix.cabeca:
				giro = giro * Quaternion(Vector3.RIGHT, -0.10 - 0.16 * (k % 2))
			c.r.append(giro)
			c.e.append((f.e[a] as Vector3).lerp(g.e[b], q))
		c.olhos.append(1 if nome in [&"palma", &"rir"] else 0)
		c.boca.append(1 if nome == &"palma" or (nome == &"rir" and k % 2 == 0) else 0)
		c.item.append(lerpf(-0.45, 1.5, x[4]))
	return c


## Em cada pose do andar, qual pe segura o corpo ate a proxima. Pulando, nenhum: o que falta da passada se divide pelas poses no ar.
static func _medir_passo(c: Dictionary, passada: float) -> void:
	var baixo := minf(c.pes[0].y, c.pes[1].y)
	for x: Vector3 in c.pes:
		baixo = minf(baixo, x.y)
	var apoio := PackedInt32Array()
	var soma := 0.0
	var no_ar := 0
	var vira := PackedByteArray()               # com os dois pes no chao (o sapo caindo do pulo), ninguem vira
	for k: int in c.n:
		var l: int = (k + 1) % int(c.n)
		var qual := -1
		var melhor := baixo + NO_CHAO
		for pe in 2:
			var alto := maxf(c.pes[k * 2 + pe].y, c.pes[l * 2 + pe].y)
			var anda: float = c.pes[k * 2 + pe].z - c.pes[l * 2 + pe].z
			if alto < melhor and anda > -0.001:
				melhor = alto
				qual = pe
		apoio.append(qual)
		var outro := baixo + NO_CHAO
		if qual >= 0:
			outro = maxf(c.pes[k * 2 + 1 - qual].y, c.pes[l * 2 + 1 - qual].y)
		vira.append(1 if outro >= baixo + NO_CHAO else 0)
		if qual < 0:
			no_ar += 1
		else:
			soma += c.pes[k * 2 + qual].z - c.pes[l * 2 + qual].z
	c.apoio = apoio
	c.vira = vira
	c.no_ar = maxf(passada * c.n / 12.0 - soma, 0.0) / maxi(no_ar, 1)
	c.volta = soma + c.no_ar * no_ar


# ------------------------------------------------------------------ montar
## `parente` = {tamanho, cabeca, cor}: o mesmo molde, com outro corpo e outra roupa.
func montar(quem: String, parente := {}) -> void:
	id = quem
	name = quem
	tamanho = parente.get("tamanho", 1.0)
	cabeca = parente.get("cabeca", 1.0)
	ficha = ficha_de(quem)
	_lento = float(ficha.passada) < 0.5
	_molde = molde(quem)
	for i: int in _molde.ossos.size():
		_esqueleto.add_bone(_molde.ossos[i])
		if _molde.pais[i] >= 0:
			_esqueleto.set_bone_parent(i, _molde.pais[i])
		_esqueleto.set_bone_rest(i, _molde.repouso[i])
	add_child(_esqueleto)
	_corpo.mesh = _molde.malha
	_corpo.skin = _molde.pele
	_corpo.material_override = Materiais.marcada()
	_corpo.custom_aabb = CAIXA
	_corpo.set_instance_shader_parameter(&"vivo", 1.0)
	if ficha.has("roupa"):                       # a roupa das familias sai branca do Blender: a cor de fabrica esta na ficha
		_corpo.set_instance_shader_parameter(&"tom", Color(parente.get("cor", ficha.roupa) as String))
	_esqueleto.add_child(_corpo)
	_corpo.skeleton = NodePath("..")
	_item.material_override = Materiais.marcada()
	_item.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_item.hide()
	add_child(_item)
	_pisca = 10 + absi(hash(quem)) % 40
	_por(&"parado", absi(hash(quem)) % 12)
	_cara(0, 0)
	_mostrar_oficio(false)
	_vestir_pose()
	_ver_os_pes()


## Os pontos da sombra na pose de agora, no mundo da vila: ver `VizinhoSombra`.
func silhueta() -> PackedVector3Array:
	var r := PackedVector3Array()
	for o: int in _molde.contorno:
		r.append_array(transform * _esqueleto.get_bone_global_pose(o) * (_molde.contorno[o] as PackedVector3Array))
	return r


func ordem_da_silhueta() -> PackedInt32Array:
	return _molde.ordem_do_contorno


func pontos_da_silhueta() -> int:
	return _molde.pontos_do_contorno


func sombra(sim: bool) -> void:
	_corpo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if sim else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func lugar() -> Vector2:
	return _lugar


func frente() -> Vector2:
	return Vector2(sin(giro), cos(giro))


func altura() -> float:
	return float(ficha.altura) * tamanho


## O recorte claro de quem esta atras de uma casa (visual/silhueta.gd). `escondido` = Escondido.quanto, a cada pose.
func recortar(escondido: float) -> void:
	if _recorte == null:
		_recorte = Silhueta.new(func(m: Material) -> void: _corpo.material_overlay = m)
	_recorte.bateu(escondido)


func recortado() -> bool:
	return _recorte != null and _recorte.acesa()


func raio() -> float:
	return float(ficha.raio) * tamanho


func fazendo() -> StringName:
	return _nome


func andando() -> bool:
	return _nome == &"andar"


## Poe ali de uma vez, sem andar.
func levar(p: Vector2, para := 0.0, alto := 0.0) -> void:
	_lugar = p
	giro = para
	chao = alto
	inclina = 0.0
	_pe = -1
	_salto = 0.0
	_passagem = 0
	_pousado = true
	_posicionar()


## No meio de um pulo ele ja tem onde cair: [lugar, altura]. Fora disso, onde esta.
func pouso() -> Array:
	if no_ar():
		return [fila[0].p, float(fila[0].alto)]
	return [lugar(), chao]


## No meio de um pulo?
func no_ar() -> bool:
	return not fila.is_empty() and fila[0].faz == &"pular" and int(fila[0].get("t", -1)) >= 0


func mandar(acoes: Array[Dictionary]) -> void:
	var antes := fila
	var pulando := no_ar()
	fila = acoes
	if pulando:
		fila.push_front(antes[0])               # no meio do pulo ninguem muda de ideia
	if _cima_vezes < 0:
		_cima = &""
	dorme = false


func livre() -> bool:
	return fila.is_empty()


## O que ele leva: &"maos" (as duas, na frente), &"martelo" ou &"mala" (na direita), &"machado" ou &"picareta" (no cabo). `null` larga.
func segurar(malha: Mesh, como := &"maos") -> void:
	if malha == null:
		_item.hide()
		return
	_item.mesh = malha
	_chegou = 0.001
	_na_mao = como
	_item.show()


func segurando() -> bool:
	return _item.visible


# ------------------------------------------------------------------ uma pose
func passo(ve := true) -> void:
	_solto = -1
	_achata = 1.0
	_salto = 0.0
	if _passagem > 0:
		_passagem -= 1
	_batendo = true
	for vez in 2 if pressa and (Compasso.n % 2 == 0 or _lento) and andando() else 1:
		if fila.is_empty():
			_seguir()
		else:
			var a := fila[0]
			if _agir(a, ve) and not fila.is_empty() and is_same(fila[0], a):   # quem chamou pode ter trocado a fila
				fila.pop_front()
	if _cima != &"":
		_kc = (_kc + 1) if not _fase_cima.is_valid() or _cima_vezes > 0 else int(_fase_cima.call() * int(clipe(_molde, id, _cima).n))
		var n: int = clipe(_molde, id, _cima).n
		if _kc >= n:
			_kc = 0
			_cima_vezes -= 1
			if _cima_vezes == 0:
				_cima = &""
	_batendo = false
	if ve:
		_vestir_pose()
	else:
		_passagem = 0
		_segura = false
	_ver_os_pes()
	_posicionar()


## Continua o clipe de agora, em volta.
func _seguir() -> void:
	if _nome == &"andar":
		_por(&"parado")
	elif _segura:
		_segura = false
	else:
		_pe = -1                                # ja trocou de gesto: o clipe mexe os pes dele
		_k = (_k + 1) % int(_c.n)


## Uma pose da acao. Verdadeiro quando ela acabou.
func _agir(a: Dictionary, ve: bool) -> bool:
	a.t = int(a.get("t", -1)) + 1
	if a.t == 0 and _cima != &"" and _cima_vezes > 0 and (a.faz == &"pular" or a.faz == &"ficar" and sentado):
		a.t = -1                                # sentado, comemorando: acaba o gesto antes de comer ou de descer do banco
		_seguir()
		return false
	match a.faz:
		&"ir":
			if espera > 0:
				espera -= 1
				if _nome == &"andar":
					_por(&"parado")
				else:
					_seguir()
				return false
			return _andar(a) if ve else _andar_longe(a)
		&"virar":
			return _virar(a.giro)
		&"pular":
			return _pular(a)
		&"pisar":                               # o corpo ainda vai um pouco para a frente ate o pe assentar
			_seguir()
			if a.t < 2:
				return false
			if _lugar.distance_to(a.p) > 0.12:  # parou fora do lugar: um passinho miudo acerta
				fila.insert(1, {faz = &"pular", p = a.p, giro = giro, alto = 0.0, miudo = true, ar = 2} as Dictionary)
			return true
		&"clipe":                               # uma vez, ou `vezes`
			if a.t == 0:
				_por(a.nome)
				a.falta = int(a.get("vezes", 1)) * int(_c.n) + 1
			else:
				_seguir()
			return a.t >= a.falta
		&"ficar":                               # `poses` negativo: ate mandarem outra coisa
			if a.t == 0:
				_por_cima(a.get("cima", &""), -1)
				_fase_cima = a.get("fase_cima", Callable())
				var de := int(a.get("de", 0))
				if a.has("fase"):               # entra na danca ja no compasso
					de = int((a.fase as Callable).call() * int(clipe(_molde, id, a.nome).n))
				_por(a.nome, de)
				sentado = _nome == &"sentar"
			elif a.has("fase") and not _segura:     # danca no tempo da musica
				_pe = -1
				_k = int((a.fase as Callable).call() * int(_c.n)) % int(_c.n)
			else:
				_seguir()
			dorme = a.get("dorme", false)
			if int(a.get("poses", -1)) >= 0 and a.t >= int(a.poses):
				if a.has("cima") and _cima_vezes < 0:
					_cima = &""
				return true
			return false
		&"chamar":
			(a.f as Callable).call()
			_seguir()
			return true
		&"levar":
			levar(a.p, giro)
			return true
	return true


# ------------------------------------------------------------------ andar
## Um passo pelo caminho {pontos, i}. O corpo vira aos poucos e o pe de apoio segura o lugar.
func _andar(a: Dictionary) -> bool:
	var pts: PackedVector2Array = a.pontos
	var i: int = a.get("i", 0)
	while i < pts.size() - 1 and pts[i].distance_to(_lugar) < 0.45:
		i += 1
	a.i = i
	if not a.has("de"):
		a.de = _lugar
	var d := pts[i] - _lugar
	var passada: float = clipe(_molde, id, &"andar").volta / clipe(_molde, id, &"andar").n * tamanho
	if i == pts.size() - 1 and (d.length() < passada * 0.75 or (a.t > 0 and _nome == &"andar" and d.dot(frente()) <= passada * 0.5 and d.length() < 0.5)):
		if _nome == &"andar":
			_por(&"parado")
		if chao == 0.0:
			fila.insert(1, {faz = &"pisar", p = pts[i]} as Dictionary)
		return true
	# mira um pouco adiante na linha do caminho, e nao no fim dela: assim nao corta canto
	var vem: Vector2 = pts[i - 1] if i > 0 else a.de
	var mira := Geometry2D.get_closest_point_to_segment(_lugar, vem, pts[i]).move_toward(pts[i], 0.7) - _lugar
	var quer := atan2(mira.x + desvio.x, mira.y + desvio.y)
	var dif := angle_difference(giro, quer)
	if _nome != &"andar" and absf(dif) > 0.5 or absf(dif) > 1.1:
		if _nome == &"andar":
			_por(&"parado")
			return false
		_virar(quer)
		return false
	if _nome != &"andar":
		_por(&"andar")
		giro = wrapf(giro + clampf(dif, -GIRA, GIRA), -PI, PI)
		return false
	if _segura:
		_segura = false
		return false
	var pe: int = _c.apoio[_k]
	_cravar(pe if _c.vira[_k] == 1 else 2)      # onde ele esta agora, antes de virar
	if _c.vira[_k] == 1:
		giro = wrapf(giro + clampf(dif, -GIRA, GIRA), -PI, PI)
	if pe < 0:                                  # no ar: vai com o embalo
		_lugar += frente() * float(_c.no_ar) * tamanho
	_k = (_k + 1) % int(_c.n)
	return false


## Fora da vista: a mesma velocidade, sem pose nem pe.
func _andar_longe(a: Dictionary) -> bool:
	var c := clipe(_molde, id, &"andar")
	var falta: float = float(c.volta) / float(c.n) * tamanho
	var pts: PackedVector2Array = a.pontos
	var i: int = a.get("i", 0)
	_pe = -1
	if _nome != &"andar":
		_nome = &"andar"
		_c = c
		_passagem = 0
	_k = (_k + 1) % int(c.n)
	while falta > 0.0:
		var d := pts[i] - _lugar
		if d.length() > falta:
			_lugar += d.normalized() * falta
			giro = atan2(d.x, d.y)
			break
		_lugar = pts[i]
		falta -= d.length()
		i += 1
		if i >= pts.size():
			_por(&"parado")
			return true
	a.i = i
	return false


## Vira no lugar, um pe de cada vez: o que fica no chao segura o corpo, o outro sai. A ultima pose junta os dois.
func _virar(para: float) -> bool:
	if _segura or _nome not in [&"parado", &"sentar"]:
		if _segura:
			_segura = false
		else:
			_por(&"parado")
		return false
	var dif := angle_difference(giro, para)
	var virando := _no_alto >= 0
	if absf(dif) < 0.04:
		if virando and not sentado:
			_cravar(1 - _no_alto)
			_no_alto = -1
			return false
		_seguir()
		return true
	if sentado:
		_pe = -1
	elif virando:                               # o pe que estava no ar desce ja no lugar novo
		_pe = -1
		_no_alto = 1 - _no_alto
	else:
		_no_alto = 1 if dif > 0.0 else 0
		_cravar(1 - _no_alto)
	giro = wrapf(giro + clampf(dif, -RODA, RODA), -PI, PI)
	_solto = _no_alto
	_achata = 1.02
	return false


## Pulinho com os dois pes: subir no banco, descer dele, passar por cima da cerca.
## {p, giro, alto: altura de onde cai, nome: o clipe em que pousa, cima}
func _pular(a: Dictionary) -> bool:
	if a.t == 0:
		_pe = -1
		a.de = _lugar
		a.de_giro = giro
		a.de_alto = chao
		var longe: float = _lugar.distance_to(a.p)
		a.ar = int(a.get("ar", clampi(roundi(longe / 0.3), 2, 5)))
		a.pico = maxf(maxf(chao, a.alto) - chao, 0.0) + 0.16 + longe * 0.12 + float(a.get("por_cima", 0.0))
		if a.get("miudo", false):               # so para acertar o lugar: mal sai do chao, e sem bracos para cima
			a.pico = 0.07
		if _nome != &"sentar":
			_por(&"parado")
		_passagem = 0
		_achata = 0.86
		return false
	if a.t <= a.ar:
		var f: float = float(a.t) / (a.ar + 1.0)
		_lugar = (a.de as Vector2).lerp(a.p, f)
		giro = wrapf(lerp_angle(a.de_giro, a.giro, f) + float(a.get("volta", 0.0)) * f, -PI, PI)
		chao = lerpf(a.de_alto, a.alto, f)
		_salto = float(a.pico) * 4.0 * f * (1.0 - f)
		_solto = 2
		_achata = 1.07
		if a.t > 3:
			inclina *= 0.4                      # sai da janela de cabeca, por baixo do toldo, e endireita no ar
		if a.t == 1 and not a.get("miudo", false):
			_no_ar()
		return false
	if a.t == a.ar + 1:
		inclina = 0.0
		_lugar = a.p
		giro = a.giro
		chao = a.alto
		_pousado = true
		_por(a.get("nome", &"parado"))
		_passagem = 0
		sentado = _nome == &"sentar"
		if a.get("cima", &"") != &"":
			_por_cima(a.cima, -1)
		_achata = 0.88
		return false
	_achata = 1.05
	_seguir()
	return true


## Os bracos sobem no pulo: meio caminho para a pose mais alta de comemorar.
func _no_ar() -> void:
	_guardar_pose()
	_c = clipe(_molde, id, &"comemorar")
	_nome = &"comemorar"
	_k = 2
	_passagem = 3
	_cima = &""


# ------------------------------------------------------------------ gesto
## Troca o clipe. A primeira pose e a do meio do caminho, achatada: e a antecipacao que tira o estalo.
func _por(nome: StringName, de := 0) -> void:
	if nome == _nome:
		return
	if not _molde.anim.has(nome) and not nome in GOLPES:
		nome = &"parado"
	if _nome != &"":
		_guardar_pose()
		if _pousado and nome != &"sentar" and _nome != &"sentar":
			_cravar(1 - _no_alto if _no_alto >= 0 else _mais_baixo())
		else:
			_pe = -1
	_no_alto = -1
	_nome = nome
	_c = clipe(_molde, id, nome)
	_k = de % int(_c.n)
	_passagem = 0 if _de.is_empty() else (1 if _batendo else 2)
	_segura = _passagem > 0
	if nome != &"sentar":
		sentado = false


## Ja sentado, ou em pe, sem passar pela pose do meio.
func assentar(nome: StringName, cima := &"") -> void:
	_nome = &""
	_cima = &""
	_por(nome)
	_passagem = 0
	_segura = false
	sentado = nome == &"sentar"
	if cima != &"":
		_por_cima(cima, -1)
	_ver_os_pes()


## O maior dos gestos: pula, da a volta no ar e cai comemorando.
func rodopiar() -> void:
	_cima = &""
	var senta := sentado
	var resto := fila.duplicate()
	var r: Array[Dictionary] = [{faz = &"ficar", nome = &"sentar" if senta else &"parado", poses = 3, gesto = true}]     # toma folego: a camera abre antes do pulo
	for i in 2:
		r.append({faz = &"pular", p = _lugar, giro = giro, alto = chao, volta = TAU, ar = 6, por_cima = 0.34, gesto = true, nome = &"sentar" if senta else &"parado"})
	if senta:
		r.append({faz = &"chamar", f = gesto.bind(&"comemorar", 3)})
	else:
		r.append({faz = &"clipe", nome = &"comemorar", vezes = 3, gesto = true})
	if not resto.is_empty() and resto[0].faz == &"ficar":
		resto[0].t = -1
	fila.assign(r + resto)


## Um gesto por cima do que estiver fazendo, uma vez. Sentado ou na bancada, so da cintura para cima.
func gesto(nome: StringName, vezes := 1) -> void:
	if sentado or _nome == &"trabalhar" or nome in [&"palma", &"rir"]:
		_por_cima(nome, vezes)
		return
	_cima = &""
	var resto: Array[Dictionary] = fila.duplicate()
	var novo := {faz = &"clipe", nome = nome, vezes = vezes, gesto = true}
	if not resto.is_empty() and resto[0].faz == &"pular":
		fila.insert(1, novo)
		return
	if not resto.is_empty() and resto[0].get("gesto", false):
		resto.pop_front()
	elif resto.is_empty() or resto[0].faz not in [&"ir", &"virar", &"ficar", &"pular", &"pisar"]:
		if resto.is_empty():
			resto = [{faz = &"ficar", nome = _nome if _nome not in [&"andar", nome] else &"parado"}]
	elif resto[0].faz == &"ficar":
		resto[0].t = -1                         # recomeca depois do gesto
	fila.assign([novo] + resto)
	if _nome == nome:
		_nome = &"de_novo"                       # o mesmo gesto outra vez passa pela pose do meio tambem


func em_gesto() -> bool:
	return (not fila.is_empty() and fila[0].get("gesto", false)) or (_cima != &"" and _cima_vezes > 0)


func _por_cima(nome: StringName, vezes: int) -> void:
	if nome == &"" or not (_molde.anim.has(nome) or nome in INVENTADOS):
		_cima = &""
		return
	if nome == _cima and _cima_vezes < 0:
		return
	if _nome != &"" and is_inside_tree():
		_guardar_pose()
		_passagem = maxi(_passagem, 1 if _batendo else 2)
	_cima = nome
	_kc = 0
	_cima_vezes = vezes


## Balanca a cabeca: `sim` ou `nao`.
func responder(qual: StringName) -> void:
	_balanca = qual
	_kb = 0


func olhar(p: Vector2, alto := 0.9) -> void:
	_alvo = p
	_alto_do_alvo = alto


func _guardar_pose() -> void:
	var p := PackedVector3Array()
	var e := PackedVector3Array()
	var r: Array[Quaternion] = []
	for i: int in _molde.n:
		p.append(_esqueleto.get_bone_pose_position(i))
		r.append(_esqueleto.get_bone_pose_rotation(i))
		e.append(_esqueleto.get_bone_pose_scale(i))
	e[int(_molde.indice.cabeca)] /= cabeca
	_de = [p, r, e, _vistos[0], _vistos[1]]
	_item_de = _cabo


# ------------------------------------------------------------------ os pes
## Onde o pe esta agora, a partir do meio do corpo, sem o giro.
func _pe_em(qual: int) -> Vector3:
	if _c.is_empty():
		return Vector3.ZERO
	if qual == 2:
		return (_pe_em(0) + _pe_em(1)) * 0.5
	var p := _pe_cru(qual)
	var larga := _larga()
	return Vector3(p.x * larga, p.y * _achatado(), p.z * larga) * tamanho


func _pe_cru(qual: int) -> Vector3:
	var p: Vector3 = _c.pes[_k * 2 + qual]
	return p.lerp(_de[3 + qual], 0.5) if _passagem == 1 and _de.size() == 5 else p


## Guarda onde os pes ficaram na pose que acabou de aparecer: e dali que a proxima parte.
func _ver_os_pes() -> void:
	_vistos[0] = _pe_cru(0)
	_vistos[1] = _pe_cru(1)
	_largo_visto = _larga()


func _achatado() -> float:
	return _achata * (0.95 if _passagem == 1 else 1.0)


func _larga() -> float:
	return 1.0 / sqrt(_achatado())


func _mais_baixo() -> int:
	return 0 if _c.pes[_k * 2].y <= _c.pes[_k * 2 + 1].y else 1


func _cravar(qual: int) -> void:
	_pe = qual
	if qual >= 0:
		var p: Vector3 = _vistos[qual] if qual < 2 else (_vistos[0] + _vistos[1]) * 0.5
		_cravo = _lugar + (Vector2(p.x, p.z) * _largo_visto * tamanho).rotated(-giro)


## O pe no mundo, como esta desenhado, para os testes.
func pe_no_mundo(qual: int) -> Vector3:
	return transform * _esqueleto.get_bone_global_pose(_molde.indice.pe_E if qual == 0 else _molde.indice.pe_D).origin


func _posicionar() -> void:
	if _pe >= 0:
		var p := _pe_em(_pe)
		_lugar = _cravo - Vector2(p.x, p.z).rotated(-giro)
	position = Vector3(_lugar.x, chao + _salto, _lugar.y)
	basis = Basis(Vector3.UP, giro) if inclina == 0.0 else Basis(Vector3.UP, giro) * Basis(Vector3.RIGHT, inclina)
	if tamanho != 1.0:
		basis = basis.scaled_local(Vector3.ONE * tamanho)
	if embalo != Transform3D.IDENTITY:
		transform = embalo * transform


# ------------------------------------------------------------------ vestir a pose
func _vestir_pose() -> void:
	var m := _molde
	var ossos: int = m.n
	var o := _k * ossos
	var meio := (_passagem == 1 or _passagem == 3) and not _de.is_empty()
	var p: PackedVector3Array = _c.p
	var r: Array[Quaternion] = _c.r
	var e: PackedVector3Array = _c.e
	for i in range(1, ossos):
		if meio:
			_esqueleto.set_bone_pose_position(i, p[o + i].lerp(_de[0][i], 0.5))
			_esqueleto.set_bone_pose_rotation(i, r[o + i].slerp(_de[1][i], 0.5))
			_esqueleto.set_bone_pose_scale(i, e[o + i].lerp(_de[2][i], 0.5))
		else:
			_esqueleto.set_bone_pose_position(i, p[o + i])
			_esqueleto.set_bone_pose_rotation(i, r[o + i])
			_esqueleto.set_bone_pose_scale(i, e[o + i])
	var ix: Dictionary = m.indice
	var olhos: int = _c.olhos[_k]
	var boca: int = _c.boca[_k]
	if _cima != &"" or carrega:
		var c := clipe(m, id, _cima if _cima != &"" else &"carrega")
		var oc: int = (_kc if _cima != &"" else 0) * ossos
		# o tronco desce ao sentar: os bracos descem junto
		var desce := Vector3(0, p[o + int(ix.tronco)].y - (c.p as PackedVector3Array)[oc + int(ix.tronco)].y, 0)
		for i: int in m.cima:
			var q: Vector3 = c.p[oc + i] + (desce if m.pais[i] == ix.corpo else Vector3.ZERO)
			if meio:
				_esqueleto.set_bone_pose_position(i, q.lerp(_de[0][i], 0.5))
				_esqueleto.set_bone_pose_rotation(i, (c.r[oc + i] as Quaternion).slerp(_de[1][i], 0.5))
				_esqueleto.set_bone_pose_scale(i, (c.e[oc + i] as Vector3).lerp(_de[2][i], 0.5))
			else:
				_esqueleto.set_bone_pose_position(i, q)
				_esqueleto.set_bone_pose_rotation(i, c.r[oc + i])
				_esqueleto.set_bone_pose_scale(i, c.e[oc + i])
		if _cima != &"":
			olhos = c.olhos[_kc]
			boca = c.boca[_kc]
	_virar_a_cabeca(ix)
	if cabeca != 1.0:
		_esqueleto.set_bone_pose_scale(ix.cabeca, _esqueleto.get_bone_pose_scale(ix.cabeca) * cabeca)
	var a := _achatado()
	if a != 1.0:
		var l := 1.0 / sqrt(a)
		_esqueleto.set_bone_pose_scale(ix.corpo, _esqueleto.get_bone_pose_scale(ix.corpo) * Vector3(l, a, l))
	if _solto >= 0 or (_passagem == 1 and _pe >= 0):
		for pe in 2:
			if _solto == pe or _solto == 2 or (_solto < 0 and _pe != pe and _pe != 2):
				for x: Array in ([["pe_E", 0.05], ["perna_E", 0.025]] if pe == 0 else [["pe_D", 0.05], ["perna_D", 0.025]]):
					_esqueleto.set_bone_pose_position(ix[x[0]], _esqueleto.get_bone_pose_position(ix[x[0]]) + Vector3(0, x[1], 0))
	_pisca -= 1
	if _pisca < 0:
		_pisca = 26 + absi(hash([id, Compasso.n])) % 44
	if fala:
		_k_da_fala += 1
		boca = 1 if _k_da_fala % 4 < 2 else 0
	_cara(1 if dorme or _pisca < 2 else olhos, 0 if dorme else boca)
	_mostrar_oficio(_nome == &"trabalhar" and _passagem != 1 and not no_lugar)
	if segurando():
		_levar_item(ix)


## A cabeca procura quem interessa, no maximo um tantinho por pose; o tronco ajuda um pouco.
func _virar_a_cabeca(ix: Dictionary) -> void:
	var quer := Vector2.ZERO
	if _alvo != Vector2.INF and not dorme:
		var d := _alvo - _lugar
		if d.length() > 0.2:
			var lado := angle_difference(giro, atan2(d.x, d.y))
			if absf(lado) < 2.3:                # atras dele, nem tenta
				quer = Vector2(clampf(lado, -0.95, 0.95), clampf(atan2(altura() * 0.75 + chao - _alto_do_alvo, d.length()), -0.35, 0.3))
	if dorme:
		quer.y = 0.34
	_olhar += (quer - _olhar).clamp(Vector2(-0.34, -0.2), Vector2(0.34, 0.2))
	var y := _olhar.x
	var x := _olhar.y - inclina * 0.75
	if _balanca != &"":
		var onda: float = [0.0, 1.0, 1.0, -1.0, -1.0, 1.0, 1.0, -1.0, 0.0][_kb]
		if _balanca == &"nao":
			y += onda * 0.32
		else:
			x += absf(onda) * (0.26 if _kb % 4 < 2 else -0.05)
		_kb += 1
		if _kb > 8:
			_balanca = &""
	if absf(y) + absf(x) < 0.01:
		return
	_esqueleto.set_bone_pose_rotation(ix.tronco, Quaternion(Vector3.UP, y * 0.25) * _esqueleto.get_bone_pose_rotation(ix.tronco))
	_esqueleto.set_bone_pose_rotation(ix.cabeca, Quaternion(Vector3.UP, y * 0.75) * Quaternion(Vector3.RIGHT, x) * _esqueleto.get_bone_pose_rotation(ix.cabeca))


func _cara(olhos: int, boca: int) -> void:
	if olhos != _olhos:
		_olhos = olhos
		_ligar("Olhos_abertos", olhos == 0)
		_ligar("Olhos_fechados", olhos == 1)
	if boca != _boca:
		_boca = boca
		_ligar("Boca_sorriso", boca == 0)
		_ligar("Boca_aberta", boca == 1)


func _mostrar_oficio(sim: bool) -> void:
	if int(sim) != _oficio:
		_oficio = int(sim)
		_ligar("Oficio", sim)


func _ligar(parte: String, sim: bool) -> void:
	for i: int in _molde.grupos.get(parte, []):
		_esqueleto.set_bone_pose_scale(i, Vector3.ONE if sim else Vector3.ZERO)


func _levar_item(ix: Dictionary) -> void:
	var c := Transform3D(Basis(_esqueleto.get_bone_pose_rotation(ix.corpo)).scaled_local(_esqueleto.get_bone_pose_scale(ix.corpo)), _esqueleto.get_bone_pose_position(ix.corpo))
	if _na_mao in GOLPES:
		_cabo = _onde_o_cabo(ix)
		if _passagem == 1:
			_cabo = _item_de.interpolate_with(_cabo, 0.5)
		_item.transform = Transform3D(c.basis.orthonormalized(), c * _cabo.origin) * Transform3D(_cabo.basis, Vector3.ZERO) * VizinhoGolpe.encaixe(_na_mao)
	elif _na_mao != &"maos":
		var p := c * _esqueleto.get_bone_pose_position(ix.mao_D)
		if _na_mao == &"mala":
			_item.transform = Transform3D(Basis(Vector3.UP, PI / 2), p - Vector3(0, minf(0.37, p.y), 0))
		else:
			var tomba := 0.9
			if _cima == &"martelo":
				tomba = clipe(_molde, id, _cima).item[_kc]
			_item.transform = Transform3D(Basis(Vector3.RIGHT, tomba).scaled(Vector3.ONE * 1.35), p + Vector3(0, 0.02, 0.05))
	else:
		var m := (_esqueleto.get_bone_pose_position(ix.mao_E) + _esqueleto.get_bone_pose_position(ix.mao_D)) * 0.5
		var p := c * m
		var a: Array = ficha.abraco
		_chegou = maxf(_chegou, clampf((p.z - 0.08) / 0.1, 0.001, 1.0))     # so aparece quando as maos ja vieram para a frente, e nao some mais
		_item.transform = Transform3D(Basis.from_scale(Vector3.ONE * _chegou), Vector3(p.x, maxf(p.y, a[1] + 0.02), maxf(p.z + 0.1, a[2])))


## Batendo, a ferramenta esta onde o golpe manda; fora disso, no ombro, com a mao direita no cabo.
func _onde_o_cabo(ix: Dictionary) -> Transform3D:
	if _nome in GOLPES:
		return _c.item[_k]
	return Transform3D(Basis(Vector3.UP, 0.22) * Basis(Vector3.RIGHT, -2.35), _esqueleto.get_bone_pose_position(ix.mao_D) + Vector3(0.02, -0.06, 0.09))


## Nesta pose a ferramenta encostou no que ele esta fazendo?
func bateu() -> bool:
	if _passagem > 0 or _segura:
		return false
	return _k == VizinhoGolpe.BATE if _nome in GOLPES else (id == "joao" and _nome == &"trabalhar" and _k in TIJOLOS)


## Onde o balao encosta: em cima da cabeca, no mundo.
func topo() -> Vector3:
	var c: int = _molde.indice.cabeca
	return transform * (_esqueleto.get_bone_global_pose(c).origin + Vector3(0, (float(ficha.altura) - _esqueleto.get_bone_global_rest(c).origin.y) * cabeca + 0.06, 0))


## Debrucado numa janela: a cabeca neste ponto, do lado de fora, e o resto la dentro.
func debrucar(cabeca: Vector3, para: float) -> void:
	const TOMBO := 0.62
	var h := altura() * 0.7
	var f := Vector2(sin(para), cos(para))
	levar(Vector2(cabeca.x, cabeca.z) - f * h * sin(TOMBO), para, cabeca.y - h * cos(TOMBO))
	inclina = TOMBO
	_posicionar()
