class_name Ajudante
extends RefCounted
## Uma pessoa de mentira acordada na noite do ataque: anda, pensa e ajuda so pelos comandos do jogo, no tempo de uma pessoa.
## Serve para medir quanto ajudar vale e para os testes jogarem a noite. Nao entra na partida de ninguem.
## Uso: depois de cada `mundo.passo()`, um `ajudante.passo()`. Para guiar o personagem de verdade, use `pensar()` e olhe `alvo` e `quer`.

const ANDA := 2.6                               ## metros por segundo, ja descontando os desvios (o personagem faz 3,0)
const GESTO := {&"lanterna": 4, &"recarregar": 8, &"levantar": 10, &"apito": 6} ## passos parada fazendo cada um
const REFLEXO := {"bem": 3, "devagar": 15}      ## passos entre um pensamento e outro
const CHEGA := {&"lanterna": 1.4, &"recarregar": 1.3, &"levantar": 1.3} ## de que distancia faz

var m: Mundo
var onde := Vector2.ZERO                        ## onde a pessoa esta
var alvo := Vector2.ZERO                        ## para onde vai
var quer: StringName = &""                      ## o que vai fazer la
var fez := {&"lanterna": 0, &"recarregar": 0, &"levantar": 0, &"apito": 0}
var com_apito := true
var _reflexo := 3
var _parada := 0


func _init(mundo: Mundo, comeca := Vector2.ZERO, jeito := "bem") -> void:
	m = mundo
	onde = comeca
	alvo = comeca
	_reflexo = REFLEXO.get(jeito, 3)


## Um decimo de segundo da pessoa.
func passo() -> void:
	if not m.em_ataque():
		return
	if _parada > 0:
		_parada -= 1
		return
	if m.ataque.passos % _reflexo == 0:
		pensar(onde)
	onde = onde.move_toward(alvo, ANDA * Ataque.PASSO)
	if quer != &"" and (quer == &"apito" or onde.distance_to(alvo) <= CHEGA[quer]) and m.ajudar(quer, onde):
		fez[quer] += 1
		_parada = GESTO[quer]
		quer = &""


## Escolhe a ajuda que mais vale contando a caminhada. Muda `quer` e `alvo`.
func pensar(daqui: Vector2) -> void:
	var a := m.ataque
	var melhor := 0.0
	quer = &""
	if com_apito and _aperto() >= 6 and m.por_que_nao_ajudar(&"apito", daqui) == "":
		quer = &"apito"
		alvo = daqui
		return
	for i in a.pos.size():
		if not a.assustavel(i) or a.na_isca(i):
			continue
		var tempo := daqui.distance_to(a.pos[i]) / ANDA
		if a.espera(&"lanterna") * Ataque.LANTERNA * Ataque.PASSO > tempo + 0.5:
			continue
		var vale := 1.5
		if a.estado[i] == Ataque.Estado.COMENDO:
			vale = 5.0 if tempo + a.tempo[i] < m.ajustes.tempo_farelo else 1.0
		elif a.carga[i]:
			vale = 6.0
		for j in a.pos.size():
			if j != i and a.assustavel(j) and a.pos[j].distance_to(a.pos[i]) < 1.8:
				vale += 1.0
		if vale / (0.7 + tempo) > melhor:
			melhor = vale / (0.7 + tempo)
			quer = &"lanterna"
			alvo = a.pos[i]
	for b in a.bestas:
		var tempo := daqui.distance_to(b.p) / ANDA
		if (b.pode - a.passos) * Ataque.PASSO > tempo:
			continue
		var vale := 4.0 if b.gelo > a.passos else 0.0
		for i in a.pos.size():
			if a.na_fazenda(i) and a.pos[i].distance_to(b.p) < m.ajustes.alcance_besta + 1.0:
				vale += 1.5
		if vale / (0.7 + tempo) > melhor:
			melhor = vale / (0.7 + tempo)
			quer = &"recarregar"
			alvo = b.p
	for q in a.caidas:
		var p := Grade.centro(q)
		var vale := 2.0 / (0.7 + daqui.distance_to(p) / ANDA)
		if vale > melhor and _aperto() > 0:
			melhor = vale
			quer = &"levantar"
			alvo = p


## Quantos ainda ameacam alguma coisa.
func _aperto() -> int:
	var n := 0
	for i in m.ataque.pos.size():
		if m.ataque.na_fazenda(i) and m.ataque.estado[i] != Ataque.Estado.FUGINDO:
			n += 1
	return n
