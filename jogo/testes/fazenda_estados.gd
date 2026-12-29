extends RefCounted
## Monta a fazenda em cada situacao, para os testes das telas e para as fotos. `cena` tambem abre a tela e mexe nela.

const Vila_ := preload("res://testes/vila_estados.gd")


static func recorte(jogo: Node, lado: int) -> void:
	Vila_.recorte(jogo, lado)


## De tudo um pouco: os 47 itens, dinheiro e todas as pesquisas.
static func rica(m: Mundo, moedas := 12480) -> void:
	var k := 0
	for id in m.ajustes.itens():
		m.economia.mochila[id] = [12, 3, 137, 1, 24][k % 5]
		k += 1
	for p in m.ajustes.pesquisas:
		m.economia.sabe[p.id] = true
	for c in m.ajustes.cultivos:
		m.economia.sementes[c.id] = 7
	m.economia.moedas = moedas
	m.mudou_bolsa.emit()


static func nada(m: Mundo) -> void:
	for id in m.economia.mochila:
		m.economia.mochila[id] = 0
		m.economia.caixote[id] = 0
	for id in m.economia.sementes:
		m.economia.sementes[id] = 0
	m.economia.moedas = 0
	m.mudou_bolsa.emit()


static func cena(jogo: Node, nome: String) -> void:
	var m: Mundo = jogo.mundo
	var x := nome.split("-")
	match x[0]:
		"hud":
			m.relogio.dia = 5
			if x.size() == 1:
				Vila_.dar(m, {milho = 12, repolho = 3}, 246)
				m.economia.sementes.milho = 7
				Vila_.pedido(m, "angola", "milho", 3)
				m.mudou_bolsa.emit()
			elif x[1] == "vazio":
				nada(m)
			elif x[1] == "cheio":
				rica(m, 12480)
				m.relogio.dia = 28
				jogo._escolher("tomate")
			elif x[1] == "aviso":
				m.semente = 7
				m.relogio.dia = Ataque.dia_do(7, 2)
				jogo._avisar_ataque()
				jogo.guia.feitos.clear()
			elif x[1] == "recado":
				jogo.hud.recado("Está anoitecendo e eles vêm aí. Última chance de reforçar!", 60.0)
				jogo.hud.mostrar_segunda("presentear", "Presentear")
				m.relogio.passos = 2500
				jogo._avisou_noite = true
			elif x[1] == "bicho":
				m.economia.pecas.galinheiro = 1
				m.construir("galinheiro", Vector2i(22, 10))
				jogo.heroi.levar(Vector2(7.0, 0.7))
				jogo.heroi._giro = PI
