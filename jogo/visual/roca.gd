class_name Roca
extends Node3D
## Desenha os canteiros e as plantas. Um lote por peca: 36 canteiros custam o mesmo numero de desenhos que 1.
## Le o mundo e escuta os avisos. Quem muda da um pulinho, em passos de stop motion.
##
## chegou(lugar)      onde a pessoa esta. A planta pronta perto dela balanca de leve e brilha: da vontade de colher
## Colher estica a planta e solta, com estrelinhas.

const ALTURA_DA_GOTA := [0.32, 0.62, 0.7, 0.8]  ## por idade: logo acima da planta, para nao parecer do canteiro de tras
const CHAO := 0.1                               ## a planta nasce no meio da terra fofa
const PULO := [0.35, 0.8, 1.18, 0.94, 1.04, 1.0] ## tamanho em cada pose depois de mudar
const PUXA := [1.18, 1.42, 1.62, 0.55]          ## a planta colhida: estica, estica, solta
const PERTO := 2.3                              ## metros em que a planta pronta percebe a pessoa
const BALANCA := [0.0, 0.10, 0.16, 0.08, -0.05, -0.12, -0.08, 0.03] ## quanto inclina em cada pose

var mundo: Mundo
var cenario: Cenario
var _lotes: Dictionary[String, MultiMesh] = {}
var _colhidas := Lotes.new()                    ## a planta que esta sendo puxada: ja saiu da terra, mas ainda se ve
var _pulando: Dictionary[Vector2i, int] = {}    ## quadrado -> pose do pulo
var _abertos: Dictionary[Vector2i, bool] = {}   ## canteiros ja desenhados: so a terra recem-aberta pula, a colhida nao
var _novos: Dictionary[Vector2i, bool] = {}
var _sujo := true
var _balanco := 0                               ## a gota da sede sobe e desce
var _pessoa := Vector2.INF
var _animadas: Dictionary[Vector2i, bool] = {}  ## prontas e perto da pessoa
var _prontas: Dictionary[Vector2i, Array] = {}  ## quadrado -> [peca, giro, tamanho] do que da para colher
var _puxando: Dictionary[Vector2i, Array] = {}  ## quadrado -> [peca, giro, tamanho, pose] do que acabou de ser colhido
var _n := 0


func montar(de: Mundo, no: Cenario) -> void:
	mundo = de
	cenario = no
	var nomes: Array[String] = ["Terra", "Terra_molhada", "Gota", "Planta_comida"]
	for c in mundo.ajustes.cultivos:
		for p in c.pecas:
			if p not in nomes:
				nomes.append(p)
	var cabem := mundo.ajustes.maximo           # com todas as terras vivas
	for id in mundo.terras.todas():
		cabem += int(mundo.terras.dados(id).get("canteiros", 0))
	for n in nomes:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = Acervo.malha(n)
		mm.instance_count = cabem
		mm.visible_instance_count = 0           # a caixa a Godot mesma mede: roca fora da tela nem e desenhada
		var inst := MultiMeshInstance3D.new()
		inst.name = n
		inst.multimesh = mm
		inst.material_override = Materiais.fresca()
		if n.begins_with("Terra") or n == "Gota":
			inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		else:
			Lotes.sombrear(inst)
		add_child(inst)
		_lotes[n] = mm
		_colhidas.malhas[n] = mm.mesh
	_colhidas.name = "Colhidas"
	_colhidas.vivo = 1.0
	add_child(_colhidas)
	Compasso.bateu.connect(_bateu)
	ligar(mundo)


## Passa a mostrar esta fazenda. O replay mostra a da noite do ataque e depois devolve a de verdade.
func ligar(de: Mundo) -> void:
	if mundo.mudou_canteiro.is_connected(_mudou):
		mundo.mudou_canteiro.disconnect(_mudou)
		mundo.virou_dia.disconnect(_virou)
	mundo = de
	mundo.mudou_canteiro.connect(_mudou)
	mundo.virou_dia.connect(_virou)
	refazer()


func _virou(_r: Dictionary) -> void:
	_sujo = true


## Chamar depois de carregar uma partida.
func refazer() -> void:
	_pulando.clear()
	_novos.clear()
	_abertos.clear()
	_animadas.clear()
	_prontas.clear()
	_puxando.clear()
	for q in mundo.cultivos.canteiros:
		_abertos[q] = true
		cenario.limpar_mato(q)
	_desenhar()


## Chamar a cada quadro, com o lugar da pessoa. So trabalha quando ela mudou de vizinhanca.
func chegou(lugar: Vector2) -> void:
	if lugar.distance_squared_to(_pessoa) < 0.04:
		return
	_pessoa = lugar
	_ver_perto()


func _ver_perto() -> void:
	for q: Vector2i in _animadas.keys():
		if not _prontas.has(q) or Grade.centro(q).distance_to(_pessoa) > PERTO + 0.3:
			_animadas.erase(q)
			_sujo = true
	for q in _prontas:
		if not _animadas.has(q) and Grade.centro(q).distance_to(_pessoa) <= PERTO:
			_animadas[q] = true


func _mudou(q: Vector2i) -> void:
	if _prontas.has(q) and not mundo.cultivos.pronto(q) and not mundo.restos.has(q):
		_puxando[q] = _prontas[q] + [0]         # colheu agora
		_prontas.erase(q)
		_animadas.erase(q)
		if cenario.efeitos:
			var c := Grade.centro(q)
			cenario.efeitos.brilhar(Vector3(c.x, 0.7, c.y), 5)
	_pulando[q] = 0
	_sujo = true
	if not mundo.cultivos.tem(q):
		_abertos.erase(q)
	elif not _abertos.has(q):
		_abertos[q] = true
		_novos[q] = true
		cenario.limpar_mato(q)


func _bateu(n: int) -> void:
	_n = n
	for q: Vector2i in _puxando.keys():
		_puxando[q][3] += 1
		if _puxando[q][3] >= PUXA.size():
			_puxando.erase(q)
		_sujo = true
	if not _animadas.is_empty():
		_sujo = true
		if n % 19 == 0 and cenario.efeitos:
			var c := Grade.centro(_animadas.keys().pick_random())
			cenario.efeitos.brilhar(Vector3(c.x + randf_range(-0.2, 0.2), 0.75, c.y + 0.15), 1)
	if n % 5 == 0:
		_balanco = n / 5 % 2
		_sujo = true
	for q: Vector2i in _pulando.keys():
		_pulando[q] += 1
		if _pulando[q] >= PULO.size():
			_pulando.erase(q)
			_novos.erase(q)
		_sujo = true
	if _sujo:
		_desenhar()


func _process(_delta: float) -> void:
	# a primeira pose do pulo aparece no mesmo quadro do toque
	if _sujo:
		_desenhar()


func _desenhar() -> void:
	_sujo = false
	_prontas.clear()
	var usados: Dictionary[String, int] = {}
	for q in mundo.cultivos.canteiros:
		var c := mundo.cultivos.canteiros[q]
		var onde := Grade.centro(q)
		# cada um um pouquinho torto, sempre do mesmo jeito
		var acaso := hash(q)
		var torto := (acaso % 100) / 100.0 - 0.5
		var pulo: float = PULO[_pulando[q]] if _pulando.has(q) else 1.0
		var chao := cenario.piso_do_quadrado(q)
		_por("Terra_molhada" if c.molhado else "Terra", usados, onde, torto * 0.12 + (acaso / 100 % 2) * PI, pulo if _novos.has(q) else 1.0, chao)
		if mundo.restos.has(q):
			_por("Planta_comida", usados, onde, torto * 2.6, pulo, chao)
		elif c.cultivo != "":
			var cv := mundo.ajustes.cultivo(c.cultivo)
			var i := mini(c.idade, cv.pecas.size() - 1)
			if mundo.cultivos.com_sede(q):
				_por("Gota", usados, onde, 0.6, 1.0, chao + ALTURA_DA_GOTA[i] + 0.06 * _balanco)
			var tamanho: float = cv.escalas[i] * (0.95 + 0.1 * absf(torto))
			var inclina := 0.0
			if mundo.cultivos.pronto(q):
				_prontas[q] = [cv.pecas[i], torto * 2.6, tamanho]
				if _animadas.has(q):            # cada uma no seu tempo: nao e um exercito
					inclina = balanco(q, _n)
					pulo *= 1.0 + absf(inclina) * 0.35
			_por(cv.pecas[i], usados, onde, torto * 2.6, pulo * tamanho, chao + CHAO, inclina)
	_colhidas.comecar()
	for q in _puxando:
		var x := _puxando[q]
		_colhidas.por(x[0], _torta(Grade.centro(q), x[1], x[2], cenario.piso_do_quadrado(q) + CHAO + 0.12 * x[3], 0.0, PUXA[x[3]]))
	_colhidas.terminar()
	_ver_perto()
	for n in _lotes:
		_lotes[n].visible_instance_count = usados.get(n, 0)


func _por(peca: String, usados: Dictionary[String, int], onde: Vector2, giro: float, tamanho: float, altura := 0.0, inclina := 0.0) -> void:
	var k: int = usados.get(peca, 0)
	if k >= _lotes[peca].instance_count:
		return
	_lotes[peca].set_instance_transform(k, _torta(onde, giro, tamanho, altura, inclina, 1.0))
	usados[peca] = k + 1


## Quanto a planta pronta deste quadrado se inclina nesta batida.
static func balanco(q: Vector2i, n: int) -> float:
	var k: int = (n / 2 + hash(q)) % 23
	return BALANCA[k] if k < BALANCA.size() else 0.0


## Esticar afina: a massa e sempre a mesma.
static func _torta(onde: Vector2, giro: float, tamanho: float, altura: float, inclina: float, estica: float) -> Transform3D:
	var largo := tamanho / sqrt(estica)
	return Transform3D(Basis(Vector3.BACK, inclina) * Basis(Vector3.UP, giro).scaled(Vector3(largo, tamanho * estica, largo)), Vector3(onde.x, altura, onde.y))
