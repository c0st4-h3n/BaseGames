class_name Guia
extends RefCounted
## A dica do comeco: uma frase por vez, ate a pessoa ter feito cada coisa uma vez. Aceita qualquer ordem.

## [fato que cumpre, quantas vezes, frase, para onde a seta aponta]
const PASSOS := [
	[&"colheu", 2, "Chegue perto dos repolhos e segure o botão vermelho.", &"pronto"],
	[&"plantou", 1, "Agora plante um repolho no lugar que ficou vazio.", &"vazio"],
	[&"regou", 1, "Regue! Planta sem água não cresce.", &"sede"],
	[&"vendeu", 1, "Leve a colheita até o caixote e venda.", &"caixote"],
	[&"comprou", 1, "No caixote também tem semente. Compre algumas.", &"caixote"],
	[&"abriu", 1, "Com a enxada, abra mais canteiros na grama.", &""],
	[&"dormiu", 1, "Regou tudo? Durma em casa para as plantas crescerem.", &"porta"],
]

var feitos: Dictionary[StringName, int] = {}


func ouvir(nome: StringName, _dados := {}) -> void:
	feitos[nome] = feitos.get(nome, 0) + 1


func acabou() -> bool:
	return atual() < 0


func atual() -> int:
	for i in PASSOS.size():
		if feitos.get(PASSOS[i][0], 0) < PASSOS[i][1]:
			return i
	return -1


func frase() -> String:
	var i := atual()
	return PASSOS[i][2] if i >= 0 else ""


## Para onde a seta aponta: {onde: Vector2, altura: float} ou vazio.
func alvo(mundo: Mundo, perto_de: Vector2, caixote: Vector2, porta: Vector2) -> Dictionary:
	var i := atual()
	if i < 0:
		return {}
	match PASSOS[i][3]:
		&"caixote": return {onde = caixote, altura = 1.5}
		&"porta": return {onde = porta, altura = 1.9}
		&"": return {}
	var melhor := {}
	var menor := INF
	for q in mundo.cultivos.canteiros:
		var serve := false
		match PASSOS[i][3]:
			&"pronto": serve = mundo.cultivos.pronto(q)
			&"vazio": serve = mundo.cultivos.vazio(q)
			&"sede": serve = mundo.cultivos.com_sede(q)
		var d := Grade.centro(q).distance_to(perto_de)
		if serve and d < menor:
			menor = d
			melhor = {onde = Grade.centro(q), altura = 1.0}
	return melhor
