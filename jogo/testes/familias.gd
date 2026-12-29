extends "res://testes/base.gd"
## As familias da Filo, da Mimosa e da Dalva: quanto fazem por dia, quando sai, e a casa que cresce.

const AMIGOS := preload("res://testes/amigos.gd")
const ONDE := Vector2i(17, 13)
var ajustes: Ajustes = load("res://dados/ajustes.tres")
var mapa := Mapa.new()


func _fazenda(quem: Array = ["joao", "galinha"], amizade := 1) -> Mundo:
	var m := mapa.mundo(ajustes)
	m.com_ataques = false
	m.semente = 7
	m.economia.moedas = 99999
	for id in m.economia.pecas:
		m.economia.pecas[id] = 1 if ajustes.construcao(id).unica else 9
	for id: String in ["madeira", "pedra", "tijolo"]:
		m.economia.mochila[id] = 500
	m.relogio.dia = 3
	AMIGOS.sozinho(m)
	for id: String in quem:
		AMIGOS.ensinar(m, id, amizade)
	return m


func _casa(m: Mundo, id: String) -> void:
	_certo(m.construir("casa_" + id, Vizinhanca.new(m).lote(3)), "a casa: %s" % id)


func _texto(m: Mundo) -> String:
	return JSON.stringify(m.para_dados())


## Dois mundos iguais. Se nao, mostra so onde comeca a diferenca.
func _mesmo(b: Mundo, a: Mundo, aviso: String) -> void:
	var x := _texto(b)
	var y := _texto(a)
	var i := 0
	while x != y and i < mini(x.length(), y.length()) and x[i] == y[i]:
		i += 1
	_certo(x == y, "%s: veio %s, esperava %s" % [aviso, x.substr(maxi(0, i - 60), 100), y.substr(maxi(0, i - 60), 100)])


func _copia(m: Mundo) -> Mundo:
	var n := mapa.mundo(ajustes)
	n.com_ataques = m.com_ataques
	_certo(n.de_dados(JSON.parse_string(_texto(m))), "abre")
	return n


func _jantou(m: Mundo, id: String, sim := true) -> void:
	m.vila.estado[id].comeu = sim
	m.vila.mudou.emit()


# ------------------------------------------------------------------ a tabela
func teste_a_tabela() -> void:
	var f := Ajustes.familias()
	_igual(f.keys(), ["galinha", "vaca", "ovelha"], "tres especies")
	var nomes := {}
	for m in ajustes.moradores:
		nomes[m.chama] = true
	for e: String in f:
		var x: Dictionary = f[e]
		var obra := ajustes.construcao(x.trabalho)
		_certo(obra != null and obra.trabalho == e and obra.unica and obra.preco == 0 and obra.tipo == "vila", "%s trabalha em %s" % [e, x.trabalho])
		_certo(ajustes.itens().has(x.faz) and x.cada.size() == 2 and x.cada[0] > 0 and x.cada[1] > x.cada[0], "%s faz %s, mais se jantou" % [e, x.faz])
		_igual([x.parentes.size(), x.casa.size()], [3, 3], "%s: tres parentes, tres obras" % e)
		for i in 3:
			var p: Dictionary = x.parentes[i]
			_certo(p.nome != "" and not nomes.has(p.nome) and p.altura > 0.5 and Color.html_is_valid(p.cor), "parente %s" % p)
			nomes[p.nome] = true
			var c: Dictionary = x.casa[i]
			_certo(c.nivel == i + 1 and c.moedas > (x.casa[i - 1].moedas if i > 0 else 0), "cada obra pede mais: %s" % c)
			for id: String in c.custa:
				_certo(ajustes.itens().has(id) and c.custa[id] > 0, "custa %s" % id)
		var gente := ajustes.moradores.filter(func(m: Morador) -> bool: return m.especie == e)
		_certo(gente.size() == 1 and gente[0].produz == x.faz, "e um vizinho desta especie")


func teste_nada_mais_e_criacao() -> void:
	for id: String in ["galinheiro", "curral", "ovelheiro"]:
		_certo(ajustes.construcao(id) == null and ajustes.receitas.all(func(r: Receita) -> bool: return r.maquina != id), "%s nao existe mais" % id)
	_certo(ajustes.pesquisa("criacao") == null and ajustes.pesquisa("curral") == null and ajustes.pesquisa("queijeira") != null, "nem a pesquisa")
	_igual([ajustes.construcao("queijeira").pesquisa, ajustes.pesquisa("tear").antes, ajustes.pesquisa("queijeira").antes], ["queijeira", "queijeira", "esteira"], "o caminho das descobertas")


# ------------------------------------------------------------------ quanto e quando
func teste_por_dia() -> void:
	var m := _fazenda([])
	var cada: Array = Ajustes.familias().galinha.cada
	_igual([m.vila.familia("galinha"), m.vila.por_dia("galinha"), m.vila.parentes("galinha").size()], [0, 0, 0], "ninguem ainda")
	AMIGOS.ensinar(m, "galinha", 1)
	AMIGOS.ensinar(m, "tatu", 1)
	_igual([m.vila.familia("galinha"), m.vila.familia("tatu"), m.vila.parentes("tatu").size()], [1, 1, 0], "ela so, e o Tatu mora sozinho")
	_igual(m.vila.por_dia("galinha"), cada[0], "sem jantar")
	_jantou(m, "galinha")
	_igual(m.vila.por_dia("galinha"), cada[1], "jantou")
	m.vila.crescer("galinha"); m.vila.crescer("galinha")
	_igual([m.vila.familia("galinha"), m.vila.por_dia("galinha")], [3, 3 * cada[1]], "tres pessoas, um jantar")
	_igual(m.vila.parentes("galinha").map(func(p: Dictionary) -> String: return p.nome), ["Neném", "Pipoca"], "quem ja chegou, na ordem")
	AMIGOS.ensinar(m, "sapo", 1)
	m.economia.mochila.cancao = 1
	m.vila.usar("cancao")
	_igual(m.vila.por_dia("galinha"), 6 * cada[1], "dia de cancao, em dobro")
	_igual([m.vila.por_dia("vaca"), m.vila.por_dia("tatu"), m.vila.por_dia("")], [0, 0, 0], "quem nao mora aqui, ou nao tem especie, nao faz nada")
	m.vila.crescer("galinha"); m.vila.crescer("galinha"); m.vila.crescer("tatu"); m.vila.crescer("vaca")
	_igual([m.vila.familia("galinha"), m.vila.familia("tatu"), m.vila.familia("vaca")], [4, 1, 0], "para no quatro, e so nas familias")


## Uma por vez na parte clara, a ultima antes de escurecer, e nada de noite.
func teste_sai_aos_poucos() -> void:
	var m := _fazenda()
	_jantou(m, "galinha")
	m.construir("granja", ONDE)
	var o := m.obras.em(ONDE)
	var n := m.vila.por_dia("galinha")
	_igual([m.producao.trabalho(o), m.producao.faz(o), m.producao.fazendo(o), o.cota], ["galinha", "ovo", "ovo", n], "a granja")
	var quando: Array[int] = []
	m.producao.terminou.connect(func(_o: Dictionary, id: String, quantos: int) -> void:
		_igual([id, quantos], ["ovo", 1], "um ovo")
		quando.append(m.relogio.passos))
	for i in m.relogio.duracao_dia:
		m.passo()
	_igual([quando.size(), o.saida, o.cota], [n, {"ovo": n}, 0], "o dia todo")
	var de: int = m.relogio.duracao_dia / n
	for i in n:
		_certo(absi(quando[i] - de * (i + 1)) <= 2, "o ovo %d em %d" % [i, quando[i]])
	for i in m.relogio.duracao_noite - 5:
		m.passo()
	_igual(quando.size(), n, "de noite nao")
	_certo(m.producao.parada(), "a granja dorme")


## Dormir cedo todo dia rende o mesmo que ficar acordado, e a manha seguinte ja comeca a conta de novo.
func teste_dormir_cedo() -> void:
	var cedo := _fazenda(["joao", "galinha", "vaca", "ovelha"])
	var tarde := _fazenda(["joao", "galinha", "vaca", "ovelha"])
	for m: Mundo in [cedo, tarde]:
		m.construir("granja", ONDE); m.construir("leiteria", Vector2i(20, 13)); m.construir("fiacao", Vector2i(24, 13))
	for dia in 7:
		if dia > 0:
			tarde.adiantar(tarde.relogio.duracao_dia - 300)
		cedo.dormir(); tarde.dormir()
	for lugar: String in ["granja", "leiteria", "fiacao"]:
		var a: Dictionary = cedo.obras.todas(lugar)[0].saida
		_igual(a, tarde.obras.todas(lugar)[0].saida, "%s: igual" % lugar)
		_igual(Economia.soma(a), 7 * int(Ajustes.familias()[ajustes.construcao(lugar).trabalho].cada[0]), "%s: uma semana sem dar jantar ainda rende" % lugar)


## Crescer, jantar e cantar no meio do dia: soma o que falta, sem perder nem repetir.
func teste_muda_no_meio_do_dia() -> void:
	var cada: Array = Ajustes.familias().galinha.cada
	var m := _fazenda(["joao", "galinha", "sapo"])
	m.construir("granja", ONDE)
	var o := m.obras.em(ONDE)
	m.adiantar(m.relogio.duracao_dia / 2 + 10)
	var ja: int = Economia.soma(o.saida)
	_igual([ja + o.cota, o.hoje], [cada[0], cada[0]], "meio dia")
	m.vila.crescer("galinha")
	_igual(ja + o.cota, 2 * cada[0], "chegou mais um: entra na conta de hoje")
	m.economia.mochila.cancao = 1
	m.vila.usar("cancao")
	_igual(ja + o.cota, 4 * cada[0], "e a cancao tambem")
	m.vila.mudou.emit(); m.producao.ligar(); m.vila.mudou.emit()
	_igual(ja + o.cota, 4 * cada[0], "avisar de novo nao soma de novo")
	m.dormir()
	_igual(Economia.soma(o.saida), 4 * cada[0], "saiu tudo")
	_igual(o.cota, 2 * cada[0], "e amanha a cancao acabou")


func teste_esteira_leva() -> void:
	var m := _fazenda(["joao", "vaca"])
	var cx: Vector2i = m.obras.todas(Obras.CAIXOTE)[0].q
	_certo(m.construir("leiteria", cx + Vector2i(0, 3)), "a leiteria: %s" % m.impede("leiteria", cx + Vector2i(0, 3)))
	for i in 2:
		_certo(m.construir("esteira", cx + Vector2i(0, 2 - i), 3), "esteira: %s" % m.impede("esteira", cx + Vector2i(0, 2 - i)))
	m.adiantar(m.relogio.duracao_dia + 50)
	_igual(m.economia.caixote.leite, Ajustes.familias().vaca.cada[0], "o leite vai sozinho para o caixote")
	_igual(m.abastecer(cx + Vector2i(0, 3)), 0, "e nao se poe nada la")


func teste_rachada() -> void:
	var m := _fazenda()
	m.construir("granja", ONDE)
	var o := m.obras.em(ONDE)
	m.adiantar(100)
	o.rachada = true
	m.producao.ligar()
	m.adiantar(1000)
	_igual([Economia.soma(o.saida), m.producao.rende(o)], [0, false], "rachada nao rende")
	m.economia.mochila.massa = 50
	for id in m.economia.mochila:
		m.economia.mochila[id] = maxi(m.economia.mochila[id], 20)
	_certo(m.consertar(ONDE), "conserta")
	m.dormir()
	_igual(Economia.soma(o.saida), Ajustes.familias().galinha.cada[0], "consertou no mesmo dia: nao perdeu")
	o.rachada = true
	m.producao.ligar()
	m.dormir()
	_igual(Economia.soma(o.saida), Ajustes.familias().galinha.cada[0], "um dia inteiro rachada: esse se perde")


## O lugar vem de graca com a vizinha, volta se sumir, muda de lugar e nao se guarda.
func teste_o_lugar_de_trabalho() -> void:
	var m := mapa.mundo(ajustes)
	m.com_ataques = false
	m.semente = 7
	_certo("Filó" in m.falta_para("granja"), "antes dela: %s" % m.falta_para("granja"))
	_certo(not m.comprar_peca("granja"), "nem comprando")
	AMIGOS.sozinho(m)
	AMIGOS.ensinar(m, "joao", 1); AMIGOS.ensinar(m, "tatu", 1); AMIGOS.ensinar(m, "capivara", 1)
	m.dormir()
	_igual(m.economia.pecas.granja, 0, "ainda nao")
	m.vila.esperando = "galinha"
	m.vila.reparar()
	m.vila.virar(7)
	_igual(m.economia.pecas.granja, 1, "veio com ela")
	_certo(m.construir("granja", ONDE), "poe: %s" % m.impede("granja", ONDE))
	var o := m.obras.em(ONDE)
	_igual([o.hoje, m.producao.rende(o)], [0, false], "ela ainda esta no portao")
	AMIGOS.ensinar(m, "galinha", 1)
	_certo(o.hoje > 0 and m.producao.rende(o), "agora trabalha")
	_certo("Filó" in m.por_que_nao_retirar(ONDE) and not m.retirar(ONDE), "nao se guarda: %s" % m.por_que_nao_retirar(ONDE))
	m.adiantar(1000)
	var antes := [o.saida.duplicate(), o.cota]
	_certo(m.mover(ONDE, ONDE + Vector2i(4, 0)), "mas muda de lugar")
	o = m.obras.em(ONDE + Vector2i(4, 0))
	_igual([o.saida, o.cota], antes, "e leva o que tinha")
	m.dormir()
	_igual(m.economia.pecas.granja, 0, "e nao vem outra")
	_certo(m.impede("granja", ONDE) != "" or m.economia.pecas.granja == 0, "uma so")


# ------------------------------------------------------------------ a casa
func teste_aumentar() -> void:
	var m := _fazenda(["joao", "galinha", "tatu"])
	m.construir("granja", ONDE)
	_casa(m, "galinha")
	var obra: Dictionary = Ajustes.familias().galinha.casa[0]
	var fatos: Array = []
	m.fato.connect(func(n: StringName, d: Dictionary) -> void: if n in [&"aumentou", &"cresceu"]: fatos.append([n, d]))
	var moedas := m.economia.moedas
	_certo(m.aumentar("galinha"), "chama: %s" % m.por_que_nao_aumentar("galinha"))
	_igual([moedas - m.economia.moedas, 500 - m.economia.mochila.madeira, 500 - m.economia.mochila.pedra], [obra.moedas, obra.custa.madeira, obra.custa.pedra], "pagou")
	_igual([m.empreitada.agora().tipo, m.empreitada.agora().id], [&"casa", "galinha"], "o Joao vai")
	_certo(not m.aumentar("galinha") and "já vai" in m.por_que_nao_aumentar("galinha"), "uma de cada vez: %s" % m.por_que_nao_aumentar("galinha"))
	_igual(m.vila.familia("galinha"), 1, "ainda e so ela")
	m.dormir()
	if m.vila.familia("galinha") == 1:          # chamado de manha, acaba no mesmo dia; de tarde, no outro
		m.dormir()
	_igual(m.vila.familia("galinha"), 2, "a casa ficou pronta")
	_igual(fatos, [[&"aumentou", {morador = "galinha"}], [&"cresceu", {morador = "galinha", parente = "Neném", quantos = 2}]], "e contou")
	_igual(m.vila.por_dia("galinha"), 2 * int(Ajustes.familias().galinha.cada[0]), "e rende por dois")


## O que aconteceu vira assunto na primeira conversa de hoje ou de amanha, uma vez so.
func teste_contam_na_conversa() -> void:
	var m := _fazenda(["joao", "vaca"], 2)
	for id: String in ["joao", "vaca"]:
		m.vila.estado[id].conheceu = true
	_casa(m, "vaca")
	m.aumentar("vaca")
	while m.vila.familia("vaca") == 1:
		m.dormir()
	var n := _copia(m)
	for x: Mundo in [m, n]:
		var fala := x.vila.conversar("vaca")
		_certo(fala.evento == "cresceu" and "{" not in " ".join(fala.texto), "a Mimosa conta: %s" % fala)
		_igual(x.vila.conversar("joao").evento, "aumentou", "e o Joao tambem")
		_certo(x.vila.conversar("vaca").evento != "cresceu", "uma vez so")
	m.dormir()
	_certo(m.vila.conversar("vaca").evento != "cresceu", "nem amanha de novo")
	_igual(m.vila._dizer("tatu", "cresceu", {parente = "Canjica"}).texto, ["Chegou Canjica! A casa ficou mais animada."], "a reserva, com o nome")
	# a terra: enquanto abre, e quando fica pronta
	m.chamar("sul")
	var obra := false
	while m.terras.em_obra.has("sul"):
		obra = m.vila.conversar("joao").evento == "obra" or obra
		m.dormir()
	_certo(obra, "ele fala do servico")
	_igual(m.vila.conversar("joao").evento, "obra_pronta", "e conta que acabou")
	m.chamar("leste")
	AMIGOS.limpar(m, "leste")
	m.dormir(); m.dormir(); m.dormir()
	_certo(m.vila.conversar("joao").evento != "obra_pronta" and not m.vila.estado.joao.has("nova"), "tres dias depois ja e assunto velho")
	var d: Dictionary = JSON.parse_string(_texto(m))
	for lixo: Variant in [null, 3, [], ["x", 1], ["cresceu", 1], ["obra_pronta", "a"], ["aumentou", 1e300]]:
		d.vila.estado.joao.nova = lixo
		var x := mapa.mundo(ajustes)
		_certo(x.de_dados(d) and not x.vila.conversar("joao").is_empty(), "lixo %s" % [lixo])


func teste_por_que_nao() -> void:
	var m := _fazenda([])
	var diz := func(id: String, parte: String, aviso: String) -> void:
		_certo(parte in m.por_que_nao_aumentar(id) and not m.aumentar(id), "%s: %s" % [aviso, m.por_que_nao_aumentar(id)])
	diz.call("tatu", "tamanho certo", "sem familia")
	diz.call("ninguem", "tamanho certo", "inventado")
	diz.call("galinha", "ainda não mora", "nao chegou")
	AMIGOS.ensinar(m, "galinha", 1)
	diz.call("galinha", "João", "sem o Joao")
	AMIGOS.ensinar(m, "joao", 1)
	diz.call("galinha", "no chão", "casa na mao")
	_casa(m, "galinha")
	m.economia.moedas = 3
	diz.call("galinha", "moedas", "sem dinheiro")
	m.economia.moedas = 99999
	m.economia.mochila.madeira = 0
	diz.call("galinha", "adeira", "sem madeira")
	m.economia.mochila.madeira = 500
	_certo(m.aumentar("galinha"), "agora sim")
	m.dormir(); m.dormir()
	_igual(m.vila.familia("galinha"), 2, "cresceu")
	diz.call("galinha", "amizade 2", "a segunda pede amizade")
	AMIGOS.ensinar(m, "galinha", 3)
	for vez in 2:
		_certo(m.aumentar("galinha"), "obra %d: %s" % [vez + 2, m.por_que_nao_aumentar("galinha")])
		m.dormir(); m.dormir()
	_igual(m.vila.familia("galinha"), 4, "completa")
	var moedas := m.economia.moedas
	diz.call("galinha", "completa", "cheia")
	_igual(m.economia.moedas, moedas, "e nao cobra")
	_certo(m.vila.cartas.any(func(c: Dictionary) -> bool: return c.de == "galinha" and c.qual == "familia_galinha"), "a Filo escreve")


func teste_no_meio_do_ataque_nao() -> void:
	var m := _fazenda()
	_casa(m, "galinha")
	m.relogio.passos = m.relogio.duracao_dia
	m._vir({dia = 3, semente = 5, qual = 1, lados = [2], farelos = 3, torroes = 0, cascas = 0, poeiras = 0, grandao = "", vida_grandao = 0})
	_certo(m.ataque != null and "Ressecado" in m.por_que_nao_aumentar("galinha") and not m.aumentar("galinha"), "agora nao: %s" % m.por_que_nao_aumentar("galinha"))


## A terra e as casas dividem o Joao: cada obra na sua vez.
func teste_fila_com_terra() -> void:
	var m := _fazenda(["joao", "galinha", "vaca"], 2)
	_casa(m, "galinha"); _casa(m, "vaca")
	_certo(m.aumentar("vaca") and m.chamar("sul") and m.aumentar("galinha"), "tres servicos")
	_igual(m.empreitada.fila.map(func(s: Dictionary) -> String: return s.id), ["vaca", "sul", "galinha"], "na ordem do pedido")
	var ordem := []
	m.fato.connect(func(n: StringName, d: Dictionary) -> void:
		if n == &"cresceu": ordem.append(d.morador)
		if n == &"reviveu": ordem.append(d.terra))
	for dia in 8:
		m.dormir()
	_igual(ordem, ["vaca", "sul", "galinha"], "e nessa ordem ficam prontos")


# ------------------------------------------------------------------ passo a passo, aos saltos e no arquivo
func teste_saltos() -> void:
	for caso in 3:
		var a := _fazenda(["joao", "galinha", "vaca", "ovelha"], 2)
		a.construir("granja", ONDE); a.construir("leiteria", Vector2i(20, 13)); a.construir("fiacao", Vector2i(24, 13))
		_casa(a, "galinha"); _casa(a, "vaca")
		_jantou(a, "vaca")
		a.vila.crescer("ovelha")
		a.aumentar("vaca"); a.aumentar("galinha")
		a.adiantar(caso * 531)
		var b := _copia(a)
		_mesmo(b, a, "ida e volta no comeco %d" % caso)
		var sorte := RandomNumberGenerator.new()
		sorte.seed = caso
		for vez in 12:
			var n := mini(sorte.randi_range(1, 700), a.relogio.duracao_dia + a.relogio.duracao_noite - 2 - a.relogio.passos)
			for i in n:
				a.passo()
			while n > 0:
				var k := mini(n, sorte.randi_range(1, 400))
				if a.relogio.passos - n < a.relogio.duracao_dia - 1:
					k = mini(k, a.relogio.duracao_dia - 1 - b.relogio.passos) if b.relogio.passos < a.relogio.duracao_dia - 1 else 1
				if k == 1:
					b.passo()
				else:
					b.adiantar(k)
				n -= k
			_mesmo(b, a, "caso %d, vez %d, passo %d" % [caso, vez, a.relogio.passos])
			b = _copia(b)
			if vez % 4 == 3:
				a.dormir(); b.dormir()
				_mesmo(b, a, "caso %d, virou %d" % [caso, vez])
		_certo(a.vila.familia("vaca") == 2 and a.vila.familia("galinha") == 2, "e as duas casas cresceram no caminho")


## Arquivo estragado: familia de mil, cota maior que o dia, familia em quem nao tem.
func teste_desconfia() -> void:
	var m := _fazenda(["joao", "galinha", "tatu"])
	m.construir("granja", ONDE)
	var d: Dictionary = JSON.parse_string(_texto(m))
	d.vila.estado.galinha.familia = 1000
	d.vila.estado.tatu.familia = 3
	for x: Dictionary in d.obras:
		if x.id == "granja":
			x.hoje = -5; x.cota = 1e9; x.falta = "a"
	var n := mapa.mundo(ajustes)
	n.com_ataques = false
	_certo(n.de_dados(d), "abre")
	_igual([n.vila.familia("galinha"), n.vila.familia("tatu")], [4, 1], "familia do tamanho que existe")
	n.dormir(); n.dormir()
	_igual(Economia.soma(n.obras.em(ONDE).saida), 2 * n.vila.por_dia("galinha"), "e a granja anda certa")
	for lixo: Variant in [null, "x", [], NAN, INF, -3, {}, true]:
		d.vila.estado.galinha.familia = lixo
		for x: Dictionary in d.obras:
			if x.id == "granja":
				x.hoje = lixo; x.cota = lixo; x.falta = lixo
		n = mapa.mundo(ajustes)
		_certo(n.de_dados(d) and n.vila.familia("galinha") == 1, "lixo %s" % [lixo])


## O pedido de ovo, leite e la conta com o que a familia faz de verdade.
func teste_pedidos() -> void:
	var m := _fazenda(["joao", "tatu"])
	var p := m.vila._pedidos
	_igual(p.esforco("ovo", 6, 0, m.vila.niveis), Pedidos.NAO_DA, "sem a Filo ninguem pede ovo")
	AMIGOS.ensinar(m, "galinha", 1)
	_igual(p.esforco("ovo", 6, 0, m.vila.niveis), Pedidos.NAO_DA, "nem sem a granja")
	m.construir("granja", ONDE)
	var cada: Array = Ajustes.familias().galinha.cada
	_igual(p.esforco("ovo", 6, 0, m.vila.niveis), Vector3i(0, ceili(6.0 / cada[0]) + 1, 0), "seis ovos")
	_jantou(m, "galinha")
	m.vila.crescer("galinha")
	_igual(p.esforco("ovo", 12, 0, m.vila.niveis), Vector3i(0, ceili(6.0 / cada[1]) + 1, 0), "a familia maior faz mais depressa")
	for dia in 20:
		m.dormir()
		for x in m.vila.pedidos + m.vila.encomendas:
			_certo(x.item not in ["leite", "la", "queijo", "tecido"], "pede so o que existe: %s" % x.item)
