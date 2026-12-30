class_name VilaObras
extends RefCounted
## O servico do Mestre Joao nas telas: o que ele faz agora, quanto falta, a ordem das obras e, enquanto ele nao mora aqui, quando chega.
## So monta e mostra. As contas sao de `mundo.empreitada`.

const FILA_CABE := 3                            ## obras a mostra; as outras viram "+2"


static func o_joao(mundo: Mundo) -> Morador:
	return mundo.ajustes.morador(Empreitada.QUEM)


## O nome de uma obra: {tipo, id}
static func nome(mundo: Mundo, s: Dictionary) -> String:
	match s.tipo:
		&"terra": return mundo.terras.dados(s.id).nome
		&"casa":
			var m := mundo.ajustes.morador(s.id)
			return "Casa %s %s" % [m.de, m.chama]
	return "Árvore com fita"


static func figura(s: Dictionary) -> String:
	return {&"terra": "vila_seca", &"casa": "casa_" + str(s.id)}.get(s.tipo, "machado")


static func falta(dias: int) -> String:
	match dias:
		0: return "Acaba hoje"
		1: return "Acaba amanhã"
	return "Faltam %d dias" % dias


## Quantos dias uma terra ainda nao chamada leva. A primeira da fazenda e a estreia dele: a mesma conta de Mundo.chamar.
static func leva(mundo: Mundo) -> int:
	var t := mundo.terras
	return Empreitada.ESTREIA if t.vivas.size() == 1 and t.em_obra.is_empty() else mundo.empreitada.dias_de_terra()


## Que lugar esta obra tem na fila, ou -1.
static func lugar(mundo: Mundo, tipo: StringName, id: String) -> int:
	for i in mundo.empreitada.fila.size():
		if mundo.empreitada.fila[i].tipo == tipo and mundo.empreitada.fila[i].id == id:
			return i
	return -1


static func _uma(coisa: String) -> String:
	return ("uma " if coisa.get_slice(" ", 0) in ["Moita", "Pedra", "Árvore", "Mangueira"] else "um ") + coisa.left(1).to_lower() + coisa.substr(1)


## O que ele esta fazendo neste momento, numa frase.
static func fazendo(mundo: Mundo) -> String:
	var e := mundo.empreitada
	var a := e.agora()
	if a.is_empty():
		return "É só chamar. Enquanto isso, ele cata madeira e pedra."
	if not e.trabalha():
		return "Hoje tem festa. Amanhã ele volta ao serviço."
	if e.luz() <= 0:
		return "Por hoje chega. Amanhã cedo ele continua."
	match a.tipo:
		&"fita": return "Está derrubando %s com a sua fita." % _uma(mundo.objetos.lista[a.chave].nome)
		&"casa": return "Está aumentando a casa %s %s." % [mundo.ajustes.morador(a.id).de, mundo.ajustes.morador(a.id).chama]
	return "Está tirando %s." % _uma(mundo.objetos.lista[a.chave].nome) if a.chave != Grade.NADA else "Está acabando de limpar."


## Sem obra, ele cata material: a ajuda {tipo = catou, item, n} que a vila conta de manha.
static func catou(mundo: Mundo, a: Dictionary) -> String:
	return "O Mestre João catou %s" % mundo.quantia(a.item, a.n)


## Enquanto ele nao mora na vila: o que falta para ele chegar. Vazio depois.
static func quando_vem(mundo: Mundo) -> String:
	var v := mundo.vila
	if v.chegou(Empreitada.QUEM):
		return ""
	if v.esperando == Empreitada.QUEM:
		return "Está esperando no portão."
	var ordem: Array[String] = v.primeiro.duplicate()
	for m in mundo.ajustes.moradores:
		if m.id not in ordem:
			ordem.append(m.id)
	var antes := ordem.slice(0, ordem.find(Empreitada.QUEM)).filter(func(id: String) -> bool: return not v.estado.has(id)).size()
	if antes == 0:
		var dia := maxi(int(o_joao(mundo).chega.get("dia", 0)) if Empreitada.QUEM not in v.primeiro else 0, v._ultima_chegada + Vila.ESPERA)
		return "Ele chega amanhã." if dia - v.dia() <= 1 else "Ele chega daqui a %d dias." % (dia - v.dia())
	if v.esperando != "" and antes == 1:
		return "Ele vem depois de quem está no portão."
	return "Antes dele %s." % ("vem mais um vizinho" if antes == 1 else "vêm mais %d vizinhos" % antes)


# ------------------------------------------------------------------ pecas
## A foto dele com o que ele tem a dizer: `alto` em letra grande, `baixo` em letra menor.
## Ele ja esta na tela (na conversa)? Entao `foto` e outra figura.
static func cartao(mundo: Mundo, alto: String, baixo: String, lado := 112.0, cor := VilaPecas.MEL, foto := "") -> PanelContainer:
	var p := VilaPecas.mancha(cor, 30, 12)
	var l := VilaPecas.linha(16)
	l.name = "L"
	p.add_child(l)
	var r: Control = VilaPecas.retrato(o_joao(mundo), lado) if foto == "" else Estilo.icone(foto, lado)
	r.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	l.add_child(r)
	var v := VilaPecas.coluna(-4, BoxContainer.ALIGNMENT_CENTER)
	v.name = "V"
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_child(v)
	if alto != "":
		v.add_child(VilaPecas.texto(alto, 36, Estilo.TINTA, -1))
	if baixo != "":
		v.add_child(VilaPecas.texto(baixo, 27, Estilo.CLARO, -1))
	return p


## Sem o Joao: quem ele e e quando chega.
static func sem_ele(mundo: Mundo, lado := 112.0) -> PanelContainer:
	return cartao(mundo, "É com o Mestre João", quando_vem(mundo), lado)


## A ordem das obras, da vez para o fim. `esta` fica acesa. `toque` recebe a obra, se der para ir ate ela. Cabe na cabeca da folha.
static func fila(mundo: Mundo, esta := {}, toque := Callable(), cabem := FILA_CABE) -> Control:
	var l := VilaPecas.linha(8)
	var obras := mundo.empreitada.fila
	var mostra := mini(obras.size(), cabem)
	for i in mostra:
		var s := obras[i]
		var acesa: bool = not esta.is_empty() and esta.tipo == s.tipo and esta.id == s.id
		var b := VilaPecas.cartao(Vector2(0, 90), VilaPecas.TRIGO, 26)
		if acesa:
			VilaPecas.pintar_cartao(b, VilaPecas.MEL, 26, VilaPecas.OURO)
		b.name = "Obra%d" % i
		b.clip_contents = true
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var h := VilaPecas.linha(4)
		b.add_child(VilaPecas.cheio(h, Vector4(8, 2, 8, 8)))
		var conta := VilaPecas.ficha(str(i + 1), 26, Color.WHITE, Estilo.CLARO)
		conta.custom_minimum_size.x = 38
		conta.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(conta)
		var n := VilaPecas.item(figura(s), 60)
		n.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(n)
		var v := VilaPecas.coluna(-10, BoxContainer.ALIGNMENT_CENTER)
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(v)
		for x: Array in [[nome(mundo, s), 25, Estilo.TINTA], [falta(mundo.empreitada.servico(i).dias), 24, Estilo.CLARO]]:
			var t := Estilo.rotulo(x[0], x[1], x[2])
			t.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
			t.clip_text = true
			v.add_child(t)
		if toque.is_valid():
			b.pressed.connect(toque.bind(s))
		else:
			b.mouse_filter = Control.MOUSE_FILTER_IGNORE
		l.add_child(b)
	if mostra < obras.size():
		var mais := VilaPecas.mancha(VilaPecas.TRIGO, 26, 12)
		mais.add_child(VilaPecas.ao_meio(Estilo.rotulo("+%d" % (obras.size() - mostra), 30, Estilo.CLARO)))
		(mais.get_child(0) as Label).vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		l.add_child(mais)
	return l
