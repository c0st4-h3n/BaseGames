class_name Oficina
extends Node3D
## Desenha tudo que foi construido e o que anda na esteira. Le o mundo; nao muda nada.
##
## montar(mundo, cenario, efeitos), ligar(mundo), refazer()   como sempre
## partes(o, mundo)    as pecas de uma obra. Sem mundo e para a previa: vem junto a parte que mexe, parada
## cor_de(o)           a cor da peca: a que a pessoa escolheu (`obra.cor`), ou a de fabrica (casas.json e enfeites.json)
## mudaram_luzes       [lugar, alcance] de tudo que ilumina. Sao mais que 8: o Ambiente acende as mais perto da camera
## em_casa(q)          tem gente nesta casa agora? A janela acende e a chamine solta fumaca. Quem sabe e `quem_esta`, se alguem der
##                     (VilaViva.em_casa, que ve o vizinho entrar pela porta); sem ele, vale a rotina de `mundo.vila.onde`
##
## quem_trabalha       func(q) -> bool: tem alguem da familia no posto, neste lugar de trabalho? (VilaViva.trabalha_em) Sem ele, vale a rotina
##
## O que esta parado vai em lotes por pedaco do mapa e so e refeito quando alguem constroi. O que se mexe e refeito a cada pose,
## mas so o que a camera ve. Granja, leiteria e fiacao ficam com `TrabalhoVivo`; mesa, banca, festa e portao com `Praca`.

const PULO := [0.35, 0.8, 1.15, 0.94, 1.04, 1.0]
const GIRO_PAS := 0.34                          ## quanto as pas do moinho andam em cada pose
const PEDACO := 6.0                             ## metros
const CERCAS := {cerca = "Cerca", cerquinha_branca = "Cerquinha_branca", cerca_viva = "Cerca_viva"} ## ligam sozinhas nas vizinhas, e a pessoa pula
const DE_FRENTE := ["producao", "vila", "defesa"] ## tipos feitos para serem vistos de frente: nao giram
const OBRA := 30                                ## poses de andaime antes de a casa aparecer
const CRESCE := 9                               ## o Joao acabou: poses de poeira no andaime antes de o quarto novo pular para fora
const NOVO := [0.12, 0.55, 1.22, 0.86, 1.08, 0.97, 1.0] ## a altura do quarto novo, pose a pose
const CASA_SACODE := [1.0, 0.95, 1.05, 0.98, 1.02, 1.0, 1.0] ## e a casa velha sentindo o tranco
const PRENSA := [0.0, 0.0, 0.25, 0.7, 1.0, 1.0, 0.92, 1.0, 1.0, 0.6, 0.2, 0.0] ## quanto a prensa desce em cada pose
const PENTE := [0.0, 0.0, 0.0, -0.08, 0.55, 1.0, 0.8, 1.0, 0.4, 0.0] ## o pente puxa, bate duas vezes e volta

signal mudaram_luzes(onde: Array)               ## [lugar, alcance] de cada forno, lampiao, janela...

var mundo: Mundo
var pontos: Dictionary                          ## arte/maquinas.json, criacao.json, trabalho.json e defesas.json: onde encaixam pas, topo e fumaca
var quem_esta := Callable()                     ## func(id do morador) -> bool
var quem_trabalha := Callable()                 ## func(q do lugar de trabalho) -> bool
var praca := Praca.new()
var trabalho := TrabalhoVivo.new()
var _cenario: Cenario
var _efeitos: Efeitos
var _paradas := Lotes.new()                     ## so refaz quando alguem constroi
var _maquinas := Lotes.new()                    ## as maquinas paradas
var _fervendo := Lotes.new()                    ## e trabalhando: a mesma peca, com a massa remexida a cada pose
var _vivas := Lotes.new()                       ## o que se mexe: pas, topo da besta, balanco
var _itens := Lotes.new()
var _pulando: Dictionary[Vector2i, int] = {}
var _saltando: Array[Array] = []                ## [obra, quanto o chao sobe] das que estao no meio do pulo
var _mira: Dictionary[Vector2i, float] = {}     ## para onde cada besta olha
var _disparo: Dictionary[Vector2i, int] = {}    ## poses que faltam com a corda frouxa
var _pas: Dictionary[Vector2i, float] = {}      ## quanto cada moinho ja rodou
var _mexem: Array[Dictionary] = []              ## as obras que tem alguma coisa para refazer a cada pose
var _casas: Array[Dictionary] = []
var _acesas: Dictionary[Vector2i, bool] = {}    ## casas com gente
var _andando: Dictionary[Vector2i, bool] = {}   ## maquinas trabalhando
var _andaimes: Dictionary[Vector2i, int] = {}   ## casa nova -> poses que faltam
var _em_obra := Grade.NADA                      ## a casa que o Joao esta aumentando
var _crescendo: Dictionary[Vector2i, int] = {}  ## casa que acabou de ganhar um quarto -> em que pose esta
var _feitas: Dictionary[Vector2i, String] = {}  ## o que ja estava aqui, para saber o que e novo
var _faltas: Dictionary[Vector2i, Array] = {}   ## maquina parada -> o que falta para ela andar
var _sujo := true
var _n := 0

static var _arte := {}                          ## as tabelas de arte ja lidas


func montar(de: Mundo, cenario: Cenario, efeitos: Efeitos) -> void:
	mundo = de
	_cenario = cenario
	_efeitos = efeitos
	cenario.efeitos = efeitos
	pontos = tabela("maquinas").merged(tabela("criacao")).merged(tabela("trabalho")).merged(tabela("defesas"))
	var m := Acervo.malhas()
	for l: Lotes in [_paradas, _maquinas, _fervendo, _vivas, _itens]:
		l.malhas = m
	for x in mundo.ajustes.construcoes:
		if x.tipo == "chao" or x.id in ["amarelinha", "laguinho"]:
			_paradas.sem_sombra[x.peca] = true
	for peca in m:                              # do que mexe, so o que e grande faz sombra que se nota
		if not (peca.begins_with("Moinho") or peca.begins_with("Catavento") or peca.begins_with("Besta") or peca in ["Balanco_assento", "Cadeira_balanco", "Rede_pano", "Isca"]):
			_vivas.sem_sombra[peca] = true
	_paradas.pedaco = PEDACO
	_paradas.juntar_sombra = true
	_fervendo.vivo = 1.0
	_maquinas.enxuto = 0.16
	_fervendo.enxuto = 0.16
	_itens.sombra = false
	_itens.material = Materiais.marcada()       # balao e colheita na esteira passam na frente da silhueta
	for l: Lotes in [_paradas, _maquinas, _fervendo, _vivas, _itens]:
		add_child(l)
	add_child(praca)
	praca.montar(mundo, cenario)
	Compasso.bateu.connect(_bateu)
	ligar(mundo)


## Passa a mostrar esta fazenda: a de verdade ou a do replay.
func ligar(de: Mundo) -> void:
	if mundo.mudou_obra.is_connected(_mudou):
		mundo.mudou_obra.disconnect(_mudou)
		mundo.fato.disconnect(_fato)
	mundo = de
	mundo.mudou_obra.connect(_mudou)
	mundo.fato.connect(_fato)
	_mira.clear()
	_disparo.clear()
	praca.ligar(mundo)
	trabalho.esquecer()
	refazer()


func refazer() -> void:
	_pulando.clear()
	_andaimes.clear()
	_crescendo.clear()
	_feitas.clear()
	for q in mundo.obras.feitas:
		_feitas[q] = mundo.obras.feitas[q].id
		for s in Obras.quadrados(q, mundo.obras.feitas[q].lado):
			_cenario.limpar_mato(s)
	_barrar_tudo()
	_ver_casas()
	_desenhar_paradas()
	praca.refazer()


func ponto(peca: String, qual: String) -> Vector3:
	return vetor((pontos.get(peca, {}) as Dictionary).get(qual))


static func vetor(l: Variant, padrao := Vector3.ZERO) -> Vector3:
	return Vector3(l[0], l[1], l[2]) if l is Array else padrao


## Uma das tabelas que a arte escreve junto com as malhas.
static func tabela(nome: String) -> Dictionary:
	if not _arte.has(nome):
		_arte[nome] = JSON.parse_string(FileAccess.get_file_as_string("res://arte/%s.json" % nome))
	return _arte[nome]


func mirar(q: Vector2i, para: Vector2) -> void:
	var d := para - Obras.meio(mundo.obras.em(q))
	_mira[q] = atan2(d.x, d.y)


func disparar(q: Vector2i) -> void:
	_disparo[q] = 4


func em_casa(q: Vector2i) -> bool:
	return _acesas.has(q)


func _mudou(q: Vector2i) -> void:
	_sujo = true
	if mundo.obras.feitas.has(q):
		var o := mundo.obras.feitas[q]
		_pulando[q] = 0
		if _feitas.get(q, "") != o.id and _e_casa(o.id):
			_andaimes[q] = OBRA
		_feitas[q] = o.id
		for s in Obras.quadrados(q, o.lado):
			_cenario.limpar_mato(s)
	else:
		_feitas.erase(q)
		_andaimes.erase(q)
		_crescendo.erase(q)
		_pas.erase(q)
		_faltas.erase(q)
	_barrar_tudo()
	_ver_casas()
	praca.refazer()


## O Joao acabou de aumentar a casa: poeira, e o quarto novo pula para fora.
func _fato(nome: StringName, d: Dictionary) -> void:
	if nome != &"cresceu":
		return
	var q := mundo.vila.casa_de(d.morador)
	if q != Grade.NADA:
		_crescendo[q] = 0
		_sujo = true


static func _e_casa(id: String) -> bool:
	return id.begins_with("casa_") and tabela("casas").casas.has(id.trim_prefix("casa_"))


# ---------------------------------------------------------------- por onde se anda

## Maquina e enfeite barram o caminho. Esteira, caminho e cerca nao: passa por cima, para ninguem se prender.
func _barrar_tudo() -> void:
	_cenario.desbarrar_obras()
	_cenario.escondido.limpar()
	for q in mundo.obras.feitas:
		var o := mundo.obras.feitas[q]
		if o.id in ["esteira", "amarelinha"] or CERCAS.has(o.id) or Obras.fixa(o) or _tipo(o.id) == "chao":
			continue
		_cenario.barrar("obra", Obras.meio(o), Vector2(o.lado) * 0.5 - Vector2(0.14, 0.14), 0.0, q)
		for x: Array in partes(o, mundo if _e_casa(o.id) else null):
			if _paradas.malhas.has(x[0]):
				_cenario.escondido.por(x[0], _paradas.malhas[x[0]], _por(o, x[1]))


func _tipo(id: String) -> String:
	var c := mundo.ajustes.construcao(id)
	return c.tipo if c else ""


## Quanto o chao sobe num ponto: anda por cima da esteira e pula a cerca.
func altura_em(p: Vector2) -> float:
	var o := mundo.obras.em(Grade.quadrado(p))
	if o.is_empty():
		return 0.0
	if o.id == "esteira":
		return _tampo()
	if CERCAS.has(o.id) and not o.get("caida", false):
		var d := (p - Obras.meio(o)).abs()
		var deitada: bool = mundo.obras.id_em(o.q + Vector2i.LEFT) == o.id or mundo.obras.id_em(o.q + Vector2i.RIGHT) == o.id
		var em_pe: bool = mundo.obras.id_em(o.q + Vector2i.UP) == o.id or mundo.obras.id_em(o.q + Vector2i.DOWN) == o.id
		var ate := d.x if em_pe and not deitada else (minf(d.x, d.y) if em_pe else d.y)
		return 0.75 * (1.0 - smoothstep(0.1, 0.5, ate))
	return 0.0


## A altura do pano da esteira.
func _tampo() -> float:
	return (pontos.get("esteira", {}) as Dictionary).get("altura", 0.2)


# ---------------------------------------------------------------- cada pose

func _process(_delta: float) -> void:
	if _sujo:                                   # no mesmo quadro do toque: quem comeca a pular sai de um lote e entra no outro
		_desenhar_paradas()
		_desenhar_vivas(a_vista(self))


func _bateu(n: int) -> void:
	_n = n
	for t: String in ["reta", "esq", "dir"]:
		_paradas.trocar("Esteira_%s_0" % t, "Esteira_%s_%d" % [t, n / 2 % 3])
	for q: Vector2i in _pulando.keys():
		_pulando[q] += 1
		if _pulando[q] >= PULO.size():
			_pulando.erase(q)
			_sujo = true                        # assentou: volta para o lote dos parados
	for q: Vector2i in _andaimes.keys():
		_levantar(q)
	for q: Vector2i in _crescendo.keys():
		_crescer(q)
	for q: Vector2i in _disparo.keys():
		_disparo[q] -= 1
		if _disparo[q] <= 0:
			_disparo.erase(q)
	if n % 6 == 0:
		_ver_casas()
	for o in _mexem:                            # comecou ou parou de trabalhar: troca de lote
		if _andando.get(o.q, false) != _trabalha(o):
			_sujo = true
	if _sujo:
		_desenhar_paradas()
	_paradas.assentar()
	var olho := a_vista(self)
	_desenhar_vivas(olho)
	_fumaca(olho)


## O barulho da granja, da leiteria e da fiacao, para quem ouve daqui. So uma chamada manda neles: com duas o som cortava duas vezes por segundo.
func escutar(onde: Vector2) -> void:
	trabalho.escutar(_mexem, _andando, onde)


## A casa nova passa uns instantes no andaime, com serragem voando, e entao aparece.
func _levantar(q: Vector2i) -> void:
	_andaimes[q] -= 1
	var c := Obras.meio(mundo.obras.feitas[q])
	if _andaimes[q] % 5 == 2:
		var a := _andaimes[q] * 1.9
		_efeitos.soltar("Lasca", Vector3(c.x + cos(a) * 0.9, 1.0 + 0.5 * sin(a * 0.7), c.y + 0.6 + sin(a) * 0.4), 3, 0.8)
	if _andaimes[q] <= 0:
		_andaimes.erase(q)
		_pulando[q] = 0
		_efeitos.soltar("Fumaca", Vector3(c.x, 0.4, c.y + 1.0), 6, 1.2)
		_efeitos.confete(Vector3(c.x, 2.2, c.y), 14)
		_sujo = true


func _crescer(q: Vector2i) -> void:
	_crescendo[q] += 1
	var k := _crescendo[q]
	var c := Obras.meio(mundo.obras.feitas[q])
	var lado: float = [1.15, -1.2, 0.8][clampi(mundo.vila.familia(_dono(mundo.obras.feitas[q])) - 2, 0, 2)]
	if k < CRESCE:
		if k % 2 == 1:
			_efeitos.soltar("Fumaca", Vector3(c.x + lado * (0.5 + 0.12 * k), 0.35 + 0.1 * k, c.y + 1.0 - 0.1 * k), 3, 0.9)
			_efeitos.soltar("Lasca", Vector3(c.x + lado * 0.7, 1.1, c.y + 0.9), 3, 1.1)
	elif k == CRESCE:
		Som.tocar("casa_cresce", -2.0)
		_efeitos.soltar("Fumaca", Vector3(c.x + lado, 0.5, c.y + 0.9), 8, 1.5)
		_efeitos.confete(Vector3(c.x + lado * 0.6, 2.3, c.y + 0.3), 22)
	elif k >= CRESCE + NOVO.size():
		_crescendo.erase(q)
		_barrar_tudo()
	_sujo = true


static func _dono(o: Dictionary) -> String:
	return (o.id as String).trim_prefix("casa_")


## O pedaco de chao que a camera ve, com folga para sombra e para o que e alto e fica logo abaixo da tela.
static func a_vista(no: Node3D) -> Rect2:
	var vp := no.get_viewport() if no.is_inside_tree() else null
	var cam := vp.get_camera_3d() if vp else null
	if cam == null or cam.global_basis.z.y < 0.1:
		return Rect2(-60, -60, 120, 120)
	var s := vp.get_visible_rect().size
	var r := Rect2()
	for k in 4:
		var canto := Vector2(s.x * (k % 2), s.y * (k / 2))
		var de := cam.project_ray_origin(canto)
		var d := cam.project_ray_normal(canto)
		if d.y > -0.05:
			return Rect2(-60, -60, 120, 120)
		var p := de + d * (-de.y / d.y)
		r = Rect2(p.x, p.z, 0, 0) if k == 0 else r.expand(Vector2(p.x, p.z))
	return r.grow_individual(2.0, 1.5, 2.0, 4.0)


# ---------------------------------------------------------------- o que esta parado

func _desenhar_paradas() -> void:
	_sujo = false
	var luz := praca.luzes()
	_paradas.comecar()
	_maquinas.comecar()
	_fervendo.comecar()
	_mexem.clear()
	_casas.clear()
	_andando.clear()
	_saltando.clear()
	var esperam: Dictionary[Vector2i, Array] = {}
	for q in mundo.obras.feitas:
		var o := mundo.obras.feitas[q]
		if Obras.fixa(o):
			continue
		var cor := cor_de(o)
		if _e_casa(o.id):
			_casas.append(o)
			if not _acesas.has(q):
				cor.a = 2.0                     # ninguem em casa: janela apagada
			if _andaimes.has(q):
				_paradas.por("Casa_andaime", _por(o, Transform3D.IDENTITY), cor)
				continue
			if _em_obra == q or _crescendo.get(q, CRESCE) < CRESCE:
				_paradas.por("Casa_andaime", _por(o, Transform3D.IDENTITY), cor)
			if _crescendo.get(q, 0) >= CRESCE:
				_saltando.append([o, Transform3D.IDENTITY])
				continue
		var trabalha := _trabalha(o)
		_andando[q] = trabalha
		var sobe := Transform3D(Basis.IDENTITY, Vector3(0, _cenario.piso_do_quadrado(q), 0)) if _tipo(o.id) == "chao" else Transform3D.IDENTITY
		if _pulando.has(q):                     # enquanto pula vai com o que se mexe: a vila inteira nao e dita de novo a cada pose
			_saltando.append([o, sobe])
			_registrar(o, luz)
			continue
		var onde := _fervendo if trabalha else (_maquinas if mundo.producao.e_maquina(o) else _paradas)
		var pecas := partes(o, mundo)
		if _crescendo.has(q):                   # ainda atras da poeira
			pecas.pop_back()
		for x: Array in pecas:
			onde.por(x[0], _por(o, sobe * x[1]), cor)
		if TrabalhoVivo.e(o) and TrabalhoVivo.espera(o, mundo) != "":
			var placa := _por(o, TrabalhoVivo.placa(o))
			_paradas.por("Placa_madeira", placa)
			esperam[q] = [TrabalhoVivo.espera(o, mundo), placa]
		_registrar(o, luz)
	_paradas.terminar()
	_maquinas.terminar()
	_fervendo.terminar()
	trabalho.retratar(self, esperam)
	mudaram_luzes.emit(luz)


func _registrar(o: Dictionary, luz: Array) -> void:
	_juntar_luz(o, luz)
	if o.id in ["besta", "irrigador", "catavento", "esteira", "isca", "esguicho"] or mundo.producao.e_maquina(o) or tabela("enfeites").get(Acervo.peca_de(o.id), {}).has("mexe"):
		_mexem.append(o)


## Maquina com a receita andando, ou lugar de trabalho com gente dentro.
func _trabalha(o: Dictionary) -> bool:
	if o.get("rachada", false):
		return false
	if TrabalhoVivo.e(o):
		if quem_trabalha.is_valid():
			return quem_trabalha.call(o.q)
		var dono := TrabalhoVivo.de_quem(o, mundo)
		var faz := mundo.vila.onde(dono) if dono != "" else {}
		return faz.get("lugar", &"") == &"oficio" and faz.fazendo == &"trabalhar"
	return o.receita >= 0 and mundo.producao.e_maquina(o)


func _por(o: Dictionary, t: Transform3D, pulo := 1.0) -> Transform3D:
	var c := Obras.meio(o)
	if o.get("caida", false) and o.id not in ["cerca", "isca"]: # enfeite tombado de lado; estes dois tem a peca quebrada
		t = Transform3D(Basis(Vector3(0.4, 0, 1).normalized(), 1.4), Vector3(0.3, 0.16, 0)) * t
	return Transform3D(Basis.from_scale(Vector3(1.0, pulo, 1.0)), Vector3(c.x, 0, c.y)) * t


static func _girada(o: Dictionary) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, -int(o.get("giro", 0)) * PI / 2), Vector3.ZERO)


## As pecas paradas de uma obra: [malha, lugar]. Serve tambem para a previa ao construir: sem `no_mundo`, o que mexe vem junto.
static func partes(o: Dictionary, no_mundo: Mundo = null) -> Array:
	var rachada: bool = o.get("rachada", false)
	var giro := _girada(o)
	match o.id:
		"irrigador": return [["Irrigador", Transform3D.IDENTITY]]
		"besta": return [["Besta_base", Transform3D.IDENTITY]]
		"isca":                                 # a inteira balanca, e vai com o que se mexe
			if o.get("caida", false):
				return [["Isca_comida", Transform3D.IDENTITY]]
			return [] if no_mundo else [["Isca", Transform3D.IDENTITY]]
		"esteira":
			var de: int = no_mundo.producao.vem_de(o) if no_mundo else int(o.giro)
			if de == o.giro:
				return [["Esteira_reta_0", giro]]
			var entra := Transform3D(Basis(Vector3.UP, -de * PI / 2), Vector3.ZERO)
			return [["Esteira_dir_0" if (de + 1) % 4 == int(o.giro) else "Esteira_esq_0", entra]]
		"catavento": return [["Catavento_base", giro]]
		"lampiao": return [["Lampiao_novo", giro]]
	if CERCAS.has(o.id):
		return _cerca(o, no_mundo)
	var peca := Acervo.peca_de(o.id)
	if rachada:
		for fim: String in ["_rachado", "_rachada"]:
			if Acervo.tem(peca + fim):
				peca += fim
				break
	var c := _construcao(o.id)
	if TrabalhoVivo.PARTE.has(o.id) and not no_mundo and not rachada:
		return [[peca, Transform3D.IDENTITY], [TrabalhoVivo.peca_que_gira(o), Transform3D(Basis.IDENTITY, vetor(tabela("trabalho")[peca][TrabalhoVivo.PARTE[o.id]]))]]
	if c.get("tipo", "") in DE_FRENTE:
		var r := [[peca, Transform3D.IDENTITY]]
		if no_mundo and _e_casa(o.id):          # um quarto a mais para cada parente
			for k in no_mundo.vila.familia(_dono(o)) - 1:
				r.append(["%s_mais_%d" % [peca, k + 1], Transform3D.IDENTITY])
		return r
	if c.get("tipo", "") == "chao":             # cada quadrado virado para um lado, sempre o mesmo; tabua so inverte
		var vira := absi(hash(o.get("q", Vector2i.ZERO)) / 7) % 4
		return [[peca, Transform3D(Basis(Vector3.UP, (vira if o.id != "caminho_madeira" else vira / 2 * 2) * PI / 2), Vector3.ZERO)]]
	var mexe := _o_que_mexe(peca)
	if mexe.is_empty():
		return [[peca, giro]]
	var solta := [mexe.peca, giro * Transform3D(Basis.IDENTITY, vetor(mexe.ponto))]
	if no_mundo:
		return [] if mexe.peca == peca else [[peca, giro]]
	return [solta] if mexe.peca == peca else [[peca, giro], solta]


static func _o_que_mexe(peca: String) -> Dictionary:
	return (tabela("enfeites").get(peca, {}) as Dictionary).get("mexe", {})


static var _construcoes := {}
static func _construcao(id: String) -> Dictionary:
	if _construcoes.is_empty():
		for c: Dictionary in Ajustes.tabela("construcoes"):
			_construcoes[c.id] = c
	return _construcoes.get(id, {})


## A cor da parte tingida. Alfa 0 quando a peca nao tem parte assim.
static func cor_de(o: Dictionary) -> Color:
	var qual: int = o.get("cor", -1)
	var cores: Array = Ajustes.aparencias().cores
	var fabrica := ""
	if _e_casa(o.id):
		fabrica = tabela("casas").casas[(o.id as String).trim_prefix("casa_")].parede
	else:
		fabrica = (tabela("enfeites").get(Acervo.peca_de(o.id), {}) as Dictionary).get("cor", "")
	if fabrica == "":
		return Lotes.SEM_COR
	return Color(cores[qual]) if qual >= 0 and qual < cores.size() else Color(fabrica)


static func _cerca(o: Dictionary, no_mundo: Mundo) -> Array:
	var peca: String = CERCAS[o.id]
	if o.get("caida", false) and peca == "Cerca":
		return [["Cerca_quebrada", Transform3D.IDENTITY]]
	var r := [[peca + "_poste", Transform3D.IDENTITY]]
	var liga := 0
	for d in 4:
		if no_mundo and no_mundo.obras.id_em((o.q as Vector2i) + Obras.DIRECOES[d]) == o.id:
			r.append([peca + "_braco", Transform3D(Basis(Vector3.UP, -d * PI / 2), Vector3.ZERO)])
			liga += 1
	if liga == 0:                               # sozinha: dois bracos, para parecer cerca
		for d: int in ([0, 2] if int(o.get("giro", 0)) % 2 == 0 else [1, 3]):
			r.append([peca + "_braco", Transform3D(Basis(Vector3.UP, -d * PI / 2), Vector3.ZERO)])
	return r


# ---------------------------------------------------------------- luz

func _juntar_luz(o: Dictionary, luz: Array) -> void:
	if o.get("rachada", false) or o.get("caida", false):
		return
	match o.id:
		"forno": luz.append([_por(o, Transform3D.IDENTITY) * ponto("Forno", "fogo"), 3.2])
		"tacho": luz.append([_por(o, Transform3D.IDENTITY) * ponto("Tacho", "fogo"), 2.8])
		"lampiao": luz.append([_por(o, _girada(o)) * ponto("Lampiao_novo", "luz"), 5.0])
		_:
			if _e_casa(o.id):
				if _acesas.has(o.q):
					for p: Array in tabela("casas").casas[(o.id as String).trim_prefix("casa_")].luz:
						luz.append([_por(o, Transform3D.IDENTITY) * (vetor(p) + Vector3(0, 0, 0.45)), 3.4])
				return
			var l: Variant = (tabela("enfeites").get(Acervo.peca_de(o.id), {}) as Dictionary).get("luz")
			if l is Array:
				luz.append([_por(o, _girada(o)) * vetor(l), 5.0 if o.id in ["fogueira", "poste_luz"] else 3.4])


## Quem esta em casa agora. Mudou: acende ou apaga a janela.
func _ver_casas() -> void:
	var agora: Dictionary[Vector2i, bool] = {}
	var gente := mundo.vila.presentes()
	for q in mundo.obras.feitas:
		var id: String = mundo.obras.feitas[q].id
		if not _e_casa(id) or _andaimes.has(q):
			continue
		id = id.trim_prefix("casa_")
		if id in gente and (quem_esta.call(id) if quem_esta.is_valid() else mundo.vila.onde(id).get("lugar", &"") in [&"dentro", &"casa"]):
			agora[q] = true
	if agora != _acesas:
		_acesas = agora
		_sujo = true
	var obra := Grade.NADA                      # so a que esta na vez: as outras esperam sem andaime
	if not mundo.empreitada.fila.is_empty() and mundo.empreitada.fila[0].tipo == &"casa":
		obra = mundo.vila.casa_de(mundo.empreitada.fila[0].id)
	if obra != _em_obra:
		_em_obra = obra
		_sujo = true


# ---------------------------------------------------------------- o que se mexe

func _desenhar_vivas(olho: Rect2) -> void:
	_vivas.comecar()
	_itens.comecar()
	for x: Array in _saltando:
		var o: Dictionary = x[0]
		var cor := cor_de(o)
		if _e_casa(o.id) and not _acesas.has(o.q):
			cor.a = 2.0
		var pecas := partes(o, mundo)
		if _crescendo.has(o.q):
			var k := clampi(_crescendo[o.q] - CRESCE, 0, NOVO.size() - 1)
			for i in pecas.size():
				_vivas.por(pecas[i][0], _por(o, pecas[i][1], NOVO[k] if i == pecas.size() - 1 else CASA_SACODE[k]), cor)
			continue
		for y: Array in pecas:
			_vivas.por(y[0], _por(o, x[1] * y[1], PULO[_pulando.get(o.q, PULO.size() - 1)]), cor)
	var forte: bool = mundo.economia.pecas.get("virote", 0) > 0
	for o in _mexem:
		var c := Obras.meio(o)
		if not olho.has_point(c):
			continue
		var q: Vector2i = o.q
		var pulo: float = PULO[_pulando[q]] if _pulando.has(q) else 1.0
		var anda: bool = _andando.get(q, false)
		match o.id:
			"moinho":
				_pas[q] = _pas.get(q, 0.4) + (GIRO_PAS if anda else 0.0)
				_vivas.por("Moinho_pas", _por(o, Transform3D(Basis(Vector3.BACK, _pas[q]), ponto("Moinho", "pas")), pulo))
			"forno":
				if anda:
					_fogo(o, "Forno", 0.42)
			"tacho":
				# meio pose sim, meio pose nao: quem mexe um doce grosso para de vez em quando
				_pas[q] = _pas.get(q, 0.5) + (0.42 if anda and _n % 9 < 7 else 0.0)
				_vivas.por("Tacho_colher", _por(o, Transform3D(Basis(Vector3.UP, _pas[q]), ponto("Tacho", "colher")), pulo))
				if anda:
					_fogo(o, "Tacho", 0.5)
			"queijeira":
				var desce: float = PRENSA[(_n / 2 + hash(q) % 12) % PRENSA.size()] if anda else 0.0
				_vivas.por("Queijeira_prensa", _por(o, Transform3D(Basis(Vector3.UP, desce * 1.2), ponto("Queijeira", "prensa").lerp(ponto("Queijeira", "prensa_ate"), desce)), pulo))
			"tear":
				var bate: float = PENTE[(_n + hash(q) % 10) % PENTE.size()] if anda else 0.0
				_vivas.por("Tear_pente", _por(o, Transform3D(Basis.IDENTITY, ponto("Tear", "pente").lerp(ponto("Tear", "pente_ate"), bate)), pulo))
			"granja", "leiteria", "fiacao":
				if not o.get("rachada", false):
					_vivas.por(TrabalhoVivo.peca_que_gira(o), _por(o, trabalho.encaixe(o, anda, _n), pulo))
			"irrigador":
				_vivas.por("Irrigador_cabeca", _por(o, Transform3D(Basis(Vector3.UP, _n * 0.3), ponto("Irrigador", "cabeca")), pulo))
			"catavento":
				var vento: float = 0.0 if o.get("caida", false) else _n * 0.22
				_vivas.por("Catavento_pas", _por(o, _girada(o) * Transform3D(Basis(Vector3.BACK, vento), ponto("Catavento", "pas")), pulo))
			"besta":
				var nome := "Besta_topo_%s%d" % ["pedra_" if forte else "", 1 if _disparo.has(q) else 0]
				_vivas.por(nome, _por(o, Transform3D(Basis(Vector3.UP, _mira.get(q, 0.0)), ponto("Besta", "topo")), pulo))
			"isca":                             # um repolho todo prosa: fica se mostrando
				if not o.get("caida", false):
					var k := (_n / 2 + absi(hash(q))) % 14
					_vivas.por("Isca", _por(o, Transform3D(Basis(Vector3.BACK, [0.0, 0.07, 0.11, 0.07, 0.0, -0.07, -0.11, -0.07][k] if k < 8 else 0.0), Vector3.ZERO), pulo * (1.05 if k == 9 else 1.0)))
			"esguicho":                         # de dia so pinga; a noite quem gira e molha e a Invasao
				if (_n + absi(hash(q))) % 34 == 0 and not _de_ataque():
					_efeitos.soltar("Gota", _por(o, Transform3D.IDENTITY) * (ponto("Esguicho", "topo") + ponto("Esguicho_topo", "bico") * Vector3(1, 0.4, 0.8)), 2, 0.35)
			"esteira":
				var itens := mundo.ajustes.itens()
				for x: Array in o.itens:
					var p := lugar_na_esteira(o, x, mundo.ajustes.esteira)
					_apoiar(itens[x[0]].peca, Vector3(p.x, _tampo(), p.y), 1.0, 0.35)
			_:
				if not mundo.producao.e_maquina(o):
					_mexer(o, pulo)
		if mundo.producao.e_maquina(o) and not o.get("rachada", false):
			if not o.saida.is_empty():
				_pronto(o)
			elif o.receita < 0:
				_pedir(o)
	_vivas.terminar()
	_itens.terminar()


func _de_ataque() -> bool:
	return mundo.ataque != null


## Enfeite que balanca, treme ou gira com o vento, cada um no seu ritmo.
func _mexer(o: Dictionary, pulo: float) -> void:
	var mexe := _o_que_mexe(Acervo.peca_de(o.id))
	if mexe.is_empty():
		return
	var acaso := absi(hash(o.q)) % 97
	var peca: String = mexe.peca
	var volta := Basis.IDENTITY
	var eixo: Vector3 = {x = Vector3.RIGHT, y = Vector3.UP, z = Vector3.BACK}[mexe.eixo]
	if not o.get("caida", false):
		match mexe.jeito:
			"balanca":
				var t := 0.5 + 0.5 * sin((_n / 2 + acaso) * TAU / (13 + acaso % 5))
				volta = Basis(eixo, deg_to_rad(lerpf(mexe.graus[0], mexe.graus[1], t)))
			"gira":                             # cata o vento: vira de uma vez, passa do ponto e volta
				var k := (_n + acaso) / 40
				var de := (absi(hash(k)) % 100 - 50) * 0.022
				var para := (absi(hash(k + 1)) % 100 - 50) * 0.022
				var p: int = (_n + acaso) % 40
				volta = Basis(eixo, lerpf(de, para, [0.0, 0.45, 1.25, 0.9, 1.08, 1.0][mini(p, 5)]))
			"treme":
				var poses: Array = mexe.get("poses", [])
				if poses.is_empty():
					volta = Basis(eixo, 0.12 * (_n / 3 % 2))
				else:
					peca = poses[(_n / 2 + acaso) % poses.size()]
	_vivas.por(peca, _por(o, _girada(o) * Transform3D(volta, vetor(mexe.ponto)), pulo), cor_de(o))


## Labareda na boca de quem esta cozinhando.
func _fogo(o: Dictionary, peca: String, tamanho: float) -> void:
	var k := (_n / 2 + absi(hash(o.q))) % 3
	_vivas.por("Fogueira_fogo_%d" % k, _por(o, Transform3D(Basis.from_scale(Vector3(tamanho, tamanho * (1.0 + 0.12 * (k - 1)), tamanho * 0.6)), ponto(peca, "fogo") - Vector3(0, 0.16, 0.12))))


## Um item em pe em cima de alguma coisa, seja qual for a altura da malha dele.
func _apoiar(peca: String, onde: Vector3, tamanho: float, giro: float) -> void:
	_itens.por(peca, Transform3D(Basis(Vector3.UP, giro).scaled(Vector3.ONE * tamanho), onde - Vector3(0, Acervo.caixa(peca).position.y * tamanho, 0)))


func _em_cima(o: Dictionary) -> Vector3:
	return _por(o, Transform3D.IDENTITY) * vetor((pontos.get(Acervo.peca_de(o.id), {}) as Dictionary).get("pronto"), Vector3(0, 2.35, 0.5))


## Pronto para pegar: o que terminou fica pulando em cima da maquina. Ate tres, em leque.
func _pronto(o: Dictionary) -> void:
	var itens := mundo.ajustes.itens()
	var quais: Array[String] = []
	for id: String in o.saida:
		for k in mini(o.saida[id], 3):
			quais.append(itens[id].peca)
	quais.resize(mini(quais.size(), 3))
	var c := _em_cima(o)
	for k in quais.size():
		var salto: float = [0.0, 0.10, 0.16, 0.10, 0.0, 0.0][(_n / 2 + k * 2) % 6]
		_apoiar(quais[k], c + Vector3((k - (quais.size() - 1) * 0.5) * 0.52, salto - 0.2, -0.12 * absf(k - (quais.size() - 1) * 0.5)), Acervo.caber(quais[k], 0.62), sin((_n / 2 + k * 5) * 0.5) * 0.5)
	if (_n + absi(hash(o.q))) % 15 == 0:
		_efeitos.brilhar(c + Vector3(0, 0.3, 0.2), 1)


## Parada por falta de alguma coisa: um balaozinho mostra o que ainda tem que chegar.
func _pedir(o: Dictionary) -> void:
	if _n % 4 == 0 or not _faltas.has(o.q):
		_faltas[o.q] = falta(o)
	var quais: Array = _faltas[o.q]
	if quais.is_empty():
		return
	var de_frente := Basis(Vector3.RIGHT, -Ambiente.INCLINACAO)
	var c := _em_cima(o) + Vector3(0.35, 0.05 + 0.05 * ((_n / 6 + absi(hash(o.q))) % 2), 0.1)
	var largo := 0.55 + 0.38 * quais.size()
	_itens.por("Balao", Transform3D(de_frente * Basis.from_scale(Vector3(largo, 0.92, 1.0)), c))
	_itens.por("Balao_bolha", Transform3D(de_frente * Basis.from_scale(Vector3(0.2, 0.2, 1.0)), c + de_frente * Vector3(-0.22, -0.52, 0.02)))
	_itens.por("Balao_bolha", Transform3D(de_frente * Basis.from_scale(Vector3(0.12, 0.12, 1.0)), c + de_frente * Vector3(-0.32, -0.70, 0.04)))
	for k in quais.size():
		var peca: String = quais[k]
		var t := Acervo.caber(peca, 0.5)
		var meio := Acervo.caixa(peca).get_center()
		_itens.por(peca, Transform3D(de_frente * Basis(Vector3.RIGHT, 0.35) * Basis(Vector3.UP, 0.3).scaled(Vector3.ONE * t), c + de_frente * Vector3((k - (quais.size() - 1) * 0.5) * 0.4, 0, 0.16)) * Transform3D(Basis.IDENTITY, -meio))


## As pecas do que falta para esta maquina andar: olha a receita que ja tem mais coisa dentro. Vazio se nada falta.
func falta(o: Dictionary) -> Array[String]:
	var itens := mundo.ajustes.itens()
	var melhor: Receita = null
	var nota := -1.0
	for r in mundo.ajustes.receitas:
		if r.maquina != o.id or not mundo.producao.sabe(r) or (o.get("so", "") != "" and Producao.chave(r) != o.so):
			continue
		var tem := 0.0
		var pede := 0.0
		for id in r.entra:
			tem += mini(o.entrada.get(id, 0), r.entra[id])
			pede += r.entra[id]
		if tem / pede > nota:
			nota = tem / pede
			melhor = r
	var saida: Array[String] = []
	if melhor:
		for id in melhor.entra:
			if o.entrada.get(id, 0) < melhor.entra[id] and saida.size() < 3:
				saida.append(itens[id].peca)
	return saida


## Entra pela beirada de onde veio, passa pelo meio e sai pela frente.
static func lugar_na_esteira(o: Dictionary, x: Array, inteiro: int) -> Vector2:
	var t := float(x[1]) / inteiro
	var c := Grade.centro(o.q)
	var de := Vector2(Obras.DIRECOES[x[2]])
	var para := Vector2(Obras.DIRECOES[o.giro])
	if x[2] == o.giro:
		return c + para * (t - 0.5)
	# curva: um quarto de volta em vez de uma quina
	var a := c - de * 0.5
	var b := c + para * 0.5
	return a.lerp(c, t).lerp(c.lerp(b, t), t)


## Maquina trabalhando ou rachada, e chamine de quem esta em casa. Cada uma no seu tempo.
func _fumaca(olho: Rect2) -> void:
	for o in _mexem:
		if not mundo.producao.e_maquina(o) or not (_andando.get(o.q, false) or o.get("rachada", false)):
			continue
		if (_n + absi(hash(o.q))) % 7 == 0 and olho.has_point(Obras.meio(o)):
			_efeitos.fumegar(_por(o, Transform3D.IDENTITY) * ponto(Acervo.peca_de(o.id), "fumaca"))
	for o in _casas:
		if not _acesas.has(o.q) or (_n + absi(hash(o.q))) % 11 != 0 or not olho.has_point(Obras.meio(o)):
			continue
		var f: Variant = tabela("casas").casas[(o.id as String).trim_prefix("casa_")].get("fumaca")
		if f is Array:
			_efeitos.fumegar(_por(o, Transform3D.IDENTITY) * vetor(f))
