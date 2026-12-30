class_name Mundo
extends RefCounted
## O jogo inteiro sem nada visual. A tela le este estado, escuta os avisos e so muda alguma coisa por um comando.
## Todo comando devolve verdadeiro se valeu.

signal mudou_canteiro(q: Vector2i)
signal mudou_obra(q: Vector2i)                  ## construiu, tirou, moveu ou rachou
signal mudou_bolsa                              ## moedas, mochila, sementes, pecas ou terra
signal objeto_caiu(chave: Vector2i, quem: StringName) ## arvore, tronco, moita ou pedra saiu do chao. quem = &"pessoa" ou &"joao"
signal virou_dia(resumo: Dictionary)
signal anoiteceu                                ## comecou uma noite com ataque
signal na_noite(f: Dictionary)                  ## cada coisa que acontece no ataque, para a tela e o som
signal fato(nome: StringName, dados: Dictionary) ## para o relatorio de teste e para a dica do comeco

const VERSAO := 5                               ## 1 = Marco 1, so com a roca; 2 = nunca saiu daqui; 3 = a V0; 4 = a vila; 5 = o Joao e as familias

const FERRO := 2                                ## amizade com o Joao em que ele da o machado de ferro
const TETO := 99999999                          ## moedas ou itens: mais que isso so em arquivo estragado

var ajustes: Ajustes
var relogio: Relogio
var grade: Grade                                ## onde se pode construir
var chao: Grade                                 ## onde se pode pisar
var seco := Grade.new()                         ## e onde se pode pisar numa terra em obra
var cultivos: Cultivos
var economia: Economia
var obras := Obras.new()
var producao: Producao
var terras := Terras.new()
var objetos := Objetos.new(terras)              ## arvore, pedra e mato que da para tirar
var empreitada: Empreitada                      ## o servico do Joao-de-barro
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
	producao.relogio = relogio
	# metodos e nao funcoes soltas: uma funcao solta seguraria este mundo na memoria para sempre
	producao.entregou.connect(_entregou)
	producao.terminou.connect(_terminou)
	casa = Casa.new(ajustes, economia)
	aparencia = Aparencia.new(ajustes, economia)
	fato.connect(_somar)
	vila = Vila.new(ajustes, economia, relogio, obras, terras)
	vila.aparencia = aparencia
	vila.mudou.connect(_mudou_vila)
	vila.fato.connect(_fato_da_vila)
	empreitada = Empreitada.new(relogio, vila, obras, objetos)
	empreitada.derrubou.connect(_joao_derrubou)
	empreitada.aumentou.connect(_casa_pronta)
	vila.servico = empreitada.alvo
	fato.connect(vila.ouvir)                    # o album dela: o que ja se colheu e fez, e a casa que puseram
	mudou_bolsa.connect(vila.reparar)           # e a roupa e o enfeite que a pessoa ja teve
	aparencia.mudou.connect(vila.reparar)
	vila.reparar()
	_aprender()


## Da para pisar aqui: esta vivo ou em obra, e nao tem arvore, pedra nem agua. Obra se confere a parte.
func pisa(q: Vector2i) -> bool:
	return chao.livre(q) if terras.viva(q) else seco.livre(q) and terras.na_obra(q)


## O quadrado mais perto deste de onde se volta para casa a pe. Quando uma terra revive, arvore e lago aparecem onde antes se andava.
func saida(q: Vector2i) -> Vector2i:
	var visto: Dictionary[Vector2i, bool] = {}
	var vez: Array[Vector2i] = []
	for o in obras.todas(Obras.CAIXOTE):
		vez.append((o.q as Vector2i) + Vector2i.DOWN)
	var melhor := Grade.NADA
	while not vez.is_empty():
		var x: Vector2i = vez.pop_back()
		if visto.has(x) or not pisa(x) or not pisavel(obras.em(x)):
			continue
		visto[x] = true
		var d := (x - q).length_squared()
		if melhor == Grade.NADA or d < (melhor - q).length_squared() or (d == (melhor - q).length_squared() and x < melhor):
			melhor = x
		for lado in Obras.DIRECOES:
			vez.append(x + lado)
	return melhor


func _mudou_vila() -> void:
	for r in _aprender():
		fato.emit(&"aprendeu", {maquina = r.maquina, item = r.sai})
	mudou_bolsa.emit()


## Uma receita com `morador` so vale quando a amizade chega la.
func aprendeu(r: Receita) -> bool:
	return r.morador == "" or vila.nivel(r.morador) >= r.nivel


## Passa para as maquinas o que os vizinhos ja ensinaram, e para os lugares de trabalho quanto cada familia faz hoje. Devolve as receitas novas.
func _aprender() -> Array[Receita]:
	var novas: Array[Receita] = []
	for r in ajustes.receitas:
		if producao.aprender(r, aprendeu(r)):
			novas.append(r)
	for especie: String in Ajustes.familias():
		producao.por_dia[especie] = vila.por_dia(especie)
	producao.repartir()
	if not novas.is_empty():
		producao.ligar()
	return novas


## Alguem usou uma cancao do Sapo hoje? Quem sabe e a vila.
func dia_de_cancao() -> bool:
	return vila.dia_de_cancao()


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


func _terminou(o: Dictionary, id: String, quantos: int) -> void:
	fato.emit(&"produziu", {maquina = o.id, item = id, quantos = quantos, espera = not producao.tem_saida(o.q)})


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
	empreitada.passo()
	var fim := relogio.passo()
	if relogio.passos == relogio.duracao_dia:
		_anoitecer()
	elif ataque != null and not fim:
		ataque.passo()
		for f in ataque.fatos:
			_estragar(f)
	return fim


## Muitos passos de uma vez, com o mesmo resultado de um por um. So para quando nao ha ataque, e sem passar do anoitecer nem da virada.
func adiantar(passos: int) -> void:
	while passos > 0:
		var n := mini(passos, empreitada.espera())
		producao.correr(n)
		empreitada.correr(n - 1)
		relogio.passos += n - 1
		empreitada.passo()                      # o que acontece neste ve a mesma hora que veria passo a passo
		relogio.passos += 1
		passos -= n


func dormir(na_cama := true) -> void:
	_virar(na_cama)


func _virar(na_cama: bool) -> void:
	# as maquinas seguem trabalhando no resto do dia e da noite que a pessoa pulou
	rapido = true
	producao.acordar()
	var fim := relogio.duracao_dia + relogio.duracao_noite - 1
	while relogio.passos < fim:
		var ate := relogio.passos
		if ate < relogio.duracao_dia - 1:
			ate = relogio.duracao_dia - 1
		elif ate >= relogio.duracao_dia and (ataque == null or ataque.acabou):
			ate = fim
		if ate > relogio.passos:                # sem ataque, so a producao anda: da para correr
			adiantar(ate - relogio.passos)
		else:
			passo()
	rapido = false
	_irrigar()
	var resumo := cultivos.virar()
	_irrigar()
	producao.virar()
	relogio.virar()
	empreitada.amanhecer()
	resumo.ataque = _amanhecer()
	resumo.dia = relogio.dia
	resumo.nova_estacao = Calendario.dia_da_estacao(relogio.dia) == 1
	resumo.na_cama = na_cama
	resumo.presente = _socorrer()
	resumo.vila = vila.virar(semente)
	_atender(resumo.vila.ajudas)
	if not resumo.ataque.is_empty():
		resumo.socorro = vila.depois_do_ataque(resumo.ataque)
		_atender(resumo.socorro.ajudas)
	vila.saber_do_ataque(sinal())
	_mudou_vila()
	fato.emit(&"dormiu", {dia = relogio.dia, na_cama = na_cama})
	virou_dia.emit(resumo)


## O que os vizinhos fazem na fazenda de manha: consertar a maquina rachada e regar. O resto a Vila ja fez.
func _atender(feitas: Array) -> void:
	for a: Dictionary in feitas:
		match StringName(a.get("tipo", "")):
			&"consertar":
				if obras.feitas.has(a.get("q")) and obras.feitas[a.q].rachada:
					obras.feitas[a.q].rachada = false
					producao.ligar()
					mudou_obra.emit(a.q)
			&"regar":
				var n := int(a.get("n", 0))
				a.n = 0
				for q in cultivos.canteiros:
					if a.n < n and cultivos.com_sede(q):
						cultivos.regar(q)
						a.n += 1
						mudou_canteiro.emit(q)
			&"avisar":
				if sinal().get("quando") != "depois": # e um dia so por ataque
					a.cercas = 0
				economia.pecas.cerca += int(a.cercas)


## Ninguem fica preso: sem moeda, sem semente que sirva agora, sem colheita e sem planta, aparecem sementes no caixote.
func _socorrer() -> int:
	var barata := mais_barata()
	for c in da_estacao():
		if economia.sementes[c.id] > 0:
			return 0
	if economia.valor() > 0 or economia.moedas >= barata.semente:
		return 0
	for q in cultivos.canteiros:
		if not cultivos.vazio(q):
			return 0
	for q in obras.feitas:
		if producao.rende(obras.feitas[q]):     # rachada, ou com 1 fuba esperando o segundo, nao conta: ali nao sai nada
			return 0
	var n := 6
	economia.sementes[barata.id] += n
	return n


# ------------------------------------------------------------------ a noite de ataque
func em_ataque() -> bool:
	return ataque != null and not ataque.acabou


## O que da para saber hoje: {quando: "hoje" | "amanha" | "depois" (so com a Onca na vila), lados, farelos, torroes, qual}. Vazio se a noite vai ser tranquila.
func sinal() -> Dictionary:
	var chave := [semente, relogio.dia, ataque != null, com_ataques, vila.antecedencia()]
	if _sinal[0] != chave:                      # a tela pergunta todo quadro
		_sinal = [chave, _calcular_sinal()]
	return _sinal[1]


func _calcular_sinal() -> Dictionary:
	for x: Array in [["hoje", 0], ["amanha", 1], ["depois", 2]].slice(0, vila.antecedencia() + 1):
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
	for id: String in vila.abertas.keys():      # levaram o prato que estava pela metade: o proximo igual vem inteiro
		if not vila.mesa.has(id):
			vila.abertas.erase(id)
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


## No meio do ataque a fazenda guardada e a do anoitecer: o que mudasse agora se perderia. So `ajudar` vale.
func livre() -> bool:
	return ataque == null


## O que se planta hoje.
func da_estacao() -> Array[Cultivo]:
	var e := Calendario.estacao(relogio.dia)
	var r: Array[Cultivo] = []
	for c in ajustes.cultivos:
		if c.estacao == e:
			r.append(c)
	return r


## A semente mais barata de hoje: e a que aparece na porta de quem ficou sem nada.
func mais_barata() -> Cultivo:
	return da_estacao().reduce(func(a: Cultivo, b: Cultivo) -> Cultivo: return b if b.semente < a.semente else a)


func na_estacao(id: String) -> bool:
	var c := ajustes.cultivo(id)
	return c != null and c.estacao == Calendario.estacao(relogio.dia)


func pode_abrir(q: Vector2i) -> bool:
	return livre() and cabe(q) and not cultivos.tem(q) and not obras.tem(q) and cultivos.canteiros.size() < economia.terra


func abrir(q: Vector2i) -> bool:
	if not pode_abrir(q):
		return false
	cultivos.abrir(q)
	_cobrir()
	return _feito(q, &"abriu", {})


## Desfaz um canteiro vazio, para quem errou o lugar.
func fechar(q: Vector2i) -> bool:
	if not livre() or not cultivos.vazio(q):
		return false
	cultivos.canteiros.erase(q)
	restos.erase(q)
	_cobrir()
	return _feito(q, &"fechou", {})


func pode_plantar(q: Vector2i, id: String) -> bool:
	return livre() and cultivos.vazio(q) and economia.sementes.get(id, 0) > 0 and na_estacao(id)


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
	if not livre() or not cultivos.com_sede(q):
		return false
	cultivos.regar(q)
	return _feito(q, &"regou", {})


func colher(q: Vector2i) -> bool:
	if not livre() or not cultivos.pronto(q):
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
	if not livre() or n <= 0 or ajustes.itens()[id].venda <= 0:
		return false
	var ganho := n * ajustes.itens()[id].venda
	economia.gastar(id, n)
	economia.moedas += ganho
	mudou_bolsa.emit()
	fato.emit(&"vendeu", {cultivo = id, quantos = n, ganho = ganho})
	vila.vendeu()
	return true


## Quanto guardar deste item ao vender tudo: dois dias de servico das maquinas, o que uma pesquisa ainda pede e o que um vizinho pediu.
func reserva(id: String) -> int:
	if ajustes.itens()[id].grupo in ["vila", "obra"]: # o que os vizinhos fizeram e o que saiu do chao so se vende um por um, por querer
		return economia.total(id)
	var n := 0
	for o in producao.maquinas():
		n += producao.gasta(o, id, 2.0 * (ajustes.dia + ajustes.noite))
	for p in ajustes.pesquisas:
		if not economia.sabe.get(p.id, false) and (p.antes == "" or economia.sabe.get(p.antes, false)):
			n += custo(p.id).get(id, 0)
	for p: Dictionary in vila.pedidos + vila.encomendas.filter(func(e: Dictionary) -> bool: return e.aceita):
		if p.item == id:
			n += p.n
	return mini(n, economia.total(id))


## Quanto "vender tudo" rende.
func sobra() -> int:
	var v := 0
	for id in economia.mochila:
		v += (economia.total(id) - reserva(id)) * ajustes.itens()[id].venda
	return v


func vender_tudo() -> int:
	if not livre():
		return 0
	var ganho := sobra()
	for id in economia.mochila:
		vender(id, economia.total(id) - reserva(id))
	return ganho


func comprar_sementes(id: String, quantos: int) -> bool:
	var c := ajustes.cultivo(id)
	if not livre() or quantos <= 0 or not na_estacao(id) or not economia.pagar(c.semente * quantos):
		return false
	economia.sementes[id] += quantos
	mudou_bolsa.emit()
	fato.emit(&"comprou", {semente = id, quantos = quantos})
	return true


## Quantos canteiros da para ter com as terras de hoje.
func maximo() -> int:
	return ajustes.maximo + terras.canteiros()


## Quantos canteiros vem na proxima compra. 0 quando ja tem todos.
func lote() -> int:
	return clampi(maximo() - economia.terra, 0, ajustes.lote)


## A roca do comeco e barata; nas terras novas, cada lote custa um pouco mais.
func preco_da_terra() -> int:
	var longe := economia.terra - ajustes.maximo
	return ajustes.preco_lote if longe < 0 else ajustes.preco_longe + ajustes.sobe_longe * (longe / ajustes.lote)


func pode_comprar_terra() -> bool:
	return livre() and lote() > 0 and economia.moedas >= preco_da_terra()


func comprar_terra() -> bool:
	if not pode_comprar_terra():
		return false
	var mais := lote()
	economia.pagar(preco_da_terra())
	economia.terra += mais
	mudou_bolsa.emit()
	fato.emit(&"comprou_terra", {total = economia.terra})
	return true


# ------------------------------------------------------------------ a casa das familias
## Por que o Joao ainda nao pode aumentar a casa deste vizinho. Vazio quando pode.
func por_que_nao_aumentar(id: String) -> String:
	var m := ajustes.morador(id)
	if m == null or m.especie == "":
		return "Essa casa já é do tamanho certo."
	var nome := quem(id)
	if not vila.chegou(id):
		return "%s ainda não mora aqui." % (nome.left(1).to_upper() + nome.substr(1))
	if not vila.pode_crescer(id):
		return "A família %s %s já está completa." % [m.de, m.chama]
	if empreitada.tem(&"casa", id):
		return "O Mestre João já vai aumentar essa casa."
	var joao := _falta_o_joao()
	if joao != "":
		return joao
	var obra := vila.proxima_obra(id)
	if vila.nivel(id) < obra.nivel:
		return "Precisa de amizade %d com %s." % [obra.nivel, nome]
	if vila.casa_de(id) == Grade.NADA:
		return "Ponha a casa %s %s no chão primeiro." % [m.de, m.chama]
	if not livre():
		return "Agora não: tem Ressecado na fazenda."
	return _falta_pagar(obra.moedas, obra.custa)


## Paga e chama o Joao: num dia de servico a casa cresce e chega mais um da familia.
func aumentar(id: String) -> bool:
	if por_que_nao_aumentar(id) != "":
		return false
	var obra := vila.proxima_obra(id)
	economia.pagar(obra.moedas)
	economia.gastar_itens(obra.custa)
	empreitada.por(&"casa", id)
	mudou_bolsa.emit()
	fato.emit(&"aumentou", {morador = id})
	return true


func _casa_pronta(id: String) -> void:
	vila.crescer(id)


# ------------------------------------------------------------------ terra nova e o que sai do chao
## Por que o Joao ainda nao pode abrir esta terra. Vazio quando pode.
func por_que_nao_chamar(id: String) -> String:
	var t := terras.dados(id)
	if t.is_empty():
		return "Essa terra não existe."
	if terras.vivas.has(id):
		return "%s já está viva." % t.nome
	if terras.em_obra.has(id):
		return "%s já está em obra." % t.nome
	var joao := _falta_o_joao()
	if joao != "":
		return joao
	if not terras.alcanca(id):
		var faltam: Array = (t.antes as Array).filter(func(x: String) -> bool: return not terras.vivas.has(x))
		return "Abra antes: %s." % _e_mais(faltam.map(func(x: String) -> String: return terras.dados(x).nome))
	if not livre():
		return "Agora não: tem Ressecado na fazenda."
	return _falta_pagar(int(t.preco), t.get("custa", {}))


func _falta_o_joao() -> String:
	if vila.chegou(Empreitada.QUEM):
		return ""
	return "Ponha a casa do Mestre João primeiro." if vila.esperando == Empreitada.QUEM else "Quem faz isso é o Mestre João, e ele ainda não chegou."


## Paga e chama o Joao para esta terra. Ja da para entrar nela e tirar o que e pequeno; quando nao sobrar nada seco, ela revive.
func chamar(id: String) -> bool:
	if por_que_nao_chamar(id) != "":
		return false
	var t := terras.dados(id)
	economia.pagar(int(t.preco))
	economia.gastar_itens(t.get("custa", {}))
	empreitada.por(&"terra", id, terras.vivas.size() == 1 and terras.em_obra.is_empty()) # a primeira e a estreia dele
	terras.em_obra[id] = true
	mudou_bolsa.emit()
	fato.emit(&"chamou", {terra = id})
	_ver_se_limpou(id)
	return true


## Nao sobrou nada seco: a terra volta a vida, e da para plantar e construir nela.
func _ver_se_limpou(id: String) -> void:
	if not terras.em_obra.has(id) or objetos.proximo(id) != Grade.NADA:
		return
	_reviver(id)
	mudou_bolsa.emit()
	fato.emit(&"reviveu", {terra = id})


func _reviver(id: String) -> void:
	terras.em_obra.erase(id)
	terras.vivas[id] = true
	empreitada.acabou(id)
	objetos.esquecer(id)


## Presente do Joao: com ele a pessoa tambem derruba o que e grande.
func tem_machado_de_ferro() -> bool:
	return vila.nivel(Empreitada.QUEM) >= FERRO


func pode_golpear(chave: Vector2i) -> bool:
	return livre() and objetos.de_pe(chave) and (not objetos.lista[chave].grande or tem_machado_de_ferro())


## Um golpe da pessoa: {caiu, deu: {item: n}, faltam: golpes}, ou vazio se nao pode. O que cai vai para a mochila na hora.
func golpear(chave: Vector2i) -> Dictionary:
	if not pode_golpear(chave):
		return {}
	var faltam := objetos.golpes(chave) - 1
	if faltam > 0:
		objetos.batidas[chave] = objetos.batidas.get(chave, 0) + 1
		return {caiu = false, deu = {}, faltam = faltam}
	var deu: Dictionary = objetos.lista[chave].da.duplicate()
	for id: String in deu:
		economia.mochila[id] += deu[id]
	mudou_bolsa.emit()
	_derrubar(chave, &"pessoa")
	return {caiu = true, deu = deu, faltam = 0}


func pode_marcar(chave: Vector2i) -> bool:
	return livre() and vila.chegou(Empreitada.QUEM) and objetos.de_pe(chave) and objetos.lista[chave].grande and not objetos.lista[chave].seco


## Poe ou tira a fita: o Joao derruba o que tem fita, alem da obra dele.
func marcar(chave: Vector2i) -> bool:
	if not pode_marcar(chave):
		return false
	if objetos.marcados.has(chave):
		objetos.marcados.erase(chave)
	else:
		objetos.marcados.append(chave)
	fato.emit(&"marcou", {peca = objetos.lista[chave].peca, fita = objetos.marcados.has(chave)})
	return true


## O que o Joao tira vai para a banca.
func _joao_derrubou(chave: Vector2i) -> void:
	vila.deixar_na_banca(objetos.lista[chave].da)
	_derrubar(chave, &"joao")


func _derrubar(chave: Vector2i, quem: StringName) -> void:
	var o := objetos.lista[chave]
	objetos.tirar(chave)
	_abrir_o_chao(o)
	objeto_caiu.emit(chave, quem)
	fato.emit(&"cortou", {peca = o.peca, quem = quem})
	if o.seco:
		_ver_se_limpou(o.terra)


## O quadrado de quem caiu fica livre para andar, plantar e construir, se outra peca nao o fecha tambem.
func _abrir_o_chao(o: Dictionary, abre := true) -> void:
	for b: Dictionary in o.barras:
		for x: Array in [[seco, Mapa.PISO, Mapa.FOLGA]] if o.seco else [[grade, 1.0, 0.42], [chao, Mapa.PISO, Mapa.FOLGA]]:
			if abre:
				x[0].abrir_area(b.centro, b.meia * x[1], b.giro, x[2])
			else:
				x[0].fechar_area(b.centro, b.meia * x[1], b.giro, x[2])


## Ao chegar no caixote: o que a esteira usa fica nele, e o resto do que estiver nele vai para a mochila se nao houver esteira.
func arrumar() -> int:
	if not livre():
		return 0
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


## Da para pisar em cima desta obra: esteira e caminho. O resto barra.
func pisavel(o: Dictionary) -> bool:
	if o.is_empty() or o.id == "esteira":
		return true
	var c := ajustes.construcao(o.id)
	return c != null and c.tipo == "chao"


## Por que nao da para por aqui. Vazio quando da.
func impede(id: String, q: Vector2i) -> String:
	var c := ajustes.construcao(id)
	if c == null or c.lado < 1:
		return "Isso não se põe no chão."
	if c.tipo == "movel":
		return "Isso é para dentro de casa."
	var rasteiro := c.tipo == "chao" or id == "esteira"
	for s in Obras.quadrados(q, Vector2i.ONE * c.lado):
		if cultivos.tem(s):
			return "Aqui tem canteiro."
		if obras.tem(s):
			return "Aqui já tem uma construção."
		if not terras.viva(s):
			return "Aqui tem obra do Mestre João. Dá para usar quando a terra reviver." if terras.na_obra(s) else "Aqui ainda é terra seca."
		if grade.reservado(s):
			if not rasteiro:
				return "Precisa ficar livre para passar. Só esteira ou caminho pode aqui."
		elif not grade.livre(s):
			return "Aqui não cabe."
		elif terras.beirada(s) and c.tipo != "chao":
			return "Perto da terra seca não dá: fica livre para passar."
	return ""


## Ja tem esta peca, na mao ou no chao.
func tem_peca(id: String) -> bool:
	return economia.pecas.get(id, 0) > 0 or not obras.todas(id).is_empty()


## Vende hoje? Uns enfeites so chegam na estacao deles. Quem ja tem usa o ano todo.
func da_epoca(c: Construcao) -> bool:
	return c.estacao < 0 or c.estacao == Calendario.estacao(relogio.dia)


## Os enfeites que so se compram nesta estacao.
func enfeites_da_estacao(qual: int) -> Array[Construcao]:
	return ajustes.construcoes.filter(func(c: Construcao) -> bool: return c.estacao == qual)


## O que falta para conseguir uma peca, em uma frase. Vazio quando da para comprar agora.
func falta_para(id: String) -> String:
	var c := ajustes.construcao(id)
	if c == null:
		return "Isso não existe."
	if (c.unica or c.lado == 0) and tem_peca(id):
		return "Você já tem."
	if c.festa != "":
		return "É prêmio de festa: não se compra."
	if not da_epoca(c):
		return "Volta %s." % Calendario.quando(c.estacao)
	if c.tipo == "vila":
		if c.mora != "":
			return "" if vila.esperando == c.mora else "Ninguém está esperando por esta casa."
		if c.trabalho != "":
			return "" if vila.tem_da_especie(c.trabalho) else "Vem com %s." % quem(vila.da_especie(c.trabalho))
		return "" if _tem_vizinho() else "Vem com o primeiro vizinho."
	var p := ajustes.pesquisa(economia.falta_saber(c))
	if p != null:
		return "Descubra no laboratório: %s." % p.nome.to_lower()
	if c.morador != "" and vila.nivel(c.morador) < c.nivel:
		var m := ajustes.morador(c.morador)
		return "Precisa de amizade %d com %s %s." % [c.nivel, m.de.right(1), m.nome]
	return _falta_pagar(c.preco, c.custa)


## "o Mestre João", "a Mimosa"
func quem(id: String) -> String:
	var m := ajustes.morador(id)
	return "%s %s" % [m.de.right(1), m.chama] if m != null else ""


## Alguem ja mora aqui ou esta no portao?
func _tem_vizinho() -> bool:
	return vila.esperando != "" or not vila.estado.is_empty()


## "Faltam 30 moedas e 2 mudas.", ou vazio se da para pagar.
func _falta_pagar(preco: int, custa: Dictionary) -> String:
	var partes := []
	var n := preco - economia.moedas
	var total := maxi(n, 0)
	if n > 0:
		partes.append("%s %s" % [Economia.milhar(n), "moeda" if n == 1 else "moedas"])
	for id: String in custa:
		n = int(custa[id]) - economia.total(id)
		if n > 0:
			partes.append(quantia(id, n))
			total += n
	return "" if partes.is_empty() else "%s %s." % ["Falta" if total == 1 else "Faltam", _e_mais(partes)]


## "1 broa", "3 potes de molho"
func quantia(id: String, n: int) -> String:
	var i := ajustes.itens()[id]
	return "%d %s" % [n, i.nome.left(1).to_lower() + i.nome.substr(1) if n == 1 else i.plural]


## {"broa": 2, "milho": 6} -> "2 broas e 6 milhos"
func lista(itens: Dictionary) -> String:
	return _e_mais(itens.keys().map(func(id: String) -> String: return quantia(id, int(itens[id]))))


## "a, b e c"
static func _e_mais(partes: Array) -> String:
	if partes.size() < 2:
		return "".join(partes)
	return "%s e %s" % [", ".join(partes.slice(0, -1)), partes[-1]]


func comprar_peca(id: String) -> bool:
	if not livre() or falta_para(id) != "":
		return false
	var c := ajustes.construcao(id)
	economia.pagar(c.preco)
	economia.gastar_itens(c.custa)
	economia.pecas[id] += c.lote
	mudou_bolsa.emit()
	fato.emit(&"comprou_peca", {peca = id})
	return true


## Casa, mesa e banca vem de graca com quem chega: nao precisam estar na mao.
func construir(id: String, q: Vector2i, giro := 0) -> bool:
	if not livre() or impede(id, q) != "":
		return false
	var c := ajustes.construcao(id)
	if c.unica and not obras.todas(id).is_empty():
		return false
	if economia.pecas.get(id, 0) > 0:
		economia.pecas[id] -= 1
	elif c.tipo != "vila" or falta_para(id) != "":
		return false
	obras.por(id, q, Vector2i.ONE * c.lado, posmod(giro, 4))
	mudou_bolsa.emit()
	return _obrou(q, &"construiu", {peca = id})


## Por que esta obra nao pode ser guardada. Vazio quando pode.
func por_que_nao_retirar(q: Vector2i) -> String:
	var o := obras.em(q)
	if o.is_empty():
		return "Aqui não tem nada."
	if Obras.fixa(o):
		return "Este fica sempre aqui."
	if o.rachada:
		return "Conserte antes de guardar."
	var c := ajustes.construcao(o.id)
	if c.tipo == "vila":
		if c.trabalho != "":
			return "É aqui que %s trabalha. Dá para mudar de lugar." % quem(vila.da_especie(c.trabalho)) if vila.tem_da_especie(c.trabalho) else ""
		if c.mora == "" and _tem_vizinho():
			return "A vila usa todo dia. Dá para mudar de lugar."
		if c.mora != "" and vila.chegou(c.mora):
			return "Tem gente morando. Dá para mudar de lugar."
	return ""


## Guarda a peca. O que estava dentro vai para a mochila, e a tinta tambem volta.
func retirar(q: Vector2i) -> bool:
	if not livre() or por_que_nao_retirar(q) != "":
		return false
	var o := obras.em(q)
	obras.tirar(o.q)
	economia.pecas[o.id] += 1
	_esvaziar(o)
	mudou_bolsa.emit()
	return _obrou(o.q, &"retirou", {peca = o.id})


## Tudo que esta dentro de uma obra vai para a mochila.
func _esvaziar(o: Dictionary) -> void:
	for lista: Dictionary in [o.entrada, o.saida]:
		for id: String in lista:
			economia.mochila[id] += lista[id]
	if o.receita >= 0:                          # o que estava sendo feito volta a ser ingrediente
		var r := producao.receita(o)
		for id in r.entra:
			economia.mochila[id] += r.entra[id]
	for x: Array in o.itens:
		economia.mochila[x[0]] += 1
	if o.cor >= 0:
		economia.mochila.tinta += 1


## Muda de lugar com tudo que tem dentro. De graca.
func mover(de: Vector2i, para: Vector2i, giro := -1) -> bool:
	var o := obras.em(de)
	if not livre() or o.is_empty() or Obras.fixa(o):
		return false
	var velho: Vector2i = o.q
	obras.tirar(velho)
	if impede(o.id, para) != "":
		obras.devolver(o, velho)
		producao.ligar()                        # voltou para o fim da lista, e a ordem decide quem recebe primeiro: igual ao arquivo
		return false
	obras.devolver(o, para)
	if giro >= 0:
		o.giro = giro % 4
	mudou_obra.emit(velho)
	return _obrou(para, &"moveu", {peca = o.id})


func pode_pintar(q: Vector2i) -> bool:
	var o := obras.em(q)
	var c := ajustes.construcao(o.id) if not o.is_empty() else null
	return c != null and (c.cores or c.mora != "")


## Troca a cor. Gasta 1 tinta; voltar para a cor de fabrica (-1) e de graca.
func pintar(q: Vector2i, cor: int) -> bool:
	var o := obras.em(q)
	if not livre() or not pode_pintar(q) or cor < -1 or cor >= Ajustes.aparencias().cores.size() or cor == o.cor:
		return false
	if cor >= 0 and not economia.gastar("tinta", 1):
		return false
	o.cor = cor
	mudou_bolsa.emit()
	mudou_obra.emit(o.q)
	fato.emit(&"pintou", {peca = o.id, cor = cor})
	return true


func girar(q: Vector2i, giro := -1) -> bool:
	var o := obras.em(q)
	if not livre() or o.is_empty() or Obras.fixa(o):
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
	return &"" if producao.para_por(o, economia.mochila).is_empty() else &"abastecer"


## Tira o que ficou pronto. Ingrediente que sobrou sozinho numa maquina parada vem junto.
func pegar(q: Vector2i) -> int:
	var o := obras.em(q)
	if not livre() or o.is_empty():
		return 0
	var n := 0
	for lista: Dictionary in [o.saida, o.entrada] if producao.esquecido(o) else [o.saida]:
		for id: String in lista:
			economia.mochila[id] += lista[id]
			n += lista[id]
		lista.clear()
	if n == 0:
		return 0
	producao.acordar()
	mudou_bolsa.emit()
	fato.emit(&"pegou", {maquina = o.id, quantos = n})
	return n


## Poe da mochila o que fecha receita nesta maquina, ate encher.
func abastecer(q: Vector2i) -> int:
	var o := obras.em(q)
	if not livre() or o.is_empty():
		return 0
	var n := 0
	var vai := producao.para_por(o, economia.mochila)
	for id in vai:
		economia.mochila[id] -= vai[id]
		o.entrada[id] = o.entrada.get(id, 0) + vai[id]
		n += vai[id]
	if n > 0:
		producao.acordar()
		mudou_bolsa.emit()
		fato.emit(&"abasteceu", {maquina = o.id, quantos = n})
	return n


## A maquina passa a fazer so esta receita (`Producao.chave`). Vazio: volta a fazer de tudo.
func escolher(q: Vector2i, qual: String) -> bool:
	var o := obras.em(q)
	if not livre() or not producao.e_maquina(o) or qual == o.get("so", ""):
		return false
	if qual == "":
		o.erase("so")
	else:
		var i := producao.achar(o.id, qual)
		if i < 0 or not producao.sabe(producao.receitas_de(o.id)[i]):
			return false
		o.so = qual
	return _obrou(o.q, &"escolheu", {maquina = o.id, receita = qual})


## Paga com raspas; quem nao tem paga com moedas.
func consertar(q: Vector2i) -> bool:
	var o := obras.em(q)
	if not livre() or o.is_empty() or not o.rachada:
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
## O que esta pesquisa pede hoje. Fora da primavera, quem nao guardou a colheita certa paga com a da estacao:
## ninguem espera um ano por um milho.
func custo(id: String) -> Dictionary:
	var p := ajustes.pesquisa(id)
	if p == null:
		return {}
	var outro: Dictionary = p.outras[Calendario.estacao(relogio.dia)] if p.outras.size() == 4 else {}
	if outro.is_empty() or economia.tem_itens(p.custo):
		return p.custo
	var r := {}
	for item: String in outro:                  # o arquivo traz os numeros quebrados
		r[item] = int(outro[item])
	return r


func pode_pesquisar(id: String) -> bool:
	var p := ajustes.pesquisa(id)
	return livre() and p != null and not economia.sabe.get(id, false) and (p.antes == "" or economia.sabe.get(p.antes, false)) and economia.tem_itens(custo(id))


func pesquisar(id: String) -> bool:
	if not pode_pesquisar(id) or not economia.gastar_itens(custo(id)):
		return false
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
		terras = terras.vivas.keys(), em_obra = terras.em_obra.keys(), objetos = objetos.para_dados(), empreitada = empreitada.para_dados(), vila = vila.para_dados(), casa = casa.para_dados(), aparencia = aparencia.para_dados()}
	if completo and not foto.is_empty():
		r.foto = foto
		r.estrago = estrago
		r.jogo = ProjectSettings.get_setting("application/config/version")
	return r


## So o que nao e o de sempre: uma fazenda cheia de esteira continua cabendo num arquivo pequeno.
func _obras_para_dados() -> Array:
	var r := []
	for q in obras.feitas:
		var o := obras.feitas[q]
		if Obras.fixa(o):
			continue
		var x := {id = o.id, q = [q.x, q.y], giro = o.giro}
		if o.cor >= 0:
			x.cor = o.cor
		if o.rachada:
			x.rachada = true
		for k: String in ["entrada", "saida", "itens"]:
			if not o[k].is_empty():
				x[k] = o[k].duplicate(true)
		if producao.e_maquina(o):               # a receita vai pelo nome: a ordem da tabela pode mudar
			var lista := producao.receitas_de(o.id)
			if o.receita >= 0:
				x.receita = Producao.chave(lista[o.receita])
				x.falta = o.falta
			if o.get("ultima", -1) >= 0:
				x.ultima = Producao.chave(lista[o.ultima])
			if o.has("so"):
				x.so = o.so
			if o.get("hoje", 0) > 0:
				x.hoje = o.hoje
				x.cota = o.cota
				x.falta = o.falta
		if o.get("vez", 0) != 0:
			x.vez = o.vez
		r.append(x)
	return r


## Volta de um arquivo. Desconfia de tudo: numero fora do lugar vira o mais perto que faz sentido, e cultivo que nao existe some.
func de_dados(d: Dictionary) -> bool:
	if not numero(d.get("versao")) in range(1, VERSAO + 1) or not d.get("canteiros") is Array:
		return false
	var antiga := numero(d.versao) < 5
	if antiga:
		d = FazendaAntiga.traduzir(d)
	semente = numero(d.get("semente"), semente)
	relogio.dia = maxi(1, numero(d.get("dia"), 1))
	relogio.passos = clampi(numero(d.get("passos")), 0, relogio.duracao_dia + relogio.duracao_noite - 1)
	for k: String in contas:
		contas[k] = _contar(d.get("contas"), k)
	if numero(d.versao) == 1:                   # fazenda da versao antiga: fica tudo, e os dez dias comecam agora
		relogio.dia = 1
		relogio.passos = 0
	if d.get("terras") is Array:                # antes de tudo: dizem quantos canteiros e onde cabem as coisas
		for vez in 3:                           # em qualquer ordem, mas canto so com as vizinhas vivas
			for x: Variant in d.terras:
				if terras.alcanca(str(x)):
					terras.vivas[str(x)] = true
	if d.get("em_obra") is Array:
		for x: Variant in d.em_obra:
			if terras.alcanca(str(x)):
				terras.em_obra[str(x)] = true
	for k in objetos.tirados:                   # este mundo ja tinha sido jogado: tudo volta para o chao antes de ler
		_abrir_o_chao(objetos.lista[k], false)
	objetos.de_dados(d.get("objetos"))
	for k in objetos.tirados:
		_abrir_o_chao(objetos.lista[k])
	economia.moedas = clampi(numero(d.get("moedas")), 0, TETO)
	economia.terra = clampi(numero(d.get("terra")), ajustes.canteiros, maximo())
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
	aparencia.de_dados(d.get("aparencia"))
	casa.de_dados(d.get("casa"))
	vila.de_dados(d.get("vila"))
	if antiga:                                  # o Joao conta o que mudou. Guardada, a partida ja e da versao nova: a carta chega uma vez so
		vila._escrever(Empreitada.QUEM, "mudou_040", {"tijolo": 3})
	cultivos.canteiros.clear()
	for x: Variant in d.canteiros:
		if not x is Array or x.size() < 5:
			continue
		var q := Vector2i(numero(x[0], -999), numero(x[1], -999))
		var c := ajustes.cultivo(str(x[2]))
		if cultivos.tem(q):
			continue
		if not cabe(q) or obras.tem(q) or cultivos.canteiros.size() >= economia.terra:
			if c != null and Grade.dentro(q):   # o mapa mudou: a planta volta para a mao, colhida ou em semente
				if numero(x[3]) >= c.dias:
					economia.mochila[c.id] += 1
				else:
					economia.sementes[c.id] += 1
			continue
		cultivos.abrir(q)
		if c != null:
			cultivos.canteiros[q].cultivo = c.id
			cultivos.canteiros[q].idade = clampi(numero(x[3]), 0, c.dias)
		cultivos.canteiros[q].molhado = x[4] is bool and x[4]
	if d.get("obras") is Array:
		for x: Variant in d.obras:
			if x is Dictionary:
				_obra_de_dados(x)
	empreitada.de_dados(d.get("empreitada"), terras)
	for id: String in terras.em_obra.keys():    # so em arquivo estragado: em obra e ja sem nada seco
		if objetos.proximo(id) == Grade.NADA:
			_reviver(id)
	vila.reparar(true)                          # partida de antes dessas paginas: conta o que ja tem no armario, na mao e no chao
	_aprender()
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
	if c == null or c.lado < 1 or not l is Array or l.size() != 2:
		return
	if c.unica:                                 # duas casas do mesmo vizinho, so em arquivo estragado
		if not obras.todas(c.id).is_empty():
			return
		economia.pecas[c.id] = 0
	var q := Vector2i(numero(l[0], -999), numero(l[1], -999))
	var cabe_aqui := impede(c.id, q) == ""
	var o := obras.por(c.id, q, Vector2i.ONE * c.lado, posmod(numero(d.get("giro")), 4)) if cabe_aqui else Obras.nova(c.id, q, Vector2i.ONE * c.lado)
	if c.cores or c.mora != "":
		o.cor = clampi(numero(d.get("cor"), -1), -1, Ajustes.aparencias().cores.size() - 1)
	o.rachada = d.get("rachada") is bool and d.rachada and producao.e_maquina(o)
	if producao.e_maquina(o):
		for id in economia.mochila:
			for lado: String in ["entrada", "saida"]:
				var n := _contar(d.get(lado), id)
				if n > 0:
					o[lado][id] = n
		producao.retomar(o, _qual_receita(c.id, d.get("receita")), numero(d.get("falta")))
		var ultima := _qual_receita(c.id, d.get("ultima"))
		if ultima >= 0:
			o.ultima = ultima
		if d.get("so") is String and producao.achar(c.id, d.so) >= 0:
			o.so = d.so
		if c.trabalho != "":
			o.hoje = clampi(numero(d.get("hoje")), 0, 999)
			o.cota = clampi(numero(d.get("cota")), 0, o.hoje)
			o.falta = clampi(numero(d.get("falta")), 0, relogio.duracao_dia)
	if numero(d.get("vez")) > 0:
		o.vez = numero(d.vez)
	if c.id == "esteira" and d.get("itens") is Array:
		var teto := ajustes.esteira
		for x: Variant in d.itens:
			if not (x is Array and x.size() == 3 and economia.mochila.has(str(x[0]))):
				continue
			if o.itens.size() < Producao.CABEM and teto >= 0:
				var p := clampi(numero(x[1]), 0, teto)
				o.itens.append([str(x[0]), p, posmod(numero(x[2]), 4)])
				teto = p - ajustes.esteira / Producao.CABEM
			else:
				economia.mochila[str(x[0])] += 1 # em cima uma da outra nao cabem
	if not cabe_aqui:                           # o mapa mudou: a peca volta para a mao, com o que tinha dentro
		economia.pecas[c.id] += 1
		_esvaziar(o)


## A receita como veio do arquivo: pelo nome ou, nas partidas ate a versao 3, pelo lugar que tinha na tabela.
func _qual_receita(maquina: String, qual: Variant) -> int:
	if qual is String:
		return producao.achar(maquina, qual)
	var antes: Array = {moinho = ["milho"], forno = ["abobora", "fuba"]}.get(maquina, [])
	var i := numero(qual, -1)
	return producao.achar(maquina, antes[i]) if i >= 0 and i < antes.size() else -1


## O JSON devolve todo numero como float. Numero absurdo nao e numero.
static func numero(v: Variant, padrao := 0) -> int:
	return int(v) if (v is float and absf(v) < 1e15) or v is int else padrao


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
	return clampi(numero(lista.get(id)), 0, TETO) if lista is Dictionary else 0
