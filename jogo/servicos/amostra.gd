class_name Amostra
extends RefCounted
## Uma vila pronta por estacao, para conhecer em minutos o que leva horas para construir: os dezesseis vizinhos, familias de todo tamanho
## e o Joao no meio de uma obra. Nada dela e salvo: quem visita volta
## para a propria fazenda como deixou, e quem fecha o jogo no meio da visita abre na fazenda dele.

const SEMENTE := 7
const CHEGADA := Vector2(4.0, 17.4)             ## na praca, com a mesa e as casas em volta
const HERANCA := ["sul", "leste", "oeste", "norte"]
## o dia em que o grandao de cada estacao vem com esta semente; a festa e no dia 14
const DIAS := [12, 24, 40, 53]
const HORA := 0.47                              ## logo antes de a vila ir para a praca
const AMIZADE := {capivara = 4, tatu = 3, joao = 3, galinha = 3, angola = 3, vaca = 4, tamandua = 3, quati = 2, ovelha = 2, arara = 4, tucano = 2, sapo = 3, preguica = 2, onca = 3, jabuti = 2, lobo = 1}
const FAMILIA := {vaca = 4, galinha = 3, ovelha = 2} ## quantos moram em cada casa
const EM_OBRA := "sudeste"                      ## a terra que o Joao esta abrindo, a um dia e meio do comeco
const MATERIAL := {madeira = 120, pedra = 30, tijolo = 16} ## da para aumentar mais uma casa

## peca x y [giro] [cor]
const OBRAS := """
moinho 13 11
forno 17 11
tacho 21 11
casa_capivara 3 25
casa_tatu 7 27
casa_angola 11 25
casa_arara 15 25
casa_quati 22 25
casa_tucano 27 27
casa_preguica 3 31
casa_onca 12 31
casa_jabuti 26 31
mesa 18 28
banca 22 29
fonte 15 29
casa_sapo 34 9
casa_tamandua 24 -5
casa_lobo -9 4
casa_ovelha 11 15
casa_vaca 17 15
casa_galinha 21 15
casa_joao 25 15
granja -4 9
leiteria -9 9
fiacao -13 9
queijeira -3 5
tear -6 5
irrigador 23 5
irrigador 26 5
irrigador 28 11
besta 8 25
besta 29 31
besta 43 8
besta 43 14
besta -14 6
besta -14 13
besta 16 -9
besta 21 -8
cerca 42 10
cerca 42 11
cerca 42 12
poste_luz 18 27
poste_luz 21 31
poste_luz 11 29
poste_luz 26 29
banco 13 29
banco 20 31
quadro_avisos 21 27
canteiro_rosa 14 28 0 0
canteiro_margarida 17 31 0 2
canteiro_lavanda 14 30
canteiro_lavanda 14 17
canteiro_margarida 20 17 0 1
vaso_girassol 24 17
canteiro_rosa 21 28 0 4
roseira 6 25
roseira 10 28
vaso_girassol 2 28
vaso_girassol 7 26
bandeirinhas 19 26
varal_luz 18 31
arco_flor 19 24
estatua_capivara 10 32
rede 7 31
banco_tronco 22 33
banco_tronco 24 33
fogueira 23 33
caixa_correio 11 28
topiaria 24 31
jabuticabeira 29 25
laguinho 36 13
guarda_sol 33 13
coqueiro 38 9
sapo_pedra 37 11
catavento 27 3
espantalho 29 9
galo_vento 21 3
pilha_lenha 11 13
barril 23 13
carrinho_mao 25 8
casinha_passaro 14 4
balanco 21 -3
gangorra 21 -5
mesa_piquenique 28 -2
"""
## peca x y ate_x ate_y: em linha, passando por cima do que ja tem
const LINHAS := """
caminho_pedra 1 30 30 30
caminho_pedra 19 23 19 33
caminho_pedra 20 23 20 33
caminho_pedra 21 32 25 32
caminho_madeira 32 10 41 10
caminho_flor 23 -6 30 -6
caminho_terra -1 12 -14 12
caminho_terra 12 18 23 18
cerquinha_branca -14 8 -2 8
cerquinha_branca 21 8 27 8
cerca_viva 2 34 9 34
"""
## a volta da fabrica: [de, ate] seguindo a ordem. Sai do caixote por baixo e volta por cima
const VOLTA := [[13, 9], [13, 10], null, [15, 12], [16, 12], null, [19, 12], [20, 12], null, [22, 10], [22, 9], [21, 9], [20, 9], [19, 9], [18, 9], [17, 9], [16, 9], [15, 9], [15, 8]]
const ROCAS := [Rect2i(21, 4, 6, 4), Rect2i(26, 10, 5, 3)]
## o que cada estacao pos a mais, nos mesmos lugares
const DA_ESTACAO := [
	"coroa_festa 17 33\npipa 25 2\ncanteiro_margarida 23 28 0 3\ncanteiro_rosa 9 26 0 6",
	"barraca_praia 34 14\nguarda_sol 38 14\ncoqueiro 32 8\ncacto 25 28",
	"tonel_uva 17 32\nvela_abobora 17 29\nvela_abobora 21 29\nespantalho 9 26",
	"mastro_sao_joao 17 32\nfogueira 21 29\nlanterna_papel 23 28\nlanterna_papel 14 27"]

static var visitando := -1                      ## a estacao da vila que se esta vendo; -1 = na propria fazenda


static func aberta() -> bool:
	return visitando >= 0


static func boas_vindas() -> String:
	return "%s numa vila pronta. Hoje à noite vem o Grandão.\nNada daqui é salvo: para voltar, toque na pausa." % Ajustes.calendario().estacoes[visitando].nome


## Poe o mundo no ponto da amostra desta estacao, na manha do dia em que o grandao vem.
static func montar(m: Mundo, estacao: int) -> void:
	m.semente = SEMENTE
	m.relogio.dia = DIAS[estacao] - 1
	for id: String in HERANCA:
		m.terras.vivas[id] = true
	var e := m.economia
	for p in m.ajustes.pesquisas:
		e.sabe[p.id] = true
	for c in m.ajustes.construcoes:
		if e.pecas.has(c.id):
			e.pecas[c.id] = 99
	_gente(m)
	for l in OBRAS.strip_edges().split("\n") + (DA_ESTACAO[estacao] as String).split("\n"):
		_por(m, l.split(" "))
	_volta(m)
	for l in LINHAS.strip_edges().split("\n"):
		var p := l.split(" ")
		var q := Vector2i(int(p[1]), int(p[2]))
		var ate := Vector2i(int(p[3]), int(p[4]))
		while true:
			if m.impede(p[0], q) == "":
				m.construir(p[0], q)
			if q == ate:
				break
			q += (ate - q).sign()
	_roca(m, estacao)
	for c in m.ajustes.construcoes:             # sobra pouco de cada, para a pessoa por do jeito dela
		if e.pecas.has(c.id):
			e.pecas[c.id] = 0 if c.tipo == "vila" else mini(e.pecas[c.id], 2)
	e.moedas = 99999
	e.mochila.merge(m.terras.dados(EM_OBRA).get("custa", {}), true)
	m.chamar(EM_OBRA)
	_bolsa(m, estacao)
	m.dormir()
	var ate := int(m.relogio.duracao_dia * HORA) # de manha cedo todos ainda estao em casa: chega com a praca enchendo
	m.adiantar(ate - m.relogio.passos)


static func _por(m: Mundo, p: PackedStringArray) -> bool:
	var q := Vector2i(int(p[1]), int(p[2]))
	if m.impede(p[0], q) != "" or not m.construir(p[0], q, int(p[3]) if p.size() > 3 else 0):
		return false
	if p.size() > 4:
		m.obras.em(q).cor = int(p[4])
	return true


static func _volta(m: Mundo) -> void:
	for i in VOLTA.size():
		if VOLTA[i] == null:
			continue
		var q := Vector2i(VOLTA[i][0], VOLTA[i][1])
		var giro := 0
		if i + 1 < VOLTA.size() and VOLTA[i + 1] != null:
			giro = Obras.DIRECOES.find(Vector2i(VOLTA[i + 1][0], VOLTA[i + 1][1]) - q)
		elif i + 1 < VOLTA.size():              # entra na maquina no mesmo rumo
			giro = Obras.DIRECOES.find(q - Vector2i(VOLTA[i - 1][0], VOLTA[i - 1][1]))
		else:
			giro = Obras.DIRECOES.find(Vector2i.LEFT)
		m.construir("esteira", q, giro)


static func _gente(m: Mundo) -> void:
	var v := m.vila
	var k := 0
	for x in m.ajustes.moradores:
		var nivel: int = AMIZADE[x.id]
		var ficha := Vila._novo(maxi(1, m.relogio.dia - 47 + k * 3))
		ficha.conheceu = true
		ficha.pontos = Vila.PONTOS[nivel] + 2
		ficha.carta = nivel
		for i: String in x.ama.slice(0, 1) + x.gosta.slice(0, 2):
			ficha.provou[i] = true
		if FAMILIA.has(x.id):
			ficha.familia = FAMILIA[x.id]
		v.estado[x.id] = ficha
		v.niveis[x.id] = nivel
		v.album.vizinhos[x.id] = ficha.chegou
		k += 1


static func _roca(m: Mundo, estacao: int) -> void:
	var plantas := m.ajustes.cultivos.filter(func(c: Cultivo) -> bool: return c.estacao == estacao)
	for r: Rect2i in ROCAS:                     # canteiro alem da terra comprada some quando o replay da noite refaz a fazenda
		m.economia.terra = maxi(m.economia.terra, m.cultivos.canteiros.size() + r.get_area())
		for y in r.size.y:
			for x in r.size.x:
				var q := r.position + Vector2i(x, y)
				if not m.abrir(q):              # pelo mundo, e nao direto na roca: e ele que liga o irrigador
					continue
				var c: Cultivo = plantas[(y + (1 if r == ROCAS[1] else 0)) % plantas.size()]
				m.cultivos.plantar(q, c.id)
				m.cultivos.canteiros[q].idade = maxi(0, c.dias - (x % 3))


static func _bolsa(m: Mundo, estacao: int) -> void:
	var e := m.economia
	e.moedas = 6500
	for c in m.ajustes.cultivos:
		if c.estacao == estacao:
			e.mochila[c.id] = 14
			e.sementes[c.id] = 12
	for id: String in ["broa", "geleia", "queijo", "leite", "ovo", "la", "farinha"]:
		if e.mochila.has(id):
			e.mochila[id] = 4
	for x in m.ajustes.moradores:
		e.mochila[x.produz] = 6
	e.mochila.merge(MATERIAL, true)
	for id: String in ["milho", "tomate"]:      # moinho e forno vivem do milho, o tacho do tomate: da para mais de tres dias de visita
		e.caixote[id] = 300
	for id: String in ["pao_de_queijo", "bolo", "torta", "pizza", "suco_melancia", "milho"]:
		if e.mochila.has(id):
			m.vila.mesa[id] = 3
