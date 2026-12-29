class_name Ajudando
extends Node3D
## A pessoa na rua durante a noite: a lanterna na mao, o gesto de cada ajuda e, no replay, o caminho de uma ajuda ate a outra.
## Nao decide nada: quem diz se a ajuda vale e o Mundo.

const ALTO := 3.4                               ## a luz desce de cima da cabeca, e o circulo no chao e o alcance de verdade
const BRILHO := 7.0
const ANTES := 2.0                              ## poses do gesto ate encostar
const ANDA := 2.7                               ## metros por segundo indo de uma ajuda a outra no replay
## Tipo de ajuda -> [gesto, gesto se o personagem ainda nao tiver esse, o que leva na mao]
const GESTOS := {&"levantar": [&"consertar", &"cavar", "Martelo"], &"recarregar": [&"consertar", &"plantar", "Martelo"],
	&"lanterna": [&"lanterna", &"comemorar", "Lanterna"], &"apito": [&"acenar", &"comemorar", "Lanterna"]}

var heroi: Personagem
var luz := SpotLight3D.new()
var fora := false                               ## esta na rua, visivel e com a lanterna
var _efeitos: Efeitos
var _segurava := ""
var _pulo := 0.0                                ## segundos que faltam do clarao

# so no replay
var _caminho: Array = []                        ## as ajudas: [passo, tipo, x, y]
var _fez := 0                                   ## quantas ja mostrou
var _porta := Vector2.ZERO


func montar(quem: Personagem, efeitos: Efeitos) -> void:
	heroi = quem
	_efeitos = efeitos
	luz.light_color = Color(1.0, 0.86, 0.55)
	luz.light_energy = BRILHO
	luz.spot_range = ALTO + 2.0
	luz.spot_angle = rad_to_deg(atan(Ataque.LUZ / ALTO)) + 3.0
	luz.spot_angle_attenuation = 0.45
	luz.spot_attenuation = 0.6
	luz.rotation.x = -PI / 2
	luz.visible = false
	add_child(luz)


## Sai para a rua. `onde` = INF: fica onde ja esta.
func sair(onde := Vector2.INF) -> void:
	heroi._ao_bater = Callable()                # anoiteceu no meio de um gesto: ele nao vale mais
	if not fora:
		_segurava = heroi._segurando
	fora = true
	if onde != Vector2.INF:
		heroi.levar(onde)
		_poeira()
	heroi.show()
	heroi.segurar("Lanterna")
	luz.visible = true
	_seguir(0.0)


## Entra em casa, ou acabou a noite.
func entrar() -> void:
	if fora:
		heroi.segurar(_segurava)
		_poeira()
	fora = false
	luz.visible = false
	heroi.direcao = Vector2.ZERO
	heroi.hide()


## Acabou: devolve o personagem como estava.
func largar() -> void:
	if fora:
		heroi.segurar(_segurava)
	fora = false
	luz.visible = false
	heroi.direcao = Vector2.ZERO
	_caminho = []


func _poeira() -> void:
	for k in 5:
		_efeitos.fumegar(heroi.position + Vector3(cos(k * 1.26) * 0.35, 0.3 + 0.15 * k, sin(k * 1.26) * 0.35))


## O gesto de uma ajuda. `ao_bater` roda na pose em que a mao encosta.
func fazer(tipo: StringName, alvo: Vector2, ao_bater: Callable) -> void:
	var g: Array = GESTOS[tipo]
	var tem: bool = heroi._player.has_animation(g[0])
	if tipo in [&"lanterna", &"apito"]:         # so se vira: o corpo nao sai do lugar
		var d := alvo - heroi.lugar()
		alvo = heroi.lugar() + (d.normalized() if d.length() > 0.2 else heroi.frente()) * 0.75
	heroi.agir(g[0] if tem else g[1], alvo, g[2] if tem or tipo == &"lanterna" else "", ao_bater)


## Clareou: a luz pula e volta em meio segundo.
func clarao() -> void:
	_pulo = 0.5


func _process(delta: float) -> void:
	if fora:
		_seguir(delta)


func _seguir(delta: float) -> void:
	_pulo = maxf(_pulo - delta, 0.0)
	luz.position = heroi.position + Vector3(0, ALTO, 0)
	luz.light_energy = BRILHO * (1.0 + 2.2 * _pulo / 0.5)


# ------------------------------------------------------------------ o replay
## Vai refazer estas ajudas. Sem nenhuma, a pessoa estava em casa.
func refazer(ajudas: Array, porta: Vector2, passo: float) -> void:
	_caminho = ajudas
	_porta = porta
	_fez = 0
	if _caminho.is_empty():
		entrar()
		return
	sair()
	pular(passo)


## A linha do tempo pulou para ca: ja aparece no lugar certo, sem repetir gesto.
func pular(passo: float) -> void:
	if _caminho.is_empty():
		return
	_fez = 0
	while _fez < _caminho.size() and _caminho[_fez][0] <= passo:
		_fez += 1
	heroi._acao = &""
	heroi._ao_bater = Callable()
	heroi.levar(onde_estava(passo))


## Onde a pessoa devia estar neste passo: espera em cada ajuda e sai a tempo de chegar na proxima.
func onde_estava(passo: float) -> Vector2:
	var k := 0
	while k < _caminho.size() and _caminho[k][0] <= passo:
		k += 1
	var de := _lugar_da(k - 1) if k > 0 else _porta
	if k >= _caminho.size():
		return de
	var para := _lugar_da(k)
	var chega: float = _caminho[k][0] - 4.0     # um pouco antes, para o gesto comecar parado
	var sai: float = _caminho[k - 1][0] + 6.0 if k > 0 else 0.0
	var leva := de.distance_to(para) / ANDA / Ataque.PASSO
	return de.lerp(para, clampf(inverse_lerp(maxf(sai, chega - leva), maxf(chega, sai + 0.1), passo), 0.0, 1.0))


func _lugar_da(k: int) -> Vector2:
	return Vector2(_caminho[k][2], _caminho[k][3]) / 1000.0


## Um quadro do replay: anda ate o lugar da proxima ajuda e comeca o gesto para a mao encostar no passo certo.
func guiar(a: Ataque, passo: float, velocidade: float, delta: float) -> void:
	if _caminho.is_empty() or not fora:
		return
	if _fez < _caminho.size() and passo >= _caminho[_fez][0] - ANTES / 12.0 / Ataque.PASSO * velocidade:
		var x: Array = _caminho[_fez]
		_fez += 1
		if delta > 0.0:
			_por(_lugar_da(_fez - 1))
			fazer(StringName(str(x[1])), alvo_de(a, StringName(str(x[1])), heroi.lugar()), Callable())
		return
	if heroi.ocupado():
		heroi.direcao = Vector2.ZERO
		return
	var para := heroi.cenario.livre(onde_estava(passo))
	var d := para - heroi.lugar()
	# segue o caminho, e corre se ficou para tras contornando uma maquina
	var v := minf(d.length() / maxf(delta, 0.001), maxf(6.0, ANDA * 1.6) * velocidade)
	heroi.direcao = d.normalized() if d.length() > 0.04 else Vector2.ZERO
	if delta > 0.0 and d.length() > 0.04:
		_por(heroi.lugar() + d.normalized() * v * delta)


func _por(p: Vector2) -> void:
	heroi._lugar = p
	heroi.position = Vector3(p.x, 0, p.y)


## Para onde se virar em cada ajuda.
func alvo_de(a: Ataque, tipo: StringName, aqui: Vector2) -> Vector2:
	match tipo:
		&"levantar":
			var q := a._caida_perto(aqui)
			if q != Grade.NADA:
				return a._meio_de_pe(q)
		&"recarregar":
			var b := a._besta_perto(aqui)
			if not b.is_empty():
				return aqui.clamp(b.p - Vector2(0.5, 0.5), b.p + Vector2(0.5, 0.5))
		&"lanterna":
			var r := a._na_luz(aqui)
			if not r.is_empty():
				return a.pos[r[0]]
	return aqui + heroi.frente()
