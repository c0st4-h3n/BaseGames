extends RefCounted
## As cenas da casa por dentro e da tela de criar, para as fotos (`foto.gd casa=...`) e para os testes.

## [movel, x, y, giro, cor]
const CHEIA := [["cama", 0, 0, 0, 3], ["guarda_roupa", 3, 0, 0, -1], ["estante", 4, 0, 0, 8], ["relogio_cuco", 5, 0, 0, -1], ["quadro_vaca", 0, 0, 0, -1], ["quadro_fazenda", 3, 0, 0, -1],
	["geladeira", 0, 4, 1, -1], ["fogao_lenha", 0, 5, 1, -1], ["mesa_jantar", 2, 4, 0, -1], ["cadeira", 1, 4, 3, -1], ["cadeira", 3, 4, 1, 1], ["tapete_redondo", 5, 3, 0, -1], ["tapete_listrado", 6, 1, 0, 9], ["sofa", 5, 2, 0, -1], ["radio", 6, 2, 0, -1],
	["aquario", 7, 4, 3, -1], ["bau", 1, 0, 0, -1], ["luminaria", 4, 2, 0, -1], ["planta_sala", 7, 0, 0, -1]]


static func mobiliar(m: Mundo, moveis := CHEIA) -> void:
	for x: Array in moveis:
		m.economia.pecas[x[0]] += 1
		if not m.casa.por(x[0], Vector2i(x[1], x[2]), x[3]):
			m.economia.pecas[x[0]] -= 1
			print("ERROR nao coube %s: %s" % [x[0], m.casa.impede(x[0], Vector2i(x[1], x[2]))])
			continue
		var c := m.ajustes.construcao(x[0])
		m.casa._camada(c)[Vector2i(x[1], x[2])].cor = x[4]
	m.casa.mudou.emit()


static func com_lembranca(m: Mundo) -> void:
	m.economia.pecas["trofeu_grandao"] = 1
	m.vila.album.festas = {"flores": 14, "junina": 56, "luau": 28}
	var v: GDScript = load("res://testes/vila_estados.gd")
	v.cheia(m, 3)


## Entra pela porta e espera o corte acabar.
static func entrar(jogo: Node) -> void:
	jogo.heroi.levar(jogo._lugar_porta)
	jogo.por_dentro.entrar(jogo.heroi)
	for i in 240:
		await jogo.get_tree().process_frame
		if jogo.por_dentro.aberto and not jogo.por_dentro.passando() and not jogo.heroi.ocupado():
			return


## Quanto se desenha agora: fora, dentro, arrumando e criando o personagem.
static func pesar(jogo: Node, onde: String) -> void:
	RenderingServer.render_loop_enabled = true
	var t := jogo.get_tree()
	for i in 12:
		await t.process_frame
	var chamadas := 0
	var triangulos := 0
	var cpu := 0.0
	for i in 6:
		await RenderingServer.frame_post_draw
		chamadas = maxi(chamadas, int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)))
		triangulos = maxi(triangulos, int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)))
		cpu += Performance.get_monitor(Performance.TIME_PROCESS)
	RenderingServer.render_loop_enabled = false
	print("GPU peso %-10s %4d chamadas  %7d triangulos  %4d ouvintes do Compasso  %5d nos" % [onde, chamadas, triangulos, Compasso.bateu.get_connections().size(), t.get_node_count()])


## casa=<cena>[,<cena>]: peso (mede e escreve), vazia, cheia, noite, tarde, outono, inverno, papel-1..5, sentado, deitado, cortina-0..3, visita, arrumar, arrumar-pegar, arrumar-cor, arrumar-parede, arrumar-piso
static func cena(jogo: Node, nome: String) -> void:
	var m: Mundo = jogo.mundo
	var p := nome.split("-")
	var d: PorDentro = jogo.por_dentro
	var t := jogo.get_tree()
	m.economia.mochila["tinta"] = 5
	if p[0] != "vazia":
		com_lembranca(m)
		mobiliar(m)
	m.economia.moedas = 740
	if p[0] in ["primavera", "outono", "inverno"]:
		m.relogio.dia = {"primavera": 6, "outono": 33, "inverno": 48}[p[0]]
	m.relogio.passos = int(m.relogio.duracao_dia * {"noite": 0.97, "tarde": 0.72}.get(p[0], 0.3))
	jogo._olhar_o_ceu()
	if p[0] == "peso":
		await pesar(jogo, "fora")
	await entrar(jogo)
	jogo.heroi.levar(d.chao.origem + Vector2(0.4, 0.6))
	if "papel" in m.casa and p.size() > 1 and p[0] == "papel":
		m.casa.papel = int(p[1])
		m.casa.piso = int(p[2])
		m.casa.cor = int(p[3])
		m.casa.mudou.emit()
	match p[0]:
		"peso":
			await pesar(jogo, "dentro")
			d.arrumar()
			await pesar(jogo, "arrumando")
			jogo._fechar_paineis()
			jogo._abrir_tela(&"criar", {primeira = false})
			await pesar(jogo, "criando")
		"sentado":
			d.usar(m.casa.moveis[Vector2i(5, 2) if p.size() < 2 else Vector2i(3, 4)])
		"deitado":                              # deitado, deitado-1..3 (a cama girada), deitado-chao
			if p.size() > 1:
				for x: Dictionary in m.casa.todos():
					m.casa.tirar(x.q)
				if p[1] != "chao":
					mobiliar(m, [["cama", 3, 2, int(p[1]), 3]])
			d._deitar()
		"cortina":                              # cortina-0..3: a pose em que o corte esta fechando
			d._cortina.passar(func() -> Vector2: return PorDentro._na_tela(d.quarto.camera, jogo.heroi), Callable())
			d._cortina._k = int(p[1])
			d._cortina._por(MovelCortina.FECHA[int(p[1])])
			Compasso.por_segundo = 0.01
		"visita":
			d.visitas(["capivara", "sapo", "onca"])
		"radio":
			d.usar(m.casa.moveis[Vector2i(6, 2)])
		"arrumar":
			m.economia.pecas["cadeira"] = 1
			m.economia.pecas["bau"] = 2
			d.arrumar()
			for i in 30:
				await t.process_frame
			var a := d.painel
			match p[1] if p.size() > 1 else "":
				"pegar": a._pegar("planta_sala")
				"ruim":
					a._pegar("cadeira")
					a._levar(Vector2i(2, 4))
				"comprar": a._pegar("geladeira")
				"tranca": a._pegar("aquario")
				"escolhido": a._escolher(m.casa.moveis[Vector2i(5, 2)])
				"cor":
					a._escolher(m.casa.moveis[Vector2i(5, 2)])
					a._apertou(&"cor")
				"parede", "piso": a._ver(StringName(p[1]))


## Finge o furo da camera e a curva da tela.
static func recorte(jogo: Node, lado: int) -> void:
	(load("res://testes/vila_estados.gd") as GDScript).recorte(jogo, lado)
