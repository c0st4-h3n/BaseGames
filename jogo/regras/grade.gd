class_name Grade
extends RefCounted
## O mapa em quadrados de 1 metro. Diz o que ocupa cada um e converte de metro para quadrado.
## A fazenda do comeco vai de (0, 0) a (31, 23), com o meio na origem do mundo. As terras novas ficam em volta dela,
## por isso um quadrado pode ter numero negativo: "nenhum" e Grade.NADA, nunca (-1, -1).

const FAZENDA := Vector2i(32, 24)               ## o pedaco que ja comeca vivo
const ORIGEM := Vector2i(-16, -12)              ## canto do mapa inteiro
const TAMANHO := Vector2i(64, 48)               ## o mapa inteiro, com todas as terras
const FIM := ORIGEM + TAMANHO                   ## um depois do ultimo
const NADA := Vector2i(-999, -999)
const RESERVADO := 128

var _fixo := PackedByteArray()                  ## quantas pecas fecham o quadrado (casa, arvore, lago...), mais RESERVADO se e so para passar


func _init() -> void:
	_fixo.resize(TAMANHO.x * TAMANHO.y)


static func centro(q: Vector2i) -> Vector2:
	return Vector2(q) - Vector2(FAZENDA) * 0.5 + Vector2(0.5, 0.5)


static func quadrado(p: Vector2) -> Vector2i:
	return Vector2i((p + Vector2(FAZENDA) * 0.5).floor())


static func dentro(q: Vector2i) -> bool:
	return q.x >= ORIGEM.x and q.y >= ORIGEM.y and q.x < FIM.x and q.y < FIM.y


## Lugar deste quadrado numa lista do mapa inteiro. So para quadrado de dentro.
static func indice(q: Vector2i) -> int:
	return (q.y - ORIGEM.y) * TAMANHO.x + q.x - ORIGEM.x


static func do_indice(i: int) -> Vector2i:
	return Vector2i(i % TAMANHO.x, i / TAMANHO.x) + ORIGEM


static func prender(q: Vector2i) -> Vector2i:
	return q.clamp(ORIGEM, FIM - Vector2i.ONE)


func livre(q: Vector2i) -> bool:
	return dentro(q) and _fixo[indice(q)] == 0


## Outra igual, para mexer sem mudar esta.
func copia() -> Grade:
	var g := Grade.new()
	g._fixo = _fixo.duplicate()
	return g


func fechar(q: Vector2i) -> void:
	if dentro(q):
		_fixo[indice(q)] += 1


## Uma das pecas que fechavam este quadrado saiu. Ele so abre quando sai a ultima.
func abrir(q: Vector2i) -> void:
	if dentro(q) and _fixo[indice(q)] % RESERVADO > 0:
		_fixo[indice(q)] -= 1


## Frente do caixote e do laboratorio: fica livre para a pessoa. Esteira pode, porque da para andar por cima.
func reservar(q: Vector2i) -> void:
	if dentro(q):
		_fixo[indice(q)] |= RESERVADO


func reservado(q: Vector2i) -> bool:
	return dentro(q) and _fixo[indice(q)] == RESERVADO


## Fecha todo quadrado que encosta num retangulo girado.
func fechar_area(meio: Vector2, meia: Vector2, giro: float, folga := 0.42) -> void:
	for q in _da_area(meio, meia, giro, folga):
		fechar(q)


## Desfaz um `fechar_area` com os mesmos numeros.
func abrir_area(meio: Vector2, meia: Vector2, giro: float, folga := 0.42) -> void:
	for q in _da_area(meio, meia, giro, folga):
		abrir(q)


static func _da_area(meio: Vector2, meia: Vector2, giro: float, folga: float) -> Array[Vector2i]:
	var r: Array[Vector2i] = []
	var alcance := Vector2.ONE * (meia.length() + 1.0)
	var a := quadrado(meio - alcance)
	var b := quadrado(meio + alcance)
	for y in range(a.y, b.y + 1):
		for x in range(a.x, b.x + 1):
			var l := (centro(Vector2i(x, y)) - meio).rotated(giro).abs() - meia
			if l.x < folga and l.y < folga:
				r.append(Vector2i(x, y))
	return r
