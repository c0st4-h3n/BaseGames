extends RefCounted
## As situacoes dos vizinhos para as fotos: `vizinhos=nome` no `foto.gd`. Cada uma comeca de uma partida nova.

const TODOS := ["capivara", "tatu", "angola", "tamandua", "quati", "arara", "tucano", "sapo", "preguica", "onca", "jabuti", "lobo", "joao", "galinha", "vaca", "ovelha"]


## Onde cada um mora na vila das fotos e dos testes, em metros. A mesa fica no largo do sul.
const CASAS := {"capivara": Vector2(-5, 14.5), "tatu": Vector2(5, 14), "angola": Vector2(-9, 14.5), "tamandua": Vector2(9, 14), "quati": Vector2(-5.5, 20), "arara": Vector2(5.5, 20),
	"tucano": Vector2(9.5, 19.5), "sapo": Vector2(-9.5, 20), "preguica": Vector2(-13, 17), "onca": Vector2(13, 17), "jabuti": Vector2(-8.5, 9), "lobo": Vector2(8, 3),
	"joao": Vector2(13.5, 21), "galinha": Vector2(4.5, 9), "vaca": Vector2(-13, 13), "ovelha": Vector2(13, 13)}
## Onde fica o trabalho de cada familia, e a amarelinha dos pequenos.
static var muda := {}                           ## muda=vaca:5,14: esta casa noutro lugar, para a foto
const TRABALHOS := [["granja", Vector2(3.5, 13.2)], ["leiteria", Vector2(-3.6, 9.6)], ["fiacao", Vector2(9, 9)], ["amarelinha", Vector2(-1.8, 14.8)]]
const COISAS := [["mesa", Vector2(0, 17)], ["banca", Vector2(3.5, 17.5)], ["banco", Vector2(-3, 17)], ["banco_tronco", Vector2(-3, 18.5)], ["cadeira_balanco", Vector2(-11.5, 17.8)], ["mesa_piquenique", Vector2(3, 19.7)],
	["rede", Vector2(-13, 20)], ["balanco", Vector2(-2.6, 20)], ["canteiro_margarida", Vector2(2.5, 14.8)], ["roseira", Vector2(-2.5, 14.8)], ["lampiao", Vector2(2.5, 21)]]


## Uma vila de verdade: o sul, o leste e o oeste vivos, e cada coisa onde a pessoa poderia ter posto.
static func povoar(jogo: Node3D, quem: Array, nivel := 2, dia := 20, coisas := COISAS) -> void:
	var m: Mundo = jogo.mundo
	for t: String in ["sul", "leste", "oeste"]:
		m.terras.vivas[t] = true
	jogo.cenario.viver(m.terras.vivas.keys())
	for x: Array in coisas:
		por(m, x[0], x[1])
	for x in 7:
		por(m, "caminho_pedra", Vector2(x - 3.5, 14.5))
	if quem.has("vaca") or quem.has("galinha") or quem.has("ovelha"):
		for x: Array in TRABALHOS:
			por(m, x[0], x[1])
	for id: String in quem:
		por(m, "casa_" + id, muda.get(id, CASAS[id]), jogo.cenario)
	(load("res://testes/vila_estados.gd") as GDScript).morar(m, quem, nivel, dia)
	for f: Array in Guia.PASSOS:
		jogo.guia.feitos[f[0]] = 9
	jogo.oficina.quem_trabalha = jogo.vila_viva.trabalha_em     # ate a principal ligar
	jogo.oficina.refazer()
	jogo.vila_viva.refazer()


## Poe no lugar permitido mais perto do ponto.
## Casa procura onde nenhuma copa nem outra casa tampe a frente dela.
static func por(m: Mundo, id: String, onde: Vector2, cenario: Cenario = null) -> void:
	var lado := m.ajustes.construcao(id).lado
	var melhor := Grade.NADA
	var perto := INF
	var q := Grade.quadrado(onde - Vector2.ONE * (lado - 1) * 0.5)
	for y in range(-9, 10):
		for x in range(-9, 10):
			var p := q + Vector2i(x, y)
			var d := Vector2(x, y).length()
			if cenario != null and d < perto:
				var c := Grade.centro(p) + Vector2.ONE * (lado - 1) * 0.5
				for b in cenario.barreiras:
					var e: Vector2 = b.centro - c
					if absf(e.x) < 1.6 + b.meia.x and e.y > 0.5 and e.y < 5.0:
						d += 2.5
				for o: Dictionary in m.obras.feitas.values():
					if o.lado.x == 3 and absf(Obras.meio(o).x - c.x) < 3.6 and absf(Obras.meio(o).y - c.y) < 5.5:
						d += 9.0 if absf(Obras.meio(o).y - c.y) > 4.2 or absf(Obras.meio(o).x - c.x) > 2.9 else 40.0
				if absf(c.x) < 4.6 and c.y > 11.0 and c.y < 23.5:
					d += 40.0
			if d < perto and m.impede(id, p) == "":
				perto = d
				melhor = p
	if melhor != Grade.NADA:
		m.obras.por(id, melhor, Vector2i(lado, lado))
		m.mudou_obra.emit(melhor)


static func hora(jogo: Node3D, h: float) -> void:
	var m: Mundo = jogo.mundo
	m.relogio.passos = int(h * m.relogio.duracao_dia)
	jogo.ambiente.noite = m.relogio.escuro()
	jogo.vila_viva.refazer()


static func batidas(n: int) -> void:
	for i in n:
		Compasso.n += 1
		Compasso.bateu.emit(Compasso.n)


static func camera(jogo: Node3D, onde: Vector2, largura := 15.8, graus := 43.0) -> void:
	jogo.set_process(false)
	jogo.ambiente._levar(onde, largura, deg_to_rad(graus), -1.0, 1.0)


static func cena(jogo: Node3D, nome: String, a: Dictionary) -> void:
	match nome:
		"poses": _poses(jogo, a)
		"chegada": await _chegada(jogo, a)      # partida nova: ela vem de fora do portao, e a espera vista de varios lados
		"pronta":                               # com amostra=0..3: a vila pronta, na hora `h`, com quem mora nela andando
			hora(jogo, float(a.get("h", "0.5")))
			camera(jogo, _ponto(a.get("em_vista", "3,18")), float(a.get("largura", "15.8")))
			jogo.hud.hide()
			batidas(int(a.get("espera", "240")))
		"hora":                                 # hora=0.35 olha=x,y largura=15.8 espera=200 dia=20
			var quem: Array = Array((a.quem as String).split(",")) if a.has("quem") else TODOS.duplicate()
			quem.erase(a.get("porta", ""))
			if a.has("muda"):
				muda[(a.muda as String).get_slice(":", 0)] = _ponto((a.muda as String).get_slice(":", 1))
			povoar(jogo, quem, int(a.get("nivel", "2")), int(a.get("dia", "20")), COISAS + [["lampiao", Vector2(-1.6, 15.4)], ["lampiao", Vector2(2.0, 15.4)]] if a.has("luzes") else COISAS)
			_por_na_mesa(jogo.mundo)
			situar(jogo.mundo, a)
			jogo.oficina.refazer()
			hora(jogo, float(a.get("h", "0.35")))
			var c := _ponto(a.get("em_vista", "0,17")) if not a.has("na_casa") else Obras.meio(jogo.mundo.obras.em(jogo.mundo.vila.casa_de(a.na_casa))) + Vector2(0, 1.2)      # na_casa=vaca
			if a.has("heroi"):
				jogo.heroi.levar(_ponto(a.heroi))
				jogo.vila_viva.heroi = _ponto(a.heroi)
			else:
				jogo.heroi.hide()
			camera(jogo, c, float(a.get("largura", "15.8")), float(a.get("graus", "43")))
			batidas(int(a.get("espera", "200")))
			if a.has("junto"):                      # junto=vaca:2: a camera vai ate onde este esta
				c = jogo.vila_viva.corpo(a.junto).lugar()
				camera(jogo, c, float(a.get("largura", "15.8")), float(a.get("graus", "43")))
				batidas(3)
			if a.has("toca"):                       # toca=galinha:1: a pessoa tocou neste parente
				var dele: Vector2 = jogo.vila_viva.corpo(a.toca).lugar()
				jogo.heroi.show()
				jogo.heroi.levar(dele + Vector2(0.95, 0.45))
				jogo.heroi.rotation.y = -1.9
				jogo.vila_viva.heroi = dele + Vector2(0.95, 0.45)
				jogo.vila_viva.parente_falou((a.toca as String).get_slice(":", 0), int((a.toca as String).get_slice(":", 1)))
				for k in 60:
					batidas(int(k % 5 == 0))
					await jogo.get_tree().process_frame
			if a.has("joao"):
				print("GPU joao: ", jogo.mundo.empreitada.agora(), " fica em ", jogo.vila_viva.roteiro.servico._lugar, " vivas ", jogo.mundo.terras.vivas.keys())
			if a.has("conta"):                      # conta=1: quem esta onde, e fazendo o que
				for id: String in jogo.vila_viva.todos():
					var v: Vizinho = jogo.vila_viva.corpo(id)
					print("GPU ", id, " ", jogo.vila_viva.sei[id].chave, " em ", v.lugar().snappedf(0.1), " ", v.fazendo(), "" if not jogo.vila_viva.sei[id].dentro else " DENTRO", " fila ", v.fila.size())
			if a.has("limpa"):
				jogo.hud.hide()
			if a.has("sem"):                        # para contar os desenhos de cada coisa
				jogo.vila_viva.hide()
			if a.has("cochilam"):                   # cochilam=preguica,sapo: cada um no seu assento
				for id: String in (a.cochilam as String).split(","):
					jogo.vila_viva.sei[id].vez = 0
					jogo.vila_viva.gente[id].mandar(jogo.vila_viva.roteiro._sentar(id, {lugar = &"casa", fazendo = &"cochilar"}, RandomNumberGenerator.new()))
					jogo.vila_viva.sei[id].parte_em = Compasso.n + 9999
				batidas(int(a.get("depois", "150")))
			if a.has("janela"):                     # todos na janela de uma vez
				for id: String in jogo.vila_viva.gente:
					jogo.vila_viva.roteiro.por_na_janela(id)
					jogo.vila_viva.sei[id].parte_em = Compasso.n + 9999
					jogo.vila_viva.sei[id].chave = "janela"
				batidas(3)
			if a.has("cada"):
				await _cada(jogo, float(a.cada), a.saida)
			if a.has("corre"):                      # a casa ficou pronta: corre ate ela
				jogo.vila_viva.roteiro.correr_para_casa(a.corre)
				a.filme = a.corre
			if a.has("cresce"):                     # cresce=vaca: a obra da casa acaba agora
				for k in 3:
					await jogo.get_tree().process_frame
				await RenderingServer.frame_post_draw
				jogo.get_viewport().get_texture().get_image().save_png((a.saida as String).replace(".png", "_antes.png"))
				jogo.mundo.empreitada.fila.clear()
				jogo.mundo.vila.crescer(a.cresce)
				await _filme(jogo, a)
				camera(jogo, c, float(a.get("largura", "15.8")), float(a.get("graus", "43")))
				batidas(2)
			if a.has("filme"):
				await _filme(jogo, a)
			if a.has("quem_fala"):
				if a.has("recorte"):
					(load("res://testes/vila_estados.gd") as GDScript).recorte(jogo, int(a.recorte))
				await _conversas(jogo, a)


## Um retrato de cada vizinho, todos numa folha so. `metros` e a largura do que cabe em cada um.
static func _cada(jogo: Node3D, metros: float, saida: String) -> void:
	var ids: Array = jogo.vila_viva.todos()
	var folha := Image.create_empty(1600, 400 * ceili(ids.size() / 4.0), false, Image.FORMAT_RGB8)
	for i in ids.size():
		var v: Vizinho = jogo.vila_viva.corpo(ids[i])
		camera(jogo, v.lugar(), metros * 2.2, 36.0)
		for id: String in ids:
			jogo.vila_viva._ver(id)
		jogo.vila_viva.vista.abrir(v.lugar())
		batidas(3)
		for k in 3:
			await jogo.get_tree().process_frame
		await RenderingServer.frame_post_draw
		var f := jogo.get_viewport().get_texture().get_image()
		f.convert(Image.FORMAT_RGB8)
		var lado := f.get_height()
		f = f.get_region(Rect2i((f.get_width() - lado) / 2, 0, lado, lado))
		f.resize(396, 396)
		folha.blit_rect(f, Rect2i(0, 0, 396, 396), Vector2i(i % 4 * 400 + 2, i / 4 * 400 + 2))
	folha.save_png(saida.replace(".png", "_cada.png"))


## A tela de conversa aberta com cada um, na vila de verdade, como a pessoa ve. conversa=ama,gosta... mostra a reacao.
static func _conversas(jogo: Node3D, a: Dictionary) -> void:
	var ids: PackedStringArray = (a.quem_fala as String).split(",")
	var reacoes: PackedStringArray = (a.get("reacao", "") as String).split(",")
	var folha := Image.create_empty(1600, (int(720 * 798.0 / jogo.get_viewport().get_visible_rect().size.x) + 4) * ceili(ids.size() / 2.0), false, Image.FORMAT_RGB8)
	var arvore := jogo.get_tree()
	jogo.set_process(true)
	jogo.hud.show()
	jogo.heroi.show()
	if a.has("tira"):                           # um so, em varios momentos: tira=8 passo=20
		await _tira(jogo, a, ids[0])
		return
	for i in ids.size():
		var id := ids[i]
		var v: Vizinho = jogo.vila_viva.gente[id]
		var p := v.lugar() + v.frente()
		for g: float in [0.0, 0.8, -0.8, 1.6, -1.6, 2.4, -2.4, PI]:
			var longe: Array = [1.05, 1.3].filter(func(x: float) -> bool: return jogo.vila_viva.caminhos.livre(v.lugar() + v.frente().rotated(g) * x, 0.24))
			if not longe.is_empty():                # no balcao, do lado de fora dele
				p = v.lugar() + v.frente().rotated(g) * longe[0]
				break
		jogo.heroi.levar(p)
		RenderingServer.render_loop_enabled = false
		for k in 20:
			await arvore.process_frame
		jogo._mira = {acao = &"conversar", q = Grade.NADA, id = id}
		jogo._fazer(&"conversar")
		for k in int(a.get("quadros", "110")):
			await arvore.process_frame
		if reacoes[i % reacoes.size()] != "":
			jogo.vila_viva._fato(&"presenteou", {morador = id, item = "bolo", reacao = StringName(reacoes[i % reacoes.size()])})
			jogo.vila_viva.reagir(id, &"presente", "bolo")
			for k in int(a.get("depois", "150")):
				await arvore.process_frame
		RenderingServer.render_loop_enabled = true
		for k in 3:
			await arvore.process_frame
		await RenderingServer.frame_post_draw
		var f := jogo.get_viewport().get_texture().get_image()
		f.convert(Image.FORMAT_RGB8)
		f.resize(798, int(f.get_height() * 798.0 / f.get_width()))
		folha.blit_rect(f, Rect2i(Vector2i.ZERO, f.get_size()), Vector2i(i % 2 * 800, i / 2 * (f.get_height() + 2)))
		print("     ", id, " em ", v.lugar(), " heroi ", jogo.heroi.lugar(), " giro ", snappedf(v.giro, 0.01), " faz ", v.fazendo(), " fim ", jogo.vila_viva.sei[id].fim, " fila ", v.fila)
		jogo._fechar_paineis()
	folha.save_png((a.saida as String).replace(".png", "_conversa.png"))


## Um vizinho seguido de perto, a cada `passo` batidas.
static func _chegada(jogo: Node3D, a: Dictionary) -> void:
	var m: Mundo = jogo.mundo
	m.relogio.passos = 900
	if a.has("recorte"):
		(load("res://testes/vila_estados.gd") as GDScript).recorte(jogo, int(a.recorte))
	if a.has("canteiro"):                       # cavaram bem onde ela esperaria
		m.obras.por("lampiao", Grade.quadrado(VizinhoRoteiro.ESPERA), Vector2i.ONE)
		m.mudou_obra.emit(Grade.quadrado(VizinhoRoteiro.ESPERA))
	m.vila.esperando = "capivara"
	m.vila.fato.emit(&"no_portao", {morador = "capivara"})
	var p: Vector2 = jogo.vila_viva.roteiro.portao()
	print("     espera em ", p)
	var fotos := []
	for k: int in [30, 22, 18, 16]:             # batidas entre uma foto e outra, com a pessoa parada perto
		fotos.append([Vector2(0.6, 7.0), k])
	for d: Vector2 in [Vector2(0.5, -1.2), Vector2(1.3, 0.1), Vector2(0.2, -2.3), Vector2(1.0, -3.6)]:
		fotos.append([p + d, 60])
	var alto := int(800.0 * jogo.get_viewport().get_texture().get_height() / jogo.get_viewport().get_texture().get_width())
	var folha := Image.create_empty(1600, (alto + 4) * 4, false, Image.FORMAT_RGB8)
	for i in fotos.size():
		jogo.heroi.levar(fotos[i][0])
		jogo.vila_viva.heroi = fotos[i][0]
		jogo.ambiente.seguir(jogo.heroi.position, -1.0)
		batidas(fotos[i][1])
		for k in 160 if i in [3, 7] else 0:     # espera o balao dela: a exclamacao tem de ser vista junto com a seta
			if jogo.vila_viva.sei.capivara.balao_ate > jogo.vila_viva.batidas() + 14 and jogo.vila_viva.batidas() > jogo.vila_viva.sei.capivara.balao_em + 5:
				break
			batidas(1)
		for k in 4:
			await jogo.get_tree().process_frame
		jogo.ambiente.seguir(jogo.heroi.position, -1.0)
		await RenderingServer.frame_post_draw
		var f := jogo.get_viewport().get_texture().get_image()
		f.convert(Image.FORMAT_RGB8)
		if i == 4:
			f.save_png((a.saida as String).replace(".png", "_espera.png"))
		f.resize(798, alto)
		folha.blit_rect(f, Rect2i(0, 0, 798, alto), Vector2i(i % 2 * 802, i / 2 * (alto + 4)))
	folha.save_png((a.saida as String).replace(".png", "_chegada.png"))


static func _filme(jogo: Node3D, a: Dictionary) -> void:
	var n := int(a.get("tira", "12"))
	var folha := Image.create_empty(1600, 400 * ceili(n / 4.0), false, Image.FORMAT_RGB8)
	var v: Vizinho = jogo.vila_viva.corpo(a.filme) if a.has("filme") else null      # sem filme: a casa que cresce, com a camera parada
	var c := func() -> Vector2: return v.lugar() if v != null else Obras.meio(jogo.mundo.obras.em(jogo.mundo.vila.casa_de(a.cresce))) + Vector2(0, 0.9)
	for i in n:
		camera(jogo, c.call(), float(a.get("metros", "2.8")) * 2.2, float(a.get("graus", "36")))
		batidas(int(a.get("passo", "4")))
		camera(jogo, c.call(), float(a.get("metros", "2.8")) * 2.2, float(a.get("graus", "36")))
		for k in 3:
			await jogo.get_tree().process_frame
		await RenderingServer.frame_post_draw
		var f := jogo.get_viewport().get_texture().get_image()
		f.convert(Image.FORMAT_RGB8)
		var lado := f.get_height()
		f = f.get_region(Rect2i((f.get_width() - lado) / 2, 0, lado, lado))
		f.resize(396, 396)
		folha.blit_rect(f, Rect2i(0, 0, 396, 396), Vector2i(i % 4 * 400 + 2, i / 4 * 400 + 2))
	folha.save_png((a.saida as String).replace(".png", "_filme.png"))


static func _tira(jogo: Node3D, a: Dictionary, id: String) -> void:
	var n := int(a.tira)
	var folha := Image.create_empty(1600, 402 * ceili(n / 4.0), false, Image.FORMAT_RGB8)
	var arvore := jogo.get_tree()
	var v: Vizinho = jogo.vila_viva.gente[id]
	var p: Vector2 = v.lugar() + v.frente() * 1.05
	jogo.heroi.levar(p)
	RenderingServer.render_loop_enabled = false
	for k in 10:
		await arvore.process_frame
	jogo._mira = {acao = &"conversar", q = Grade.NADA, id = id}
	jogo._fazer(&"conversar")
	if a.has("reacao"):                         # sem reacao: a chegada dele, desde o primeiro quadro
		for k in 130:
			await arvore.process_frame
		jogo.vila_viva._fato(&"presenteou", {morador = id, item = "bolo", reacao = StringName(a.reacao)})
		jogo.vila_viva.reagir(id, &"presente", "bolo")
	if a.get("reacao", "") == "subiu":
		jogo.vila_viva._fato(&"subiu", {morador = id})
		jogo.vila_viva.reagir(id, &"comemorar")
	for i in n:
		RenderingServer.render_loop_enabled = false
		for k in int(a.get("passo", "20")) - 2:
			await arvore.process_frame
		RenderingServer.render_loop_enabled = true
		for k in 2:
			await arvore.process_frame
		await RenderingServer.frame_post_draw
		var f := jogo.get_viewport().get_texture().get_image()
		f.convert(Image.FORMAT_RGB8)
		var c: Vector2 = jogo.ambiente.camera.unproject_position(Vector3(v.lugar().x, 0.75, v.lugar().y))
		var lado := int(f.get_height() * 0.62)
		f = f.get_region(Rect2i(clampi(int(c.x) - lado / 2, 0, f.get_width() - lado), clampi(int(c.y) - lado / 2, 0, f.get_height() - lado), lado, lado))
		f.resize(398, 398)
		folha.blit_rect(f, Rect2i(0, 0, 398, 398), Vector2i(i % 4 * 400, i / 4 * 402))
	folha.save_png((a.saida as String).replace(".png", "_tira.png"))


static func _ponto(t: String) -> Vector2:
	return Vector2(float(t.split(",")[0]), float(t.split(",")[1]))


## festa=1, porta=lobo, ataque=0, ajudam=1: o que ha de especial neste dia.
static func situar(m: Mundo, a: Dictionary) -> void:
	var v := m.vila
	if a.has("festa"):
		v._abrir_festa()
	if a.has("porta"):
		v.estado.erase(a.porta)
		v.esperando = a.porta
	if a.has("ataque"):
		v.ataque_em = int(a.ataque)
		for x in 9:
			por(m, "cerca", Vector2(-10 + x, -5))
	if a.has("ajudam"):
		var alvos := m.obras.todas("cerca") if a.has("ataque") else m.obras.todas("lampiao")
		for id: String in (a.ajudam as String).split(","):
			v.tarefas[id] = alvos[v.tarefas.size() % alvos.size()].q
	for id: String in ["galinha", "vaca", "ovelha"]:        # parentes=0..3 em cada casa; sem dizer, a familia inteira
		if v.estado.has(id) and int(a.get("parentes", "3")) > 0:
			v.estado[id].familia = 1 + int(a.get("parentes", "3"))
	match a.get("joao", ""):                    # joao=fita|terra|casa: o servico dele
		"fita":
			var perto := Vector2(float((a.get("arvore", "-6,12") as String).split(",")[0]), float((a.get("arvore", "-6,12") as String).split(",")[1]))
			var melhor := Grade.NADA
			for k in m.objetos.lista:
				if m.pode_marcar(k) and (melhor == Grade.NADA or m.objetos.lista[k].onde.distance_to(perto) < m.objetos.lista[melhor].onde.distance_to(perto)):
					melhor = k
			m.objetos.marcados.append(melhor)
			print("     fita em ", m.objetos.lista[melhor])
		"terra":
			m.terras.em_obra[a.get("terra", "sudeste")] = true
			m.empreitada.por(&"terra", a.get("terra", "sudeste"))
			m.fato.emit(&"chamou", {terra = a.get("terra", "sudeste")})
		"casa":
			v.estado[a.get("de", "vaca")].familia = 1 + int(a.get("tinha", "0"))
			m.empreitada.por(&"casa", a.get("de", "vaca"))
	if a.has("banca"):
		for id: String in v.presentes():
			v.banca[m.ajustes.morador(id).produz] = 1
	v._hora_da_rotina = []


static func _por_na_mesa(m: Mundo) -> void:
	for id: String in ["bolo", "pao", "suco_uva", "queijo", "pizza"]:
		if m.ajustes.itens().has(id):
			m.vila.mesa[id] = 3


## Um vizinho em varias poses lado a lado: vizinhos=poses quem=capivara clipe=andar
static func _poses(jogo: Node3D, a: Dictionary) -> void:
	jogo.set_process(false)
	jogo.heroi.hide()
	var clipes: PackedStringArray = a.get("clipe", "andar").split(",")
	var quantas := int(a.get("quantas", "8"))
	var quem: PackedStringArray = a.get("quem", "capivara").split(",")
	var z := 0.0
	var lado := a.has("lado")                   # lado=1: um de cada, um do lado do outro
	for q in quem:
		for c in clipes:
			for i in quantas:
				var v := Vizinho.new()
				jogo.add_child(v)
				if q.contains(":"):                 # parente: quem=vaca:2
					v.montar(q.get_slice(":", 0), VizinhoFamilia.corpo_de(q.get_slice(":", 0), Ajustes.familias()[q.get_slice(":", 0)].parentes[int(q.get_slice(":", 1))]))
				else:
					v.montar(q)
				if c in ["machado", "picareta"] or a.has("cabo"):
					v.segurar(Materiais.malhas("res://arte/personagem.glb")[(a.get("cabo", c) as String).capitalize()], StringName(a.get("cabo", c)))
				v.levar(Vector2((quem.find(q) - quem.size() * 0.5 + 0.5 if lado else i - quantas * 0.5 + 0.5) * float(a.get("vao", "1.25")), z + float(a.get("z", "0"))), deg_to_rad(float(a.get("giro", "0"))))
				v._nome = &"" 
				v._de = []
				v._por(StringName(c), int(a.get("pula", "1")) * i)
				v._passagem = 0
				v._vestir_pose()
				v._posicionar()
			z += 0.0 if lado else float(a.get("fila", "1.7"))
	if a.has("limpa"):
		jogo.hud.hide()
	jogo.ambiente.assistir(Vector2(0, z * 0.5 - 0.6 + float(a.get("z", "0"))), float(a.get("largura", "11")), -1.0)
