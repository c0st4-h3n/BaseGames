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


## casa=<cena>[,<cena>]: vazia, cheia, noite, tarde, outono, inverno, papel-1..5, sentado, deitado, visita, arrumar, arrumar-pegar, arrumar-cor, arrumar-parede, arrumar-piso
static func cena(jogo: Node, nome: String) -> void:
	var m: Mundo = jogo.mundo
	var p := nome.split("-")
	var d: PorDentro = jogo.por_dentro
	var t := jogo.get_tree()
	m.economia.moedas = 740
	m.economia.mochila["tinta"] = 5
	if p[0] in ["outono", "inverno", "verao"]:
		m.relogio.dia = {"verao": 20, "outono": 33, "inverno": 48}[p[0]]
	if p[0] != "vazia":
		com_lembranca(m)
		mobiliar(m)
	m.relogio.passos = int(m.relogio.duracao_dia * {"noite": 0.97, "tarde": 0.72}.get(p[0], 0.3))
	jogo._olhar_o_ceu()
	await entrar(jogo)
	jogo.heroi.levar(d.chao.origem + Vector2(0.4, 0.6))
	if "papel" in m.casa and p.size() > 1 and p[0] == "papel":
		m.casa.papel = int(p[1])
		m.casa.piso = int(p[2])
		m.casa.cor = int(p[3])
		m.casa.mudou.emit()
	match p[0]:
		"sentado":
			d.usar(m.casa.moveis[Vector2i(5, 2) if p.size() < 2 else Vector2i(3, 4)])
		"deitado":
			d._deitar()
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
