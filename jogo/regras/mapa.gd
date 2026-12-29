class_name Mapa
extends RefCounted
## A fazenda vazia, lida do arquivo de posicoes da arte: o que barra, onde ficam as coisas e por onde os Ressecados entram.
## Nao desenha nada, entao os testes simulam a fazenda de verdade sem tela.

enum Lado { CIMA, DIREITA, BAIXO, ESQUERDA }

const NOMES := ["por cima", "pela direita", "por baixo", "pela esquerda"]
const RUMO: Array[Vector2] = [Vector2.UP, Vector2.RIGHT, Vector2.DOWN, Vector2.LEFT]
## O vao entre as arvores em cada lado, em quadrados: o da fazenda do comeco e o da terra daquele lado, depois de viva.
const VAOS: Array[Rect2i] = [Rect2i(18, 0, 3, 1), Rect2i(31, 9, 1, 5), Rect2i(18, 23, 4, 1), Rect2i(0, 8, 1, 4)]
const VAOS_LONGE: Array[Rect2i] = [Rect2i(18, -12, 3, 1), Rect2i(47, 9, 1, 5), Rect2i(18, 35, 4, 1), Rect2i(-16, 8, 1, 4)]

## Meia largura e meia profundidade do que barra o caminho.
const BARRA := {
	"Casa": Vector2(2.15, 1.6), "Moinho": Vector2(0.6, 0.55), "Torre": Vector2(0.75, 0.75), "Esteira": Vector2(2.0, 0.4),
	"Ipe": Vector2(0.3, 0.3), "Mangueira": Vector2(0.3, 0.3), "Arvore": Vector2(0.3, 0.3), "Arbusto": Vector2(0.45, 0.45),
	"Pedra": Vector2(0.3, 0.3), "Cerca": Vector2(0.65, 0.12), "Lampiao": Vector2(0.12, 0.12), "Lago": Vector2(1.9, 1.05),
	"Caixote": Vector2(0.95, 0.42), "Laboratorio": Vector2(0.88, 0.8),
	"Rochedo": Vector2(0.95, 0.75), "Barranco": Vector2(4.35, 0.57), "Poca": Vector2(1.1, 0.7), "Taboa": Vector2(0.28, 0.22),
	"Fardo_redondo": Vector2(0.52, 0.5), "Carroca": Vector2(0.72, 0.3), "Tronco_caido": Vector2(1.0, 0.24),
}
## O mesmo para o que so existe na terra seca: vale enquanto ela esta em obra.
const BARRA_SECA := {
	"Seco_moita": Vector2(0.32, 0.32), "Seco_tronco_0": Vector2(0.28, 0.28), "Seco_tronco_1": Vector2(0.28, 0.28), "Seco_tronco_2": Vector2(0.35, 0.3),
	"Seco_tronco_3": Vector2(1.05, 0.28), "Seco_pedra_0": Vector2(0.38, 0.34), "Seco_pedra_1": Vector2(0.34, 0.34), "Seco_pedra_2": Vector2(0.4, 0.32),
}
## A origem da esteira fica na ponta, nao no meio.
const CENTRO := {"Esteira": Vector2(2.0, 0.0), "Cerca": Vector2(0.6, 0.0)}
## O que nao cabe num retangulo so: [meio, meia, meio, meia...], no eixo da peca. No lago fica livre a passagem da ponte.
const PARTES := {
	"Lago_grande": [Vector2(-2.95, 0.0), Vector2(1.65, 1.5), Vector2(-2.7, 0.0), Vector2(0.95, 2.1), Vector2(2.6, 0.0), Vector2(2.1, 1.45), Vector2(2.6, 0.0), Vector2(1.2, 2.2)],
	"Nascente": [Vector2(-0.1, -1.25), Vector2(1.55, 0.6), Vector2(0.0, 0.1), Vector2(1.15, 0.95), Vector2(1.7, 1.0), Vector2(0.7, 0.5), Vector2(2.75, 1.65), Vector2(0.65, 0.45), Vector2(3.6, 2.4), Vector2(0.35, 0.3)],
	"Portao": [Vector2(-1.22, 0.0), Vector2(0.26, 0.24), Vector2(1.22, 0.0), Vector2(0.26, 0.24)],
}
## Da para passar por cima, mas nao para construir.
const SO_OBRA := {"Ponte": Vector2(0.7, 1.6)}
const PISO := 0.9                               ## quem anda passa mais rente do que quem constroi
const FOLGA := 0.12

static var _lidos: Dictionary[String, Dictionary] = {}

var dados: Dictionary
var grade := Grade.new()                        ## onde se pode construir
var chao := Grade.new()                         ## onde se pode pisar
var seco := Grade.new()                         ## onde se pode pisar numa terra em obra


func _init(arquivo := "res://arte/fazenda.json") -> void:
	dados = ler(arquivo)
	for i: Dictionary in dados.instancias:
		if conta(i):
			for b in barras_de(i):
				grade.fechar_area(b.centro, b.meia, b.giro)
				chao.fechar_area(b.centro, b.meia * PISO, b.giro, FOLGA)
			if SO_OBRA.has(i.peca):
				grade.fechar_area(Vector2(i.x, i.z), SO_OBRA[i.peca] * float(i.escala), i.giro)
		elif i.get("quando") == "seca":
			for b in barras_secas(i):
				seco.fechar_area(b.centro, b.meia * PISO, b.giro, FOLGA)
	var c: Array = dados.get("catavento", dados.get("vaca", [])) # o que avisa do ataque
	if c.size() >= 3:
		grade.fechar_area(Vector2(c[0], c[1]), Vector2(0.5, 0.95), c[2])
		chao.fechar_area(Vector2(c[0], c[1]), Vector2(0.4, 0.8), c[2], FOLGA)
	var livres := Obras.quadrados(canto_caixote() + Vector2i(0, 1), Vector2i(2, 1)) + Obras.quadrados(canto_laboratorio() + Vector2i(0, 2), Vector2i(2, 1))
	if dados.get("lugares", {}).has("portao"):  # embaixo do arco passa a vila inteira
		livres += Obras.quadrados(Grade.quadrado(Vector2(dados.lugares.portao[0], dados.lugares.portao[1])) - Vector2i(1, 2), Vector2i(3, 4))
	for q in livres:
		grade.reservar(q)
	grade.fechar_area(porta(), Vector2(0.9, 0.35), 0.0)


## Por onde se entra deste lado, com as terras que ja estao vivas.
static func vao(lado: int, terras: Terras) -> Rect2i:
	return VAOS_LONGE[lado] if terras != null and terras.vivas.has(Terras.VIZINHA[lado]) else VAOS[lado]


## O arquivo de posicoes, lido uma vez so: e grande e varias partes do jogo olham para ele. Ninguem muda o que vem daqui.
static func ler(arquivo: String) -> Dictionary:
	if not _lidos.has(arquivo):
		_lidos[arquivo] = JSON.parse_string(FileAccess.get_file_as_string(arquivo))
	return _lidos[arquivo]


## Esta peca barra alguma coisa? A que so existe na terra seca some quando ela revive, e a moldura fica fora do mapa.
static func conta(i: Dictionary) -> bool:
	return i.get("quando", "viva") != "seca" and (i.has("terra") or _na_fazenda(i))


static func _na_fazenda(i: Dictionary) -> bool:
	return absf(i.x) <= Grade.FAZENDA.x * 0.5 and absf(i.z) <= Grade.FAZENDA.y * 0.5


## Todos os retangulos que barram o caminho nesta peca.
static func barras_de(i: Dictionary) -> Array[Dictionary]:
	var lista: Array[Dictionary] = []
	if BARRA.has(i.peca):
		lista.append(barra_de(i))
	var partes: Array = PARTES.get(i.peca, [])
	for k in range(0, partes.size(), 2):
		lista.append({centro = Vector2(i.x, i.z) + (partes[k] as Vector2).rotated(-float(i.giro)) * float(i.escala), meia = (partes[k + 1] as Vector2) * float(i.escala), giro = float(i.giro)})
	return lista


static func barra_de(i: Dictionary) -> Dictionary:
	var giro: float = i.giro
	return {centro = Vector2(i.x, i.z) + (CENTRO.get(i.peca, Vector2.ZERO) as Vector2).rotated(-giro), meia = (BARRA[i.peca] as Vector2) * float(i.escala), giro = giro}


## O que barra numa terra em obra: o tronco e a pedra secos, alem da cerca e do barranco de sempre.
static func barras_secas(i: Dictionary) -> Array[Dictionary]:
	if BARRA_SECA.has(i.peca):
		return [{centro = Vector2(i.x, i.z), meia = (BARRA_SECA[i.peca] as Vector2) * float(i.escala), giro = float(i.giro)}]
	return barras_de(i)


## Onde esta a primeira peca com este nome, em metros.
func lugar(peca: String) -> Vector2:
	for i: Dictionary in dados.instancias:
		if i.peca == peca:
			return Vector2(i.x, i.z)
	return Vector2.ZERO


func porta() -> Vector2:
	return lugar("Casa") + Vector2(0, 2.1)


func canto_caixote() -> Vector2i:
	return Grade.quadrado(lugar("Caixote") + Vector2(-0.5, 0))


func canto_laboratorio() -> Vector2i:
	return Grade.quadrado(lugar("Laboratorio") + Vector2(-0.5, -0.5))


## Um mundo novo nesta fazenda, com o que ela ja traz. O terreno e copia: o que se derruba num mundo continua de pe nos outros.
func mundo(ajustes: Ajustes) -> Mundo:
	var m := Mundo.new(ajustes, grade.copia(), chao.copia())
	m.seco = seco.copia()
	m.objetos.montar(dados.instancias)
	m.por_fixa(Obras.CAIXOTE, canto_caixote(), Vector2i(2, 1))
	m.por_fixa(Obras.LABORATORIO, canto_laboratorio(), Vector2i(2, 2))
	return m
