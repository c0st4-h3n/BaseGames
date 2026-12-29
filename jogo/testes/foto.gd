extends Node
## Tira fotos da cena para conferencia. Precisa de tela (xvfb-run serve).
## Uso: godot --path jogo res://testes/foto.tscn -- saida=/tmp/a.png quadros=40 noite=1 andar=1,0 painel=1 aperto=12

const Lugar := preload("res://testes/foto_lugar.gd")


func _ready() -> void:
	Salvamento.pasta = "user://foto_%d/" % OS.get_process_id()   # partida nova a cada foto
	DirAccess.make_dir_recursive_absolute(Salvamento.pasta)
	var a := {}
	for x in OS.get_cmdline_user_args():
		var kv := x.split("=")
		a[kv[0]] = kv[1]
	if a.has("partida"):                         # partida=/caminho/x.save: abre esta fazenda guardada
		DirAccess.copy_absolute(a.partida, Salvamento.new().atual())
	Amostra.visitando = int(a.get("amostra", "-1")) # amostra=0..3: a vila pronta desta estacao; as chaves lugar_* valem nela
	var jogo: Node3D = load("res://prova/cena.tscn" if a.has("prova") else "res://principal.tscn").instantiate()
	add_child(jogo)
	if not a.has("prova"):
		jogo.mundo.aparencia.feito = true       # sem a tela de criar o personagem por cima; ela tem a chave `criar`
	await get_tree().process_frame
	if a.has("noite") and a.has("prova"):
		jogo._relogio = 0.0
		jogo.aplicar(&"noite", true)
		jogo.aplicar(&"brilho", true)
	for o: Array in Tela.OPCOES:
		if o[0] != &"noite" and a.has(String(o[0])):
			jogo.aplicar(o[0], str_to_var(a[String(o[0])]))
	if a.has("painel"):
		(jogo.tela._abrir.get_child(1) as Button).pressed.emit()
	if a.has("resultado"):
		var p := Prova.new()
		for i in Prova.CASOS.size():
			p.resultados.append({fps = 58.2 - i * 3, lentos = 0.1 * i, pior = 31.0 + i, gpu = 9.4, quadros = 460, hz = 60})
		jogo.tela.mostrar_resultado(p.veredito(), p.tabela(), p.relatorio(Vector2i(2400, 1080)))
	if a.has("andar"):
		var d: PackedStringArray = a.andar.split(",")
		for par: Array in [["ui_right", float(d[0])], ["ui_left", -float(d[0])], ["ui_down", float(d[1])], ["ui_up", -float(d[1])]]:
			if par[1] > 0.0:
				Input.action_press(par[0], par[1])
	# no jogo: em=x,y poe o heroi ali; olha=x,y vira; mao=milho escolhe; age=1 aperta o botao; abre=caixote|pausa|pergunta; hora=0.8
	if a.has("dica"):
		# adianta a dica ate um passo: dica=abriu
		for f: Array in Guia.PASSOS:
			if f[0] == StringName(a.dica):
				break
			jogo.guia.feitos[f[0]] = 9
	if a.has("recado"):                          # recado=60: a manha mais cheia que existe, com estes segundos no total
		jogo.hud.recado("8 da Primavera. 14 plantas cresceram, 9 no ponto de colher, 2 sem água não cresceram.\nA Iara viu poeira na beirada esquerda e deixou 12 cercas. Eles chegam depois de amanhã.\nO Seu Zeca consertou uma máquina. O Tião já regou 3 canteiros. O Nico vendeu 6 sacos de farinha por 288 moedas. O Rudá trouxe 7 sementes de girassol e terra para 1 canteiro.", float(a.recado))
	if a.has("em"):
		jogo.heroi.levar(_par(a.em))
		jogo.ambiente.seguir(jogo.heroi.position, -1.0)
	if a.has("olha"):
		var o := _par(a.olha)
		jogo.heroi._giro = atan2(o.x, o.y)
	if a.has("mao"):
		jogo._escolher(a.mao)
	if a.has("roca"):
		# uma roca com tudo que existe, em todas as idades
		var m: Mundo = jogo.mundo
		m.economia.terra = 36
		m.economia.moedas = 146
		var k := 0
		for c in m.ajustes.cultivos:
			for idade in c.dias + 1:
				for vez in 2:
					var q := Vector2i(17 + k % 6, 12 + k / 6)
					k += 1
					m.abrir(q)
					m.cultivos.canteiros[q] = {cultivo = c.id, idade = idade, molhado = vez == 0}
			m.economia.sementes[c.id] = 7
			m.economia.mochila[c.id] = 3
		for x in 4:
			m.abrir(Vector2i(17 + x, 15))
		m.mudou_bolsa.emit()
		for f: Array in Guia.PASSOS:
			jogo.guia.feitos[f[0]] = 9
	if a.has("fabrica"):
		_fabrica(jogo.mundo)
		for f: Array in Guia.PASSOS:
			jogo.guia.feitos[f[0]] = 9
	if a.has("construir"):                      # construir=producao | defesa | enfeite, com pega=moinho e risca=x,y,x,y (metros)
		jogo.construir.abrir(jogo.heroi.lugar(), a.construir)
		jogo._abriu_painel()
		if a.has("pega"):
			jogo.construir._escolher(a.pega)
	if a.has("noite"):                          # noite=2 (qual ataque), semente=7, passo=250; replay=1 mostra como replay; manha=1, o resumo
		var m: Mundo = jogo.mundo
		m.semente = int(a.get("semente", "7"))
		m.relogio.dia = Ataque.dia_do(m.semente, int(a.noite))
		if a.has("aviso") or a.has("vespera"):
			m.relogio.dia -= 1 if a.has("vespera") else 0
			jogo._avisar_ataque()
		else:
			m.rapido = a.has("replay") or a.has("manha")
			m.relogio.passos = m.relogio.duracao_dia - 1
			m.passo()
			while (a.has("replay") or a.has("manha")) and m.em_ataque():
				m.passo()
			if a.has("replay"):
				m.relogio.dia += 1
				m._amanhecer()
				m.relogio.passos = 100
				jogo._ver_replay()
			if a.has("manha"):
				jogo.manha.abrir(m.estrago, m.ajustes, "Dia 6. 4 plantas cresceram, 2 no ponto de colher.")
				jogo._abriu_painel()
			for i in int(a.get("passo", "0")):
				if a.has("replay"):
					jogo.assistir.mundo.passo()
				else:
					m.passo()
			jogo.ambiente.noite = 0.0 if a.has("manha") else 1.0
			if jogo.assistir.aberto:
				for i in 60:
					jogo.assistir._enquadrar(0.1)
	if a.has("noite_recorte"):                   # finge o furo da camera e a curva: noite_recorte=100 dos dois lados
		for r: Recorte in jogo.find_children("*", "Recorte", true, false):
			(r.get_children().filter(func(n: Node) -> bool: return n is Timer)[0] as Timer).stop()
			for lado: String in ["left", "right"]:
				r.add_theme_constant_override("margin_" + lado, int(a.noite_recorte))
	if a.has("noite_quem"):
		await _noite_de(jogo, a)
	if a.has("pesar"):
		await _pesar(a.pesar)
	if a.keys().any(func(k: String) -> bool: return k.begins_with("lugar_")):
		await _lugar(jogo, a)
	if a.keys().any(func(k: String) -> bool: return k.begins_with("acabamento_")):
		(load("res://testes/foto_acabamento.gd") as GDScript).cena(jogo, a)
	if a.has("foco"):                            # foco=qualidade,forma do desfoque
		RenderingServer.camera_attributes_set_dof_blur_quality(int(a.foco.split(",")[0]), false)
		RenderingServer.camera_attributes_set_dof_blur_bokeh_shape(int(a.foco.split(",")[1]))
	if a.has("vizinhos"):                       # as situacoes de foto_vizinhos.gd
		await (load("res://testes/foto_vizinhos.gd") as GDScript).cena(jogo, a.vizinhos, a)
	if a.has("escala"):
		get_viewport().scaling_3d_scale = float(a.escala)
	if a.has("tomba"):
		for o: Dictionary in jogo.mundo.obras.feitas.values():
			if ajustes_de(jogo, o.id) == "enfeite":
				o.caida = true
		jogo.oficina.refazer()
	if a.has("grafico"):
		jogo._por_grafico(int(a.grafico))
	if a.has("hora"):
		jogo.mundo.relogio.passos = int(float(a.hora) * 3000)
	if a.has("tela"):                            # tela=amostra: abre esta tela da V1
		jogo._abrir_tela(StringName(a.tela))
	if a.has("abre"):
		jogo.get(a.abre).callv("abrir", ["4 plantas estão com sede e não vão crescer.\nDormir assim mesmo?", "Vou regar", "Dormir"] if a.abre == "pergunta" else [])
		jogo._abriu_painel()
	if a.has("age"):
		await get_tree().process_frame
		await get_tree().process_frame
		jogo.hud.apertou.emit()
		if a.age == "1":
			jogo.hud.soltou.emit()
	if a.has("casa"):                            # casa=cheia,noite,arrumar-cor (cenas de casa_estados.gd): uma foto por cena, num jogo novo cada; recorte=100
		await _vila(jogo, (a.casa as String).split(","), a.saida, int(a.get("recorte", "0")), int(a.get("quadros", "40")), "res://testes/casa_estados.gd")
		get_tree().quit()
		return
	if a.has("criar"):                           # criar=corpo,roupa-tronco,loja-sueter (cenas de criar_estados.gd), como em `casa`
		await _vila(jogo, (a.criar as String).split(","), a.saida, int(a.get("recorte", "0")), int(a.get("quadros", "40")), "res://testes/criar_estados.gd")
		get_tree().quit()
		return
	if a.has("vila"):                            # vila=mesa,conversa-capivara-longa (cenas de vila_estados.gd): uma foto por cena, num jogo novo cada; recorte=77
		await _vila(jogo, (a.vila as String).split(","), a.saida, int(a.get("recorte", "0")), int(a.get("quadros", "40")))
		get_tree().quit()
		return
	if a.has("fazenda"):                         # fazenda=hud,caixote-cheio (cenas de fazenda_estados.gd), do mesmo jeito
		await _vila(jogo, (a.fazenda as String).split(","), a.saida, int(a.get("recorte", "0")), int(a.get("quadros", "40")), "res://testes/fazenda_estados.gd")
		get_tree().quit()
		return
	var n := int(a.get("quadros", "20"))
	var fotos := int(a.get("fotos", "1"))
	if a.has("perto"):
		jogo.set_process(false)
		var c: Camera3D = jogo.ambiente.camera
		var q: PackedStringArray = a.perto.split(",")
		c.fov = float(q[2]); c.position += Vector3(float(q[0]), 0, float(q[1]))
	for k in fotos:
		# sem desenhar enquanto espera, que aqui e lento. Precisa de --fixed-fps: quadro sem desenho passa voando
		RenderingServer.render_loop_enabled = n < 11
		for i in n:
			if i == n - 8:                      # com menos, o balao de maquina ainda sai cinza (docs/pesquisa/acabamento.md)
				RenderingServer.render_loop_enabled = true
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var nome: String = a.saida if fotos == 1 else (a.saida as String).replace(".png", "_%02d.png" % k)
		get_viewport().get_texture().get_image().save_png(nome)
	print("GPU %s | %s | desenhos %d | triangulos %d" % [RenderingServer.get_video_adapter_name(), RenderingServer.get_current_rendering_method(),
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
	if a.has("lugar_peso"):
		print("GPU %s | de verdade %d" % [Lugar.contar(get_viewport()), Lugar.de_verdade(jogo)])
		if a.lugar_peso != "1":
			for x: Array in Lugar.pesar(jogo, jogo.ambiente.camera).slice(0, int(a.lugar_peso)):
				print("GPU   %6d = %3d x %5d  %s%s" % [x[0], x[1], x[2], x[3], "  sombra" if x[4] else ""])
	get_tree().quit()


## As cenas do lugar vivo: as chaves estao em foto_lugar.gd.
func _lugar(jogo: Node, a: Dictionary) -> void:
	var m: Mundo = jogo.mundo
	for f: Array in Guia.PASSOS:
		jogo.guia.feitos[f[0]] = 9
	if not jogo.cenario.mudou_estacao.is_connected(jogo.ambiente.estacao): # ate a principal ligar
		jogo.ambiente.ligar(jogo.cenario, m)
	jogo.hud.visible = a.has("lugar_hud")
	var olha := Vector2.INF
	if a.has("lugar_estacao"):
		m.relogio.dia = 1 + 14 * int(a.lugar_estacao)
		jogo.cenario.estacao(int(a.lugar_estacao))
	if a.has("lugar_vila"):
		print("GPU obras %d" % Lugar.vila(m))
	if a.has("lugar_cena"):
		olha = Lugar.cena(m, a.lugar_cena, a.get("lugar_festa", ""))
	if a.has("lugar_vivas"):
		for id: String in a.lugar_vivas.split(","):
			m.terras.vivas[id] = true
	jogo.cenario.viver(m.terras.vivas.keys())
	jogo.oficina.refazer()
	jogo._por_lugar(false)
	m.com_ataques = false
	if a.has("lugar_noite"):
		m.relogio.passos = m.relogio.duracao_dia + 10
	if a.has("lugar_hora"):
		m.relogio.passos = int(float(a.lugar_hora) * (m.relogio.duracao_dia + m.relogio.duracao_noite))
	if a.has("lugar_em"):
		olha = _par(a.lugar_em)
	if olha != Vector2.INF:
		jogo.heroi.levar(jogo.cenario.livre(olha))
		jogo.roca.chegou(jogo.heroi.lugar())
		jogo.ambiente.limite = Rect2(-40, -40, 80, 80)
		jogo.ambiente.seguir(Vector3(olha.x, 0, olha.y), -1.0)
	if a.has("lugar_desfile"):
		Lugar.desfile(jogo, olha)
	if a.has("lugar_lod"):
		get_viewport().mesh_lod_threshold = float(a.lugar_lod)
	if a.has("lugar_largura"):
		jogo.ambiente.visitar(jogo.ambiente.alvo(), float(a.lugar_largura))
	if a.has("lugar_roca"):
		Lugar.roca(m, int(a.lugar_roca))
	if a.has("lugar_tabela"):
		jogo.hud.show()
		await Lugar.tabela(jogo, [Vector2(0, 0), Vector2(-4, 4), Vector2(0, 17), Vector2(22, 0)] if m.terras.vivas.size() > 1 else [Vector2(0, 0), Vector2(-8, 4)])
	if a.has("lugar_carinho"):
		for q in m.obras.feitas:
			if CriacaoViva.BICHOS.has(m.obras.feitas[q].id):
				m.obras.feitas[q].carinho = m.relogio.dia
	for i in int(a.get("lugar_poses", 0)):
		Lugar.bater()
	if a.has("lugar_obra"):                     # constroi agora: isca, esguicho e uma casa, que passa pelo andaime
		for x: Array in [["isca", -4, 17], ["esguicho", -2, 18.5], ["casa_tatu", 2, 17.5], ["poste_luz", 5, 18]]:
			Lugar._por(m, x[0], Vector2(x[1], x[2]))
		var comida: Dictionary = Lugar._por(m, "isca", Vector2(-4, 19.5))
		comida.caida = true
		for i in int(a.lugar_obra):
			Lugar.bater()
	if a.has("lugar_colher"):                   # colhe em volta e para nesta pose, com um item indo para a mochila
		var perto: Vector2 = jogo.heroi.lugar()
		for q: Vector2i in m.cultivos.canteiros.keys():
			if Grade.centro(q).distance_to(perto) < 2.6:
				m.colher(q)
				jogo.efeitos.levar(m.ajustes.itens()["ovo"].peca, Vector3(Grade.centro(q).x, 0.8, Grade.centro(q).y), Vector3(perto.x, 1.6, perto.y))
		jogo.efeitos.confete(Vector3(perto.x + 3.0, 1.5, perto.y), 24)
		for i in int(a.lugar_colher):
			Lugar.bater()
	if a.has("lugar_reviver"):
		jogo.cenario.reviver_com_festa(a.lugar_reviver)
		while jogo.cenario.festejando() and jogo.cenario._festa.pose < int(a.get("lugar_pose", 999)):
			if jogo.cenario._fatiado:
				await get_tree().process_frame
			Lugar.bater()
		jogo.ambiente.seguir(jogo.heroi.position, 9.0)
	if a.has("lugar_virar"):
		jogo.cenario.virar_estacao(int(a.lugar_virar))
		for i in int(a.get("lugar_pose", 0)):
			Lugar.bater()
	if a.has("lugar_pose"):                     # congela aqui
		Compasso.set_process(false)


func _vila(jogo: Node, cenas: PackedStringArray, saida: String, recorte: int, quadros: int, de := "res://testes/vila_estados.gd") -> void:
	var estados: GDScript = load(de)
	for nome in cenas:
		if jogo == null:
			Salvamento.new().apagar()
			jogo = load("res://principal.tscn").instantiate()
			add_child(jogo)
			jogo.mundo.aparencia.feito = true
		RenderingServer.render_loop_enabled = false
		await get_tree().process_frame
		for f: Array in Guia.PASSOS:
			jogo.guia.feitos[f[0]] = 9
		await estados.cena(jogo, nome)
		if recorte > 0:
			estados.recorte(jogo, recorte)
		for i in quadros:
			await get_tree().process_frame
		RenderingServer.render_loop_enabled = true
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(saida.replace(".png", "_%s.png" % nome))
		print("GPU foto ", nome)
		jogo.free()
		jogo = null


## Uma linha inteira de producao e um pouco de cada coisa.
func _fabrica(m: Mundo) -> void:
	for p in m.ajustes.pesquisas:
		m.economia.sabe[p.id] = true
	m.economia.moedas = 246
	for id in m.economia.pecas:
		m.economia.pecas[id] = 40
	m.construir("moinho", Jogador.LUGAR.moinho)
	m.construir("forno", Jogador.LUGAR.forno)
	var x := Jogador.LINHA
	for e: Array in x:
		m.construir("esteira", Vector2i(e[0], e[1]), e[2])
	m.construir("irrigador", Vector2i(16, 14))
	m.construir("besta", Vector2i(22, 11))
	for i in 5:
		m.construir("cerca", Vector2i(24, 10 + i))
	for i in 3:
		m.construir("cerca", Vector2i(23 - i, 15))
	var e := ["espantalho", "vaso", "banco", "catavento", "lampiao", "anao"]
	for i in 6:
		m.construir(e[i], Vector2i(9 + i % 3 * 2, 13 + i / 3 * 2))
	for id in m.economia.pecas:
		m.economia.pecas[id] = {"esteira": 7, "cerca": 2}.get(id, 0)
	for id in m.economia.mochila:
		m.economia.mochila[id] = 6
	m.arrumar()
	for i in 700:
		m.producao.passo()
	m.mudou_bolsa.emit()


## Uma noite escolhida, ja em andamento: noite_quem=farelos,torroes,cascas,poeiras  noite_grandao=inverno  noite_lados=1,3  noite_qual=1
## noite_defesa=isca:23,12;esguicho:22,14  noite_passo=200 anda tantos passos; noite_ate=descascou anda ate este fato e mais noite_mais passos.
## noite_junto=casca poe a pessoa a noite_dist metros do primeiro desse tipo; noite_em=x,y poe ali; noite_ajuda=lanterna da a ajuda;
## noite_apito=2 da apitos; noite_tonto=1 deixa tonto; noite_janela=1 olha de casa; noite_manha=1 mostra o resumo; noite_replay=0.6 ve de novo.
func _noite_de(jogo: Node, a: Dictionary) -> void:
	var m: Mundo = jogo.mundo
	for x: String in (a.get("noite_defesa", "") as String).split(";", false):
		var id := x.get_slice(":", 0)
		m.economia.pecas[id] = 9
		if not m.construir(id, Vector2i(_par(x.get_slice(":", 1)))):
			print("ERROR nao coube %s: %s" % [x, m.impede(id, Vector2i(_par(x.get_slice(":", 1))))])
	m.economia.mochila.apito = int(a.get("noite_apito", "0"))
	m.economia.caixote.broa = 5
	var q: PackedStringArray = a.noite_quem.split(",")
	var g: String = a.get("noite_grandao", "")
	m.relogio.dia = int(a.get("noite_dia", "12"))
	m.relogio.passos = m.relogio.duracao_dia
	if a.has("noite_em"):
		jogo.heroi.levar(_par(a.noite_em))
	if a.has("noite_replay"):                   # o replay so refaz noite do calendario: noite_qual diz qual
		m.semente = 7
		m.relogio.dia = Ataque.dia_do(7, int(a.get("noite_qual", "3")))
		m.relogio.passos = m.relogio.duracao_dia - 1
		m.passo()
	else:
		m._vir({dia = m.relogio.dia, semente = 11, qual = int(a.get("noite_qual", "3")), lados = Array((a.get("noite_lados", "1") as String).split(",")).map(func(l: String) -> int: return int(l)),
			farelos = int(q[0]), torroes = int(q[1]), cascas = int(q[2]), poeiras = int(q[3]), grandao = g, vida_grandao = int(a.get("noite_vida", "40")) if g != "" else 0})
	if a.has("noite_janela"):
		jogo.assistir.ver_da_janela()
	jogo.ambiente.noite = 1.0
	var viu := [false]
	m.na_noite.connect(func(f: Dictionary) -> void: viu[0] = viu[0] or String(f.nome) == a.get("noite_ate", ""))
	for i in int(a.get("noite_passo", "0" if a.has("noite_ate") else "150")):
		m.passo()
	while a.has("noite_ate") and not viu[0] and m.em_ataque():
		m.passo()
	for i in int(a.get("noite_mais", "0")):
		m.passo()
	var t := m.ataque
	if a.has("noite_junto"):
		for b in t.bestas:
			if a.noite_junto == "besta":
				jogo.heroi.levar(b.p + Vector2(-0.6, 1.0).normalized() * float(a.get("noite_dist", "1.3")))
		for c: Vector2i in t.caidas:
			if a.noite_junto == "caida":
				jogo.heroi.levar(Grade.centro(c) + Vector2(-0.8, 0.6).normalized() * float(a.get("noite_dist", "1.3")))
		for i in t.pos.size():
			if Assistir.ROSTO[t.tipo[i]] == a.noite_junto and t.na_fazenda(i):
				jogo.heroi.levar(t.pos[i] + Vector2(-1, 0.5).normalized() * float(a.get("noite_dist", "1.3")))
				break
	if a.has("noite_tonto"):
		for i in t.pos.size():
			if t.tipo[i] == Ataque.Tipo.GRANDAO:
				t.susto[i] = t.passos + 30
	for i in 60:
		jogo.assistir._process(0.0)
		jogo.assistir._acompanhar(0.1) if jogo.assistir.na_rua else jogo.assistir._enquadrar(0.1)
	if a.has("noite_ajuda"):
		await get_tree().process_frame
		if a.noite_ajuda == "apito":
			jogo.assistir.painel.apitou.emit()
		else:
			jogo.assistir.painel.apertou.emit()
			jogo.assistir.painel.soltou.emit()
	if a.has("noite_manha") or a.has("noite_replay"):
		var j := Ajudante.new(m, jogo.heroi.lugar())
		m.rapido = true
		while m.em_ataque():
			m.passo()
			j.passo()
		jogo.assistir.parar()
		m.rapido = false
		m.estrago.venceu = m.estrago.venceu or a.get("noite_manha", "") == "venceu"
		if a.get("noite_manha", "") == "cheia": # tudo de uma vez, com os numeros mais compridos
			m.estrago.merge({lados = [0, 1], vieram = 21, cairam = 17, plantas = 12, maquinas = 2, itens = 5, cercas = 6, enfeites = 3, iscas = 1, raspas = 22, grandao = "inverno", venceu = true, levantou = 13, espantou = 27, devolveu = 12}, true)
		for id: String in ["tatu", "capivara"].slice(0, int(a.get("noite_vila", "0"))):
			m.vila.tarefas[id] = Grade.NADA if id == "capivara" else Vector2i(5, 5)
		m.relogio.dia += 1
		m._amanhecer()
		m.relogio.passos = 100
		if a.has("noite_replay"):
			jogo._ver_replay()
			jogo.assistir._ir_para(int(jogo.assistir._total * float(a.noite_replay)))
			for i in 60:
				jogo.assistir._enquadrar(0.1)
		else:
			jogo.ambiente.noite = 0.0
			jogo.heroi.show()
			jogo.manha.abrir(m.estrago, m.ajustes, "Dia 6. 4 plantas cresceram, 2 no ponto de colher.", m)
			jogo._abriu_painel()


func _par(t: String) -> Vector2:
	var p := t.split(",")
	return Vector2(float(p[0]), float(p[1]))


func ajustes_de(jogo: Node, id: String) -> String:
	var c: Construcao = jogo.mundo.ajustes.construcao(id)
	return c.tipo if c != null else ""


## Compara o custo de desenhar com cada corte. O tempo daqui nao e o do celular: so a proporcao entre as linhas interessa.
func _pesar(quais: String) -> void:
	RenderingServer.render_loop_enabled = true
	var vp := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	for volta in 5 if quais == "foco" else 2:
		for c: Array in ([["75%", 0.75, 1, 1], ["75%, desfoque simples", 0.75, 0, 1]] if quais == "foco" else [["cheio, como estava", 1.0, 1, 1], ["75%", 0.75, 1, 1], ["62%", 0.62, 1, 1]]):
			get_viewport().scaling_3d_scale = c[1]
			RenderingServer.camera_attributes_set_dof_blur_quality(c[2], false)
			RenderingServer.camera_attributes_set_dof_blur_bokeh_shape(c[3])
			for i in 3:
				await RenderingServer.frame_post_draw
			var antes := Time.get_ticks_usec()
			var gpu := 0.0
			for i in 8:
				await RenderingServer.frame_post_draw
				gpu += RenderingServer.viewport_get_measured_render_time_gpu(vp)
			print("GPU pesar %d | %s | %.0f ms por quadro | %.0f ms medidos" % [volta, c[0], (Time.get_ticks_usec() - antes) / 8000.0, gpu / 8.0])
