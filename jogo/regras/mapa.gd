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
}
## A origem da esteira fica na ponta, nao no meio.
const CENTRO := {"Esteira": Vector2(2.0, 0.0), "Cerca": Vector2(0.6, 0.0)}

var dados: Dictionary
var grade := Grade.new()                        ## onde se pode construir
var chao := Grade.new()                         ## onde se pode pisar


func _init(arquivo := "res://arte/fazenda.json") -> void:
	dados = JSON.parse_string(FileAccess.get_file_as_string(arquivo))
	for i: Dictionary in dados.instancias:
		if BARRA.has(i.peca):
			var b := barra_de(i)
			grade.fechar_area(b.centro, b.meia, b.giro)
			chao.fechar_area(b.centro, b.meia * 0.9, b.giro, 0.12)
	grade.fechar_area(Vector2(dados.vaca[0], dados.vaca[1]), Vector2(0.5, 0.95), dados.vaca[2])
	chao.fechar_area(Vector2(dados.vaca[0], dados.vaca[1]), Vector2(0.4, 0.8), dados.vaca[2], 0.12)
	for q in Obras.quadrados(canto_caixote() + Vector2i(0, 1), Vector2i(2, 1)) + Obras.quadrados(canto_laboratorio() + Vector2i(0, 2), Vector2i(2, 1)):
		grade.reservar(q)
	grade.fechar_area(porta(), Vector2(0.9, 0.35), 0.0)


## Por onde se entra deste lado, com as terras que ja estao vivas.
static func vao(lado: int, terras: Terras) -> Rect2i:
	return VAOS_LONGE[lado] if terras != null and terras.vivas.has(Terras.VIZINHA[lado]) else VAOS[lado]


static func barra_de(i: Dictionary) -> Dictionary:
	var giro: float = i.giro
	return {centro = Vector2(i.x, i.z) + (CENTRO.get(i.peca, Vector2.ZERO) as Vector2).rotated(-giro), meia = (BARRA[i.peca] as Vector2) * float(i.escala), giro = giro}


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


## Um mundo novo nesta fazenda, com o que ela ja traz.
func mundo(ajustes: Ajustes) -> Mundo:
	var m := Mundo.new(ajustes, grade, chao)
	m.por_fixa(Obras.CAIXOTE, canto_caixote(), Vector2i(2, 1))
	m.por_fixa(Obras.LABORATORIO, canto_laboratorio(), Vector2i(2, 2))
	return m
