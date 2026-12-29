class_name Campo
extends RefCounted
## Distancia de cada quadrado ate o alvo mais perto, contando os desvios. Quem anda so desce para o vizinho menor.
## Um campo serve para todos os inimigos do mesmo jeito de andar, entao 20 custam quase o mesmo que 1.
## Quando some um alvo ou cai uma cerca, so o pedaco do mapa que dependia dele e refeito: e isso que cabe num celular fraco.

const LONGE := 1 << 28
const RETO := 10
const TORTO := 14                               ## diagonal
const VIZINHOS: Array[Vector2i] = [Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0), Vector2i(0, -1), Vector2i(1, 1), Vector2i(-1, 1), Vector2i(-1, -1), Vector2i(1, -1)]
const L := Grade.TAMANHO.x
const A := Grade.TAMANHO.y
const F := L + 2                                ## as listas tem uma moldura fechada em volta: assim ninguem precisa conferir a beirada
const TODOS := F * (A + 2)
const MUITOS := TODOS / 8                       ## se mais que isto perdeu o caminho, sai mais barato refazer o mapa inteiro
const EM_VOLTA: Array[int] = [1, F, -1, -F, F + 1, F - 1, -F - 1, 1 - F] ## os VIZINHOS, na mesma ordem
const DE_LADO: Array[int] = [0, 0, 0, 0, 1, -1, -1, 1] ## na diagonal, os dois cantos em que ela raspa: i + este e j - este

var dist := PackedInt32Array()
var _peso: PackedInt32Array
var _pai := PackedInt32Array()                  ## de onde veio a distancia de cada um: e o que diz quem depende de quem
var _alvos: Dictionary[int, int] = {}           ## lugar -> com quanto ja comeca. Quem comeca com mais e menos querido
static var _filas: Array[PackedInt32Array] = [] ## uma por distancia (Dial): sem arvore nem ordenacao, porque os custos sao inteiros pequenos


## `peso`: quanto custa entrar em cada lugar. 0 = nao entra; 1 = chao; mais = cerca. Feito com `vazio()` e `lugar()`.
func _init(peso: PackedInt32Array, alvos: Dictionary[int, int] = {}) -> void:
	_peso = peso.duplicate()
	dist.resize(TODOS)
	dist.fill(LONGE)
	_pai.resize(TODOS)
	_pai.fill(-1)
	mirar(alvos)


## Uma lista de pesos com tudo fechado.
static func vazio() -> PackedInt32Array:
	var r := PackedInt32Array()
	r.resize(TODOS)
	return r


static func lugar(q: Vector2i) -> int:
	return (q.y - Grade.ORIGEM.y + 1) * F + q.x - Grade.ORIGEM.x + 1


static func quadrado(i: int) -> Vector2i:
	return Vector2i(i % F - 1, i / F - 1) + Grade.ORIGEM


func em(q: Vector2i) -> int:
	return dist[lugar(q)] if Grade.dentro(q) else LONGE


## O proximo quadrado do caminho. O proprio, se ja chegou ou se nao tem caminho.
func proximo(q: Vector2i) -> Vector2i:
	if not Grade.dentro(q):
		return q
	var i := lugar(q)
	var menor := dist[i]
	if menor == 0:
		return q
	var melhor := -1
	var chao := _peso[i] == 1
	for k in 8:
		var j := i + EM_VOLTA[k]
		var p := _peso[j]
		if p == 0:
			continue
		var c := dist[j]
		if k < 4:
			c += RETO + (p - 1) * RETO
		elif chao and p == 1 and _peso[i + DE_LADO[k]] == 1 and _peso[j - DE_LADO[k]] == 1:
			c += TORTO
		else:
			continue
		if c < menor or (melhor < 0 and c == menor and c < LONGE):
			menor = c
			melhor = k
	return q if melhor < 0 else q + VIZINHOS[melhor]


# ------------------------------------------------------------------ mudancas
## Troca os alvos. So mexe no que muda.
func mirar(novos: Dictionary[int, int]) -> void:
	var sairam := PackedInt32Array()
	var ficou := false
	for i in _alvos:
		if novos.get(i, -1) == _alvos[i]:
			ficou = true
		elif _pai[i] < 0:                       # o lugar era dele mesmo; se nao, ja pertencia a outro alvo
			sairam.append(i)
	_alvos = novos.duplicate()
	var fila := _soltar(sairam) if ficou else _do_zero()
	for i in _alvos:
		if _alvos[i] < dist[i] and _peso[i] > 0:
			dist[i] = _alvos[i]
			_pai[i] = -1
			fila.append(i)
	_espalhar(fila)


## A cerca deste lugar caiu (1) ou foi levantada (mais que 1).
func pesar(i: int, peso: int) -> void:
	if _peso[i] == peso:
		return
	_peso[i] = peso
	# o peso daqui so vale nos passos entre este lugar e os oito em volta, contando as diagonais que raspam nele
	var bloco := PackedInt32Array([i])
	for v in EM_VOLTA:
		bloco.append(i + v)
	var soltos := PackedInt32Array()
	for s in bloco:
		if _pai[s] >= 0 and bloco.has(_pai[s]):
			soltos.append(s)
	var fila := _soltar(soltos)
	for s in bloco:
		if dist[s] < LONGE and not fila.has(s):
			fila.append(s)
	_espalhar(fila)


## Esquece tudo e recomeca dos alvos.
func _do_zero() -> PackedInt32Array:
	dist.fill(LONGE)
	_pai.fill(-1)
	var fila := PackedInt32Array()
	for i in _alvos:
		if _peso[i] > 0:
			dist[i] = _alvos[i]
			fila.append(i)
	return fila


## Esquece a distancia destes e de todos que dependiam deles. Devolve quem, na beirada do buraco, ja sabe recomecar.
func _soltar(raizes: PackedInt32Array) -> PackedInt32Array:
	var mortos := raizes.duplicate()
	for r in raizes:
		_pai[r] = -1
		dist[r] = LONGE
	var k := 0
	while k < mortos.size():
		var c := mortos[k]
		k += 1
		for v in EM_VOLTA:
			if _pai[c + v] == c:
				_pai[c + v] = -1
				dist[c + v] = LONGE
				mortos.append(c + v)
		if mortos.size() > MUITOS:
			return _do_zero()
	var fila := PackedInt32Array()
	for c in mortos:
		var menor: int = _alvos.get(c, LONGE)
		var de := -1
		var chao := _peso[c] == 1
		for x in 8:
			var j := c + EM_VOLTA[x]
			var p := _peso[j]
			if p == 0 or dist[j] >= LONGE:
				continue
			var n := dist[j]
			if x < 4:
				n += p * RETO
			elif chao and p == 1 and _peso[c + DE_LADO[x]] == 1 and _peso[j - DE_LADO[x]] == 1:
				n += TORTO
			else:
				continue
			if n < menor:
				menor = n
				de = j
		if menor < LONGE:
			dist[c] = menor
			_pai[c] = de
			fila.append(c)
	return fila


## Do mais perto para o mais longe, avisa os vizinhos.
func _espalhar(comeco: PackedInt32Array) -> void:
	if comeco.is_empty():
		return
	var filas := _filas
	var dista := dist
	var peso := _peso
	var pai := _pai
	var faltam := comeco.size()
	var d := LONGE
	for i in comeco:
		var n := dista[i]
		d = mini(d, n)
		while filas.size() <= n + 128:
			filas.append(PackedInt32Array())
		filas[n].append(i)
	while faltam > 0:
		var fila := filas[d]
		if fila.is_empty():
			d += 1
			continue
		while filas.size() <= d + 256:
			filas.append(PackedInt32Array())
		for i in fila:
			if dista[i] != d:
				continue
			# o caminho e do vizinho ate aqui: paga para entrar aqui, e por isso a cerca pesa em quem a atravessa
			var aqui := peso[i]
			var n := d + maxi(aqui, 1) * RETO
			var pd := peso[i + 1]
			var pb := peso[i + F]
			var pe := peso[i - 1]
			var pc := peso[i - F]
			if pd > 0 and n < dista[i + 1]:
				dista[i + 1] = n
				pai[i + 1] = i
				filas[n].append(i + 1)
				faltam += 1
			if pb > 0 and n < dista[i + F]:
				dista[i + F] = n
				pai[i + F] = i
				filas[n].append(i + F)
				faltam += 1
			if pe > 0 and n < dista[i - 1]:
				dista[i - 1] = n
				pai[i - 1] = i
				filas[n].append(i - 1)
				faltam += 1
			if pc > 0 and n < dista[i - F]:
				dista[i - F] = n
				pai[i - F] = i
				filas[n].append(i - F)
				faltam += 1
			if aqui != 1:
				continue
			n = d + TORTO
			if pd == 1:
				if pb == 1 and peso[i + F + 1] == 1 and n < dista[i + F + 1]:
					dista[i + F + 1] = n
					pai[i + F + 1] = i
					filas[n].append(i + F + 1)
					faltam += 1
				if pc == 1 and peso[i - F + 1] == 1 and n < dista[i - F + 1]:
					dista[i - F + 1] = n
					pai[i - F + 1] = i
					filas[n].append(i - F + 1)
					faltam += 1
			if pe == 1:
				if pb == 1 and peso[i + F - 1] == 1 and n < dista[i + F - 1]:
					dista[i + F - 1] = n
					pai[i + F - 1] = i
					filas[n].append(i + F - 1)
					faltam += 1
				if pc == 1 and peso[i - F - 1] == 1 and n < dista[i - F - 1]:
					dista[i - F - 1] = n
					pai[i - F - 1] = i
					filas[n].append(i - F - 1)
					faltam += 1
		faltam -= fila.size()
		fila.clear()
		d += 1
