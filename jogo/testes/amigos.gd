extends RefCounted
## Poe a vila de verdade no ponto de que um teste precisa, sem viver os dias ate la.


## Ninguem mais chega no portao: o teste nao e sobre a vila.
static func sozinho(m: Mundo) -> Vila:
	m.vila._ultima_chegada = 99999
	return m.vila


## Este vizinho mora aqui, com esta amizade. 0 = nunca veio.
static func ensinar(m: Mundo, id: String, nivel: int) -> void:
	var v := m.vila
	if nivel <= 0:
		v.estado.erase(id)
		v.niveis.erase(id)
	else:
		if not v.estado.has(id):
			v.estado[id] = Vila._novo(m.relogio.dia)
		v.estado[id].pontos = Vila.PONTOS[nivel]
		v.estado[id].carta = nivel
		v.niveis[id] = nivel
		for x in m.ajustes.moradores:           # na ordem da tabela, que e a ordem em que chegam
			if v.estado.has(x.id):
				var e: Dictionary = v.estado[x.id]
				var n: int = v.niveis[x.id]
				v.estado.erase(x.id); v.niveis.erase(x.id)
				v.estado[x.id] = e; v.niveis[x.id] = n
	v.mudou.emit()


## A terra viva de uma vez, paga e tudo: o Joao chega se for preciso, e o que e seco cai na ordem dele. Para testes que nao sao sobre a obra.
static func abrir_terra(m: Mundo, id: String) -> bool:
	if not m.vila.estado.has("joao"):
		ensinar(m, "joao", 1)
	return m.chamar(id) and limpar(m, id)


static func limpar(m: Mundo, id: String) -> bool:
	while m.terras.em_obra.has(id):
		m._joao_derrubou(m.objetos.proximo(id))
	return m.terras.vivas.has(id)
