class_name Enxame
extends RefCounted
## Ressecados andando ate a plantacao, comendo, caindo e voltando pela borda.
## Regra pura: passo fixo, sorteio proprio e nada de visual. E o ensaio do ataque de verdade (Marco 3).

enum Estado { ANDANDO, COMENDO, CAINDO, FORA }

const PASSO := 0.1                              ## segundos por passo: 10 por segundo
const VELOCIDADE := [1.1, 0.55]                 ## farelo, torrao (metros por segundo)
const RAIO := [0.42, 0.95]
const TEMPO_COMENDO := [4.0, 8.0]
const TEMPO_CAINDO := 1.6
const TEMPO_FORA := 1.2

var tipo := PackedInt32Array()                  ## 0 farelo, 1 torrao
var estado := PackedInt32Array()
var pos := PackedVector2Array()
var antes := PackedVector2Array()               ## posicao no passo anterior, para a tela suavizar
var giro := PackedFloat32Array()
var tempo := PackedFloat32Array()               ## ha quanto tempo esta no estado atual
var passos := 0

var _alvo := PackedVector2Array()               ## onde ele para
var _qual := PackedInt32Array()                 ## qual planta ou maquina ele quer
var _sorte := RandomNumberGenerator.new()
var _alvos: Array[PackedVector2Array]
var _borda: Rect2
var _resto := 0.0


func _init(farelos: int, torroes: int, semente: int, plantas: PackedVector2Array, maquinas: PackedVector2Array, borda: Rect2) -> void:
	_sorte.seed = semente
	_alvos = [plantas, maquinas]
	_borda = borda
	for i in farelos + torroes:
		tipo.append(0 if i < farelos else 1)
		estado.append(Estado.ANDANDO)
		pos.append(Vector2.ZERO); antes.append(Vector2.ZERO); _alvo.append(Vector2.ZERO)
		_qual.append(-1)
		giro.append(0.0); tempo.append(0.0)
		_nascer(i)
		# espalha pelo caminho, para a cena ja comecar cheia
		pos[i] = pos[i].lerp(_alvo[i], _sorte.randf_range(0.0, 0.8))
		antes[i] = pos[i]


## Roda os passos que couberem neste quadro. Devolve quanto falta para o proximo (0 a 1), para suavizar.
func correr(delta: float) -> float:
	_resto += minf(delta, 0.5)
	while _resto >= PASSO:
		_resto -= PASSO
		passo()
	return _resto / PASSO


func passo() -> void:
	passos += 1
	antes = pos.duplicate()
	for i in pos.size():
		tempo[i] += PASSO
		var t := tipo[i]
		match estado[i]:
			Estado.ANDANDO:
				var falta := _alvo[i] - pos[i]
				if falta.length() < 0.15:
					_mudar(i, Estado.COMENDO)
					continue
				var rumo := (falta.normalized() + _afastar(i)).limit_length(1.0)
				pos[i] += rumo * VELOCIDADE[t] * PASSO
				if rumo.length() > 0.05:
					giro[i] = rotate_toward(giro[i], atan2(rumo.x, rumo.y), 4.0 * PASSO)
				if tempo[i] > 40.0:
					_mudar(i, Estado.CAINDO)
			Estado.COMENDO:
				var olhar := _alvos[t][_qual[i]] - pos[i]
				giro[i] = rotate_toward(giro[i], atan2(olhar.x, olhar.y), 5.0 * PASSO)
				if tempo[i] >= TEMPO_COMENDO[t]:
					_mudar(i, Estado.CAINDO)
			Estado.CAINDO:
				if tempo[i] >= TEMPO_CAINDO:
					_mudar(i, Estado.FORA)
			Estado.FORA:
				if tempo[i] >= TEMPO_FORA:
					_mudar(i, Estado.ANDANDO)
					_nascer(i)
					antes[i] = pos[i]


## Numero que resume a situacao inteira. Duas partidas iguais dao o mesmo numero.
func impressao() -> int:
	return hash([passos, estado, pos, giro, tempo])


func _mudar(i: int, novo: Estado) -> void:
	estado[i] = novo
	tempo[i] = 0.0


func _nascer(i: int) -> void:
	# entram pelo leste ou pelo sul, desviando do lago
	if _sorte.randf() < 0.65:
		pos[i] = Vector2(_borda.end.x, _borda.position.y + _sorte.randf_range(2.0, 6.5))
	else:
		pos[i] = Vector2(_borda.position.x + _sorte.randf_range(4.0, 7.5), _borda.end.y)
	_escolher(i)
	var falta := _alvo[i] - pos[i]
	giro[i] = atan2(falta.x, falta.y)


## Vai no alvo com menos gente. Farelo da a volta e come por tras da planta, de cara para a camera; Torrao bate de lado.
func _escolher(i: int) -> void:
	var lista := _alvos[tipo[i]]
	var cheio := PackedInt32Array()
	cheio.resize(lista.size())
	for j in pos.size():
		if j != i and tipo[j] == tipo[i] and _qual[j] >= 0 and estado[j] != Estado.FORA:
			cheio[_qual[j]] += 1
	var comeco := _sorte.randi() % lista.size()
	var melhor := comeco
	for k in lista.size():
		var q := (comeco + k) % lista.size()
		if cheio[q] < cheio[melhor]:
			melhor = q
	_qual[i] = melhor
	var n := cheio[melhor]
	if tipo[i] == 0:
		_alvo[i] = lista[melhor] + Vector2(_sorte.randf_range(-0.12, 0.12) + 0.45 * (n % 2), -0.5 - 0.4 * (n / 2))
	else:
		_alvo[i] = lista[melhor] + Vector2(1.15 if n % 2 == 0 else -1.15, 0.45 + 0.8 * (n / 2))


func _afastar(i: int) -> Vector2:
	var soma := Vector2.ZERO
	for j in pos.size():
		if j == i or estado[j] == Estado.FORA:
			continue
		var d := pos[i] - pos[j]
		var perto: float = RAIO[tipo[i]] + RAIO[tipo[j]]
		var dist := d.length()
		if dist < perto and dist > 0.001:
			soma += d / dist * (1.0 - dist / perto) * 2.2
	return soma
