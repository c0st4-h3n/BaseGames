class_name Campo
extends RefCounted
## Distancia de cada quadrado ate o alvo mais perto, contando os desvios. Quem anda so desce para o vizinho menor.
## Um campo serve para todos os inimigos do mesmo tipo, entao 18 custam quase o mesmo que 1.

const LONGE := 1 << 28
const RETO := 10
const TORTO := 14                               ## diagonal
const VIZINHOS: Array[Vector2i] = [Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0), Vector2i(0, -1), Vector2i(1, 1), Vector2i(-1, 1), Vector2i(-1, -1), Vector2i(1, -1)]
const L := Grade.TAMANHO.x
const A := Grade.TAMANHO.y

var dist := PackedInt32Array()
var _peso: PackedInt32Array


## `peso`: quanto custa entrar em cada quadrado. 0 = nao entra; 1 = chao; mais = cerca.
func _init(peso: PackedInt32Array, alvos: Array[Vector2i]) -> void:
	_peso = peso
	dist.resize(L * A)
	dist.fill(LONGE)
	# fila por distancia (Dial): sem arvore nem ordenacao, porque os custos sao inteiros pequenos
	var filas: Array[PackedInt32Array] = [PackedInt32Array()]
	for q in alvos:
		var i := Grade.indice(q)
		if dist[i] != 0:
			dist[i] = 0
			filas[0].append(i)
	var d := 0
	while d < filas.size():
		for i in filas[d]:
			if dist[i] != d:
				continue
			var x := i % L
			var y := i / L
			for k in 8:
				var v := VIZINHOS[k]
				var nx := x + v.x
				var ny := y + v.y
				if nx < 0 or ny < 0 or nx >= L or ny >= A:
					continue
				var j := ny * L + nx
				# o caminho e do vizinho ate aqui: paga para entrar aqui, e por isso a cerca pesa em quem a atravessa
				if peso[j] == 0 or (k > 3 and (peso[y * L + nx] != 1 or peso[ny * L + x] != 1 or peso[i] != 1 or peso[j] != 1)):
					continue
				var n := d + (RETO if k < 4 else TORTO) + (maxi(peso[i], 1) - 1) * RETO
				if n < dist[j]:
					dist[j] = n
					while filas.size() <= n:
						filas.append(PackedInt32Array())
					filas[n].append(j)
		d += 1


func em(q: Vector2i) -> int:
	return dist[Grade.indice(q)] if Grade.dentro(q) else LONGE


## O proximo quadrado do caminho. O proprio, se ja chegou ou se nao tem caminho.
func proximo(q: Vector2i) -> Vector2i:
	var melhor := q
	var menor := em(q)
	if menor == 0:
		return q
	var i := Grade.indice(q)
	for k in 8:
		var v := q + VIZINHOS[k]
		if not Grade.dentro(v):
			continue
		var j := Grade.indice(v)
		if _peso[j] == 0 and dist[j] != 0:
			continue
		if k > 3 and (_peso[Grade.indice(Vector2i(v.x, q.y))] != 1 or _peso[Grade.indice(Vector2i(q.x, v.y))] != 1 or _peso[i] != 1 or _peso[j] != 1):
			continue
		var c := dist[j] + (RETO if k < 4 else TORTO) + (maxi(_peso[j], 1) - 1) * RETO
		if dist[j] < LONGE and (c < menor or (melhor == q and c == menor)):
			menor = c
			melhor = v
	return melhor
