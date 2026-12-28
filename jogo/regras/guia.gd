class_name Guia
extends RefCounted
## A dica do comeco: uma frase por vez, ate a pessoa ter feito cada coisa uma vez. Aceita qualquer ordem,
## e so manda fazer o que da para fazer agora com o que a pessoa tem na mao.

## [fato que cumpre, quantas vezes]
const PASSOS := [[&"colheu", 2], [&"plantou", 1], [&"regou", 1], [&"vendeu", 1], [&"comprou", 1], [&"abriu", 1], [&"plantou_no_novo", 1], [&"dormiu", 1]]

var feitos: Dictionary[StringName, int] = {}


func ouvir(nome: StringName, _dados := {}) -> void:
	feitos[nome] = feitos.get(nome, 0) + 1
	if nome == &"plantou" and feitos.has(&"abriu"):
		feitos[&"plantou_no_novo"] = 1


func atual() -> StringName:
	for p: Array in PASSOS:
		if feitos.get(p[0], 0) < p[1]:
			return p[0]
	return &""


func acabou() -> bool:
	return atual() == &""


## O que mostrar agora: {frase, alvo: &"" | pronto | vazio | sede | caixote | porta, barra: "" ou o que tocar na barra}
func dizer(mundo: Mundo, na_mao: String) -> Dictionary:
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
	return _fala("Regou tudo? Durma em casa para as plantas crescerem.", &"porta")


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
