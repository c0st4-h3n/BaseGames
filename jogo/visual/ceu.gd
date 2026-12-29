class_name Ceu
extends Node3D
## O que a estacao poe no ar, em volta da camera: petala na primavera, folha no outono, garoa no inverno, poeirinha de sol no verao
## (que a noite vira vagalume). Poucos, num lote so por peca, caindo a 12 poses por segundo.
## E a nevoa baixa das manhas de inverno: um pano so, rente ao chao, com quem e alto saindo por cima.
##
## A posicao e uma conta com o numero da batida: a camera anda e cada coisa continua no lugar dela no mundo.
##
## ligar(mundo)            de onde vem a hora
## virar(qual, aos_poucos)  0 a 3. Aos poucos, o que ja estava caindo acaba de cair

const AREA := Vector2(24, 21)                   ## metros em volta do que a camera olha
const NEVOA_ATE := 0.24                         ## parte do dia em que a nevoa ja foi embora
## peca, quantos, altura de onde cai, metros por pose, quanto o vento leva, poses deitada no chao, tamanho
const CAI := [
	{peca = "Petala", quantos = 30, alto = 4.2, desce = 0.075, vento = 0.035, deita = 30, tamanho = 1.5},
	{peca = "Brilho", quantos = 22, alto = 1.9, desce = -0.012, vento = 0.012, deita = 0, tamanho = 0.30},
	{peca = "Folha_cai", quantos = 34, alto = 4.4, desce = 0.085, vento = 0.045, deita = 70, tamanho = 1.7},
	{peca = "Pingo", quantos = 46, alto = 5.0, desce = 0.52, vento = 0.06, deita = 0, tamanho = 1.0},
]

var mundo: Mundo
var qual := 0
var centro := Vector2.ZERO                      ## para onde a camera olha
var _lotes := Lotes.new()
var _nevoa := MeshInstance3D.new()
var _forca := 0.0
var _antes := -1                                ## a estacao que esta acabando de cair
var _troca := 0                                 ## a batida em que virou


func _ready() -> void:
	_lotes.malhas = Efeitos.com_pedacinhos(Acervo.malhas())
	_lotes.sombra = false
	add_child(_lotes)
	_lotes.preparar(CAI.map(func(c: Dictionary) -> String: return c.peca))
	var pano := PlaneMesh.new()
	pano.size = Vector2(44, 40)
	_nevoa.mesh = pano
	var m := ShaderMaterial.new()
	m.shader = load("res://visual/nevoa.gdshader")
	_nevoa.material_override = m
	_nevoa.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_nevoa.position.y = 0.55
	_nevoa.hide()
	add_child(_nevoa)
	Compasso.bateu.connect(_bateu)


func ligar(de: Mundo) -> void:
	mundo = de


func virar(para: int, aos_poucos := true) -> void:
	if not aos_poucos:
		_antes = -1
	elif para != qual:
		_antes = qual
		_troca = Compasso.n
	qual = para


## Quantos pedacinhos estao no ar agora.
func quantos() -> int:
	return CAI.reduce(func(s: int, c: Dictionary) -> int: return s + _lotes.quantas(c.peca), 0)


func _bateu(n: int) -> void:
	var parte := mundo.relogio.parte() if mundo else 0.5
	var escuro := mundo.relogio.escuro() if mundo else 0.0
	_lotes.comecar()
	if _chove():
		_cair(CAI[qual], n, escuro, 0, n - _troca if _antes >= 0 else 9999)
	if _antes >= 0:                             # a estacao que passou para de soltar, mas o que esta no ar ainda chega ao chao
		if n - _troca > 130:
			_antes = -1
		elif _antes != 3:
			_cair(CAI[_antes], n, escuro, _troca, 9999)
	_lotes.terminar()
	var quer := (1.0 - smoothstep(NEVOA_ATE * 0.55, NEVOA_ATE, parte)) * (1.0 - escuro) if qual == 3 else 0.0
	_forca = move_toward(_forca, quer, 0.06)
	_nevoa.visible = _forca > 0.01
	if _nevoa.visible:
		_nevoa.position = Vector3(centro.x, 0.55, centro.y)
		_nevoa.set_instance_shader_parameter(&"forca", _forca)


## Garoando agora? Quem passeia se abriga.
func garoa() -> bool:
	return qual == 3 and mundo != null and _chove()


## A garoa vem e vai: umas horas sim, outras nao. O resto cai o dia inteiro.
func _chove() -> bool:
	if qual != 3 or mundo == null:
		return true
	return absi(hash([mundo.relogio.dia, int(mundo.relogio.parte() * 6.0)])) % 5 < 2


## `so_antes` > 0: so continua quem comecou a cair antes desta batida. `faz` = ha quantas poses a estacao comecou.
func _cair(c: Dictionary, n: int, escuro: float, so_antes: int, faz: int) -> void:
	var sobe: bool = c.desce < 0.0
	var queda := ceili(c.alto / absf(c.desce))
	var ciclo: int = queda + int(c.deita)
	for i: int in c.quantos:
		var atraso := i * 37 % ciclo
		var fase := (n + atraso) % ciclo
		if (so_antes > 0 and n - fase >= so_antes) or fase > faz:
			continue
		var h := absi(hash([i, (n + atraso) / ciclo]))
		var no_ar := mini(fase, queda)
		var x := (h % 1000) * 0.001 * AREA.x + float(c.vento) * no_ar
		var z := (h / 1000 % 1000) * 0.001 * AREA.y
		if c.desce < 0.2:                       # leve: vai e volta enquanto cai
			x += 0.22 * sin(no_ar * 0.45 + i)
			z += 0.10 * cos(no_ar * 0.33 + i)
		var p := Vector3(centro.x + fposmod(x - centro.x + AREA.x * 0.5, AREA.x) - AREA.x * 0.5, 0.04, centro.y + fposmod(z - centro.y + AREA.y * 0.5, AREA.y) - AREA.y * 0.5)
		p.y = maxf(0.04, (0.15 - float(c.desce) * no_ar) if sobe else (float(c.alto) - float(c.desce) * no_ar))
		var e: float = c.tamanho * (0.85 + 0.3 * (h % 7) / 7.0)
		var b := Basis.IDENTITY
		if sobe:                                # poeira de sol de dia, vagalume de noite: acende e apaga
			e *= sin(PI * float(fase) / ciclo) * (1.0 if escuro < 0.5 else (1.5 if (n / 3 + i) % 7 < 3 else 0.0))
			b = Basis(Vector3.RIGHT, -Ambiente.INCLINACAO)
		elif c.desce > 0.2:
			b = Basis(Vector3.BACK, 0.12)
		elif no_ar < queda:
			b = Basis(Vector3(cos(i), 0.6, sin(i)).normalized(), fase * 0.55 + i)
		else:
			b = Basis(Vector3.UP, float(i))
			if fase > ciclo - 3:                # some do chao encolhendo
				e *= 0.3 * (ciclo - fase)
		if e > 0.01:
			_lotes.por(c.peca, Transform3D(b.scaled(Vector3.ONE * e), p))
