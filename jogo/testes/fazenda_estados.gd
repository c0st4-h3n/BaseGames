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
	match x[0].rstrip("0123456789"):
		"virada":                                   # virada15: a manha do dia 15
			m.relogio.dia = int(x[0].trim_prefix("virada")) - 1
			Vila_.dar(m, {milho = 12}, 246)
			m.economia.sementes.milho = 7 if x.size() > 1 else 0
			m.dormir()
			jogo.hud.recado(jogo._resumo[0], 60.0)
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
				jogo.hud.mostrar_segunda("presentear", "Presente")
				m.relogio.passos = 2500
				jogo._avisou_noite = true
			elif x[1] == "estacao":
				m.relogio.dia = 15
				jogo.hud._virou = true
				jogo.hud._mostrar_estacao()
			elif x[1] == "maquina":             # abastecer no botao grande, receitas no pequeno
				rica(m)
				m.economia.pecas.forno = 1
				m.construir("forno", Vector2i(22, 12))
				jogo.heroi.levar(Obras.meio(m.obras.em(Vector2i(22, 12))) + Vector2(0.0, 1.5))
			elif x[1] == "bicho":
				m.economia.pecas.galinheiro = 1
				m.construir("galinheiro", Vector2i(22, 10))
				jogo.heroi.levar(Vector2(7.0, 0.7))
				jogo.heroi._giro = PI
		"caixote":
			var aba := StringName(x[1]) if x.size() > 1 else &"vender"
			var como := x[2] if x.size() > 2 else "cheio"
			Vila_.morar(m, Vila_.TODOS, 2, 26 if como != "comeco" else 3)
			if como == "cheio":
				rica(m)
				Vila_.pedido(m, "angola", "milho", 6)
				Vila_.pedido(m, "capivara", "chips", 2)
				for id: String in ["queijo", "milho", "pizza", "bolo", "uva", "geleia"]:
					for quem: String in Vila_.TODOS:
						m.vila.estado[quem].provou[id] = 1
				var k := 0
				for y in 6:
					for z in 16:
						k += 1
						if k <= 60:
							m.cultivos.abrir(Vector2i(50 + z, 40 + y))
				m.economia.terra = 72
				for t: Dictionary in Ajustes.terras().slice(0, 5):
					m.terras.vivas[t.id] = true
			elif como == "vazio":
				nada(m)
			jogo.caixote.abrir({aba = aba})
			jogo._abriu_painel()
			if x.size() > 3:
				for i in 30:
					await jogo.get_tree().process_frame
				jogo.caixote._vender_um(1, x[3])
		"construir":                                # construir-aba-como-peca-cor; construir20-aba: no dia 20
			var como := x[2] if x.size() > 2 else "cheio"
			Vila_.morar(m, ["capivara", "tamandua", "tucano", "sapo"], 2, 10 if x[0] == "construir" else int(x[0].trim_prefix("construir")))
			if como == "cheio":
				rica(m)
			elif como == "pouco":
				Vila_.dar(m, {muda = 1, ferragem = 1}, 130)
			var peca := x[3].replace(".", "_") if x.size() > 3 else ""
			jogo.construir.abrir(jogo.heroi.lugar(), x[1], peca if x.size() < 6 else "")
			jogo._abriu_painel()
			if x.size() > 5:                     # construir-aba-como-peca-0-loja: a peca na roda, e nao na mao
				jogo.construir.painel.loja._trocar_aba(x[1], peca)
				if x[5] == "arrumar":
					jogo.construir._ao_chao()
			elif x.size() > 4:
				jogo.construir.painel._abrir_cores()
				jogo.construir._pintar(int(x[4]))
		"maquina":                                  # maquina-forno-como[-receita fixa]
			var como := x[2] if x.size() > 2 else "cheio"
			Vila_.morar(m, ["capivara", "tamandua"] if como != "comeco" else ["tamandua"], 2 if como != "longe" else 4, 10)
			if como == "cheio":
				rica(m)
			elif como == "comeco":
				nada(m)
				Vila_.dar(m, {abobora = 1, fuba = 3}, 60)
			m.economia.pecas[x[1]] = 1
			m.construir(x[1], Vector2i(22, 12))
			var o := m.obras.em(Vector2i(22, 12))
			if como == "cheio":
				m.abastecer(o.q)
				for i in 240:
					m.producao.passo()
			if x.size() > 3:
				m.escolher(o.q, x[3])
			maquina(jogo).abrir({q = o.q})
			jogo._abriu_painel()
		"laboratorio":                              # laboratorio-como[-pesquisa][-ja]
			var como := x[1] if x.size() > 1 else "comeco"
			for p in m.ajustes.pesquisas:
				m.economia.sabe.erase(p.id)
			Vila_.morar(m, ["capivara"], 1, 5)
			match como:
				"comeco": Vila_.dar(m, {fuba = 3, milho = 4}, 60)
				"meio":
					for id: String in ["forno", "esteira", "irrigador", "virote"]:
						m.economia.sabe[id] = true
					Vila_.dar(m, {broa = 2, milho = 9, doce = 1, raspa = 5}, 400)
				"tudo": rica(m)
			m.mudou_bolsa.emit()
			if not jogo.laboratorio.pediu.is_connected(jogo._pediu):
				jogo.laboratorio.pediu.connect(jogo._pediu)
			jogo.laboratorio.abrir()
			jogo._abriu_painel()
			if x.size() > 2:
				jogo.laboratorio._escolher(x[2])
			if x.size() > 3:
				for i in 20:
					await jogo.get_tree().process_frame
				jogo.laboratorio._ao_pesquisar()
		"pausa":
			jogo.pausa.abrir(x.size() > 1)
			jogo._abriu_painel()
		"pergunta":
			jogo._abriu_painel()
			if x.size() > 1:
				jogo.pausa.abrir()
				jogo._pensar_em_recomecar()
			else:
				jogo.pergunta.abrir("Ainda tem 14 plantas com sede e um ataque hoje à noite.\nDormir assim mesmo?", "Vou regar", "Dormir")
		"manha":                                    # manha-ruim | manha-boa
			var frase := "Dia 12. 14 plantas cresceram, 6 no ponto de colher, 3 sem água não cresceram.\nApareceram pegadas secas na beirada de baixo da fazenda…"
			if x[1] == "ruim":
				m.vila.tarefas = {"tatu": Vector2i(22, 12), "capivara": Grade.NADA, "tamandua": Grade.NADA, "sapo": Grade.NADA}
				jogo.manha.abrir({plantas = 5, maquinas = 2, itens = 4, cercas = 3, enfeites = 2, cairam = 6, vieram = 14, raspas = 8, ajudas = 3, espantou = 2, levantou = 1, devolveu = 4}, m.ajustes, frase, m)
			else:
				jogo.manha.abrir({plantas = 0, maquinas = 0, itens = 0, cercas = 0, cairam = 4, vieram = 4}, m.ajustes, "Dia 5. 8 plantas cresceram.")
			jogo._abriu_painel()


## O painel das maquinas, posto na principal como as outras telas (a principal ainda nao o tem).
static func maquina(jogo: Node) -> PainelMaquina:
	if not jogo.telas.has(&"maquina"):
		var p := PainelMaquina.new()
		p.montar(jogo.mundo)
		p.fechou.connect(jogo._fechar_paineis)
		p.pediu.connect(jogo._pediu)
		jogo.hud.raiz.add_child(p)
		jogo.telas[&"maquina"] = p
	return jogo.telas[&"maquina"]
