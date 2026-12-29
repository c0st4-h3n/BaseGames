class_name Mundo
extends RefCounted
## O jogo inteiro sem nada visual. A tela le este estado, escuta os avisos e so muda alguma coisa por um comando.
## Todo comando devolve verdadeiro se valeu.

signal mudou_canteiro(q: Vector2i)
signal mudou_obra(q: Vector2i)                  ## construiu, tirou, moveu ou rachou
signal mudou_bolsa                              ## moedas, mochila, sementes, pecas ou terra
signal virou_dia(resumo: Dictionary)
signal anoiteceu                                ## comecou uma noite com ataque
signal na_noite(f: Dictionary)                  ## cada coisa que acontece no ataque, para a tela e o som
signal fato(nome: StringName, dados: Dictionary) ## para o relatorio de teste e para a dica do comeco

const VERSAO := 4                               ## 1 = Marco 1, so com a roca; 2 = nunca saiu daqui; 3 = a V0; 4 = a vila

var ajustes: Ajustes
var relogio: Relogio
var grade: Grade                                ## onde se pode construir
var chao: Grade                                 ## onde se pode pisar
var cultivos: Cultivos
var economia: Economia
var obras := Obras.new()
var producao: Producao
var terras := Terras.new()
var vila: Vila
var casa: Casa                                  ## a casa da pessoa por dentro
var aparencia: Aparencia                        ## o personagem da pessoa e o armario
var cobertos: Dictionary[Vector2i, bool] = {}   ## canteiros que algum irrigador alcanca
var semente := 0                                ## o acaso da partida: quando e por onde vem cada ataque
var ataque: Ataque                              ## o desta noite, ou nada
var ajudas: Array = []                          ## o que a pessoa fez no ataque desta noite: [passo, tipo, x em mm, y em mm]. Vai junto da foto
var foto := {}                                  ## a fazenda no anoitecer do ultimo ataque: e dela que sai o replay
var estrago := {}                               ## o que o ultimo ataque fez
var com_ataques := true                         ## os testes de economia desligam
var rapido := false                             ## simulando sem ninguem olhar: nao avisa cada passo
var contas := {colheu = 0, ganhou = 0, fez = 0, cairam = 0, perdeu = 0} ## para a tela do fim
var _sinal := [[], {}]
var _caidos: Array = []                         ## o que as Poeiras largaram no chao esta noite: [de onde, item]
var _cargas := {}                               ## o que cada Poeira leva agora: quem -> [de onde, item]
var restos: Dictionary[Vector2i, bool] = {}     ## canteiros onde comeram a planta e ninguem mexeu ainda


func _init(regras: Ajustes, onde_construir: Grade, onde_pisar: Grade = null) -> void:
	ajustes = regras
	grade = onde_construir
	chao = onde_pisar if onde_pisar else Grade.new()
	relogio = Relogio.new(ajustes)
	cultivos = Cultivos.new(ajustes)
	economia = Economia.new(ajustes)
	producao = Producao.new(ajustes, obras, economia)
	# metodos e nao funcoes soltas: uma funcao solta seguraria este mundo na memoria para sempre
	producao.entregou.connect(_entregou)
	producao.terminou.connect(_terminou)
	vila = Vila.new(ajustes, economia, relogio, obras, terras)
	vila.mudou.connect(_mudou_vila)
	vila.fato.connect(_fato_da_vila)
	casa = Casa.new(ajustes, economia)
	aparencia = Aparencia.new(ajustes, economia)
	fato.connect(_somar)


## Da para pisar aqui: esta vivo e nao tem arvore, pedra nem agua. Obra se confere a parte.
func pisa(q: Vector2i) -> bool:
	return chao.livre(q) and terras.viva(q)


func _mudou_vila() -> void:
	mudou_bolsa.emit()


func _fato_da_vila(nome: StringName, dados: Dictionary) -> void:
	fato.emit(nome, dados)


func _entregou(id: String) -> void:
	mudou_bolsa.emit()
	fato.emit(&"entregou", {item = id})


func _somar(nome: StringName, d: Dictionary) -> void:
	match nome:
		&"colheu": contas.colheu += 1
		&"vendeu": contas.ganhou += int(d.ganho)
		&"produziu": contas.fez += 1
		&"defendeu":
			contas.cairam += int(d.cairam)
			contas.perdeu += int(d.plantas)


func _terminou(o: Dictionary, id: String) -> void:
	fato.emit(&"produziu", {maquina = o.id, item = id, espera = not producao.tem_saida(o.q)})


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
		var brigando := em_ataque()
		if passo():
			_virar(false)
			return
		if brigando and not em_ataque():        # quem esta assistindo ve o fim antes de o dia virar
			return


## Um decimo de segundo da fazenda inteira. Verdadeiro quando a noite acabou.
func passo() -> bool:
	producao.passo()
	var fim := relogio.passo()
	if relogio.passos == relogio.duracao_dia:
		_anoitecer()
	elif ataque != null and not fim:
		ataque.passo()
		for f in ataque.fatos:
			_estragar(f)
	return fim


func dormir(na_cama := true) -> void:
	_virar(na_cama)


func _virar(na_cama: bool) -> void:
	# as maquinas seguem trabalhando no resto do dia e da noite que a pessoa pulou
	rapido = true
	while relogio.passos < relogio.duracao_dia + relogio.duracao_noite - 1:
		if producao.parada():
			if relogio.passos < relogio.duracao_dia:
				relogio.passos = relogio.duracao_dia - 1 # nada acontece ate anoitecer
			elif ataque == null or ataque.acabou:
				break
		passo()
	rapido = false
	_irrigar()
	var resumo := cultivos.virar()
	_irrigar()
	relogio.virar()
	resumo.ataque = _amanhecer()
	resumo.dia = relogio.dia
	resumo.na_cama = na_cama
	resumo.presente = _socorrer()
	resumo.vila = vila.virar(semente)
	fato.emit(&"dormiu", {dia = relogio.dia, na_cama = na_cama})
	virou_dia.emit(resumo)
	mudou_bolsa.emit()


## Ninguem fica preso: sem moeda, sem semente, sem colheita e sem planta, aparecem sementes no caixote.
func _socorrer() -> int:
	if economia.valor() > 0 or Economia.soma(economia.sementes) > 0 or economia.moedas >= ajustes.cultivos[0].semente:
		return 0
	for q in cultivos.canteiros:
		if not cultivos.vazio(q):
			return 0
	for q in obras.feitas:
		if producao.rende(obras.feitas[q]):     # rachada, ou com 1 fuba esperando o segundo, nao conta: ali nao sai nada
			return 0
	var n := 6
	economia.sementes[ajustes.cultivos[0].id] += n
	return n


# ------------------------------------------------------------------ a noite de ataque
func em_ataque() -> bool:
	return ataque != null and not ataque.acabou


## O que da para saber hoje: {quando: "hoje" | "amanha", lados, farelos, torroes, qual}. Vazio se a noite vai ser tranquila.
func sinal() -> Dictionary:
	var chave := [semente, relogio.dia, ataque != null, com_ataques]
	if _sinal[0] != chave:                      # a tela pergunta todo quadro
		_sinal = [chave, _calcular_sinal()]
	return _sinal[1]


func _calcular_sinal() -> Dictionary:
	for x: Array in [["hoje", 0], ["amanha", 1]]:
		var o := Ataque.do_dia(semente, relogio.dia + x[1]) if com_ataques else {}
		if not o.is_empty() and not (x[1] == 0 and ataque != null):
			o.quando = x[0]
			return o
	return {}


func _anoitecer() -> void:
	ajudas = []
	var onda := Ataque.do_dia(semente, relogio.dia)
	if not onda.is_empty() and com_ataques:
		_vir(onda)


## Comeca o ataque desta onda. Separado de `_anoitecer` para os testes escolherem quem vem.
func _vir(onda: Dictionary) -> void:
	foto = para_dados(false)
	foto.ajudas = ajudas                        # a mesma lista: o que a pessoa fizer entra na foto na hora
	_caidos.clear()
	_cargas.clear()
	estrago = {dia = relogio.dia, lados = onda.lados, qual = onda.qual, vieram = onda.farelos + onda.torroes + onda.cascas + onda.poeiras + int(onda.grandao != ""),
		cairam = 0, plantas = 0, maquinas = 0, cercas = 0, enfeites = 0, itens = 0, iscas = 0, grandao = onda.grandao, venceu = false, raspas = 0,
		ajudas = 0, levantou = 0, espantou = 0, devolveu = 0}
	ataque = Ataque.new(self, onda)
	if not rapido:
		anoiteceu.emit()


## Ajudar sem lutar, no meio do ataque: &"levantar" a cerca ou o enfeite caido, &"recarregar" a besta, &"lanterna", &"apito".
## `onde` e onde a pessoa esta, em metros. Cada ajuda que vale fica em `ajudas`: e dela que o replay e o arquivo se refazem iguais.
func ajudar(tipo: StringName, onde: Vector2) -> bool:
	if not em_ataque() or not ataque.roteiro.is_empty() or not onde.is_finite(): # no replay, quem ajuda e o roteiro
		return false
	var x := [ataque.passos, String(tipo), roundi(onde.x * 1000.0), roundi(onde.y * 1000.0)]
	var novos := ataque.ajudar(x)
	if novos.is_empty():
		return false
	ajudas.append(x)
	for f in novos:
		_estragar(f)
	return true


## O que o botao grande faz daqui: {tipo, q}, ou vazio. O apito gasta, entao fica fora e tem botao so dele.
func ajuda_possivel(onde: Vector2) -> Dictionary:
	return ataque.ajuda_possivel(onde) if em_ataque() else {}


## A frase do que impede esta ajuda agora. Vazia quando da.
func por_que_nao_ajudar(tipo: StringName, onde: Vector2) -> String:
	return ataque.por_que_nao(tipo, onde) if em_ataque() else "Agora não precisa."


## As coisas que a Poeira pode levar: do caixote, da mesa ou da banca da vila.
func estoque(de: String) -> Dictionary:
	if de == Obras.CAIXOTE:
		return economia.caixote
	var x: Variant = vila.get(de) if de in ["mesa", "banca"] else null
	return x if x is Dictionary else {}


## Tira um do que mais tem, e no empate o primeiro em ordem alfabetica: nao depende da ordem em que a lista foi guardada.
func _tirar_um(de: String) -> String:
	var coisas := estoque(de)
	var qual := ""
	for id: String in coisas:
		if coisas[id] > 0 and (qual == "" or coisas[id] > coisas[qual] or (coisas[id] == coisas[qual] and id < qual)):
			qual = id
	if qual != "":
		_somar_em(de, qual, -1)
	return qual


func _somar_em(de: String, id: String, n: int) -> void:
	var coisas := estoque(de)
	coisas[id] = int(coisas.get(id, 0)) + n
	if coisas[id] <= 0 and de != Obras.CAIXOTE: # a lista da vila so tem o que existe
		coisas.erase(id)
	mudou_bolsa.emit()


## Afagar a criacao: a proxima producao sai em dobro. BASE: o corpo e da frente da fazenda.
func pode_carinho(_q: Vector2i) -> bool:
	return false


func carinho(_q: Vector2i) -> bool:
	return false


## Aplica na fazenda o que o ataque contou.
func _estragar(f: Dictionary) -> void:
	match f.nome:
		&"comeu":
			f.cultivo = cultivos.colher(f.q)
			restos[f.q] = true
			estrago.plantas += 1
			mudou_canteiro.emit(f.q)
		&"rachou":
			obras.feitas[f.q].rachada = true
			estrago.maquinas += 1
			mudou_obra.emit(f.q)
		&"quebrou":
			obras.feitas[f.q].caida = true
			estrago[_que_caiu(f.q)] += 1
			mudou_obra.emit(f.q)
		&"levantou":
			obras.feitas[f.q].erase("caida")
			estrago[_que_caiu(f.q)] -= 1
			estrago.levantou += 1
			mudou_obra.emit(f.q)
		&"roubou":
			for id in economia.caixote:
				if economia.caixote[id] > 0:
					economia.caixote[id] -= 1
					estrago.itens += 1
					f.item = id
					mudou_bolsa.emit()
					break
		&"pegou":
			f.item = _tirar_um(f.de)
			if f.item != "":
				_cargas[f.quem] = [f.de, f.item]
		&"soltou":                              # fica no chao, e de manha volta para o lugar
			if _cargas.has(f.quem):
				f.item = _cargas[f.quem][1]
				_caidos.append(_cargas[f.quem])
				_cargas.erase(f.quem)
				estrago.devolveu += 1
		&"levou":
			if _cargas.has(f.quem):
				f.de = _cargas[f.quem][0]
				f.item = _cargas[f.quem][1]
				_cargas.erase(f.quem)
				estrago.itens += 1
		&"filhote":
			estrago.vieram += 1
		&"assustou":
			estrago.espantou += 1
		&"apitou":
			economia.gastar("apito", 1)
			mudou_bolsa.emit()
		&"caiu":
			estrago.cairam += 1
			estrago.raspas += 1
			if f.tipo == Ataque.Tipo.GRANDAO:
				estrago.raspas += Ataque.RASPAS_GRANDAO
				estrago.venceu = true
	if f.nome in [&"levantou", &"recarregou", &"lanterna", &"apitou"]:
		estrago.ajudas += 1
	if not rapido:
		na_noite.emit(f)


func _que_caiu(q: Vector2i) -> String:
	var id: String = obras.feitas[q].id
	return "cercas" if id == "cerca" else ("iscas" if id == "isca" else "enfeites")


## O item que esta Poeira leva, para a tela desenhar. Vazio se nenhum.
func carga_de(quem: int) -> String:
	return _cargas[quem][1] if _cargas.has(quem) else ""


## De manha cerca, enfeite e isca voltam sozinhos, o que as Poeiras largaram volta para o lugar
## e as raspas de quem caiu vao para a mochila. Quem derruba o Grandao ganha o trofeu.
func _amanhecer() -> Dictionary:
	if ataque == null:
		return {}
	ataque = null
	economia.mochila.raspa += estrago.raspas
	if estrago.venceu:
		economia.pecas.trofeu_grandao += 1
	for x: Array in _caidos:
		_somar_em(x[0], x[1], 1)
	_caidos.clear()
	_cargas.clear()
	for q in obras.feitas:
		var o := obras.feitas[q]
		if o.get("caida", false):
			o.erase("caida")
			mudou_obra.emit(o.q)
	fato.emit(&"defendeu", estrago)
	return estrago


# ------------------------------------------------------------------ comandos na roca
## Livre para construir ou plantar: terra viva, fora da beirada por onde eles entram.
func cabe(q: Vector2i) -> bool:
	return grade.livre(q) and terras.viva(q) and not terras.beirada(q)


func pode_abrir(q: Vector2i) -> bool:
	return cabe(q) and not cultivos.tem(q) and not obras.tem(q) and cultivos.canteiros.size() < economia.terra


func abrir(q: Vector2i) -> bool:
	if not pode_abrir(q):
		return false
	cultivos.abrir(q)
	_cobrir()
	return _feito(q, &"abriu", {})


## Desfaz um canteiro vazio, para quem errou o lugar.
func fechar(q: Vector2i) -> bool:
	if not cultivos.vazio(q):
		return false
	cultivos.canteiros.erase(q)
	restos.erase(q)
	_cobrir()
	return _feito(q, &"fechou", {})


func pode_plantar(q: Vector2i, id: String) -> bool:
	return cultivos.vazio(q) and economia.sementes.get(id, 0) > 0


func plantar(q: Vector2i, id: String) -> bool:
	if not pode_plantar(q, id):
		return false
	economia.sementes[id] -= 1
	restos.erase(q)
	cultivos.plantar(q, id)
	if cobertos.has(q):
		cultivos.regar(q)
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
	var n := mini(quantos, economia.total(id))
	if n <= 0 or ajustes.itens()[id].venda <= 0:
		return false
	var ganho := n * ajustes.itens()[id].venda
	economia.gastar(id, n)
	economia.moedas += ganho
	mudou_bolsa.emit()
	fato.emit(&"vendeu", {cultivo = id, quantos = n, ganho = ganho})
	return true


## Quanto guardar deste item ao vender tudo: o que as maquinas usam e o que uma pesquisa ainda pede.
func reserva(id: String) -> int:
	for q in obras.feitas:
		if producao.usa(obras.feitas[q].id, id):
			return economia.total(id)
	var n := 0
	for p in ajustes.pesquisas:
		if not economia.sabe.get(p.id, false) and (p.antes == "" or economia.sabe.get(p.antes, false)):
			n += p.custo.get(id, 0)
	return mini(n, economia.total(id))


## Quanto "vender tudo" rende.
func sobra() -> int:
	var v := 0
	for id in economia.mochila:
		v += (economia.total(id) - reserva(id)) * ajustes.itens()[id].venda
	return v


func vender_tudo() -> int:
	var ganho := sobra()
	for id in economia.mochila:
		vender(id, economia.total(id) - reserva(id))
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


## Ao chegar no caixote: o que a esteira usa fica nele, e o resto do que estiver nele vai para a mochila se nao houver esteira.
func arrumar() -> int:
	var foi := 0
	for id in economia.mochila:
		if producao.puxa_do_caixote(id):
			foi += economia.mochila[id]
			economia.caixote[id] += economia.mochila[id]
			economia.mochila[id] = 0
		elif not _tem_esteira_no_caixote():
			economia.mochila[id] += economia.caixote[id]
			economia.caixote[id] = 0
	mudou_bolsa.emit()
	if foi > 0:
		fato.emit(&"guardou", {quantos = foi})
	return foi


## Quantas coisas da mochila a esteira levaria.
func para_guardar() -> int:
	var n := 0
	for id in economia.mochila:
		if economia.mochila[id] > 0 and producao.puxa_do_caixote(id):
			n += economia.mochila[id]
	return n


func _tem_esteira_no_caixote() -> bool:
	for q in obras.feitas:
		var o := obras.feitas[q]
		if o.id == "esteira":
			for d in Obras.DIRECOES:
				if obras.id_em(q + d) == Obras.CAIXOTE:
					return true
	return false


# ------------------------------------------------------------------ comandos de construir
## O que ja vem na fazenda: caixote e laboratorio.
func por_fixa(id: String, q: Vector2i, lado: Vector2i) -> void:
	obras.por(id, q, lado)
	producao.ligar()


## Por que nao da para por aqui. Vazio quando da.
func impede(id: String, q: Vector2i) -> String:
	var c := ajustes.construcao(id)
	if c == null or c.lado < 1:
		return "Isso não se põe no chão."
	for s in Obras.quadrados(q, Vector2i.ONE * c.lado):
		if cultivos.tem(s):
			return "Aqui tem canteiro."
		if obras.tem(s):
			return "Aqui já tem uma construção."
		if grade.reservado(s) and id != "esteira":
			return "Precisa ficar livre para passar. Só esteira pode aqui."
		if not terras.viva(s):
			return "Aqui ainda é terra seca."
		if not cabe(s) and not grade.reservado(s):
			return "Aqui não cabe."
	return ""


func comprar_peca(id: String) -> bool:
	var c := ajustes.construcao(id)
	if c == null or economia.falta_saber(c) != "" or (c.lado == 0 and economia.pecas[id] > 0) or not economia.pagar(c.preco):
		return false
	economia.pecas[id] += c.lote
	mudou_bolsa.emit()
	fato.emit(&"comprou_peca", {peca = id})
	return true


func construir(id: String, q: Vector2i, giro := 0) -> bool:
	if economia.pecas.get(id, 0) <= 0 or impede(id, q) != "":
		return false
	economia.pecas[id] -= 1
	obras.por(id, q, Vector2i.ONE * ajustes.construcao(id).lado, posmod(giro, 4))
	mudou_bolsa.emit()
	return _obrou(q, &"construiu", {peca = id})


## Guarda a peca. O que estava dentro vai para a mochila.
func retirar(q: Vector2i) -> bool:
	var o := obras.em(q)
	if o.is_empty() or Obras.fixa(o) or o.rachada:
		return false
	obras.tirar(o.q)
	economia.pecas[o.id] += 1
	for lista: Dictionary in [o.entrada, o.saida]:
		for id: String in lista:
			economia.mochila[id] += lista[id]
	if o.receita >= 0:                          # o que estava sendo feito volta a ser ingrediente
		var r := producao.receita(o)
		for id in r.entra:
			economia.mochila[id] += r.entra[id]
	for x: Array in o.itens:
		economia.mochila[x[0]] += 1
	mudou_bolsa.emit()
	return _obrou(o.q, &"retirou", {peca = o.id})


## Muda de lugar com tudo que tem dentro. De graca.
func mover(de: Vector2i, para: Vector2i, giro := -1) -> bool:
	var o := obras.em(de)
	if o.is_empty() or Obras.fixa(o):
		return false
	var velho: Vector2i = o.q
	obras.tirar(velho)
	if impede(o.id, para) != "":
		obras.devolver(o, velho)
		return false
	obras.devolver(o, para)
	if giro >= 0:
		o.giro = giro % 4
	mudou_obra.emit(velho)
	return _obrou(para, &"moveu", {peca = o.id})


func girar(q: Vector2i, giro := -1) -> bool:
	var o := obras.em(q)
	if o.is_empty() or Obras.fixa(o):
		return false
	o.giro = giro % 4 if giro >= 0 else (int(o.giro) + 1) % 4
	return _obrou(o.q, &"girou", {peca = o.id})


func _obrou(q: Vector2i, nome: StringName, dados: Dictionary) -> bool:
	producao.ligar()
	_cobrir()
	mudou_obra.emit(q)
	fato.emit(nome, dados)
	return true


## Quais canteiros os irrigadores alcancam: os mais perto de cada um, sem repetir.
func _cobrir() -> void:
	cobertos.clear()
	for o in obras.todas("irrigador"):
		var c := Obras.meio(o)
		var perto: Array[Vector2i] = []
		for q in cultivos.canteiros:
			if not cobertos.has(q) and Grade.centro(q).distance_to(c) <= ajustes.alcance_irriga:
				perto.append(q)
		perto.sort_custom(func(a: Vector2i, b: Vector2i) -> bool:
			var da := Grade.centro(a).distance_squared_to(c)
			var db := Grade.centro(b).distance_squared_to(c)
			return da < db if da != db else a < b)
		for q in perto.slice(0, ajustes.irriga):
			cobertos[q] = true
	_irrigar()


func _irrigar() -> void:
	for q in cobertos:
		if cultivos.com_sede(q):
			cultivos.regar(q)
			mudou_canteiro.emit(q)


# ------------------------------------------------------------------ comandos nas maquinas
## O que da para fazer nesta maquina com o que a pessoa carrega.
func acao_na_obra(o: Dictionary) -> StringName:
	if o.is_empty():
		return &""
	if o.rachada:
		return &"consertar"
	if not producao.e_maquina(o):
		return &""
	if not o.saida.is_empty():
		return &"pegar"
	for id in economia.mochila:
		if economia.mochila[id] > 0 and producao.usa(o.id, id) and o.entrada.get(id, 0) < ajustes.fila:
			return &"abastecer"
	return &""


func pegar(q: Vector2i) -> int:
	var o := obras.em(q)
	if o.is_empty() or o.saida.is_empty():
		return 0
	var n := 0
	for id: String in o.saida:
		economia.mochila[id] += o.saida[id]
		n += o.saida[id]
	o.saida.clear()
	mudou_bolsa.emit()
	fato.emit(&"pegou", {maquina = o.id, quantos = n})
	return n


func abastecer(q: Vector2i) -> int:
	var o := obras.em(q)
	if o.is_empty() or o.rachada:
		return 0
	var n := 0
	for id in economia.mochila:
		if producao.usa(o.id, id):
			var cabe: int = mini(economia.mochila[id], ajustes.fila - o.entrada.get(id, 0))
			if cabe > 0:
				economia.mochila[id] -= cabe
				o.entrada[id] = o.entrada.get(id, 0) + cabe
				n += cabe
	if n > 0:
		mudou_bolsa.emit()
		fato.emit(&"abasteceu", {maquina = o.id, quantos = n})
	return n


## Paga com raspas; quem nao tem paga com moedas.
func consertar(q: Vector2i) -> bool:
	var o := obras.em(q)
	if o.is_empty() or not o.rachada:
		return false
	var com := "raspas"
	if not economia.gastar("raspa", ajustes.conserto.raspa):
		if not economia.pagar(ajustes.conserto.moedas):
			return false
		com = "moedas"
	o.rachada = false
	mudou_bolsa.emit()
	return _obrou(o.q, &"consertou", {peca = o.id, com = com})


# ------------------------------------------------------------------ laboratorio
func pode_pesquisar(id: String) -> bool:
	var p := ajustes.pesquisa(id)
	if p == null or economia.sabe.get(id, false) or (p.antes != "" and not economia.sabe.get(p.antes, false)):
		return false
	for item in p.custo:
		if economia.total(item) < p.custo[item]:
			return false
	return true


func pesquisar(id: String) -> bool:
	if not pode_pesquisar(id):
		return false
	var p := ajustes.pesquisa(id)
	for item in p.custo:
		economia.gastar(item, p.custo[item])
	economia.sabe[id] = true
	mudou_bolsa.emit()
	fato.emit(&"pesquisou", {pesquisa = id})
	return true


# ------------------------------------------------------------------ guardar e voltar
## No meio de um ataque, o que se guarda e a foto do anoitecer e quantos passos ja foram: o resto se refaz igual.
func para_dados(completo := true) -> Dictionary:
	if completo and ataque != null:             # vale tambem depois que o ultimo caiu: as raspas so chegam de manha
		var f := foto.duplicate(true)
		f.ate = relogio.passos
		return f
	var lista := []
	for q in cultivos.canteiros:
		var c := cultivos.canteiros[q]
		lista.append([q.x, q.y, c.cultivo, c.idade, c.molhado])
	var r := {versao = VERSAO, contas = contas.duplicate(), semente = semente, dia = relogio.dia, passos = relogio.passos, moedas = economia.moedas, terra = economia.terra,
		mochila = economia.mochila.duplicate(), sementes = economia.sementes.duplicate(), canteiros = lista,
		caixote = economia.caixote.duplicate(), pecas = economia.pecas.duplicate(), sabe = economia.sabe.keys(), obras = _obras_para_dados(),
		restos = restos.keys().map(func(q: Vector2i) -> Array: return [q.x, q.y]),
		terras = terras.vivas.keys(), vila = vila.para_dados(), casa = casa.para_dados(), aparencia = aparencia.para_dados()}
	if completo and not foto.is_empty():
		r.foto = foto
		r.estrago = estrago
		r.jogo = ProjectSettings.get_setting("application/config/version")
	return r


func _obras_para_dados() -> Array:
	var r := []
	for q in obras.feitas:
		var o := obras.feitas[q]
		if not Obras.fixa(o):
			r.append({id = o.id, q = [q.x, q.y], giro = o.giro, rachada = o.rachada, entrada = o.entrada.duplicate(), saida = o.saida.duplicate(),
				receita = o.receita, falta = o.falta, itens = o.itens.duplicate(true)})
	return r


## Volta de um arquivo. Desconfia de tudo: numero fora do lugar vira o mais perto que faz sentido, e cultivo que nao existe some.
func de_dados(d: Dictionary) -> bool:
	if not numero(d.get("versao")) in [1, 2, 3, VERSAO] or not d.get("canteiros") is Array:
		return false
	semente = numero(d.get("semente"), semente)
	relogio.dia = maxi(1, numero(d.get("dia"), 1))
	relogio.passos = clampi(numero(d.get("passos")), 0, relogio.duracao_dia + relogio.duracao_noite - 1)
	for k: String in contas:
		contas[k] = _contar(d.get("contas"), k)
	if numero(d.versao) == 1:                   # fazenda da versao antiga: fica tudo, e os dez dias comecam agora
		relogio.dia = 1
		relogio.passos = 0
	economia.moedas = maxi(0, numero(d.get("moedas")))
	economia.terra = clampi(numero(d.get("terra")), ajustes.canteiros, ajustes.maximo)
	for id in economia.mochila:
		economia.mochila[id] = _contar(d.get("mochila"), id)
		economia.caixote[id] = _contar(d.get("caixote"), id)
	for c in ajustes.cultivos:
		economia.sementes[c.id] = _contar(d.get("sementes"), c.id)
	if d.get("pecas") is Dictionary:            # partida do Marco 1 nao tem: fica com as do comeco
		for id in economia.pecas:
			economia.pecas[id] = _contar(d.pecas, id)
	if d.get("sabe") is Array:
		for x: Variant in d.sabe:
			if ajustes.pesquisa(str(x)) != null:
				economia.sabe[str(x)] = true
	if d.get("terras") is Array:
		for x: Variant in d.terras:
			if not terras.dados(str(x)).is_empty():
				terras.vivas[str(x)] = true
	aparencia.de_dados(d.get("aparencia"))
	casa.de_dados(d.get("casa"))
	vila.de_dados(d.get("vila"))
	cultivos.canteiros.clear()
	for x: Variant in d.canteiros:
		if not x is Array or x.size() < 5:
			continue
		var q := Vector2i(numero(x[0], -999), numero(x[1], -999))
		if not cabe(q) or obras.tem(q) or cultivos.canteiros.size() >= economia.terra:
			continue
		cultivos.abrir(q)
		var c := ajustes.cultivo(str(x[2]))
		if c != null:
			cultivos.canteiros[q].cultivo = c.id
			cultivos.canteiros[q].idade = clampi(numero(x[3]), 0, c.dias)
		cultivos.canteiros[q].molhado = x[4] is bool and x[4]
	if d.get("obras") is Array:
		for x: Variant in d.obras:
			if x is Dictionary:
				_obra_de_dados(x)
	producao.ligar()
	restos.clear()
	if d.get("restos") is Array:
		for x: Variant in d.restos:
			if x is Array and x.size() == 2 and cultivos.vazio(Vector2i(numero(x[0], -999), numero(x[1], -999))):
				restos[Vector2i(numero(x[0]), numero(x[1]))] = true
	_cobrir()
	if d.get("ate") != null:
		_refazer_ataque(numero(d.ate), _ajudas_de_dados(d.get("ajudas")))
	elif d.get("foto") is Dictionary and d.get("estrago") is Dictionary and str(d.get("jogo")) == str(ProjectSettings.get_setting("application/config/version")):
		foto = _inteiros(d.foto)                # outra versao do jogo pode calcular diferente: esse replay se perde
		estrago = _inteiros(d.estrago)
		ajudas = _ajudas_de_dados(foto.get("ajudas"))
		foto.ajudas = ajudas
	return true


## Esta fazenda e a do anoitecer: roda a noite de novo ate onde parou, com as ajudas da pessoa nos mesmos passos.
## Se sobrar ajuda para a frente e um replay, e elas acontecem na hora delas.
func _refazer_ataque(ate: int, feitas: Array) -> void:
	relogio.passos = relogio.duracao_dia
	rapido = true
	_anoitecer()
	if ataque != null:
		ajudas.append_array(feitas)
		ataque.roteiro = feitas.duplicate()
	while ataque != null and relogio.passos < mini(ate, relogio.duracao_dia + relogio.duracao_noite - 1):
		passo()
	if ataque != null:                          # as que a pessoa deu depois do ultimo passo, antes de fechar o jogo
		ataque.fatos.clear()
		ataque.seguir_roteiro()
		for f in ataque.fatos:
			_estragar(f)
	rapido = false


## Desconfia do arquivo: ajuda sem sentido some, e as outras ficam na ordem dos passos.
func _ajudas_de_dados(v: Variant) -> Array:
	var r := []
	if v is Array:
		var ultimo := 0
		for x: Variant in v:
			if not x is Array or x.size() != 4 or not StringName(str(x[1])) in Ataque.AJUDAS or r.size() >= relogio.duracao_noite:
				continue
			var quando := numero(x[0], -1)
			if quando < ultimo or quando > relogio.duracao_noite:
				continue
			ultimo = quando
			r.append([quando, str(x[1]), clampi(numero(x[2]), -99999, 99999), clampi(numero(x[3]), -99999, 99999)])
	return r


func _obra_de_dados(d: Dictionary) -> void:
	var c := ajustes.construcao(str(d.get("id")))
	var l: Variant = d.get("q")
	if c == null or not l is Array or l.size() != 2:
		return
	var q := Vector2i(numero(l[0], -999), numero(l[1], -999))
	if impede(c.id, q) != "":                   # o mapa mudou: a peca volta para a mao
		economia.pecas[c.id] += 1
		return
	var o := obras.por(c.id, q, Vector2i.ONE * c.lado, posmod(numero(d.get("giro")), 4))
	o.rachada = d.get("rachada") is bool and d.rachada and producao.e_maquina(o)
	for id in economia.mochila:
		for lado: String in ["entrada", "saida"]:
			var n := _contar(d.get(lado), id)
			if n > 0:
				o[lado][id] = n
	producao.retomar(o, numero(d.get("receita"), -1), numero(d.get("falta")))
	if c.id == "esteira" and d.get("itens") is Array:
		for x: Variant in d.itens.slice(0, Producao.CABEM):
			if x is Array and x.size() == 3 and economia.mochila.has(str(x[0])):
				o.itens.append([str(x[0]), clampi(numero(x[1]), 0, ajustes.esteira), posmod(numero(x[2]), 4)])


## O JSON devolve todo numero como float.
static func numero(v: Variant, padrao := 0) -> int:
	return int(v) if v is float or v is int else padrao


static func _inteiros(v: Variant) -> Variant:
	if v is float:
		return int(v)
	if v is Array:
		return v.map(_inteiros)
	if v is Dictionary:
		var r := {}
		for k: Variant in v:
			r[k] = _inteiros(v[k])
		return r
	return v


static func _contar(lista: Variant, id: String) -> int:
	return maxi(0, numero(lista.get(id))) if lista is Dictionary else 0
