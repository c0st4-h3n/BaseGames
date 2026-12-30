extends "res://testes/jogo_base.gd"
## As familias na vila e o Joao trabalhando: quem ja chegou, o posto de cada um, as brincadeiras, a frase de quem e tocado, e o servico dele.

const MAES := ["galinha", "vaca", "ovelha"]
const QUEM := ["joao", "galinha", "vaca", "ovelha", "capivara", "sapo"]
var Fotos: GDScript = load("res://testes/foto_vizinhos.gd")
var vv: VilaViva
var m: Mundo


## Uma vila com as tres familias. `a` sao as chaves de `foto_vizinhos.situar`.
func _vila(hora: float, a := {}, quem := QUEM, dia := 22) -> void:
	await _abrir()
	jogo.set_process(false)
	m = jogo.mundo
	vv = jogo.vila_viva
	Fotos.povoar(jogo, quem, 2, dia, [["mesa", Vector2(0, 17)], ["banco_tronco", Vector2(4, 18)]])
	Fotos.situar(m, a)
	_na_hora(hora)
	Fotos.camera(jogo, Vector2(0, 14), 60.0)


func _na_hora(hora: float) -> void:
	m.relogio.passos = int(hora * m.relogio.duracao_dia)
	vv.refazer()


func _batidas(n: int) -> void:
	for i in n:
		Compasso.n += 1
		Compasso.bateu.emit(Compasso.n)


## Quem anda nao atravessa parede, agua nem arvore. Com folga: encostar no lote pode.
func _dentro_de_algo(id: String) -> String:
	var v := vv.corpo(id)
	if vv.sei[id].dentro or not v.visible or v.sentado or v.no_lugar or v.chao > 0.05 or (not v.fila.is_empty() and v.fila[0].faz == &"pular"):
		return ""
	var p := v.lugar()
	if not p.is_finite():
		return "sumiu"
	if vv.roteiro._no_lote(id, p):
		return ""
	var obra := ""
	for x: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]:
		var o: Dictionary = m.obras.em(Grade.quadrado(p + x * 0.4))
		if o.is_empty() or m.pisavel(o) or o.id in ["cerca", "amarelinha"] or TrabalhoVivo.e(o):
			return "dentro do cenario" if jogo.cenario.dentro(p, -0.12) and m.obras.em(Grade.quadrado(p)).is_empty() else ""
		obra = "dentro de " + o.id
	return obra


# ------------------------------------------------------------------ o corpo
func teste_o_corpo_do_parente() -> void:
	for e: String in MAES:
		var antes := INF
		for p: Dictionary in Ajustes.familias()[e].parentes:
			var mae := Vizinho.new()
			var v := Vizinho.new()
			add_child(mae)
			add_child(v)
			mae.montar(e)
			v.montar(e, VizinhoFamilia.corpo_de(e, p))
			_certo(absf(v.altura() - float(p.altura)) < 0.12, "%s: %.2f de altura, a ficha diz %.2f" % [p.nome, v.altura(), p.altura])
			_certo(v.altura() < antes and v.altura() < mae.altura(), "%s: menor que quem veio antes" % p.nome)
			antes = v.altura()
			_certo(v.cabeca >= 1.0 and v.cabeca <= 1.3, "%s: cabeca %.2f" % [p.nome, v.cabeca])
			_igual(v._corpo.mesh, mae._corpo.mesh, "%s: a mesma malha da mae, nada a mais na memoria" % p.nome)
			_certo(not (v._corpo.get_instance_shader_parameter(&"tom") as Color).is_equal_approx(mae._corpo.get_instance_shader_parameter(&"tom")), "%s: roupa de outra cor" % p.nome)
			# o pe nao escorrega, com a passada dele
			v.levar(Vector2(1, 2), 0.4)
			v.mandar([{faz = &"ir", pontos = PackedVector2Array([Vector2(1, 4), Vector2(3, 5), Vector2(3.5, 3)])}, {faz = &"virar", giro = 0.0}])
			var pes := []
			var pior := 0.0
			var poses := 0
			while not v.livre() and poses < 900:
				v.passo()
				poses += 1
				var agora := [v.pe_no_mundo(0), v.pe_no_mundo(1)]
				for pe in 2 if not pes.is_empty() else 0:
					if agora[pe].y < 0.022 * v.tamanho and pes[pe].y < 0.022 * v.tamanho:
						pior = maxf(pior, Vector2(agora[pe].x - pes[pe].x, agora[pe].z - pes[pe].z).length())
				pes = agora
			_certo(v.livre(), "%s: chegou" % p.nome)
			_certo(pior < 0.02, "%s: o pe escorregou %.1f cm" % [p.nome, pior * 100])
			mae.free()
			v.free()
	_certo(VizinhoFamilia.voz(0.62) > VizinhoFamilia.voz(0.8) and VizinhoFamilia.voz(0.8) > VizinhoFamilia.voz(0.95) and VizinhoFamilia.voz(0.95) > 1.0, "quanto menor, mais fina a voz")


# ------------------------------------------------------------------ quem mora aqui
func teste_so_quem_ja_chegou() -> void:
	await _vila(0.35, {parentes = "0"})
	_igual(vv.filhos.size(), 0, "ninguem ainda")
	m.vila.estado["vaca"].familia = 3
	_na_hora(0.35)
	_igual(vv.filhos.keys(), ["vaca:0", "vaca:1"], "dois na casa da vaca")
	_igual(vv.todos().size(), QUEM.size() + 2, "contados junto com os outros")
	# mais um: sai pela porta depois da poeira, e acena
	m.vila.crescer("vaca")
	_certo(vv.filhos.has("vaca:2"), "o corpo ja existe")
	_certo(vv.sei["vaca:2"].dentro, "mas espera la dentro a obra acabar")
	var viu := {}
	for n in 160:
		_batidas(1)
		if not vv.sei["vaca:2"].dentro:
			viu[vv.filhos["vaca:2"].fazendo()] = true
			if not viu.has(&"longe"):
				viu[&"longe"] = vv.filhos["vaca:2"].lugar().distance_to(vv.roteiro.porta("vaca")) < 0.6
	_certo(viu.get(&"longe", false), "aparece na porta de casa")
	_certo(viu.has(&"andar") and viu.has(&"acenar"), "desce a calcada e acena: %s" % [viu.keys()])
	# a noite chega sem ninguem na rua, e de manha ele existe
	m.vila.estado["ovelha"].familia = 2
	_na_hora(1.1)
	m.vila.crescer("ovelha")
	_batidas(60)
	_certo(vv.filhos.has("ovelha:1") and vv.sei["ovelha:1"].dentro, "chegou de noite: fica dentro")
	m.relogio.dia += 1
	_na_hora(0.4)
	_batidas(60)
	_certo(not vv.sei["ovelha:1"].dentro, "de dia sai com os outros")
	# foi embora a familia (fazenda de outro): os corpos saem
	m.vila.estado["vaca"].familia = 1
	_na_hora(0.4)
	_igual(vv.filhos.keys().filter(func(x: String) -> bool: return x.begins_with("vaca")).size(), 0, "sem familia, sem corpo")
	_fechar()


## O dia inteiro, de hora em hora: no lugar que a rotina manda, sem atravessar nada nem ficar parado no caminho.
func teste_um_dia_da_familia() -> void:
	await _vila(0.0)
	_igual(vv.filhos.size(), 9, "tres em cada casa")
	var brincou := {}
	for passos in range(0, m.relogio.duracao_dia + m.relogio.duracao_noite - 60, 60):
		m.relogio.passos = passos
		for k in 18:
			_batidas(4)
			for id in vv.filhos:
				var erro := _dentro_de_algo(id)
				if erro != "":
					_certo(false, "%s em %s, passo %d: %s" % [id, vv.filhos[id].lugar(), passos, erro])
				if vv.filhos[id].fazendo() in [&"comemorar", &"dancar", &"sentar"] or vv.filhos[id].pressa:
					brincou[id] = true
	_igual(brincou.size(), 9, "todos brincam em algum momento: %s" % [brincou.keys()])
	Fotos._por_na_mesa(m)
	_na_hora(0.84)
	_batidas(260)
	_certo(vv.filhos.values().filter(func(v: Vizinho) -> bool: return v.sentado).size() >= 7, "no jantar, a rodinha: %s" % [vv.filhos.values().filter(func(v: Vizinho) -> bool: return v.sentado).size()])
	for a in vv.todos():
		for b in vv.todos():
			if a < b and VizinhoFamilia.e_parente(a) and not vv.sei[a].dentro and not vv.sei[b].dentro:
				var d := vv.corpo(a).lugar().distance_to(vv.corpo(b).lugar())
				_certo(d > (vv.corpo(a).raio() + vv.corpo(b).raio()) * 0.9, "%s encosta em %s na mesa: %.2f" % [a, b, d])
	_na_hora(1.1)
	_batidas(30)
	_igual(vv.filhos.keys().filter(func(x: String) -> bool: return not vv.sei[x].dentro).size(), 0, "de noite todos em casa")
	_fechar()


## A rotina muda bem no meio de um pulo por cima de um arbusto: ele cai do outro lado e so entao segue, sem parar dentro dele.
func teste_pulo_interrompido() -> void:
	await _vila(0.4)
	var moita: Dictionary = {}
	for b: Dictionary in jogo.cenario.barreiras:
		if b.peca == "Arbusto" and vv.caminhos.livre(b.centro + Vector2(1.0, 0), 0.3) and vv.caminhos.livre(b.centro - Vector2(1.0, 0), 0.3):
			moita = b
			break
	_certo(not moita.is_empty(), "ha um arbusto com os dois lados livres")
	var v := vv.gente["sapo"]
	for quando in range(1, 5):
		v.levar(moita.centro - Vector2(1.0, 0), PI / 2)
		v.assentar(&"parado")
		v.mandar([{faz = &"pular", p = moita.centro + Vector2(1.0, 0), giro = PI / 2, alto = 0.0, por_cima = 0.6}] as Array[Dictionary])
		_batidas(quando)
		_certo(v.no_ar(), "no ar, pose %d" % quando)
		vv.sei["sapo"].chave = "outra coisa"
		vv.sei["sapo"].parte_em = 0
		for n in 60:
			_batidas(1)
			if not v.no_ar() and v.chao < 0.05:
				_igual(_dentro_de_algo("sapo"), "", "pose %d, %d batidas depois, em %s" % [quando, n, v.lugar()])
		_certo(vv.sei["sapo"].chave != "outra coisa", "e seguiu a rotina")
	_fechar()


## Virar roda em cima de um pe: quem escorrega para dentro de um arbusto da um passinho para fora.
func teste_virar_ao_lado_do_arbusto() -> void:
	await _vila(0.4)
	var saiu := 0
	for b: Dictionary in jogo.cenario.barreiras.filter(func(x: Dictionary) -> bool: return x.peca == "Arbusto").slice(0, 12):
		var v := vv.gente["vaca"]
		v.levar(b.centro + Vector2(b.meia.x - 0.1, 0), 0.0)
		v.assentar(&"parado")
		v.no_lugar = false
		v.mandar([{faz = &"chamar", f = vv.roteiro._desencostar.bind("vaca")}, {faz = &"ficar", nome = &"parado", poses = 30}] as Array[Dictionary])
		_certo(jogo.cenario.dentro(v.lugar(), 0.0), "comeca encostada demais")
		vv.sei["vaca"].conversa = true          # a rotina nao se mete
		_batidas(8)
		vv.sei["vaca"].conversa = false
		saiu += int(not jogo.cenario.dentro(v.lugar(), 0.0))
	_certo(saiu >= 11, "saiu do arbusto: %d de 12" % saiu)
	_fechar()


## Pega-pega em volta do portao: nem quem corre nem quem vai atras atravessa um poste, uma arvore ou uma obra.
func teste_pega_pega_nao_atravessa() -> void:
	await _vila(0.55)
	var f := vv.roteiro.familia
	var correram := 0
	for k in 240:
		var sorte := RandomNumberGenerator.new()
		sorte.seed = k
		var centro := Vector2(sorte.randf_range(-3.0, 3.0), sorte.randf_range(9.0, 13.0))
		f._pega.clear()
		for id: String in ["vaca:0", "vaca:1"]:
			vv.corpo(id).levar(vv.caminhos.perto_de(centro, 0.24), 0.0)
			var de := vv.corpo(id).lugar()
			for a in f._correr(id, "vaca", centro, 0.3, sorte):
				correram += 1
				for para: Vector2 in a.pontos if a.faz == &"ir" else PackedVector2Array([a.p]) if a.faz == &"pular" else PackedVector2Array():
					if a.faz == &"ir":
						for i in 21:
							var p := de.lerp(para, i / 20.0)
							var na_obra := [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)].all(func(x: Vector2) -> bool: return not m.pisa(Grade.quadrado(p + x * 0.05)))
							if jogo.cenario.dentro(p, -0.05) or na_obra:
								_certo(false, "%d: %s passa por dentro de algo em %s, indo de %s a %s" % [k, id, p, de, para])
								break
					de = para
	_certo(correram > 1000, "correram: %d" % correram)
	_fechar()


# ------------------------------------------------------------------ no trabalho
func _no_posto() -> Array:
	return vv.todos().filter(func(x: String) -> bool: return vv.corpo(x).no_lugar and not vv.sei[x].dentro)


func teste_cada_um_no_seu_posto() -> void:
	await _vila(0.3)
	var pontos: Dictionary = Oficina.tabela("trabalho")
	var visto := {}
	for n in 400:                               # os turnos sao de sorte: espera ate todos passarem
		if visto.size() == 12:
			break
		_batidas(12)
		for id: String in _no_posto():
			var i := VizinhoFamilia.ordem(id) + 1 if VizinhoFamilia.e_parente(id) else 0
			var mae := VizinhoRoteiro.dona(id)
			var o := m.obras.todas({galinha = "granja", vaca = "leiteria", ovelha = "fiacao"}[mae])[0]
			var l: Array = pontos[Acervo.peca_de(o.id)].lugares[i].onde
			_certo(vv.corpo(id).lugar().distance_to(Obras.meio(o) + Vector2(l[0], l[2])) < 0.2, "%s no posto %d" % [id, i])
			_certo(not vv.corpo(id).segurando(), "%s: a ferramenta ja esta no lugar" % id)
			visto[id] = true
	_igual(visto.size(), 12, "a familia toda passa pelo trabalho: %s" % [visto.keys()])
	for id: String in ["granja", "leiteria", "fiacao"]:
		_certo(m.obras.todas(id).size() == 1, id)
	# quem esta no posto faz a peca girar; saiu todo mundo, para
	_certo(vv.trabalha_em(m.obras.todas("leiteria")[0].q), "a leiteria anda")
	vv.chovendo = true
	_batidas(260)
	_igual(_no_posto(), [], "choveu: ninguem trabalha")
	_certo(not vv.trabalha_em(m.obras.todas("leiteria")[0].q), "e ela para")
	vv.chovendo = false
	_na_hora(1.1)
	_batidas(20)
	_igual(_no_posto(), [], "de noite, vazio")
	m.relogio.dia = 14
	m.vila._abrir_festa()
	_certo(not m.vila.festa.is_empty(), "e dia de festa")
	_na_hora(0.35)
	_batidas(200)
	_igual(_no_posto(), [], "em festa, vazio")
	_certo(vv.filhos.values().any(func(v: Vizinho) -> bool: return v.fazendo() == &"dancar"), "estao dancando")
	_certo(not vv.trabalha_em(Grade.NADA) and not vv.trabalha_em(Vector2i(2, 2)), "quadrado sem nada nao trabalha")
	_fechar()


## O lugar sai do chao, ou racha, com a familia la dentro: todos saem dele e seguem a vida.
func teste_o_lugar_some() -> void:
	await _vila(0.3)
	_batidas(300)
	_certo(_no_posto().any(func(x: String) -> bool: return x.begins_with("vaca")), "trabalhando")
	var q: Vector2i = m.obras.todas("leiteria")[0].q
	m.obras.em(q).rachada = true
	m.mudou_obra.emit(q)
	_batidas(200)
	_igual(_no_posto().filter(func(x: String) -> bool: return x.begins_with("vaca")), [], "rachou: sairam")
	m.obras.em(q).rachada = false
	m.obras.tirar(q)
	m.mudou_obra.emit(q)
	_batidas(300)
	_igual(_no_posto().filter(func(x: String) -> bool: return x.begins_with("vaca")), [], "sumiu: ninguem trabalha no vazio")
	for id in vv.todos():
		_igual(_dentro_de_algo(id), "", id)
	_fechar()


# ------------------------------------------------------------------ o toque
func teste_o_toque_no_parente() -> void:
	await _vila(0.42)
	_batidas(200)
	_igual(vv.parente_perto(Vector2(200, 200)), {}, "longe de todos, nada")
	var id: String = vv.filhos.keys().filter(func(x: String) -> bool: return not vv.sei[x].dentro)[0]
	var v := vv.filhos[id]
	var perto := vv.parente_perto(v.lugar() + Vector2(0.5, 0.2))
	_certo(perto.has_all(["morador", "i", "nome", "onde"]) and perto.size() == 4, "o que a principal recebe: %s" % [perto])
	_certo(perto.nome == m.vila.parentes(perto.morador)[perto.i].nome and perto.onde == vv.filhos["%s:%d" % [perto.morador, perto.i]].lugar(), "e e dele mesmo: %s" % [perto])
	for mae: String in MAES:
		for i in 3:
			var dele := "%s:%d" % [mae, i]
			var frases: Array = Falas.solto("parentes")[mae][i].falas
			vv.sei[dele].dentro = false
			vv.heroi = vv.filhos[dele].lugar() + Vector2(0.7, 0.4)
			var antes := ""
			var ditas := {}
			for k in 40:
				vv.parente_falou(mae, i)
				var agora := vv._balao.texto()
				_certo(agora in frases, "%s diz o que e dele: %s" % [dele, agora])
				_certo(agora != antes, "%s nao repete a ultima" % dele)
				_certo(vv._balao._painel.size.x < 540.0 and vv._balao._painel.size.y < 190.0, "%s: o balao cabe, %s: %s" % [dele, vv._balao._painel.size, agora])
				antes = agora
				ditas[agora] = true
			_certo(ditas.size() >= frases.size() - 2, "%s varia: %d de %d" % [dele, ditas.size(), frases.size()])
	# falando, ele nao e oferecido de novo; quando o balao some, volta a ser
	vv.heroi = v.lugar() + Vector2(0.6, 0.3)
	vv.parente_falou(VizinhoRoteiro.dona(id), VizinhoFamilia.ordem(id))
	_certo(vv._balao.falando() and vv._balao.quem() == v, "o balao e dele")
	_certo(vv.parente_perto(v.lugar()).get("onde", Vector2.INF) != v.lugar(), "falando, espera acabar")
	# quem nao existe, ou esta dormindo, nao quebra
	vv.parente_falou("vaca", 9)
	vv.parente_falou("ninguem", 0)
	vv.parente_falou("capivara", 0)
	_na_hora(1.1)
	_batidas(20)
	_certo(not vv._balao.falando(), "anoiteceu: o balao some")
	vv.parente_falou("vaca", 0)
	_certo(not vv._balao.falando(), "dormindo nao fala")
	_igual(vv.parente_perto(vv.roteiro.porta("vaca")), {}, "nem aparece no botao")
	_fechar()


func teste_susto_no_ataque() -> void:
	await _vila(0.72, {ataque = "0"})
	var susto := {}
	for n in 300:
		_batidas(1)
		for id in vv.filhos:
			if vv.filhos[id].fazendo() == &"assustar":
				susto[id] = true
				_certo(vv.filhos[id].lugar().distance_to(vv.roteiro.porta(id)) < 2.6, "%s encolhido junto de casa" % id)
	_certo(susto.size() >= 7, "os pequenos se assustam: %s" % [susto.keys()])
	_na_hora(1.05)
	_batidas(30)
	_certo(vv.filhos.keys().all(func(x: String) -> bool: return vv.sei[x].dentro), "e de noite estao todos dentro")
	_fechar()


# ------------------------------------------------------------------ o Joao
func teste_joao_na_arvore() -> void:
	await _vila(0.35, {joao = "fita", arvore = "-6,12"})
	var golpes := []
	vv.joao_golpe.connect(func(onde: Vector2) -> void: golpes.append(onde))
	var o: Dictionary = m.objetos.lista[m.objetos.marcados[0]]
	_igual(m.empreitada.agora().tipo, &"fita", "a vez e da fita")
	var andou := false
	var j := vv.gente["joao"]
	for n in 700:
		_batidas(1)
		andou = andou or j.andando()
		_igual(_dentro_de_algo("joao"), "", "a caminho")
		if golpes.size() >= 6:
			break
	_certo(golpes.size() >= 6 and golpes.all(func(p: Vector2) -> bool: return p == o.onde), "bate na arvore marcada: %d golpes em %s" % [golpes.size(), o.onde])
	_igual(vv.joao_batendo, o.onde, "joao_batendo diz onde")
	var d := j.lugar().distance_to(o.onde)
	_certo(d > 0.6 and d < 1.5, "a um golpe de distancia: %.2f" % d)
	_certo(j.segurando(), "com o machado na mao")
	# um golpe por volta do clipe: nem um a mais
	golpes.clear()
	var seguidas := 0
	for n in 240:
		var antes := golpes.size()
		_batidas(1)
		seguidas = seguidas + 1 if golpes.size() > antes else 0
		_certo(seguidas < 2, "dois golpes seguidos")
	_certo(golpes.size() >= 8 and golpes.size() <= 30, "no ritmo do trabalhar: %d em 20 s" % golpes.size())
	# a pessoa chega perto: cumprimenta e volta ao servico
	var acenou := false
	vv.perto(j.lugar() + Vector2(1.6, 0.6), Vector2.LEFT)
	for n in 400:
		_batidas(1)
		acenou = acenou or j.fazendo() == &"acenar"
	_certo(acenou, "cumprimenta quem chega")
	golpes.clear()
	_batidas(200)
	_certo(golpes.size() > 0, "e volta a bater")
	# caiu: para de bater na hora
	m.objeto_caiu.emit(o.chave, &"joao")
	m.objetos.marcados.clear()
	_batidas(2)
	_igual(vv.joao_batendo, Vector2.INF, "caiu, parou")
	_batidas(200)
	_certo(vv.joao_batendo == Vector2.INF, "sem servico, nao bate em arvore")
	_fechar()


## Alvo todo cercado, ou do outro lado da agua: aparece onde der, sem atravessar nada, e nao fica preso.
func teste_joao_sem_caminho() -> void:
	await _vila(0.35, {joao = "fita", arvore = "-6,12"})
	var o: Dictionary = m.objetos.lista[m.objetos.marcados[0]]
	var q := Grade.quadrado(o.onde)
	for y in range(-3, 4):
		for x in range(-3, 4):
			var p := q + Vector2i(x, y)
			if maxi(absi(x), absi(y)) >= 1 and m.obras.em(p).is_empty() and Grade.dentro(p):
				m.obras.por("barril", p, Vector2i.ONE)
				m.mudou_obra.emit(p)
	_na_hora(0.35)
	var lugares := {}
	for n in 600:
		_batidas(1)
		_igual(_dentro_de_algo("joao"), "", "cercado")
		if vv.joao_batendo != Vector2.INF:
			_certo(vv.gente["joao"].lugar().distance_to(o.onde) < 1.6, "so bate se alcanca")
		lugares[vv.gente["joao"].lugar().snappedf(0.5)] = true
	_certo(not vv.sei["joao"].dentro, "esta a vista em algum lugar")
	# libera: da um jeito de chegar
	for x in m.obras.todas("barril"):
		m.obras.tirar(x.q)
		m.mudou_obra.emit(x.q)
	var bateu := false
	for n in 900:
		_batidas(1)
		bateu = bateu or vv.joao_batendo == o.onde
	_certo(bateu, "abriram caminho: foi la e bateu")
	_fechar()


func teste_joao_na_terra_em_obra() -> void:
	await _vila(0.35, {joao = "terra", terra = "sudeste"})
	var golpes := []
	vv.joao_golpe.connect(func(onde: Vector2) -> void: golpes.append(onde))
	var caidos := 0
	for k in 4:                                 # derruba quatro, um atras do outro
		var a := m.empreitada.agora()
		golpes.clear()
		for n in 900:
			_batidas(1)
			_igual(_dentro_de_algo("joao"), "", "na terra seca")
			if vv.sei["joao"].longe and vv.joao_batendo != Vector2.INF: # fora da camera ele nao da sinal
				golpes.append(vv.joao_batendo)
			if golpes.size() >= 3:
				break
		_certo(golpes.size() >= 3 and golpes.all(func(p: Vector2) -> bool: return p == a.alvo), "%d: bate no da vez, %s" % [k, a.alvo])
		m.objetos.tirados[a.chave] = true
		m.objeto_caiu.emit(a.chave, &"joao")
		caidos += 1
		_certo(m.empreitada.agora().get("chave", Grade.NADA) != a.chave, "e a vez passa para outro")
	_igual(caidos, 4, "quatro no chao")
	# festa, noite e chuva
	_na_hora(1.1)
	_batidas(20)
	_igual(vv.joao_batendo, Vector2.INF, "de noite nao trabalha")
	m.relogio.dia = 14
	m.vila._abrir_festa()
	_certo(not m.vila.festa.is_empty(), "e dia de festa")
	_na_hora(0.4)
	_batidas(200)
	_igual(vv.joao_batendo, Vector2.INF, "em festa tambem nao")
	_fechar()


func teste_joao_na_casa() -> void:
	await _vila(0.35, {joao = "casa", de = "vaca"})
	var golpes := []
	vv.joao_golpe.connect(func(onde: Vector2) -> void: golpes.append(onde))
	_batidas(600)
	var c := Obras.meio(m.obras.em(m.vila.casa_de("vaca")))
	_certo(golpes.size() > 3 and golpes.all(func(p: Vector2) -> bool: return p.distance_to(c) < 4.0 and p.y > c.y + 0.8), "assenta tijolo na frente da casa: %s" % [golpes.slice(0, 2)])
	_igual(jogo.oficina._paradas.quantas("Casa_andaime"), 1, "com o andaime de pe")
	# tiraram a casa da fila: volta para a rotina dele
	m.empreitada.fila.clear()
	m.fato.emit(&"chamou", {terra = ""})
	_batidas(300)
	golpes.clear()
	_batidas(120)
	_igual(golpes, [], "sem obra, nada de golpe na casa dela")
	# sem o Joao na vila, nada quebra
	m.vila.estado.erase("joao")
	_na_hora(0.4)
	_batidas(60)
	_igual(vv.joao_batendo, Vector2.INF, "ele nem mora aqui")
	_fechar()


## A vila pronta: tudo isto junto, com o Joao no meio de uma obra.
func teste_vila_pronta() -> void:
	await _abrir()
	jogo.set_process(false)
	m = jogo.mundo
	vv = jogo.vila_viva
	Amostra.montar(m, 1)
	jogo.cenario.viver(m.terras.vivas.keys())
	jogo.oficina.refazer()
	_na_hora(0.4)
	_igual([vv.gente.size(), vv.filhos.size()], [16, 6], "dezesseis e seis parentes")
	Fotos.camera(jogo, Vector2(0, 14), 90.0)
	var bateu := false
	var trabalha := {}
	for n in 1200:
		_batidas(1)
		bateu = bateu or vv.joao_batendo != Vector2.INF
		if n % 20 == 0:
			for id in vv.todos():
				var erro := _dentro_de_algo(id)
				if erro != "":
					_certo(false, "%s em %s: %s" % [id, vv.corpo(id).lugar(), erro])
			for x: String in TrabalhoVivo.PARTE:
				if not m.obras.todas(x).is_empty() and vv.trabalha_em(m.obras.todas(x)[0].q):
					trabalha[x] = true
	_certo(bateu, "o Joao trabalha na terra")
	_igual(trabalha.size(), 3, "os tres lugares andam: %s" % [trabalha.keys()])
	_fechar()
