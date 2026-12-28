class_name Guia
extends RefCounted
## A dica do comeco: uma frase por vez, ate a pessoa ter feito cada coisa uma vez. Aceita qualquer ordem,
## e so manda fazer o que da para fazer agora com o que a pessoa tem na mao.

## [fato que cumpre, quantas vezes]
const PASSOS := [[&"colheu", 2], [&"plantou", 1], [&"regou", 1], [&"vendeu", 1], [&"comprou", 1], [&"abriu", 1], [&"plantou_no_novo", 1], [&"dormiu", 1],
	[&"construiu_moinho", 1], [&"abasteceu", 1], [&"pegou", 1], [&"pesquisou_forno", 1], [&"construiu_forno", 1],
	[&"pesquisou_esteira", 1], [&"construiu_esteira", 1], [&"entregou", 1]]
const BASICO := 8                               ## os primeiros passos, so da roca

var feitos: Dictionary[StringName, int] = {}


func ouvir(nome: StringName, dados := {}) -> void:
	feitos[nome] = feitos.get(nome, 0) + 1
	if nome in [&"construiu", &"pesquisou"]:
		feitos[StringName("%s_%s" % [nome, dados.get("peca", dados.get("pesquisa", ""))])] = 1
	if nome == &"plantou" and feitos.has(&"abriu"):
		feitos[&"plantou_no_novo"] = 1
	if nome == &"dormiu" and atual() == &"entregou":
		feitos[&"insistiu"] = feitos.get(&"insistiu", 0) + 1
		if feitos[&"insistiu"] >= 3:            # tres dias dizendo a mesma coisa: a pessoa ja leu
			feitos[&"entregou"] = 1


func atual() -> StringName:
	for p: Array in PASSOS:
		if feitos.get(p[0], 0) < p[1]:
			return p[0]
	return &""


func acabou() -> bool:
	return atual() == &""


## Ja sabe cuidar da roca.
func basico() -> bool:
	for i in BASICO:
		if feitos.get(PASSOS[i][0], 0) < PASSOS[i][1]:
			return false
	return true


## O que mostrar agora: {frase, alvo: &"" | pronto | vazio | sede | porta | nome de uma obra, barra: "" ou o que tocar na barra}
func dizer(mundo: Mundo, na_mao: String) -> Dictionary:
	if mundo.economia.pecas.get("besta", 0) > 0 and not feitos.has(&"construiu_besta") and not mundo.sinal().is_empty():
		var lado: String = Mapa.NOMES[mundo.sinal().lados[0]]
		return _fala("Vem ataque %s! Você já tem uma besta: toque no martelo e ponha perto da roça, desse lado." % lado, &"", "construir")
	match atual():
		&"":
			return _fala("")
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
	return _maquinas(mundo)


func _maquinas(mundo: Mundo) -> Dictionary:
	var e := mundo.economia
	match atual():
		&"construiu_moinho": return _obra(mundo, "moinho", "Próximo passo: um moinho.", "Toque no martelo e construa o moinho.")
		&"construiu_forno": return _obra(mundo, "forno", "Agora um forno: broa vale 70.", "Toque no martelo e construa o forno.")
		&"abasteceu":
			if mundo.obras.todas("moinho").is_empty():
				return _fala("Ponha o moinho no chão: toque no martelo.", &"", "construir")
			if e.mochila.milho > 0:
				return _fala("Leve o milho ao moinho.", &"moinho")
			for q in mundo.cultivos.canteiros:
				if mundo.cultivos.canteiros[q].cultivo == "milho":
					return _fala("Quando o milho ficar no ponto, colha e leve ao moinho.")
			if e.sementes.milho > 0:
				return _fala("O moinho usa milho. Plante a semente que você tem.")
			return _fala("O moinho usa milho. Compre semente no caixote.", &"caixote")
		&"pegou":
			for o in mundo.obras.todas("moinho") + mundo.obras.todas("forno"):
				if not o.saida.is_empty():
					return _fala("Ficou pronto! Pegue na máquina.", StringName(o.id))
			return _fala("")
		&"pesquisou_forno": return _pesquisa(mundo, "forno")
		&"pesquisou_esteira": return _pesquisa(mundo, "esteira")
		&"construiu_esteira": return _obra(mundo, "esteira", "Com esteiras, a fazenda trabalha sozinha.", "Toque no martelo e risque esteiras com o dedo.")
		&"entregou": return _fala("Ligue em volta: caixote, moinho, forno e de volta ao caixote.")
	return _fala("")


static func _obra(mundo: Mundo, id: String, porque: String, faca: String) -> Dictionary:
	var preco := mundo.ajustes.construcao(id).preco
	if mundo.economia.pecas[id] == 0 and mundo.economia.moedas < preco:
		return _fala("%s Custa %d moedas, você tem %d." % [porque, preco, mundo.economia.moedas])
	return _fala(faca, &"", "construir")


static func _pesquisa(mundo: Mundo, id: String) -> Dictionary:
	var p := mundo.ajustes.pesquisa(id)
	if mundo.pode_pesquisar(id):
		return _fala("Leve 2 fubás ao laboratório e descubra: %s." % p.nome.to_lower(), &"laboratorio")
	return _fala("Junte 2 fubás para descobrir: %s. Você tem %d." % [p.nome.to_lower(), mundo.economia.total("fuba")])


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


## A semente que da para plantar agora: a que esta na mao, se tiver, ou a primeira que tiver.
static func com_semente(mundo: Mundo, na_mao: String) -> String:
	if mundo.economia.sementes.get(na_mao, 0) > 0:
		return na_mao
	for c in mundo.ajustes.cultivos:
		if mundo.economia.sementes[c.id] > 0:
			return c.id
	return ""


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


## O canteiro que serve mais perto. {onde: Vector2, altura: float} ou vazio.
static func mais_perto(mundo: Mundo, alvo: StringName, perto_de: Vector2) -> Dictionary:
	var melhor := {}
	var menor := INF
	for q in mundo.cultivos.canteiros:
		var d := Grade.centro(q).distance_to(perto_de)
		if d < menor and _serve(mundo, q, alvo):
			menor = d
			melhor = {onde = Grade.centro(q), altura = 1.0}
	return melhor
