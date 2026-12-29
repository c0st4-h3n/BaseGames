class_name FazendaAntiga
extends RefCounted
## Passa uma partida guardada antes da versao 5 para a de hoje. Mexe so nos dados, antes de o Mundo ler, e nada se perde:
## o primeiro cercado de cada bicho vira o lugar de trabalho da familia, no mesmo lugar e com as esteiras; do segundo em diante
## volta o que ele custou; o que havia dentro vai para a mochila; e a vizinha que falta passa na frente da fila.

## moedas e ferragem: o preco que tinha. come: quanto cada receita gastava, para devolver a que estava no meio.
const CERCADOS := {
	"galinheiro": {vira = "granja", especie = "galinha", moedas = 160, ferragem = 0, come = {"milho": 1, "tomate": 1, "girassol": 1, "trigo": 1}},
	"curral": {vira = "leiteria", especie = "vaca", moedas = 380, ferragem = 1, come = {"repolho": 2, "milho": 1, "batata_doce": 1, "cenoura": 1, "tomate": 1}},
	"ovelheiro": {vira = "fiacao", especie = "ovelha", moedas = 520, ferragem = 2, come = {"repolho": 3, "trigo": 2, "batata_doce": 1, "tomate": 1}},
}


static func traduzir(velha: Dictionary) -> Dictionary:
	var d := velha.duplicate(true)
	var mochila: Dictionary = d.mochila if d.get("mochila") is Dictionary else {}
	var tinha: Dictionary[String, bool] = {}
	var volta := {moedas = 0, ferragem = 0}
	var obras: Array = d.obras if d.get("obras") is Array else []
	for i in range(obras.size()):
		var x: Variant = obras[i]
		var c: Dictionary = CERCADOS.get(str(x.get("id")), {}) if x is Dictionary else {}
		if c.is_empty():
			continue
		_esvaziar(x, c, mochila)
		if tinha.has(x.id):
			_devolver(c, 1, volta)
			obras[i] = null
		else:
			tinha[x.id] = true
			var nova := {id = c.vira}
			for k: String in ["q", "giro", "rachada", "vez"]:
				if x.has(k):
					nova[k] = x[k]
			obras[i] = nova
	if d.get("pecas") is Dictionary:            # o que estava na mao
		for id: String in CERCADOS:
			var n := clampi(Mundo.numero(d.pecas.get(id)), 0, 999)
			d.pecas.erase(id)
			if n > 0 and not tinha.has(id):
				tinha[id] = true
				d.pecas[CERCADOS[id].vira] = 1
				n -= 1
			_devolver(CERCADOS[id], n, volta)
	if volta.moedas > 0:
		d.moedas = Mundo.numero(d.get("moedas")) + volta.moedas
		_guardar(mochila, "ferragem", volta.ferragem)
	if not mochila.is_empty():
		d.mochila = mochila
	if d.get("sabe") is Array and (d.sabe.has("criacao") or d.sabe.has("curral")) and not d.sabe.has("queijeira"):
		d.sabe.append("queijeira")
	if not tinha.is_empty():
		if not d.get("vila") is Dictionary:
			d.vila = {}
		d.vila.primeiro = [Empreitada.QUEM] + CERCADOS.keys().filter(func(id: String) -> bool: return tinha.has(id)).map(func(id: String) -> String: return CERCADOS[id].especie)
	return d


static func _devolver(c: Dictionary, n: int, volta: Dictionary) -> void:
	volta.moedas += c.moedas * n
	volta.ferragem += c.ferragem * n


static func _esvaziar(x: Dictionary, c: Dictionary, mochila: Dictionary) -> void:
	for lado: String in ["entrada", "saida"]:
		if x.get(lado) is Dictionary:
			for id: Variant in x[lado]:
				_guardar(mochila, str(id), Mundo.numero(x[lado][id]))
	if c.come.has(str(x.get("receita"))):       # a que estava no meio: volta o que ela comeu
		_guardar(mochila, str(x.receita), c.come[str(x.receita)])


static func _guardar(mochila: Dictionary, id: String, n: int) -> void:
	if n > 0:
		mochila[id] = maxi(0, Mundo.numero(mochila.get(id))) + n
