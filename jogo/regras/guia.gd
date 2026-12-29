class_name Guia
extends RefCounted
## Uma frase por vez: primeiro o comeco guiado, ate a pessoa ter feito cada coisa uma vez, depois o proximo desejo.
## Aceita qualquer ordem, e so manda fazer o que da para fazer agora com o que a pessoa tem na mao.

## O comeco. [fato que cumpre, quantas vezes]
const PASSOS := [[&"colheu", 2], [&"plantou", 1], [&"regou", 1], [&"vendeu", 1], [&"comprou", 1], [&"abriu", 1], [&"plantou_no_novo", 1], [&"dormiu", 1],
	[&"construiu_moinho", 1], [&"abasteceu", 1], [&"pegou", 1], [&"pesquisou_forno", 1], [&"construiu_forno", 1],
	[&"pesquisou_esteira", 1], [&"construiu_esteira", 1], [&"entregou", 1]]
const BASICO := 8                               ## os primeiros passos, so da roca
const LER := 3                                  ## dias dizendo a mesma coisa: a pessoa ja leu, e a dica se cala
## Depois do comeco: [ideia, maquina que ela libera], na ordem em que uma ajuda a outra
const IDEIAS := [["irrigador", "irrigador"], ["tacho", "tacho"], ["queijeira", "queijeira"], ["tear", "tear"]]

var feitos: Dictionary[StringName, int] = {}
var _dizendo := &""                             ## a dica que esta na tela, para contar os dias


func ouvir(nome: StringName, dados := {}) -> void:
	if dados.get("quem") == Empreitada.QUEM:    # o que o Joao faz nao e a pessoa aprendendo
		return
	feitos[nome] = feitos.get(nome, 0) + 1
	if nome in [&"construiu", &"pesquisou"]:
		feitos[StringName("%s_%s" % [nome, dados.get("peca", dados.get("pesquisa", ""))])] = 1
	if nome == &"plantou" and feitos.has(&"abriu"):
		feitos[&"plantou_no_novo"] = 1
	if nome == &"colheu" and feitos.has(&"dormiu"):
		feitos[&"colheu_de_novo"] = 1
	if nome == &"dormiu" and _dizendo != &"":
		feitos[_dizendo] = feitos.get(_dizendo, 0) + 1
		_dizendo = &""


func atual() -> StringName:
	for p: Array in PASSOS:
		if feitos.get(p[0], 0) < p[1]:
			return p[0]
	return &""


## Fez o comeco inteiro.
func acabou() -> bool:
	return atual() == &""


## Ja sabe cuidar da roca.
func basico() -> bool:
	for i in BASICO:
		if feitos.get(PASSOS[i][0], 0) < PASSOS[i][1]:
			return false
	return true


## O que mostrar agora: {frase, alvo: &"" | pronto | vazio | sede | moita | porta | visita (quem espera no portao) | nome de uma obra, barra: "" ou o que tocar na barra}
func dizer(mundo: Mundo, na_mao: String) -> Dictionary:
	_dizendo = &""
	if not mundo.livre():                       # no ataque ninguem manda em nada
		return _fala("")
	if mundo.economia.pecas.get("besta", 0) > 0 and not feitos.has(&"construiu_besta") and not mundo.sinal().is_empty():
		var lado: String = Mapa.NOMES[mundo.sinal().lados[0]]
		return _fala("Você tem uma besta guardada. Toque no martelo e ponha perto da roça, %s." % lado, &"", "construir")
	if feitos.has(&"dormiu") and not feitos.has(&"colheu_de_novo") and _tem(mundo, &"pronto"): # a primeira manha: dormir valeu a pena, e isso vem antes dos recados
		return _fala("As plantas cresceram! Colha o que está no ponto.", &"pronto")
	if mundo.vila.esperando != "" and mundo.vila.a_vista():
		return _fala("Chegou gente nova! Vá até lá e converse.", &"visita")
	if basico() or atual() == &"dormiu":        # antes de dormir pela primeira vez tambem ha o que fazer pela vila
		var v := _vizinhos(mundo)
		if v.frase != "":
			return v
	if basico():
		var a := _aperto(mundo)
		if a.frase != "":
			return a
	match atual():
		&"":
			return _desejos(mundo)
		&"colheu":
			if _tem(mundo, &"pronto"):
				return _fala("Chegue perto dos repolhos e segure o botão grande, à direita.", &"pronto")
			return _fala("Quando uma planta ficar no ponto, segure o botão grande para colher.")
		&"plantou":
			return _plantar(mundo, na_mao, "Agora plante no lugar que ficou vazio. É o mesmo botão.")
		&"regou":
			if _tem(mundo, &"sede"):
				return _fala("Regue! Planta sem água não cresce.", &"sede")
			return _fala("Durma em casa. Amanhã as plantas pedem água de novo.", &"porta")
		&"vendeu":
			if mundo.economia.na_mochila() > 0:
				return _fala("Leve a colheita até o caixote e venda.", &"caixote")
			return _fala("Colha alguma coisa para vender no caixote.", &"pronto")
		&"comprou":
			return _fala("No caixote também tem semente. Compre algumas.", &"caixote")
		&"abriu":
			if mundo.cultivos.canteiros.size() >= mundo.economia.terra:
				return _fala("Compre mais terra no caixote, para abrir canteiros novos.", &"caixote")
			if na_mao != Mira.ENXADA:
				return _fala("Hora de aumentar a roça: toque na enxada.", &"", Mira.ENXADA)
			return _fala("Num pedaço de grama, segure o botão para abrir canteiros.")
		&"plantou_no_novo":
			return _plantar(mundo, na_mao, "Plante nos canteiros novos.")
		&"dormiu":
			return _fala("Regou tudo? Durma em casa para as plantas crescerem.", &"porta")
	return _maquinas(mundo, na_mao)


## Canteiro vazio, sem semente e sem moeda nem para quatro da mais barata: antes de qualquer desejo, como voltar a ter. Vazia se nao e o caso.
func _aperto(mundo: Mundo) -> Dictionary:
	var barata: int = mundo.da_estacao().map(func(c: Cultivo) -> int: return c.semente).min()
	var vazios := mundo.cultivos.canteiros.keys().filter(mundo.cultivos.vazio).size()
	if mundo.economia.moedas >= barata * mini(vazios, 4) or not _tem(mundo, &"vazio") or com_semente(mundo, "") != "" or _tem(mundo, &"pronto"):
		return _fala("")
	for o in mundo.producao.maquinas():
		if not o.saida.is_empty():
			return _fala("Sem moeda? Tem coisa pronta: %s. Pegue e venda." % _minusculo(mundo.ajustes.construcao(o.id).nome), StringName(o.id))
	if mundo.economia.valor() > 0:
		return _fala("Sem moeda para semente? Venda um pouco do que você guardou no caixote.", &"caixote")
	return _fala("")


func _maquinas(mundo: Mundo, na_mao: String) -> Dictionary:
	match atual():
		&"construiu_moinho": return _obra(mundo, "moinho", "Próximo passo: um moinho.", "Toque no martelo e construa o moinho.")
		&"construiu_forno": return _obra(mundo, "forno", "Agora um forno: broa vale %d." % mundo.ajustes.itens().broa.venda, "Toque no martelo e construa o forno.")
		&"abasteceu":
			if mundo.obras.todas("moinho").is_empty():
				return _fala("Ponha o moinho no chão: toque no martelo.", &"", "construir")
			var f := _alimentar(mundo, "moinho")
			if f.has("cresce"):
				return _enquanto_cresce(mundo, na_mao, f)
			return f if f.frase != "" else _desejos(mundo)
		&"pegou":
			for o in mundo.obras.todas("moinho") + mundo.obras.todas("forno"):
				if not o.saida.is_empty():
					return _fala("Ficou pronto! Pegue na máquina.", StringName(o.id))
			return _fala("")
		&"pesquisou_forno": return _pesquisa(mundo, "forno")
		&"pesquisou_esteira": return _pesquisa(mundo, "esteira")
		&"construiu_esteira": return _obra(mundo, "esteira", "Com esteiras, a fazenda trabalha sozinha.", "Toque no martelo e risque esteiras com o dedo.")
		&"entregou":
			if mundo.economia.pecas.get("esteira", 0) == 0 and mundo.falta_para("esteira") != "": # nao manda ligar sem ter com que
				return _desejos(mundo)
			if not _cansou(&"dica_volta"):
				return _dica(&"dica_volta", "Ligue em volta: caixote, moinho, forno e de volta ao caixote.")
			return _desejos(mundo)
	return _fala("")


## Como por a primeira comida nesta maquina, com o que da na estacao. Vazia se nada da estacao serve nela.
func _alimentar(mundo: Mundo, maquina: String) -> Dictionary:
	var onde: String = mundo.ajustes.construcao(maquina).nome.to_lower()
	for id in mundo.economia.mochila:
		if mundo.economia.mochila[id] > 0 and mundo.producao.usa(maquina, id):
			return _fala("Leve %s ao %s." % [mundo.ajustes.itens()[id].nome.to_lower(), onde], StringName(maquina))
	var serve := mundo.da_estacao().filter(func(c: Cultivo) -> bool: return mundo.producao.usa(maquina, c.id))
	for c: Cultivo in serve:
		for q in mundo.cultivos.canteiros:
			if mundo.cultivos.canteiros[q].cultivo == c.id:
				var f := _fala("Quando der para colher %s, leve ao %s." % [c.nome.to_lower(), onde])
				f.cresce = true
				return f
	for c: Cultivo in serve:
		if mundo.economia.sementes[c.id] > 0:
			return _fala("O %s usa %s. Plante a semente que você tem." % [onde, c.nome.to_lower()])
	if serve.is_empty():
		return _fala("")
	return _fala("O %s usa %s. Compre semente no caixote." % [onde, serve[0].nome.to_lower()], &"caixote")


## A frase so fala do que ainda esta crescendo: diz antes o que resta fazer hoje na roca, e se nao resta nada, que pode dormir.
func _enquanto_cresce(mundo: Mundo, na_mao: String, f: Dictionary) -> Dictionary:
	if _tem(mundo, &"pronto"):
		return _fala("Tem planta no ponto. Colha!", &"pronto")
	if _tem(mundo, &"vazio") and com_semente(mundo, na_mao) != "":
		return _plantar(mundo, na_mao, "Sobrou semente. Plante nos canteiros vazios.")
	if _tem(mundo, &"sede"):
		return _fala("Falta regar. Planta sem água não cresce.", &"sede")
	if mundo.sobra() > 0:
		return _fala("Venda a colheita que sobrou no caixote.", &"caixote")
	if _tem(mundo, &"vazio") and mundo.economia.moedas >= mundo.da_estacao()[0].semente:
		return _fala("Tem canteiro vazio. Compre semente no caixote.", &"caixote")
	return _fala(f.frase + " Por hoje, pode dormir.", &"porta")


## A vila: quem chegou, a mesa, a banca e o primeiro pedido.
func _vizinhos(mundo: Mundo) -> Dictionary:
	var pecas := mundo.economia.pecas
	for m in mundo.ajustes.moradores:
		var casa := "casa_" + m.id
		if pecas.get(casa, 0) > 0 and mundo.obras.todas(casa).is_empty():
			return _fala("Falta escolher o lugar da casa %s %s. Toque no martelo." % [m.de, m.nome], &"", "construir")
	for e: String in Ajustes.familias():        # sem o lugar de trabalho a familia nao faz nada
		var onde: String = Ajustes.familias()[e].trabalho
		if pecas.get(onde, 0) > 0 and mundo.vila.estado.has(mundo.vila.da_especie(e)) and mundo.obras.todas(onde).is_empty():
			return _fala("Falta escolher o lugar: %s. Toque no martelo." % _minusculo(mundo.ajustes.construcao(onde).nome), &"", "construir")
	if pecas.get("mesa", 0) > 0 and mundo.obras.todas("mesa").is_empty() and not _cansou(&"dica_mesa"):
		return _dica(&"dica_mesa", "Falta a mesa da vila, onde todos jantam. Ela está no martelo.", &"", "construir")
	if not mundo.obras.todas("mesa").is_empty() and not feitos.has(&"pos_na_mesa") and not _cansou(&"dica_comida"):
		for id in mundo.ajustes.itens():
			if mundo.ajustes.itens()[id].porcoes > 0 and mundo.economia.total(id) > 0:
				return _dica(&"dica_comida", "Ponha comida na mesa da vila. Com 1 coração, quem janta deixa algo na banca.", &"mesa")
	# a banca so quando alguem ja tem coracao para deixar coisa nela: antes disso ela passa dias vazia
	if pecas.get("banca", 0) > 0 and mundo.obras.todas("banca").is_empty() and mundo.vila.presentes().any(func(id: String) -> bool: return mundo.vila.nivel(id) > 0) and not _cansou(&"dica_banca"):
		return _dica(&"dica_banca", "Ponha a banca: ali os vizinhos deixam o que fazem.", &"", "construir")
	if not mundo.vila.banca.is_empty() and not mundo.obras.todas("banca").is_empty() and not feitos.has(&"pegou_da_banca") and not _cansou(&"dica_pegar"):
		return _dica(&"dica_pegar", "Tem coisa nova na banca. É presente dos vizinhos: pegue!", &"banca")
	if mundo.vila.estado.has(Empreitada.QUEM) and not mundo.vila.estado[Empreitada.QUEM].conheceu and not feitos.has(&"chamou") and not _cansou(&"dica_joao"):
		return _dica(&"dica_joao", "O Mestre João já tem casa. Converse com ele: é quem abre terra nova.", &"casa_joao")
	if not feitos.has(&"pedido_feito") and not _cansou(&"dica_pedido"):
		for p in mundo.vila.pedidos:
			if mundo.economia.total(p.item) >= p.n:
				var m := mundo.ajustes.morador(p.de)
				return _dica(&"dica_pedido", "Você já tem o que %s pediu: %s. Leve até lá." % [m.chama, mundo.quantia(p.item, p.n)], StringName("casa_" + p.de))
	return _fala("")


## Depois do comeco, o proximo desejo que falta: terra, moita, casa maior, ideia, maquina.
func _desejos(mundo: Mundo) -> Dictionary:
	for f: Dictionary in [_terra(mundo, true), _moita(mundo), _casa_maior(mundo)]:
		if f.frase != "":
			return f
	for x: Array in IDEIAS:
		var ideia: String = x[0]
		var maquina: String = x[1]
		if not mundo.obras.todas(maquina).is_empty():
			continue
		var qual := StringName("dica_" + (maquina if mundo.economia.sabe.get(ideia, false) else ideia))
		if mundo.ajustes.pesquisa(ideia).antes != "" and not mundo.economia.sabe.get(mundo.ajustes.pesquisa(ideia).antes, false):
			continue
		var c := mundo.ajustes.construcao(maquina)
		var f := _pesquisa(mundo, ideia) if not mundo.economia.sabe.get(ideia, false) \
			else _obra(mundo, maquina, "%s: %s" % [c.nome, c.texto.left(1).to_lower() + c.texto.substr(1)], "Toque no martelo e construa: %s." % c.nome.to_lower())
		if f.has("etapa"):                      # cada passo conta os seus dias: quem comprou a semente ainda ouve para onde levar
			qual = StringName("%s_%s" % [qual, f.etapa])
		if _cansou(qual):
			continue
		_dizendo = qual
		return f
	return _terra(mundo, false)


## A primeira terra seca, depois que o Joao mora aqui. `ja`: so se der para abrir agora, e entao vem antes dos outros desejos.
func _terra(mundo: Mundo, ja: bool) -> Dictionary:
	var qual := &"dica_terra_ja" if ja else &"dica_terra"
	if feitos.has(&"chamou") or feitos.has(&"reviveu") or not mundo.vila.chegou(Empreitada.QUEM) or _cansou(qual):
		return _fala("")
	for id in mundo.terras.todas():
		if mundo.terras.vivas.has(id) or not mundo.terras.alcanca(id):
			continue
		var falta := mundo.por_que_nao_chamar(id)
		if falta == "":
			return _dica(qual, "Chame o Mestre João para a %s. É no caderno, em Terras." % _minusculo(mundo.terras.dados(id).nome), &"", "caderno")
		if not ja:
			return _dica(qual, "O Mestre João abre terra nova. %s: %s" % [mundo.terras.dados(id).nome, falta.left(1).to_lower() + falta.substr(1)])
	return _fala("")


## O primeiro golpe da pessoa: na terra em obra, o que e pequeno e com ela.
func _moita(mundo: Mundo) -> Dictionary:
	if feitos.has(&"cortou") or mundo.terras.em_obra.is_empty() or _cansou(&"dica_moita") or mais_perto(mundo, &"moita", Vector2.ZERO).is_empty():
		return _fala("")
	return _dica(&"dica_moita", "O Mestre João tira o que é grande. Bata nas moitas e nas pedras: madeira e pedra na hora.", &"moita")


## A primeira casa que ja da para aumentar.
func _casa_maior(mundo: Mundo) -> Dictionary:
	if feitos.has(&"aumentou") or _cansou(&"dica_casa"):
		return _fala("")
	for m in mundo.ajustes.moradores:
		if m.especie != "" and mundo.por_que_nao_aumentar(m.id) == "":
			return _dica(&"dica_casa", "A casa %s %s pode crescer, e aí sai mais %s por dia. Fale com o Mestre João." % [m.de, m.chama, mundo.ajustes.itens()[m.produz].nome.to_lower()], &"casa_joao")
	return _fala("")


static func _obra(mundo: Mundo, id: String, porque: String, faca: String) -> Dictionary:
	if mundo.economia.pecas[id] > 0:
		return _fala(faca, &"", "construir")
	var falta := mundo.falta_para(id)
	if falta != "":
		return _fala("%s %s" % [porque, falta])
	return _fala(faca, &"", "construir")


static func _pesquisa(mundo: Mundo, id: String) -> Dictionary:
	var nome: String = mundo.ajustes.pesquisa(id).nome.to_lower()
	var custo := mundo.custo(id)
	if mundo.pode_pesquisar(id):
		return _fala("Leve %s ao laboratório e descubra: %s." % [mundo.lista(custo), nome], &"laboratorio")
	var tem: Array = custo.keys().filter(func(x: String) -> bool: return mundo.economia.total(x) < int(custo[x])).map(func(x: String) -> String: return str(mundo.economia.total(x)))
	var como := _como(mundo, custo.keys().filter(func(x: String) -> bool: return mundo.economia.total(x) < int(custo[x]))[0])
	var f := _fala("Junte %s para descobrir: %s.%s%s" % [mundo.lista(custo), nome, " Você tem %s." % tem[0] if custo.size() == 1 else "", " " + como.frase if como.frase != "" else ""], como.alvo)
	f.etapa = como.frase.get_slice(" ", 0).to_lower()          # compre, plante, quando, leve, tem
	return f


## Como se arranja isto com o que ja esta na fazenda: pegar pronto, levar a planta a maquina, ou plantar. Vazia se ainda nao da.
static func _como(mundo: Mundo, item: String) -> Dictionary:
	if mundo.na_estacao(item):
		return _planta(mundo, item, "É só colher quando ficar no ponto.", "Plante %s.")
	for e: String in Ajustes.familias():
		var f: Dictionary = Ajustes.familias()[e]
		if f.faz == item and mundo.producao.por_dia.get(e, 0) > 0:
			for o in mundo.obras.todas(f.trabalho):
				var onde := _minusculo(mundo.ajustes.construcao(o.id).nome)
				return _fala(("Tem %s para pegar na %s." if o.saida.get(item, 0) > 0 else "Sai %s todo dia na %s.") % [mundo.ajustes.itens()[item].nome.to_lower(), onde], StringName(o.id))
	for r in mundo.ajustes.receitas:
		if r.sai != item or mundo.obras.todas(r.maquina).is_empty() or not mundo.producao.sabe(r):
			continue
		var nome: String = mundo.ajustes.construcao(r.maquina).nome.to_lower()
		var no := ("na " if r.maquina == "queijeira" else "no ") + nome
		var ao := ("à " if r.maquina == "queijeira" else "ao ") + nome
		for o in mundo.obras.todas(r.maquina):
			if o.saida.get(item, 0) > 0:
				return _fala("Tem %s para pegar %s." % [mundo.ajustes.itens()[item].nome.to_lower(), no], StringName(r.maquina))
		var falta := r.entra.keys().filter(func(x: String) -> bool: return mundo.economia.mochila.get(x, 0) < r.entra[x])
		if falta.is_empty():
			return _fala("Leve %s %s." % [Mundo._e_mais(r.entra.keys().map(func(x: String) -> String: return mundo.ajustes.itens()[x].nome.to_lower())), ao], StringName(r.maquina))
		var f := _como(mundo, falta[0])
		if mundo.na_estacao(falta[0]):
			f = _planta(mundo, falta[0], "Quando der para colher %s, leve " + ao + ".", "Plante %s e leve " + ao + ".")
		if f.frase != "":
			return f
	return _fala("")


## "Granja da Filó" -> "granja da Filó"
static func _minusculo(nome: String) -> String:
	return nome.left(1).to_lower() + nome.substr(1)


static func _planta(mundo: Mundo, id: String, crescendo: String, plante: String) -> Dictionary:
	var nome := mundo.ajustes.cultivo(id).nome.to_lower()
	for q in mundo.cultivos.canteiros:
		if mundo.cultivos.canteiros[q].cultivo == id:
			return _fala(crescendo % nome if "%s" in crescendo else crescendo)
	if mundo.economia.sementes[id] > 0:
		return _fala(plante % nome)
	return _fala("Compre semente de %s no caixote." % nome, &"caixote")


func _plantar(mundo: Mundo, na_mao: String, frase: String) -> Dictionary:
	var semente := com_semente(mundo, na_mao)
	if semente == "":
		return _fala("Acabou a semente. Compre mais no caixote.", &"caixote")
	if semente != na_mao and _tem(mundo, &"vazio"):
		return _fala("Para plantar, toque na semente de %s." % mundo.ajustes.cultivo(semente).nome.to_lower(), &"vazio", semente)
	if not _tem(mundo, &"vazio") and mundo.cultivos.canteiros.size() >= mundo.economia.terra:
		return _fala("Falta um canteiro vazio. Colha uma planta pronta ou compre mais terra no caixote.")
	if not _tem(mundo, &"vazio"):
		return _fala("Para plantar, falta um canteiro vazio. A enxada abre mais.", &"", Mira.ENXADA if na_mao != Mira.ENXADA else "")
	return _fala(frase, &"vazio")


## A semente que da para plantar agora: a que esta na mao, se tiver e for da estacao, ou a primeira que tiver.
static func com_semente(mundo: Mundo, na_mao: String) -> String:
	if mundo.economia.sementes.get(na_mao, 0) > 0 and mundo.na_estacao(na_mao):
		return na_mao
	for c in mundo.da_estacao():
		if mundo.economia.sementes[c.id] > 0:
			return c.id
	return ""


func _cansou(qual: StringName) -> bool:
	return feitos.get(qual, 0) >= LER


## Uma dica que se cala depois de uns dias.
func _dica(qual: StringName, frase: String, alvo := &"", barra := "") -> Dictionary:
	_dizendo = qual
	return _fala(frase, alvo, barra)


static func _fala(frase: String, alvo := &"", barra := "") -> Dictionary:
	return {frase = frase, alvo = alvo, barra = barra}


static func _serve(mundo: Mundo, q: Vector2i, alvo: StringName) -> bool:
	match alvo:
		&"pronto": return mundo.cultivos.pronto(q)
		&"vazio": return mundo.cultivos.vazio(q)
		&"sede": return mundo.cultivos.com_sede(q)
	return false


static func _tem(mundo: Mundo, alvo: StringName) -> bool:
	for q in mundo.cultivos.canteiros:
		if _serve(mundo, q, alvo):
			return true
	return false


## O canteiro que serve mais perto, ou a coisa pequena para tirar numa terra em obra. {onde: Vector2, altura: float} ou vazio.
static func mais_perto(mundo: Mundo, alvo: StringName, perto_de: Vector2) -> Dictionary:
	var melhor := {}
	var menor := INF
	if alvo == &"moita":
		for terra in mundo.terras.em_obra:
			for k in mundo.objetos.em(terra):
				var o := mundo.objetos.lista[k]
				if not o.grande and perto_de.distance_to(o.onde) < menor:
					menor = perto_de.distance_to(o.onde)
					melhor = {onde = o.onde, altura = 1.0}
		return melhor
	for q in mundo.cultivos.canteiros:
		var d := Grade.centro(q).distance_to(perto_de)
		if d < menor and _serve(mundo, q, alvo):
			menor = d
			melhor = {onde = Grade.centro(q), altura = 1.0}
	return melhor
