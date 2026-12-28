class_name Mundo
extends RefCounted
## O jogo inteiro sem nada visual. A tela le este estado, escuta os avisos e so muda alguma coisa por um comando.
## Todo comando devolve verdadeiro se valeu.

signal mudou_canteiro(q: Vector2i)
signal mudou_bolsa                              ## moedas, mochila, sementes ou terra
signal virou_dia(resumo: Dictionary)
signal fato(nome: StringName, dados: Dictionary) ## para o relatorio de teste e para a dica do comeco

const VERSAO := 1

var ajustes: Ajustes
var relogio: Relogio
var grade: Grade
var cultivos: Cultivos
var economia: Economia


func _init(regras: Ajustes, mapa: Grade) -> void:
	ajustes = regras
	grade = mapa
	relogio = Relogio.new(ajustes)
	cultivos = Cultivos.new(ajustes)
	economia = Economia.new(ajustes)


## A fazenda do primeiro dia: canteiros abertos ja com planta no ponto.
func comecar(prontos: Array[Vector2i], id: String) -> void:
	for q in prontos:
		cultivos.abrir(q)
		cultivos.plantar(q, id)
		cultivos.canteiros[q].idade = ajustes.cultivo(id).dias


# ------------------------------------------------------------------ tempo
## Anda o tempo de um quadro. O dia vira sozinho se a pessoa nao dormir.
func correr(delta: float) -> void:
	for i in relogio.medir(delta):
		if relogio.passo():
			_virar(false)
			return


func dormir(na_cama := true) -> void:
	_virar(na_cama)


func _virar(na_cama: bool) -> void:
	var resumo := cultivos.virar()
	relogio.virar()
	resumo.dia = relogio.dia
	resumo.na_cama = na_cama
	resumo.presente = _socorrer()
	fato.emit(&"dormiu", {dia = relogio.dia, na_cama = na_cama})
	virou_dia.emit(resumo)
	mudou_bolsa.emit()


## Ninguem fica preso: sem moeda, sem semente, sem colheita e sem planta, aparecem sementes no caixote.
func _socorrer() -> int:
	if economia.na_mochila() > 0 or Economia.soma(economia.sementes) > 0 or economia.moedas >= ajustes.cultivos[0].semente:
		return 0
	for q in cultivos.canteiros:
		if not cultivos.vazio(q):
			return 0
	var n := 6
	economia.sementes[ajustes.cultivos[0].id] += n
	return n


# ------------------------------------------------------------------ comandos na roca
func pode_abrir(q: Vector2i) -> bool:
	return grade.livre(q) and not cultivos.tem(q) and cultivos.canteiros.size() < economia.terra


func abrir(q: Vector2i) -> bool:
	if not pode_abrir(q):
		return false
	cultivos.abrir(q)
	return _feito(q, &"abriu", {})


## Desfaz um canteiro vazio, para quem errou o lugar.
func fechar(q: Vector2i) -> bool:
	if not cultivos.vazio(q):
		return false
	cultivos.canteiros.erase(q)
	return _feito(q, &"fechou", {})


func pode_plantar(q: Vector2i, id: String) -> bool:
	return cultivos.vazio(q) and economia.sementes.get(id, 0) > 0


func plantar(q: Vector2i, id: String) -> bool:
	if not pode_plantar(q, id):
		return false
	economia.sementes[id] -= 1
	cultivos.plantar(q, id)
	mudou_bolsa.emit()
	return _feito(q, &"plantou", {cultivo = id})


func regar(q: Vector2i) -> bool:
	if not cultivos.com_sede(q):
		return false
	cultivos.regar(q)
	return _feito(q, &"regou", {})


func colher(q: Vector2i) -> bool:
	if not cultivos.pronto(q):
		return false
	var id := cultivos.colher(q)
	economia.mochila[id] += 1
	mudou_bolsa.emit()
	return _feito(q, &"colheu", {cultivo = id})


func _feito(q: Vector2i, nome: StringName, dados: Dictionary) -> bool:
	mudou_canteiro.emit(q)
	fato.emit(nome, dados)
	return true


# ------------------------------------------------------------------ comandos no caixote
func vender(id: String, quantos: int) -> bool:
	var n := mini(quantos, economia.mochila.get(id, 0))
	if n <= 0:
		return false
	var ganho := n * ajustes.cultivo(id).venda
	economia.mochila[id] -= n
	economia.moedas += ganho
	mudou_bolsa.emit()
	fato.emit(&"vendeu", {cultivo = id, quantos = n, ganho = ganho})
	return true


func vender_tudo() -> int:
	var ganho := economia.valor()
	for id in economia.mochila:
		vender(id, economia.mochila[id])
	return ganho


func comprar_sementes(id: String, quantos: int) -> bool:
	var c := ajustes.cultivo(id)
	if c == null or quantos <= 0 or not economia.pagar(c.semente * quantos):
		return false
	economia.sementes[id] += quantos
	mudou_bolsa.emit()
	fato.emit(&"comprou", {semente = id, quantos = quantos})
	return true


func pode_comprar_terra() -> bool:
	return economia.terra < ajustes.maximo and economia.moedas >= ajustes.preco_lote


func comprar_terra() -> bool:
	if not pode_comprar_terra() or not economia.pagar(ajustes.preco_lote):
		return false
	economia.terra = mini(economia.terra + ajustes.lote, ajustes.maximo)
	mudou_bolsa.emit()
	fato.emit(&"comprou_terra", {total = economia.terra})
	return true


# ------------------------------------------------------------------ guardar e voltar
func para_dados() -> Dictionary:
	var lista := []
	for q in cultivos.canteiros:
		var c := cultivos.canteiros[q]
		lista.append([q.x, q.y, c.cultivo, c.idade, c.molhado])
	return {versao = VERSAO, dia = relogio.dia, passos = relogio.passos, moedas = economia.moedas, terra = economia.terra,
		mochila = economia.mochila.duplicate(), sementes = economia.sementes.duplicate(), canteiros = lista}


## Volta de um arquivo. Desconfia de tudo: numero fora do lugar vira o mais perto que faz sentido, e cultivo que nao existe some.
func de_dados(d: Dictionary) -> bool:
	if numero(d.get("versao")) != VERSAO or not d.get("canteiros") is Array:
		return false
	relogio.dia = maxi(1, numero(d.get("dia"), 1))
	relogio.passos = clampi(numero(d.get("passos")), 0, relogio.duracao_dia + relogio.duracao_noite - 1)
	economia.moedas = maxi(0, numero(d.get("moedas")))
	economia.terra = clampi(numero(d.get("terra")), ajustes.canteiros, ajustes.maximo)
	for c in ajustes.cultivos:
		economia.mochila[c.id] = _contar(d.get("mochila"), c.id)
		economia.sementes[c.id] = _contar(d.get("sementes"), c.id)
	cultivos.canteiros.clear()
	for x: Variant in d.canteiros:
		if not x is Array or x.size() < 5:
			continue
		var q := Vector2i(numero(x[0], -1), numero(x[1], -1))
		if not Grade.dentro(q) or cultivos.canteiros.size() >= economia.terra:
			continue
		cultivos.abrir(q)
		var c := ajustes.cultivo(str(x[2]))
		if c != null:
			cultivos.canteiros[q].cultivo = c.id
			cultivos.canteiros[q].idade = clampi(numero(x[3]), 0, c.dias)
		cultivos.canteiros[q].molhado = x[4] is bool and x[4]
	return true


## O JSON devolve todo numero como float.
static func numero(v: Variant, padrao := 0) -> int:
	return int(v) if v is float or v is int else padrao


static func _contar(lista: Variant, id: String) -> int:
	return maxi(0, numero(lista.get(id))) if lista is Dictionary else 0
