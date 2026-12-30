extends RefCounted
## Monta a vila em cada situacao, para os testes das telas e para as fotos. `cena` tambem abre a tela e mexe nela.

const TODOS := ["capivara", "tatu", "angola", "tamandua", "quati", "arara", "tucano", "sapo", "preguica", "onca", "jabuti", "lobo", "joao", "galinha", "vaca", "ovelha"]
const LUGAR := Vector2(12, 12)                  ## onde o vizinho estaria, para a camera das fotos


## Esta gente morando aqui, com esta amizade. As casas ficam em volta, onde cabem.
static func morar(m: Mundo, quem: Array, nivel := 1, dia := 20) -> void:
	m.relogio.dia = dia
	m.com_ataques = false
	m.vila.esperando = ""
	m.vila.cartas.clear()
	for id: String in ["mesa", "banca"]:
		if m.obras.todas(id).is_empty():
			_por(m, id)
	for id: String in quem:
		if m.vila.casa_de(id) == Grade.NADA:
			_por(m, "casa_" + id)
		m.vila.estado[id] = Vila._novo(dia - 3)
		m.vila.estado[id].conheceu = true
		m.vila.estado[id].pontos = Vila.PONTOS[nivel]
		m.vila.estado[id].carta = nivel
		m.vila.niveis[id] = nivel
		m.vila.album.vizinhos[id] = dia - 3
	m.vila._por_em_ordem()                      # como a vila deixa quando alguem chega: a ordem desempata o jantar
	m.mudou_bolsa.emit()


static func _por(m: Mundo, id: String) -> void:
	var lado := m.ajustes.construcao(id).lado
	for y in range(-12, 36):
		for x in range(-16, 48):
			var q := Vector2i(x, y)
			var livre := true
			for i in lado:
				for j in lado:
					livre = livre and not m.obras.tem(q + Vector2i(i, j)) and not m.cultivos.tem(q + Vector2i(i, j))
			if livre and not Rect2i(4, 4, 24, 16).has_point(q):
				m.obras.por(id, q, Vector2i(lado, lado))
				return


static func dar(m: Mundo, itens: Dictionary, moedas := 0) -> void:
	for id: String in itens:
		m.economia.mochila[id] = itens[id]
	if moedas > 0:
		m.economia.moedas = moedas
	m.mudou_bolsa.emit()


static func pedido(m: Mundo, de: String, item: String, n: int, prazo := 1, moedas := 120, premio := {}) -> Dictionary:
	var p := {de = de, item = item, n = n, ate = m.relogio.dia + prazo, prazo = prazo, moedas = moedas, premio = premio, texto = 0, desde = m.relogio.dia, dito = true}
	m.vila.pedidos.append(p)
	return p


static func recorte(jogo: Node, lado: int) -> void:
	for r: Node in jogo.find_children("*", "MarginContainer", true, false):
		if r is Recorte:
			r.add_theme_constant_override(&"margin_left", lado)
			r.add_theme_constant_override(&"margin_right", lado)


## Uma vila cheia de vida, para ver as telas cheias.
static func cheia(m: Mundo, nivel := 2) -> void:
	morar(m, TODOS, nivel, 26)
	m.com_ataques = true
	var v := m.vila
	var k := 0
	for id in m.ajustes.itens():
		m.economia.mochila[id] = [12, 3, 7, 1, 24][k % 5]
		k += 1
	m.economia.moedas = 1240
	for id: String in TODOS:
		var g := m.ajustes.morador(id)
		v.estado[id].pontos += 2 + TODOS.find(id) % 4
		v.estado[id].provou = {}
		for i: String in g.ama.slice(0, 2) + g.gosta.slice(0, 2):
			v.estado[id].provou[i] = true
	for id: String in ["capivara", "tatu", "angola", "sapo", "arara", "lobo", "onca"]:
		v.banca[m.ajustes.morador(id).produz] = 2 + TODOS.find(id) % 3
	pedido(m, "capivara", "suco_melancia", 5, 0, 148, {"pao": 1})
	pedido(m, "tatu", "milho", 6, 2, 96)
	pedido(m, "arara", "palha", 4, 3, 90, {"linha": 1})
	for x: Array in [["trigo", 24, 1200, false], ["queijo", 6, 640, true]]:
		v.encomendas.append({item = x[0], n = x[1], moedas = x[2], ate = m.relogio.dia + 4, prazo = 4, selos = ceili(x[1] / 10.0), aceita = x[3]})
	m.economia.mochila["ferragem"] = 44         # tem de sobra: quem faz vai ajudar outro
	v._nova_loja()
	for c in m.ajustes.cultivos.slice(0, 7):
		v.album.plantas[c.id] = 3
	for i in m.ajustes.derivados.slice(0, 9):
		if i.grupo in ["criacao", "feito"]:
			v.album.receitas[i.id] = 4
	v.album.festas = {"flores": 14}
	v.album.historias = 4
	v.album.segredos = 1
	for x: Array in [["capivara", "nivel_1"], ["tamandua", "nivel_5"], ["angola", "nivel_2"], ["cidade", "encomendas"], ["quati", "nivel_1"]]:
		v._escrever(x[0], x[1], {"cupom": 2})
	v.cartas[0].lida = true
	m.mudou_bolsa.emit()


## As cenas das fotos: nome -> abre, mexe e deixa parado. Cada uma comeca de uma partida nova.
static func cena(jogo: Node, nome: String) -> void:
	var m: Mundo = jogo.mundo
	var t: SceneTree = jogo.get_tree()
	var v := m.vila
	var p := nome.split("-")
	var c: PainelConversa = jogo.telas[&"conversa"]
	var mesa: PainelMesa = jogo.telas[&"mesa"]
	var cad: PainelCaderno = jogo.telas[&"caderno"]
	match p[0]:
		"portao":
			v.esperando = "capivara"
			jogo._abrir_tela(&"conversa", {id = "capivara"})
			await _ler_tudo(c, p.size() < 2)
		"conversa":                              # conversa-<id>[-escolhas|-longa|-niv]
			cheia(m, 2)
			var d := {id = p[1]}
			if p.size() > 3:
				d.onde = LUGAR
			jogo._abrir_tela(&"conversa", d)
			match p[2] if p.size() > 2 else "":
				"escolhas": await _ler_tudo(c)
				"recado":
					await _ler_tudo(c)
					for i in 40:
						await t.process_frame
					c._entregar(c._pedido(), c.botoes[&"entregar"])
				"longa":
					c._fila.clear()
					c._dizer(mais_comprido(p[1]))
					c._letras = 9999.0
				"nivel":
					c._fila.clear()
					c._festejar(int(p[3]) if p.size() > 3 else 3)
		"presente", "loja", "feira", "encomendas", "pintar":
			cheia(m, 2)
			if p[0] == "feira":
				m.relogio.dia = 27
			var quem: String = {"loja": "quati", "feira": "quati", "encomendas": "angola", "pintar": "tucano"}.get(p[0], "capivara")
			if p.size() > 1 and p[1] == "vazia":
				for id in m.economia.mochila:
					m.economia.mochila[id] = 0
				m.economia.moedas = 5
				v.loja.clear()
				v.encomendas.clear()
			jogo._abrir_tela(&"conversa", {id = quem})
			await _ler_tudo(c)
			c._abrir_bandeja(StringName(p[0]))
			if p[0] == "presente" and p.size() == 1:
				(c.bandejas[&"presente"] as VilaPresente).escolher("pao_de_queijo")
			if p.size() > 1 and p[1] == "deu":
				(c.bandejas[&"presente"] as VilaPresente).escolher("milho")
				(c.bandejas[&"presente"] as VilaPresente)._dar()
				await t.create_timer(0.5).timeout
		"historia":
			cheia(m, 2)
			v.album.historias = 2 if p.size() > 1 else 5
			jogo._abrir_tela(&"conversa", {id = "jabuti"})
			await _ler_tudo(c)
			c._usar("historia")
		"mesa", "banca", "festa":
			if p.size() > 1 and p[1] == "poucos":
				morar(m, ["capivara", "tatu", "angola"], 1, 6)
				v.niveis["angola"] = 0
				v.estado["angola"].pontos = 0
				dar(m, {"milho": 8, "repolho": 3, "fuba": 2})
			elif p.size() > 1 and p[1] == "vazia":
				if p[0] == "mesa":
					morar(m, [], 1, 6)
				else:
					morar(m, ["capivara", "tatu", "angola"], 1, 6)
			else:
				cheia(m, 3)
			if p[0] == "festa":
				m.relogio.dia = 28
				var f := Calendario.festa(28)
				v.festa = {id = f.id, porcoes = 7, meta = int(f.pede.porcoes), venceu = false}
			jogo._abrir_tela(&"mesa", {aba = StringName(p[0])})
			if p[0] == "mesa" and p.size() > 1 and p[1] != "vazia":
				mesa._por("milho", 2)
			elif p[0] == "mesa" and p.size() == 1:
				for id: String in ["pao_de_queijo", "pizza", "torta", "milho"]:
					mesa._por(id, 2)
			if p.size() > 1 and p[1] == "ganha":
				for id: String in ["melancia", "suco_melancia", "compota", "abacaxi"]:
					if not m.vila.festa.venceu:
						mesa._levar_na_festa(id, 99)
			if p.size() > 1 and p[1] == "serve":
				mesa._para_que(p[2])
		"album":                                 # album-<pagina>-<vazia|meio|cheia>[-<quanto rolou>[-<id da figurinha tocada>]]
			if p[2] != "vazia":
				cheia(m, 2)
				ter(m, 2 if p[2] == "meio" else 1)
			jogo._abrir_tela(&"caderno", {aba = &"album", id = p[1]})
			(cad.paginas[&"album"] as VilaPagAlbum)._montar()
			if p.size() > 3:
				await t.process_frame
				await t.process_frame
				(cad.paginas[&"album"].get_child(0) as ScrollContainer).scroll_vertical = int(p[3])
			if p.size() > 4:
				jogo.hud.recado(VilaPecas.de_onde(m, m.ajustes.roupa(p[4]) if p[1] == "roupas" else m.ajustes.construcao(p[4])))
		"caderno":                               # caderno-<aba>[-inicio|-<id>]
			if p.size() > 2 and p[2] == "inicio":
				pass
			else:
				cheia(m, 2)
				m.terras.vivas["sul"] = true
				m.terras.vivas["leste"] = true
			var d := {aba = StringName(p[1])}
			if p.size() > 2 and p[2] not in ["inicio", "abre", "revive"]:
				d.id = p[2]
			jogo._abrir_tela(&"caderno", d)
			for i in int(p[3]) if p.size() > 3 and p[1] == "ano" else 0: # caderno-ano-abre-<estacoes para a frente>
				(cad.paginas[&"ano"] as VilaPagAno)._andar(1)
			if p.size() > 2 and p[1] == "cartas" and p[2] == "abre":
				(cad.paginas[&"cartas"] as VilaPagCartas).abrir_carta(1)
			if p.size() > 2 and p[2] == "revive":   # precisa das regras de reviver; caderno-terras-revive-<quadros depois>
				dar(m, {"muda": 99, "ferragem": 99, "palha": 99, "mapinha": 99}, 99999)
				var g: VilaPagTerras = cad.paginas[&"terras"]
				g.escolher("oeste")
				g._reviver("oeste")
				for i in int(p[3]) if p.size() > 3 else 0:
					await t.process_frame


## De cada `salto` roupas e enfeites, um.
static func ter(m: Mundo, salto: int) -> void:
	for i in range(0, m.ajustes.roupas.size(), salto):
		m.aparencia.armario[m.ajustes.roupas[i].id] = true
	var enfeites := m.ajustes.construcoes.filter(func(c: Construcao) -> bool: return c.tipo == "enfeite")
	for i in range(0, enfeites.size(), salto):
		m.economia.pecas[enfeites[i].id] = 1
	m.mudou_bolsa.emit()


## Passa todos os baloes ate as escolhas.
static func _ler_tudo(c: PainelConversa, tudo := true) -> void:
	for i in 12:
		if not tudo and c._fila.is_empty():
			break
		c._letras = 9999.0
		await c.get_tree().process_frame
		await c.get_tree().process_frame
		if c._mais.visible:
			c._avancar()
		elif not c.escrevendo():
			break


## O balao mais comprido que este vizinho tem em qualquer fala.
static func mais_comprido(id: String) -> String:
	var melhor := ""
	for t in baloes(id):
		if t.length() > melhor.length():
			melhor = t
	return melhor


static func baloes(id: String) -> Array[String]:
	var r: Array[String] = []
	_juntar(JSON.parse_string(FileAccess.get_file_as_string("res://dados/falas/%s.json" % id)), r)
	return r


static func _juntar(x: Variant, r: Array[String]) -> void:
	if x is Dictionary:
		for k: Variant in x:
			if k == "texto" and x[k] is Array:
				for t: Variant in x[k]:
					r.append(str(t))
			else:
				_juntar(x[k], r)
	elif x is Array:
		for y: Variant in x:
			_juntar(y, r)
