class_name Aparencia
extends RefCounted
## O personagem da pessoa: corpo, rosto, cabelo, o que veste e o que tem no armario. Nada visual.
## Tudo que muda a cara e de graca e a qualquer hora. So roupa nova custa, e pintar uma roupa gasta tinta.

signal mudou

const PARTES: Array[String] = ["cabeca", "tronco", "pernas", "pes", "extra"]
const SEMPRE: Array[String] = ["tronco", "pernas"] ## nunca ficam sem nada
const VESTE := {cabeca = "", tronco = "camiseta", pernas = "jardineira", pes = "botina", extra = ""}
const LETRAS := 12                              ## no nome
const LETRAS_FAZENDA := 18
## campo -> a lista de roupas.json de onde sai
const CAMPOS := {"corpo": "corpo", "pele": "pele", "olhos": "olhos", "marca": "marca", "cabelo": "cabelo", "cor_cabelo": "cor_cabelo"}

var corpo := 0
var pele := 3
var olhos := 0
var marca := 0
var cabelo := 1
var cor_cabelo := 0
var veste: Dictionary[String, String] = {}      ## parte -> id da roupa ou ""
var cores: Dictionary[String, int] = {}         ## roupa -> indice da cor, so das que a pessoa mudou
var armario: Dictionary[String, bool] = {}
var nome := ""
var fazenda := ""                               ## o nome da fazenda. Pode ficar vazio
var feito := false                              ## ja passou pela tela de criar o personagem
var niveis: Dictionary[String, int] = {}        ## amizade de cada vizinho: quem liga e a Vila
var _ajustes: Ajustes
var _economia: Economia


func _init(ajustes: Ajustes, economia: Economia) -> void:
	_ajustes = ajustes
	_economia = economia
	_zerar()


func _zerar() -> void:
	corpo = 0; pele = 3; olhos = 0; marca = 0; cabelo = 1; cor_cabelo = 0
	nome = ""
	fazenda = ""
	feito = false
	cores.clear()
	armario.clear()
	for r in _ajustes.roupas:
		if r.comeca:
			armario[r.id] = true
	veste.assign(VESTE)


## Quantas opcoes tem este campo. 0 = campo que nao existe.
static func opcoes(campo: String) -> int:
	return Ajustes.aparencias()[CAMPOS[campo]].size() if CAMPOS.has(campo) else 0


## campo = corpo, pele, olhos, marca, cabelo, cor_cabelo (indice), nome (texto) ou feito (sim ou nao).
func mudar(campo: String, valor: Variant) -> bool:
	match campo:
		"nome":
			var n := limpar(valor)
			if n == "":
				return false
			nome = n
		"fazenda":
			fazenda = limpar(valor, LETRAS_FAZENDA)
		"feito":
			if not valor is bool:
				return false
			feito = valor
		_:
			if not (valor is int or valor is float) or int(valor) < 0 or int(valor) >= opcoes(campo):
				return false
			set(campo, int(valor))
	mudou.emit()
	return true


## O nome como ele fica: sem quebra de linha, sem chave (que as falas usam) e sem espaco sobrando.
static func limpar(v: Variant, letras := LETRAS) -> String:
	if not v is String:
		return ""
	var r := ""
	for c: String in v.replace("\n", " ").replace("\t", " "):
		if c.unicode_at(0) >= 32 and c.unicode_at(0) != 127 and not c in "{}[]<>":
			r += c
	while "  " in r:
		r = r.replace("  ", " ")
	return r.strip_edges().left(letras).strip_edges()


func tem(id: String) -> bool:
	return armario.get(id, false)


func vestir(id: String) -> bool:
	var r := _ajustes.roupa(id)
	if r == null or not tem(id) or veste[r.parte] == id:
		return false
	veste[r.parte] = id
	mudou.emit()
	return true


func tirar(parte: String) -> bool:
	if not PARTES.has(parte) or SEMPRE.has(parte) or veste[parte] == "":
		return false
	veste[parte] = ""
	mudou.emit()
	return true


## O que a tela veste mesmo: com vestido, a peca de baixo nao aparece.
func a_mostra() -> Dictionary[String, String]:
	var r := veste.duplicate()
	var t := _ajustes.roupa(veste.tronco)
	if t != null and t.sem_pernas:
		r.pernas = ""
	return r


## O chapeu achata o cabelo?
func cabelo_achatado() -> bool:
	var c := _ajustes.roupa(veste.cabeca)
	return c != null and c.cobre_cabelo


## A frase do que falta para comprar. Vazio quando ja pode.
func falta_para(id: String) -> String:
	var r := _ajustes.roupa(id)
	if r == null:
		return "Essa roupa não existe."
	if tem(id):
		return "Já está no armário."
	if niveis.get(r.morador, 0) < r.nivel:
		var m := _ajustes.morador(r.morador)
		return "Precisa de amizade %d com %s %s." % [r.nivel, "a" if m.de == "da" else "o", m.nome]
	var falta := {}
	for i in r.custa:
		if _economia.total(i) < r.custa[i]:
			falta[i] = r.custa[i] - _economia.total(i)
	if not falta.is_empty():
		return "Falta %s." % Falas.lista(_ajustes, falta) if falta.size() == 1 and falta.values()[0] == 1 else "Faltam %s." % Falas.lista(_ajustes, falta)
	if _economia.moedas < r.preco:
		var n := r.preco - _economia.moedas
		return "Falta 1 moeda." if n == 1 else "Faltam %d moedas." % n
	return ""


func comprar(id: String) -> bool:
	if falta_para(id) != "" or not _economia.pagar(_ajustes.roupa(id).preco):
		return false
	var custa := _ajustes.roupa(id).custa
	for i in custa:
		_economia.gastar(i, custa[i])
	ganhar(id)
	return true


## Entra no armario sem pagar: loja, presente ou premio.
func ganhar(id: String) -> void:
	if _ajustes.roupa(id) != null:
		armario[id] = true
		mudou.emit()


## O indice em `cores`. Roupa que ninguem pintou tem a sua cor de fabrica, uma para cada.
func cor_de(id: String) -> int:
	if cores.has(id):
		return cores[id]
	return posmod(_ajustes.roupas.find(_ajustes.roupa(id)), Ajustes.aparencias().cores.size())


func pode_tingir(id: String, cor: int) -> bool:
	return tem(id) and cor >= 0 and cor < Ajustes.aparencias().cores.size() and cor != cor_de(id) and (not feito or _economia.total("tinta") > 0)


## Gasta uma tinta. Enquanto a pessoa esta criando o personagem, e de graca.
func tingir(id: String, cor: int) -> bool:
	if not pode_tingir(id, cor):
		return false
	if feito:
		_economia.gastar("tinta", 1)
	cores[id] = cor
	mudou.emit()
	return true


## O dado da tela de criar: uma cara qualquer, com roupa que ja tem. Nao mexe no nome.
func sortear(qual: int) -> void:
	var s := RandomNumberGenerator.new()
	s.seed = hash(qual)
	for campo: String in CAMPOS:
		set(campo, s.randi() % opcoes(campo))
	for parte in PARTES:
		var tenho := _ajustes.roupas.filter(func(r: Roupa) -> bool: return r.parte == parte and tem(r.id)).map(func(r: Roupa) -> String: return r.id)
		if not SEMPRE.has(parte):
			tenho.append("")
		if not tenho.is_empty():
			veste[parte] = tenho[s.randi() % tenho.size()]
	mudou.emit()


func para_dados() -> Dictionary:
	return {corpo = corpo, pele = pele, olhos = olhos, marca = marca, cabelo = cabelo, cor_cabelo = cor_cabelo, nome = nome, fazenda = fazenda, feito = feito,
		veste = veste.duplicate(), cores = cores.duplicate(), armario = armario.keys()}


func de_dados(d: Variant) -> void:
	_zerar()
	if not d is Dictionary:
		return
	for campo: String in CAMPOS:
		var n := Mundo.numero(d.get(campo), get(campo))
		if n >= 0 and n < opcoes(campo):
			set(campo, n)
	nome = limpar(d.get("nome"))
	fazenda = limpar(d.get("fazenda"), LETRAS_FAZENDA)
	feito = d.get("feito") is bool and d.feito
	if d.get("armario") is Array:
		for id: Variant in d.armario:
			if _ajustes.roupa(str(id)) != null:
				armario[str(id)] = true
	if d.get("veste") is Dictionary:
		for parte in PARTES:
			var id := str(d.veste.get(parte, ""))
			var r := _ajustes.roupa(id)
			if r != null and r.parte == parte and tem(id):
				veste[parte] = id
			elif id == "" and not SEMPRE.has(parte):
				veste[parte] = ""
	if d.get("cores") is Dictionary:
		for id: Variant in d.cores:
			if _ajustes.roupa(str(id)) != null:
				cores[str(id)] = clampi(Mundo.numero(d.cores[id]), 0, Ajustes.aparencias().cores.size() - 1)
