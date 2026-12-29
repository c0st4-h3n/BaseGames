extends "res://testes/base.gd"
## Le tudo que os vizinhos falam, escrevem e contam, e reclama do que nao cabe no balao, do que ninguem entende e de quem ficou mudo.

const PASTA := "res://dados/falas/"
const EVENTOS := ["chegou", "primeira", "presente_ama", "presente_gosta", "presente_normal", "presente_nao_curte", "presente_repetido", "pede",
	"pedido_feito", "subiu", "depois_do_ataque", "vespera", "feira", "festa", "sem_comida", "comeu", "banca"]
const PERIODOS := ["manha", "trabalho", "praca", "passeio", "casa"]
const GESTOS := ["parado", "andar", "acenar", "conversar", "presente", "trabalhar", "comer", "dancar", "sentar", "assustar", "comemorar"]
const TODO_DIA := ["presente_ama", "presente_gosta", "presente_normal", "presente_nao_curte", "presente_repetido", "pede", "pedido_feito", "sem_comida", "comeu", "banca"]
const NIVEIS := 6                               ## 0 a 5
const LETRAS := 90                              ## por balao, ja com o nome e o item no lugar
const BALOES := 3
const MINIMO := 75                              ## falas por vizinho
const CONVERSAS := 6                            ## que servem em qualquer hora: uma a mais do que a regra evita repetir
const PARAGRAFO := 260
const PIOR := {"nome": "Maximiliano", "item": "jarras de suco de melancia", "n": "12", "moedas": "1200"}

## O que nao entra em texto nenhum: enfeite de maquina, palavra de manual e palavra que decide se quem joga e ele ou ela.
const PROIBIDO := ["—", "–", "…", "bem-vind", "cansad", "querid", "jogador", "prezad", "nível", "pontos de", "clique", "botão de", "especial",
	"mágic", "jornada", "aconchegante"]
const CHAMADO := "(?<![a-zà-ú])(amig|moç|menin)[oa](?![a-zà-ú])"
const DE_QUEM_JOGA := "(?<![a-zà-ú])(você|te) (está|é|ficou|parece|anda|fica|estiver|ficar|estar|deixar?|vejo|achei) (muito |tão |meio |bem |aí |aqui )?[a-zà-ú]*(ad[oa]|id[oa]|os[oa]|zinh[oa]|pront[oa]|quiet[oa])(?![a-zà-ú])"
const VEZES := ["plantar", "colheita", "venda", "dormir", "carinho", "conversa", "presente", "pedido", "mesa", "banca", "casa", "carta", "encomenda",
	"roupa", "movel", "enfeite", "pintura", "festa", "terra", "historia", "segredo", "ajuda", "grandao"]

var _ajustes: Ajustes = load("res://dados/ajustes.tres")
var _ordem: Array[String] = []                  ## na ordem em que chegam
var _nomes: Array[RegEx] = []                   ## o nome de cada um, na mesma ordem
var _falas: Dictionary[String, Array] = {}
var _estacoes: Array = Ajustes.calendario().estacoes.map(func(e: Dictionary) -> String: return e.id)
var _festas: Array = Ajustes.calendario().festas.map(func(f: Dictionary) -> String: return f.id)
var _terras: Array = Ajustes.terras().map(func(t: Dictionary) -> String: return t.id)


func _init() -> void:
	for m in _ajustes.moradores:
		_ordem.append(m.id)
		_nomes.append(_regra("(?<![A-Za-zÀ-ú])" + m.chama.get_slice(" ", m.chama.get_slice_count(" ") - 1) + "(?![a-zà-ú])"))
		var v: Variant = _ler(m.id)
		_falas[m.id] = v if v is Array else []


func _regra(texto: String) -> RegEx:
	return RegEx.create_from_string(texto)


func _ler(nome: String) -> Variant:
	var j := JSON.new()
	return j.data if j.parse(FileAccess.get_file_as_string(PASTA + nome + ".json")) == OK else null


## Cada texto dos quinze arquivos: [onde, de quem, paragrafos].
func _tudo() -> Array:
	var r := []
	for id in _ordem:
		for i in _falas[id].size():
			r.append(["%s %d" % [id, i + 1], id, _falas[id][i].texto])
	for c: Dictionary in _ler("cartas"):
		r.append(["carta %s %s" % [c.de, c.qual], c.de, c.texto])
	var h: Dictionary = _ler("historias")
	for x: Dictionary in h.historias + h.segredos:
		r.append(["caso " + x.titulo, "jabuti", x.texto])
	for x: Array in _frases(_ler("narrador"), "narrador"):
		r.append([x[0], "", [x[1]]])
	return r


func _frases(v: Variant, onde: String) -> Array:
	if v is String:
		return [[onde, v]]
	var r := []
	for k: Variant in (v if v is Dictionary else range(v.size())):
		r.append_array(_frases(v[k], "%s %s" % [onde, k]))
	return r


func _serve(l: Dictionary, evento: String, nivel: int, outras := {}) -> bool:
	for k: String in l.quando:
		var v: Variant = l.quando[k]
		if k == "nivel":
			if nivel < v[0] or nivel > v[1]:
				return false
		elif k != "evento" and outras.get(k, "") != v:
			return false
	return l.quando.get("evento", "") == evento


## Quem nao deu nome nao ouve as linhas que chamam pelo nome, entao elas nao contam para cobrir nada.
func _sem_nome(l: Dictionary) -> bool:
	return not "{nome}" in " ".join(l.texto)


func teste_abre_tudo() -> void:
	for id in _ordem:
		_certo(_falas[id].size() >= MINIMO, "%s tem %d falas, o minimo e %d" % [id, _falas[id].size(), MINIMO])
	_certo(_ler("cartas") is Array and _ler("historias") is Dictionary and _ler("narrador") is Dictionary, "cartas, historias e narrador abrem")


func teste_toda_fala_no_formato() -> void:
	var marca := _regra("\\{[^}]*\\}")
	var certos := {evento = EVENTOS, estacao = _estacoes, periodo = PERIODOS, festa = _festas, terra = _terras, sobre = _ordem}
	for id in _ordem:
		for i in _falas[id].size():
			var l: Dictionary = _falas[id][i]
			var onde := "%s %d: %s" % [id, i + 1, " ".join(l.texto).left(40)]
			var q: Dictionary = l.quando
			for k: String in q:
				if k == "nivel":
					_certo(q.nivel is Array and q.nivel.size() == 2 and q.nivel[0] >= 0 and q.nivel[0] <= q.nivel[1] and q.nivel[1] < NIVEIS, onde + ": nivel")
				else:
					_certo(certos.has(k) and certos[k].has(q[k]), "%s: %s = %s" % [onde, k, q[k]])
			_certo(q.get("sobre", "") != id, onde + ": fala de si mesmo")
			_certo(GESTOS.has(l.gesto), "%s: gesto %s" % [onde, l.gesto])
			_certo(l.texto.size() >= 1 and l.texto.size() <= BALOES, "%s: %d baloes" % [onde, l.texto.size()])
			for b: String in l.texto:
				var cheio := b.format(PIOR)
				_certo(cheio.length() <= LETRAS, "%s: %d letras" % [onde, cheio.length()])
				_certo(b == b.strip_edges() and b.rstrip("\"").right(1) in [".", "!", "?"], onde + ": termina sem ponto")
				for m in marca.search_all(b):
					var qual := m.get_string()
					var evento: String = q.get("evento", "")
					_certo(qual == "{nome}" or (qual == "{item}" and (evento.begins_with("presente") or evento.begins_with("pede")))
						or (qual in ["{n}", "{moedas}"] and evento == "pede"), "%s: %s aqui ninguem troca" % [onde, qual])
			if q.get("evento", "") == "pede":
				_certo("{item}" in " ".join(l.texto) and "{n}" in " ".join(l.texto), onde + ": pede e nao diz o que")


func teste_ninguem_fica_mudo() -> void:
	for id in _ordem:
		var boas := _falas[id].filter(_sem_nome)
		for evento: String in EVENTOS:
			for nivel in range(1 if evento == "subiu" else 0, NIVEIS):
				for festa: String in (_festas if evento == "festa" else [""]):
					var n := boas.filter(_serve.bind(evento, nivel, {festa = festa})).size()
					_certo(n >= (2 if TODO_DIA.has(evento) else 1), "%s em %s %s, amizade %d: so %d falas" % [id, evento, festa, nivel, n])
		for nivel in NIVEIS:
			for e: String in _estacoes:
				for p: String in PERIODOS:
					var n := boas.filter(_serve.bind("", nivel, {estacao = e, periodo = p})).size()
					_certo(n >= CONVERSAS, "%s so tem %d conversas: %s, %s, amizade %d" % [id, n, e, p, nivel])
	for id in _ordem:
		var de_quem := {}
		for l: Dictionary in _falas[id]:
			de_quem[l.quando.get("sobre", "")] = true
		de_quem.erase("")
		_certo(de_quem.size() >= 10, "%s so fala de %d vizinhos" % [id, de_quem.size()])


## Ninguem conta de quem ainda nao chegou: ou ja morava aqui, ou a linha so vale com ele aqui (`sobre`).
func teste_ninguem_e_citado_antes_de_chegar() -> void:
	for id in _ordem:
		for i in _falas[id].size():
			var l: Dictionary = _falas[id][i]
			_so_quem_chegou(" ".join(l.texto), maxi(_ordem.find(id), _ordem.find(l.quando.get("sobre", ""))), "%s %d" % [id, i + 1])
	for c: Dictionary in _ler("cartas"):
		_so_quem_chegou(" ".join(c.texto), _ordem.find(c.de), "carta %s %s" % [c.de, c.qual])


func _so_quem_chegou(texto: String, ate: int, onde: String) -> void:
	for j in range(ate + 1, _ordem.size()):
		_certo(_nomes[j].search(texto) == null, "%s cita %s cedo demais" % [onde, _ordem[j]])


func teste_nada_repetido() -> void:
	var vistos := {}
	for x: Array in _tudo():
		var t := " ".join(x[2]).to_lower()
		_certo(not vistos.has(t), "%s repete %s" % [x[0], vistos.get(t, "")])
		vistos[t] = x[0]
	_certo(vistos.size() >= 1000, "sao %d textos" % vistos.size())


func teste_jeito_de_escrever() -> void:
	var joga := _regra(DE_QUEM_JOGA)
	var chamado := _regra(CHAMADO)
	for x: Array in _tudo():
		var t := " ".join(x[2]).to_lower()
		for p: String in PROIBIDO:
			_certo(not p in t, "%s: \"%s\"" % [x[0], p])
		_certo(joga.search(t) == null, "%s decide se quem joga e ele ou ela: %s" % [x[0], t])
		_certo(chamado.search(t.replace("minha melhor amiga é a", "")) == null, x[0] + ": amigo, amiga, moço, moça")
		_certo(not "  " in t and not " ," in t and not " ." in t, x[0] + ": espaco sobrando")
		var m := _ajustes.morador(x[1])
		if m != null:
			_certo(not ("obrigado" if m.de == "da" else "obrigada") in t or "\"obrigad" in t, x[0] + ": obrigado ou obrigada")


## A fonte do jogo tem que ter todas as letras, senao vira quadradinho.
func teste_a_fonte_tem_as_letras() -> void:
	var fonte: Font = load("res://interface/fonte/baloo2.woff2")
	var falta := {}
	for x: Array in _tudo():
		for c in " ".join(x[2]):
			if not fonte.has_char(c.unicode_at(0)):
				falta[c] = x[0]
	_igual(falta, {}, "letras que a fonte nao tem")


func teste_cartas() -> void:
	var tem := {}
	for c: Dictionary in _ler("cartas"):
		var onde := "carta %s %s" % [c.de, c.qual]
		_certo(not tem.has(c.de + " " + c.qual), onde + " duas vezes")
		tem[c.de + " " + c.qual] = true
		_certo(_ordem.has(c.de) or c.de == "cidade", onde + ": de quem?")
		_igual(int(c.nivel), int(c.qual) if c.qual.begins_with("nivel_") else 0, onde + ": nivel")
		_certo(c.texto.size() >= 1 and c.texto.size() <= BALOES, onde + ": paragrafos")
		for i in c.texto.size():
			var p: String = c.texto[i]
			_certo(p.length() <= PARAGRAFO and p != "", "%s: paragrafo de %d letras" % [onde, p.length()])
			# sem nome vira "Oi": so abrindo a carta, e seguido de pontuacao
			_certo(not "{" in p or (i == 0 and p.begins_with("{nome}") and p.substr(6, 1) in [",", "."] and p.count("{") == 1), onde + ": {nome} no lugar errado")
		_brinde(c.brinde, onde)
	for id in _ordem:
		for qual: String in ["chegando", "nivel_1", "nivel_2", "nivel_3", "nivel_4", "nivel_5"]:
			_certo(tem.has(id + " " + qual), "falta a carta %s de %s" % [qual, id])
	for de: String in [_ordem[0], "sapo"]:      # quem convida: o Sapo, ou o primeiro que chegou
		for f: String in _festas:
			_certo(tem.has("%s festa_%s" % [de, f]), "falta o convite %s de %s" % [f, de])
	for pagina: String in ["plantas", "receitas", "vizinhos", "festas", "historias", "segredos"]:
		_certo(tem.has("jabuti album_" + pagina), "falta a carta do album: " + pagina)
	for i in 4:
		_certo(tem.has("cidade cidade_%d" % (i + 1)), "falta a carta %d da cidade" % (i + 1))


func _brinde(b: Dictionary, onde: String) -> void:
	_certo(not b.is_empty(), onde + ": veio vazia")
	for item: String in b:
		_certo(_ajustes.itens().has(item) and b[item] >= 1 and b[item] == int(b[item]), "%s: brinde %s" % [onde, item])


func teste_casos_do_jabuti() -> void:
	var h: Dictionary = _ler("historias")
	_igual([h.historias.size(), h.segredos.size()], [12, 4], "doze casos e quatro segredos")
	var titulos := {}
	for x: Dictionary in h.historias + h.segredos:
		titulos[x.titulo] = true
		_certo(x.titulo.length() <= 32, "titulo comprido: " + x.titulo)
		_igual(x.texto.size(), 3, x.titulo + ": paragrafos")
		for p: String in x.texto:
			_certo(p.length() <= PARAGRAFO and not "{" in p, "%s: paragrafo de %d letras" % [x.titulo, p.length()])
	_igual(titulos.size(), 16, "titulos diferentes")
	for i in 4:
		_igual(int(h.segredos[i].depois_de), (i + 1) * 3, "um segredo a cada tres casos")
		_brinde(h.segredos[i].premio, h.segredos[i].titulo)


func teste_narrador() -> void:
	var n: Dictionary = _ler("narrador")
	for x: Array in _frases(n, "narrador"):
		_certo(x[1].length() <= LETRAS and not "{" in x[1], "%s: %d letras" % [x[0], x[1].length()])
	_certo(n.manha.size() >= 14, "uma manha diferente por dia da estacao")
	for par: Array in [["estacao", _estacoes], ["grandao", _estacoes], ["festa", _festas], ["festa_ganha", _festas], ["terra", _terras], ["portao", _ordem]]:
		for id: String in par[1]:
			_certo(n[par[0]].has(id) and not n[par[0]][id].is_empty(), "narrador: falta %s %s" % [par[0], id])
		_igual(n[par[0]].size(), par[1].size(), "narrador: sobra em " + par[0])
	for k: String in ["feira", "vespera", "depois_do_ataque"]:
		_certo(n[k].size() >= 4, "narrador: " + k)
	for k: String in VEZES:
		_certo(n.primeira_vez.has(k), "primeira vez: falta " + k)
	for c in _ajustes.cultivos:
		_certo(n.primeira_vez.has(c.id), "primeira colheita: falta " + c.id)
	for k: String in n.primeira_vez:
		_certo(VEZES.has(k) or _ajustes.itens().has(k), "primeira vez de que? " + k)
