class_name Falas
extends RefCounted
## Le as falas de dados/falas/*.json e escolhe a que mais combina com a hora. Nunca fica muda: sem arquivo, usa a reserva.
## A ordem e: 1) a que a pessoa ainda nao ouviu, da mais especifica para a menos; 2) quando ja ouviu todas, a que ouviu ha mais tempo.

const LEMBRA := 5                               ## as ultimas que nunca voltam, se houver outra
const MEMORIA := 80                             ## de quantas falas cada vizinho se lembra
const PESO := {estacao = 4, periodo = 3, festa = 6, terra = 5, sobre = 5} ## nivel vale de 1 a 6, conforme aperta

## Sem arquivo ou sem linha que sirva. Voz neutra, para caber em qualquer um.
const RESERVA := {
	"": [["Que dia bom para andar pela vila."], ["Passa aqui mais tarde. Vou estar por perto."], ["Senta um pouco. O serviço espera."]],
	"chegou": [["Cheguei! Só falta um canto para a minha casa."]],
	"primeira": [["Prazer! Agora a gente mora perto."]],
	"presente_ama": [["Isso é {item}? É do que eu mais gosto!"]],
	"presente_gosta": [["Que coisa boa. Adoro {item}."]],
	"presente_normal": [["Que bom que você lembrou de mim."]],
	"presente_nao_curte": [["Hum. Valeu a intenção."]],
	"presente_repetido": [["Hoje já ganhei presente. Guarda para amanhã."]],
	"pede": [["Preciso de {n} {item}. Pago {moedas} moedas."]],
	"pedido_feito": [["Era isso mesmo! Vou guardar já."]],
	"subiu": [["Gosto cada vez mais de ter você por perto."]],
	"depois_do_ataque": [["Que noite! Ainda bem que você estava aqui."]],
	"vespera": [["Tem pegada seca por aí. Melhor se preparar."]],
	"feira": [["Hoje é dia de feira!"]],
	"festa": [["Vem, que a festa é aqui!"]],
	"sem_comida": [["Hoje fiz só para mim. Amanhã a gente vê a mesa."]],
	"comeu": [["Jantei muito bem ontem."]],
	"banca": [["Deixei uma coisa para você na banca."]],
	"obra": [["Hoje o serviço é aqui. Pisa com cuidado."]],
	"obra_pronta": [["Pronto! A terra está aberta."]],
	"aumentou": [["Casa maior, do jeito que pediram."]],
	"cresceu": [["Chegou {parente}! A casa ficou mais animada."]],
}
const CARTA_RESERVA := {
	"chegando": ["Ouvi falar da sua fazenda.", "Amanhã passo aí para ver se cabe mais um."],
	"nivel": ["Gosto de morar perto de você.", "Vai um presente junto."],
	"festa": ["Vem festa aí. Separa o melhor da roça!"],
	"album": ["Completamos uma página do álbum da vila.", "Vai uma lembrança."],
	"cidade": ["A encomenda chegou inteira.", "Obrigado, gente da vila!"],
}

static var pasta := "res://dados/falas/"        ## os testes trocam
static var _lidas: Dictionary[String, Array] = {}
static var _soltas: Dictionary[String, Variant] = {}


## As linhas de um vizinho: [{quando, texto, gesto}]. Linha torta fica de fora. Vazio se nao houver arquivo.
static func linhas(id: String) -> Array:
	var caminho := pasta + id + ".json"
	if not _lidas.has(caminho):
		var boas := []
		var v: Variant = _ler(caminho)
		for x: Variant in (v if v is Array else []):
			if not x is Dictionary or not x.get("texto") is Array or not x.get("quando", {}) is Dictionary:
				continue
			var t: Array = x.texto.filter(func(b: Variant) -> bool: return b is String and b != "")
			if not t.is_empty():
				boas.append({quando = x.get("quando", {}), texto = t, gesto = str(x.get("gesto", "conversar"))})
		_lidas[caminho] = boas
	return _lidas[caminho]


## Um arquivo que nao e de vizinho (cartas, historias, narrador), como veio. Nulo se faltar.
static func solto(nome: String) -> Variant:
	var caminho := pasta + nome + ".json"
	if not _soltas.has(caminho):
		_soltas[caminho] = _ler(caminho)
	return _soltas[caminho]


## A carta escrita para este momento: {texto: [paragrafos], brinde: {item: n}}. Sem ela, um texto curto e nenhum brinde.
static func carta(de: String, qual: String) -> Dictionary:
	var lista: Variant = solto("cartas")
	if lista is Array:
		for x: Variant in lista:
			if x is Dictionary and x.get("de") == de and x.get("qual") == qual and _so_texto(x.get("texto")):
				return {texto = x.texto, brinde = x.get("brinde", {})}
	return {texto = CARTA_RESERVA.get(qual.get_slice("_", 0), CARTA_RESERVA.nivel), brinde = {}}


## Uma parte de historias.json ("historias" ou "segredos"), na ordem: {titulo, texto: [paragrafos], premio}. Passou do fim, recomeca.
static func caso(parte: String, i: int) -> Dictionary:
	var tudo: Variant = solto("historias")
	var lista: Variant = tudo.get(parte) if tudo is Dictionary else null
	if lista is Array and not lista.is_empty():
		var x: Variant = lista[posmod(i, lista.size())]
		if x is Dictionary and _so_texto(x.get("texto")):
			return {titulo = str(x.get("titulo", "")), texto = x.texto, premio = x.get("premio", {})}
	return {titulo = "Um caso do Vô Tomé", texto = ["Senta, que esta é comprida."], premio = {}}


## Uma frase do narrador, ou "" se ninguem escreveu para isso. `chave` e a lista de narrador.json; `id`, a parte dela: narrar("terra", "sul").
## Mesma partida e mesmo dia, mesma frase. A lista inteira passa antes de alguma voltar, embaralhada de novo a cada volta.
static func narrar(chave: String, id := "", semente := 0, dia := 1) -> String:
	var tudo: Variant = solto("narrador")
	var lista: Variant = tudo.get(chave) if tudo is Dictionary else null
	if lista is Dictionary:
		lista = lista.get(id)
	if lista is String:
		return lista
	if not _so_texto(lista):
		return ""
	# a feira volta toda semana, a festa e a estacao uma vez por ano: contar por dia repetiria sempre as mesmas
	var vez: int = {"feira": dia / Calendario.SEMANA, "estacao": Calendario.ano(dia), "festa": Calendario.ano(dia)}.get(chave, dia)
	var n: int = lista.size()
	var volta := vez / n if n > 2 else 0        # com duas, uma de cada vez
	var ordem := _baralho(n, [semente, chave, id, volta])
	if n > 2 and ordem[0] == _baralho(n, [semente, chave, id, volta - 1])[-1]: # nem na emenda de uma volta com a outra
		var x: int = ordem[0]
		ordem[0] = ordem[1]
		ordem[1] = x
	return lista[ordem[vez % n]]


static func _baralho(n: int, assunto: Array) -> Array:
	var sorte := RandomNumberGenerator.new()
	sorte.seed = hash(assunto)
	var r := range(n)
	for i in range(n - 1, 0, -1):
		var j := sorte.randi_range(0, i)
		var x: int = r[i]
		r[i] = r[j]
		r[j] = x
	return r


static func _so_texto(x: Variant) -> bool:
	return x is Array and not x.is_empty() and x.all(func(t: Variant) -> bool: return t is String and t != "")


static func _ler(caminho: String) -> Variant:
	if not FileAccess.file_exists(caminho):
		return null
	var j := JSON.new()                         # e nao JSON.parse_string: arquivo torto aqui nao e erro do jogo
	return j.data if j.parse(FileAccess.get_file_as_string(caminho)) == OK else null


static func esquecer() -> void:
	_lidas.clear()
	_soltas.clear()


## A linha que mais combina com a hora: {i, texto, gesto}. `i` e o lugar dela no arquivo, ou -1 se for da reserva.
## hora = {evento, nivel, estacao: 0 a 3, periodo, festa, terras: [ids], vizinhos: [ids], nome}. visto = as ja ditas, da mais velha para a mais nova.
static func escolher(id: String, hora: Dictionary, visto: Array, sorte: RandomNumberGenerator) -> Dictionary:
	var melhores: Array[int] = []
	var nota := -1
	var velha := -1                             # a que foi dita ha mais tempo
	var quando_foi := visto.size()
	var todas := linhas(id)
	for i in todas.size():
		var n := combina(todas[i].quando, hora)
		if n < 0 or (str(hora.get("nome", "")) == "" and _chama_pelo_nome(todas[i].texto)):
			continue
		var foi := visto.rfind(i)
		if foi >= 0:
			if foi < quando_foi:
				quando_foi = foi
				velha = i
		elif n > nota:
			nota = n
			melhores = [i]
		elif n == nota:
			melhores.append(i)
	if not melhores.is_empty():
		return linha(id, melhores[sorte.randi() % melhores.size()], str(hora.get("evento", "")))
	return linha(id, velha, str(hora.get("evento", "")), sorte.randi())


## Uma linha pelo numero. Numero que nao existe vira reserva.
static func linha(id: String, i: int, evento := "", qual := 0) -> Dictionary:
	var todas := linhas(id)
	if i >= 0 and i < todas.size():
		return {i = i, texto = (todas[i].texto as Array).duplicate(), gesto = StringName(todas[i].gesto)}
	var r: Array = RESERVA.get(evento, RESERVA[""])
	return {i = -1, texto = (r[absi(qual) % r.size()] as Array).duplicate(), gesto = &"conversar"}


## Quanto a condicao aperta. -1 = nao serve agora. Condicao que a gente nao conhece tambem nao serve.
static func combina(quando: Dictionary, hora: Dictionary) -> int:
	if str(quando.get("evento", "")) != str(hora.get("evento", "")):
		return -1
	var nota := 0
	for k: Variant in quando:
		var v: Variant = quando[k]
		match k:
			"evento":
				pass
			"nivel":
				var de := int(v[0]) if v is Array and v.size() == 2 else (int(v) if v is float or v is int else 99)
				var ate := int(v[1]) if v is Array and v.size() == 2 else de
				var n := int(hora.get("nivel", 0))
				if n < de or n > ate:
					return -1
				nota += clampi(6 - (ate - de), 1, 6)
			"estacao":
				var e := int(hora.get("estacao", 0))
				if not _um_destes(v, [Ajustes.calendario().estacoes[e].id, float(e), e]):
					return -1
				nota += PESO.estacao
			"periodo", "festa":
				if not _um_destes(v, [str(hora.get(k, ""))]):
					return -1
				nota += PESO[k]
			"terra", "sobre":
				if not _um_destes(v, hora.get("terras" if k == "terra" else "vizinhos", [])):
					return -1
				nota += PESO[k]
			_:
				return -1
	return nota


static func _um_destes(v: Variant, lista: Array) -> bool:
	if v is Array:
		return v.any(func(x: Variant) -> bool: return lista.has(x))
	return lista.has(v)


static func _chama_pelo_nome(texto: Array) -> bool:
	return texto.any(func(b: String) -> bool: return "{nome}" in b)


static func trocar(texto: Array, trocas: Dictionary) -> Array:
	return texto.map(func(b: String) -> String: return b.format(trocas))


## "pão de queijo" para um, "pães de queijo" para mais.
static func do_item(item: Item, n := 1) -> String:
	if item == null:
		return ""
	return item.plural if n != 1 and item.plural != "" else item.nome.left(1).to_lower() + item.nome.substr(1)


## "2 ferragens e 1 selo". Para contar o que falta ou o que veio.
static func lista(ajustes: Ajustes, itens: Dictionary) -> String:
	var r: Array[String] = []
	for id: String in itens:
		r.append("%d %s" % [itens[id], do_item(ajustes.itens().get(id), itens[id])])
	if r.size() < 2:
		return "".join(r)
	return ", ".join(r.slice(0, -1)) + " e " + r[-1]
