class_name Rotina
extends RefCounted
## Onde esta cada vizinho e o que faz, em lugares simbolicos. A mesma hora do mesmo dia da sempre a mesma resposta:
## a tela transforma "praca" em metro, e pode perguntar quando quiser.
## Quem manda, do mais forte para o mais fraco: ataque, festa, a obra do Joao, manha depois do ataque, visita, feira, dia de folga, a hora do dia.

## fazendo -> a animacao dos moradores (docs/V1.md) que serve
const GESTO := {
	&"esperar": &"acenar", &"visitar": &"acenar", &"dormir": &"parado", &"esconder": &"assustar", &"vigiar": &"parado",
	&"varrer": &"trabalhar", &"cafe": &"comer", &"regar_vaso": &"trabalhar", &"espreguicar": &"comemorar",
	&"trabalhar": &"trabalhar", &"ajudar": &"trabalhar", &"guardar": &"trabalhar",
	&"conversar": &"conversar", &"comer": &"comer", &"sentar": &"sentar", &"tocar": &"dancar", &"dancar": &"dancar",
	&"vender": &"acenar", &"comprar": &"conversar", &"entregar": &"andar", &"andar": &"andar", &"flores": &"andar",
	&"olhar_agua": &"sentar", &"cochilar": &"sentar", &"jantar": &"comer", &"janela": &"acenar", &"descansar": &"sentar",
}
const MANHA: Array[StringName] = [&"varrer", &"cafe", &"regar_vaso", &"espreguicar", &"janela"]
const PRACA: Array[StringName] = [&"comer", &"sentar", &"conversar", &"andar"]
const NOITINHA: Array[StringName] = [&"jantar", &"descansar", &"janela"]
## Por estacao: primavera, verao, outono, inverno
const PASSEIO: Array[Array] = [[&"flores", &"andar", &"flores", &"olhar_agua"], [&"olhar_agua", &"andar", &"olhar_agua", &"sentar"],
	[&"andar", &"flores", &"sentar", &"olhar_agua"], [&"andar", &"sentar", &"andar", &"flores"]]
## O jeito de cada um: na praca e no passeio, metade das vezes faz isto
const MANIA := {"capivara": &"olhar_agua", "tatu": &"andar", "joao": &"andar", "galinha": &"conversar", "angola": &"conversar", "vaca": &"sentar", "tamandua": &"flores", "quati": &"conversar", "ovelha": &"cochilar", "arara": &"andar",
	"tucano": &"olhar_agua", "sapo": &"tocar", "preguica": &"cochilar", "onca": &"vigiar", "jabuti": &"sentar", "lobo": &"andar"}


## id -> {lugar, fazendo, com: id de outro vizinho, se for conversa a dois, alvo: quadrado, se for ajuda numa coisa da fazenda}
static func do_momento(v: Vila) -> Dictionary[String, Dictionary]:
	var r: Dictionary[String, Dictionary] = {}
	var dia := v.dia()
	var hora := v.periodo()
	var noite := v.de_noite()
	if v.esperando != "":
		r[v.esperando] = _em(&"dentro", &"dormir") if noite and v.ataque_em != 0 else _em(&"portao", &"esperar")
		if v.ataque_em == 0 and (noite or hora == &"casa"):
			r[v.esperando] = _em(&"dentro", &"esconder")
	var gente := v.presentes()
	for id in gente:
		if v.casa_de(id) == Grade.NADA and not (v.ataque_em == 0 and (noite or hora == &"casa")): # guardaram a casa dele: espera no portao, sem reclamar
			r[id] = _em(&"dentro", &"dormir") if noite else _em(&"portao", &"esperar")
			continue
		r[id] = _de_um(v, id, hora, noite, _sorte([v.semente(), dia, hora, id]))
	_conversas(r, gente, _sorte([v.semente(), dia, hora]))
	return r


static func _de_um(v: Vila, id: String, hora: StringName, noite: bool, sorte: RandomNumberGenerator) -> Dictionary:
	var dia := v.dia()
	if v.ataque_em == 0 and (noite or hora == &"casa"):
		return _em(&"dentro", &"esconder")
	if not v.festa.is_empty():
		if noite and v.parte_da_noite() > 0.7:
			return _em(&"dentro", &"dormir")
		return _em(&"praca", &"tocar" if id == "sapo" else _um([&"dancar", &"dancar", &"comer", &"conversar"], sorte))
	if noite:
		return _em(&"dentro", &"dormir")
	if id == Empreitada.QUEM and v.obra_do_joao() != Grade.NADA: # enquanto ha luz e servico, e la que ele esta
		var o := _em(&"passeio", &"ajudar")
		o.alvo = v.obra_do_joao()
		return o
	if hora == &"manha":
		if v.tarefas.has(id):
			var t := _em(&"oficio" if v.tarefas[id] == Grade.NADA else &"passeio", &"ajudar")
			if v.tarefas[id] != Grade.NADA:
				t.alvo = v.tarefas[id]
			return t
		if v.visita.get("de", "") == id and not v.visita.dada:
			return _em(&"portao", &"visitar")
		return _em(&"casa", _um(MANHA, sorte))
	if v.ataque_em == 0 and hora == &"passeio":     # hoje a noite eles vem: todo mundo volta mais cedo
		return _em(&"praca", &"vigiar") if id == "onca" else _em(&"casa", &"guardar")
	if Calendario.feira(dia) and hora in [&"trabalho", &"praca"] and v.chegou("quati"):
		return _em(&"praca", &"vender" if id == "quati" else (&"tocar" if id == "sapo" else _um([&"comprar", &"comprar", &"comer", &"conversar"], sorte)))
	match hora:
		&"trabalho":
			if folga(v.semente(), id) == Calendario.dia_da_semana(dia):
				return _em(&"passeio", MANIA.get(id, &"andar"))
			if id == "angola" and sorte.randf() < 0.5:
				return _em(&"passeio", &"entregar")
			return _em(&"oficio", &"trabalhar")
		&"praca":
			if v.ataque_em == 1 and id == "onca":
				return _em(&"passeio", &"vigiar")
			return _em(&"praca", MANIA.get(id, &"sentar") if sorte.randf() < 0.4 else _um(PRACA, sorte))
		&"passeio":
			var estacao := Calendario.estacao(dia)
			if estacao == Calendario.INVERNO and sorte.randf() < 0.4:
				return _em(&"casa", _um([&"janela", &"cafe"], sorte)) # garoa: muita gente fica em casa
			return _em(&"passeio", MANIA.get(id, &"andar") if sorte.randf() < 0.4 else _um(PASSEIO[estacao], sorte))
	return _em(&"casa", _um(NOITINHA, sorte))


## Quem ia conversar arranja companhia: outro que esta no mesmo lugar.
static func _conversas(r: Dictionary[String, Dictionary], gente: Array[String], sorte: RandomNumberGenerator) -> void:
	var ordem := gente.duplicate()
	for i in range(ordem.size() - 1, 0, -1):
		var j := sorte.randi_range(0, i)
		var x: String = ordem[i]
		ordem[i] = ordem[j]
		ordem[j] = x
	for id: String in ordem:
		if r[id].fazendo != &"conversar" or r[id].has("com"):
			continue
		for outro: String in ordem:
			if outro != id and r[outro].lugar == r[id].lugar and not r[outro].has("com") and not r[outro].fazendo in [&"vender", &"tocar", &"vigiar"]:
				r[id].com = outro
				r[outro].com = id
				r[outro].fazendo = &"conversar"
				break
		if not r[id].has("com"):
			r[id].fazendo = &"sentar"


## O dia de folga de cada um nesta partida, de segunda a sexta: 0 a 4.
static func folga(semente: int, id: String) -> int:
	return posmod(hash([semente, id, "folga"]), 5)


static func _em(lugar: StringName, fazendo: StringName) -> Dictionary:
	return {lugar = lugar, fazendo = fazendo}


static func _um(lista: Array, sorte: RandomNumberGenerator) -> StringName:
	return lista[sorte.randi() % lista.size()]


static func _sorte(chave: Array) -> RandomNumberGenerator:
	var s := RandomNumberGenerator.new()
	s.seed = hash(chave)
	return s
