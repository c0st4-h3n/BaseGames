extends "res://testes/jogo_base.gd"
## Os vizinhos na tela: o corpo, os caminhos e quem esta onde.

const TODOS := ["capivara", "tatu", "angola", "tamandua", "quati", "arara", "tucano", "sapo", "preguica", "onca", "jabuti", "lobo", "joao", "galinha", "vaca", "ovelha"]


func _um(id: String) -> Vizinho:
	var v := Vizinho.new()
	add_child(v)
	v.montar(id)
	return v


## Os seis pedacos viram uma malha so, sem perder nada.
func teste_o_corpo_inteiro_e_uma_malha() -> void:
	for id: String in TODOS:
		var v := _um(id)
		_igual(v.find_children("*", "MeshInstance3D", true, false).filter(func(m: MeshInstance3D) -> bool: return m.visible).size(), 1, "%s: malhas" % id)
		var m: ArrayMesh = v._corpo.mesh
		_igual(m.get_surface_count(), 1, "%s: superficies" % id)
		_certo(m.surface_get_array_index_len(0) / 3 > 2500, "%s: triangulos demais sumiram" % id)
		_certo(RenderingServer.mesh_get_surface(m.get_rid(), 0).get("lods", []).size() >= 2, "%s: sem niveis de detalhe" % id)
		v.free()


## Andando, virando e parando, um pe no chao fica onde esta: no maximo 2 cm por pose.
func teste_o_pe_nao_escorrega() -> void:
	for id: String in TODOS:
		var v := _um(id)
		v.levar(Vector2(1, 2), 0.4)
		v.mandar([{faz = &"ir", pontos = PackedVector2Array([Vector2(1, 5), Vector2(4, 6), Vector2(4.5, 3), Vector2(1, 2)])}, {faz = &"virar", giro = 0.0}, {faz = &"clipe", nome = &"acenar"}])
		var antes := []
		var pior := 0.0
		var onde := ""
		var andou := 0.0
		var poses := 0
		var lugar := v.lugar()
		while not v.livre() and poses < 900:
			v.passo()
			poses += 1
			andou += v.lugar().distance_to(lugar)
			lugar = v.lugar()
			var agora := [v.pe_no_mundo(0), v.pe_no_mundo(1)]
			if not antes.is_empty() and v.fazendo() != &"acenar":
				for pe in 2:
					if agora[pe].y < 0.022 and antes[pe].y < 0.022:
						var d := Vector2(agora[pe].x - antes[pe].x, agora[pe].z - antes[pe].z).length()
						if d > pior:
							pior = d
							onde = "%s pe %d pose %d k %d pe %d passagem %d fila %s de %s para %s" % [v.fazendo(), pe, poses, v._k, v._pe, v._passagem, v.fila[0].faz, antes[pe], agora[pe]]
			antes = agora
		_certo(v.livre(), "%s: nao chegou, parou em %s" % [id, v.lugar()])
		_certo(pior < 0.02, "%s: o pe escorregou %.1f cm em %s" % [id, pior * 100, onde])
		var passada := float(v.ficha.passada)
		print("     %-9s %4d poses, %.2f m, pior %.1f cm, volta %.3f de %.3f" % [id, poses, andou, pior * 100, Vizinho.clipe(v._molde, id, &"andar").volta, passada * Vizinho.clipe(v._molde, id, &"andar").n / 12.0])
		v.free()



# ------------------------------------------------------------------ na vila
var Fotos: GDScript = load("res://testes/foto_vizinhos.gd")


## Uma vila com esta gente, na hora pedida do dia (0 a 1; mais que 1 e noite).
func _vila(quem: Array, hora := 0.35, dia := 20, com_banca := true) -> VilaViva:
	await _abrir()
	jogo.set_process(false)
	Fotos.povoar(jogo, quem, 2, dia, Fotos.COISAS if com_banca else [["mesa", Vector2(0, 17)]])
	return _na_hora(hora)


func _na_hora(hora: float) -> VilaViva:
	var m: Mundo = jogo.mundo
	m.relogio.passos = int(hora * m.relogio.duracao_dia)
	jogo.oficina.quem_trabalha = jogo.vila_viva.trabalha_em
	jogo.vila_viva.refazer()
	return jogo.vila_viva


func _batidas(n: int) -> void:
	for i in n:
		Compasso.n += 1
		Compasso.bateu.emit(Compasso.n)


## Quem anda pela rua nao pode estar dentro de uma obra, da agua nem de uma arvore.
func _dentro_de_algo(vv: VilaViva, id: String) -> String:
	var v := vv.gente[id]
	if vv.sei[id].dentro or vv.sei[id].janela or not v.visible or v.sentado or v.chao > 0.05 or (not v.fila.is_empty() and v.fila[0].faz == &"pular"):
		return ""
	var p := v.lugar()
	if not p.is_finite():
		return "sumiu do mapa"
	if vv.roteiro._no_lote(id, p) and str(jogo.mundo.obras.em(Grade.quadrado(p)).get("id", "")) == "casa_" + id:              # no proprio quintal pode, so nao na parede
		var l := (p - vv.roteiro.da_casa(id, Vector2.ZERO)).rotated(vv.roteiro.frente_da_casa(id))
		return "na parede de casa" if l.y < 0.4 and maxf(absf(l.x), absf(l.y)) < 1.3 and p.distance_to(vv.roteiro.porta(id)) > 0.4 else ""      # a parede vai ate 1,36
	var obra := ""
	for x: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]:         # com folga de um palmo: a quina de um lote e gramado
		var o: Dictionary = jogo.mundo.obras.em(Grade.quadrado(p + x * 0.35))
		if o.is_empty() or jogo.mundo.pisavel(o) or o.id in ["cerca", "amarelinha"] or TrabalhoVivo.e(o):       # no lugar de trabalho se trabalha dentro
			obra = ""
			break
		obra = "dentro de " + o.id
	if obra == "" and jogo.cenario.dentro(p, -0.12) and jogo.mundo.obras.em(Grade.quadrado(p)).is_empty():
		return "dentro de %s" % [jogo.cenario.barreiras.filter(func(b: Dictionary) -> bool:
			var l := (p - b.centro as Vector2).rotated(b.giro)
			return absf(l.x) < b.meia.x and absf(l.y) < b.meia.y).map(func(b: Dictionary) -> String: return "%s %s %s" % [b.peca, b.centro, b.meia])]
	return obra


## Cada um onde a rotina diz, em toda hora do dia, assim que a tela abre.
func teste_cada_um_onde_a_rotina_diz() -> void:
	var vv := await _vila(TODOS, 0.0, 22)
	var r := vv.roteiro
	var viu := {}
	for hora: float in [0.1, 0.35, 0.55, 0.75, 0.9, 1.2]:
		for dia: int in [20, 22, 23]:
			jogo.mundo.relogio.dia = dia
			_na_hora(hora)
			for id in vv.gente:
				var o := r.agora(id)
				var p := vv.gente[id].lugar()
				var onde := "%s, hora %.2f dia %d: %s %s em %s" % [id, hora, dia, o.lugar, o.fazendo, p]
				viu["%s %s" % [o.lugar, o.fazendo]] = true
				match o.lugar:
					&"dentro": _certo(vv.sei[id].dentro and vv.onde(id) == Vector2.INF and vv.em_casa(id), onde)
					&"praca", &"mesa": _certo(p.distance_to(r.praca()) < 9.0, onde)
					&"oficio": _certo(p.distance_to(r.oficio(id)) < 0.3 and vv.gente[id].fazendo() in [&"trabalhar", &"parado"], onde)
					&"casa": _certo(p.distance_to(r.da_casa(id, Vector2(0, 1.5))) < 4.5, onde)
					&"passeio": _certo(p.is_finite() and not vv.sei[id].dentro, onde)
				if o.fazendo == &"jantar" and o.lugar == &"mesa":
					_certo(vv.gente[id].sentado, onde + " de pe")
				_igual(_dentro_de_algo(vv, id), "", onde)
	print("     situacoes vistas: ", viu.keys())
	_fechar()


## Sete dias inteiros: ninguem entra em obra, ninguem fica preso, e o pe que esta no chao nao escorrega.
func teste_sete_dias() -> void:
	var vv := await _vila(TODOS, 0.0, 21)
	Fotos.camera(jogo, Vector2(0, 15), 60.0)    # todos a vista: e quando a pose conta
	var m: Mundo = jogo.mundo
	var erros := {}
	var pior := 0.0
	var onde_pior := ""
	var escorregou := 0
	var conferidos := 0
	var saiu := {}
	var batendo := 0
	var maior_rota := 0
	for d in 7:
		m.relogio.dia = 21 + d
		m.relogio.passos = 0
		m.vila._abrir_festa()
		vv.refazer()
		var antes := {}
		for n in 3500:
			m.relogio.passos = mini(n * 10 / 12, m.relogio.duracao_dia + m.relogio.duracao_noite - 1)
			var t := Time.get_ticks_usec()
			_batidas(1)
			t = Time.get_ticks_usec() - t
			maior_rota = maxi(maior_rota, t)
			if t > 5000:
				print("     batida de %.1f ms: dia %d, %d, %s" % [t / 1000.0, d, n, vv.gente.keys()[vv._vez]])
			for id in vv.gente:
				var v := vv.gente[id]
				if vv.sei[id].dentro:
					saiu.erase(id)
					antes.erase(id)
					continue
				if v._pe == 0 or v._pe == 1:
					var pe := v.pe_no_mundo(v._pe)
					if antes.has(id) and antes[id][0] == v._pe and v.andando() and maxf(pe.y, antes[id][1].y) < 0.022:
						conferidos += 1
						var l := Vector2(pe.x - antes[id][1].x, pe.z - antes[id][1].z).length()
						escorregou += int(l > 0.02)
						if l > pior:
							pior = l
							onde_pior = "%s dia %d batida %d %s k %d, antes %s, agora pe %d em %s, fila %s, pressa %s, longe %s" % [id, d, n, v.fazendo(), v._k, antes[id], v._pe, pe, v.fila.slice(0, 2), v.pressa, vv.sei[id].longe]
					antes[id] = [v._pe, pe, v.fazendo(), v._k]
				else:
					antes.erase(id)
				if n % 4 == 0:
					var e := _dentro_de_algo(vv, id)
					if e != "":
						erros["%s %s" % [id, e]] = "dia %d batida %d em %s, %s, fila %s" % [d, n, v.lugar(), vv.sei[id].chave, v.fila.slice(0, 1)]
					for outro in vv.gente:
						if outro > id and not vv.sei[outro].dentro and v.lugar().distance_to(vv.gente[outro].lugar()) < (v.raio() + vv.gente[outro].raio()) * 0.6:
							batendo += 1
	_igual(erros, {}, "gente dentro das coisas")
	_certo(escorregou <= conferidos / 5000, "o pe escorregou %d de %d vezes, pior %.1f cm: %s" % [escorregou, conferidos, pior * 100, onde_pior])
	print("     %d passos conferidos, %d acima de 2 cm, pior %.1f cm; um por dentro do outro em %.2f%% das vezes; pior batida %.1f ms" % [conferidos, escorregou, pior * 100, batendo * 100.0 / (7 * 875 * 66), maior_rota / 1000.0])
	_fechar()


## O gesto certo para cada reacao, na ordem certa: primeiro recebe, depois mostra o que achou.
## O que ele faz agora, contando o gesto da cintura para cima.
func _gesto(v: Vizinho) -> StringName:
	return v._cima if v._cima != &"" else v.fazendo()


func teste_reacoes() -> void:
	var vv := await _vila(["capivara", "sapo", "quati"], 0.35, 22)
	Fotos.camera(jogo, vv.gente.capivara.lugar(), 30.0)
	_batidas(4)
	for x: Array in [[&"ama", &"comemorar", &"coracao"], [&"gosta", &"comemorar", &"coracao"], [&"normal", &"conversar", &"brilho"], [&"nao_curte", &"assustar", &"gota"], [&"pedido", &"dancar", &"brilho"], [&"subiu", &"comemorar", &"coracao"]]:
		var v := vv.gente["capivara"]
		var heroi: Vector2 = v.lugar() + Vector2(0.9, 0.3)
		vv.encarar("capivara", heroi)
		_batidas(40)
		if x[0] == &"pedido":
			jogo.mundo.vila.fato.emit(&"pedido_feito", {morador = "capivara", item = "bolo"})
		else:
			jogo.mundo.vila.fato.emit(&"presenteou", {morador = "capivara", item = "bolo", reacao = x[0]})
		vv.reagir("capivara", &"presente", "bolo")
		if x[0] == &"subiu":
			vv.sei.capivara.pendente = &""
			jogo.mundo.vila.fato.emit(&"subiu", {morador = "capivara", nivel = 3})
			vv.sei.capivara.gestos.clear()
		else:
			vv.reagir("capivara", &"conversar")      # a fala que vem junto nao apaga a reacao
		_batidas(2)
		_igual(_gesto(v), &"presente", "%s: recebe" % x[0])
		_certo(v.segurando(), "%s: com o presente na mao" % x[0])
		if x[0] == &"subiu":
			vv.reagir("capivara", &"comemorar")
		var gestos := {}
		var baloes := {}
		var deu_volta := 0.0
		var giro := v.giro
		var poses := 0
		for i in 130:
			_batidas(1)
			gestos[_gesto(v)] = true
			baloes[vv.sei.capivara.balao] = true
			deu_volta += absf(angle_difference(giro, v.giro))
			giro = v.giro
			poses += int(v.em_gesto())
		_certo(gestos.has(x[1]), "%s: fez %s" % [x[0], gestos.keys()])
		_certo(baloes.has(x[2]), "%s: balao %s" % [x[0], baloes.keys()])
		if x[0] == &"subiu":
			_certo(deu_volta > TAU, "subiu de nivel e nao rodopiou: %.1f" % deu_volta)
		_certo(not v.segurando(), "%s: ainda com o presente na mao" % x[0])
		vv.encarar("", Vector2.INF)
		_batidas(30)
	_fechar()


## Na conversa ele fica ao lado da pessoa, de frente para a camera, e a boca so mexe com a voz.
func teste_conversa() -> void:
	var vv := await _vila(TODOS, 0.55, 22)
	Fotos.camera(jogo, Vector2(0, 17), 60.0)
	_batidas(60)
	for id: String in TODOS:
		var v := vv.gente[id]
		if vv.sei[id].dentro:
			continue
		var heroi := Vector2.INF
		for g: float in [0.0, 0.8, -0.8, 1.6, -1.6, 2.4, -2.4, PI]:
			var p := v.lugar() + v.frente().rotated(g) * 1.0
			if vv.caminhos.livre(p, 0.24):
				heroi = p
				break
		if heroi == Vector2.INF:
			continue
		_certo(not vv.perto(heroi, (v.lugar() - heroi).normalized()).is_empty(), "%s: da para conversar" % id)
		vv.encarar(id, heroi)
		var fim := vv.onde(id) - VilaViva.EM_CIMA_DO_BALAO
		_batidas(75)                            # da tempo de dar a volta na pessoa
		_certo(v.lugar().distance_to(fim) < 0.15, "%s: a camera foi para %s e ele esta em %s, %s" % [id, fim, v.lugar(), v.fila])
		_certo(absf(v.giro) < 0.75 or v.sentado, "%s: de lado para a camera, %.2f" % [id, v.giro])
		_certo(v.lugar().distance_to(heroi) > 0.55, "%s: em cima da pessoa, %.2f" % [id, v.lugar().distance_to(heroi)])
		_certo(absf(v.lugar().x - heroi.x) > 0.6 or v.lugar().y > heroi.y, "%s: atras da pessoa, em %s, ela em %s, %s, livres %s" % [id, v.lugar(), heroi, v.fazendo(),
			VizinhoRoteiro.AO_LADO.map(func(x: Vector2) -> bool: return vv.caminhos.livre(heroi + x + Vector2(signf(x.x) * v.raio(), 0), 0.24))])
		for outro in vv.gente:
			var f := vv.gente[outro].lugar() - v.lugar()
			var faz := vv.gente[outro].fila
			var agora_mesmo: bool = not faz.is_empty() and int(faz[0].get("t", 99)) < 26   # parou ali agora: pedem licenca a cada 24 poses
			_certo(outro == id or agora_mesmo or not VizinhoRoteiro._chegou(vv.gente[outro]) or not vv.roteiro._pode_sair(outro) or absf(f.x) > 0.5 or f.y < 0.15 or f.y > 1.6, "%s: %s de pe na frente da conversa, a %s, %s" % [id, outro, f, vv.gente[outro].fila])
		vv.encarar("", Vector2.INF)
		_certo(not vv.sei[id].conversa, "soltou")
		_batidas(20)
	for id: String in vv.gente:                 # quem olha a rua da janela ouve quem para na frente dela
		vv.roteiro.por_na_janela(id)
		if not vv.sei[id].janela:
			continue
		var la := vv.gente[id].lugar()
		var rua := vv.caminhos.perto_de(la + Vector2(0, 0.6), 0.24)
		_igual(vv.perto(rua, (la - rua).normalized()).get("id", ""), id, "%s na janela, a %.2f: da para chamar" % [id, la.distance_to(rua)])
		vv.sei[id].janela = false
		vv.refazer()
	for id: String in ["quati", "sapo", "capivara", "jabuti"]:      # quem esta na janela pula para fora: quem joga tamparia ela
		vv.roteiro.por_na_janela(id)
		var janela := vv.gente[id].lugar()
		var heroi := vv.caminhos.perto_de(janela + Vector2(0, 1.2), 0.24)
		vv.encarar(id, heroi)
		_batidas(24)
		var v := vv.gente[id]
		_certo(not vv.sei[id].janela and v.chao == 0.0 and v.inclina == 0.0 and v.lugar().y > janela.y + 0.4, "%s: saiu da janela para conversar, %s" % [id, v.lugar()])
		_certo(absf(v.lugar().x - heroi.x) > 0.6, "%s: do lado da pessoa, %s e %s" % [id, v.lugar(), heroi])
		_igual(_dentro_de_algo(vv, id), "", "%s: fora das paredes" % id)
		vv.encarar("", Vector2.INF)
	for id: String in ["quati", "lobo", "tatu"]:                    # pego no ar: conta de onde ele cai
		var v := vv.gente[id]
		var de := Vector2(0.5, 19.0)
		v.levar(de, 0.0)
		v.mandar([{faz = &"pular", p = de + Vector2(1.2, 0), giro = 0.0, alto = 0.0}])
		_batidas(3)
		_certo(v.lugar() != de and v.lugar() != de + Vector2(1.2, 0), "%s: esta no ar, em %s" % [id, v.lugar()])
		var heroi := de + Vector2(1.9, 0.1)
		vv.encarar(id, heroi)
		_batidas(50)
		_certo(v.lugar().distance_to(vv.sei[id].fim) < 0.1, "%s: a camera foi para %s e ele caiu em %s" % [id, vv.sei[id].fim, v.lugar()])
		_certo(v.lugar().distance_to(heroi) > 0.55, "%s: caiu em cima da pessoa" % id)
		vv.encarar("", Vector2.INF)
	for senta: bool in [true, false]:           # sentada, o tatu muda de lado; de pe, ela da licenca
		var onca := vv.gente["onca"]
		for id: String in TODOS:                # os outros longe
			if id not in ["onca", "tatu"]:
				vv.gente[id].levar(Vector2(-12, 20), 0.0)
		onca.levar(Vector2(0.0, 19.6), 0.0)
		onca.mandar([{faz = &"ficar", nome = &"sentar" if senta else &"parado"}])
		onca.sentado = senta
		var tatu := vv.gente["tatu"]
		tatu.levar(Vector2(0.0, 18.8), 0.0)
		vv.encarar("tatu", Vector2(1.0, 18.9))
		for k in 70:
			_batidas(1)
			_certo(tatu.lugar().distance_to(Vector2(1.0, 18.9)) > 0.4, "tatu: atravessou a pessoa, em %s" % tatu.lugar())
		var f := onca.lugar() - tatu.lugar()
		_certo(tatu.lugar().distance_to(vv.sei["tatu"].fim) < 0.15 and (absf(f.x) > 0.6 or f.y < 0.15), "a onca tampa o tatu: ela em %s, ele em %s" % [onca.lugar(), tatu.lugar()])
		_igual(onca.lugar().distance_to(Vector2(0.0, 19.6)) < 0.1, senta, "so quem esta de pe sai")
		vv.encarar("", Vector2.INF)
	_certo(vv.vista._fora.is_empty() or vv.vista._volta, "a vista ficou aberta")
	_fechar()


## Do jeito que a pessoa faz: anda ate ele, aperta o botao grande, le, da um presente e diz tchau.
func _na_mao_dela() -> bool:
	return jogo.heroi._corpo._vagas["Mao"].visible or jogo.heroi._corpo._solta != null and jogo.heroi._corpo._solta.visible


func teste_conversa_com_o_dedo() -> void:
	await _abrir()
	Fotos.povoar(jogo, ["tatu", "capivara"], 1, 20)
	var vv := _na_hora(0.35)
	var m: Mundo = jogo.mundo
	jogo._por_lugar(false)
	var gosta: String = m.ajustes.morador("tatu").ama[0]
	(load("res://testes/vila_estados.gd") as GDScript).dar(m, {gosta: 2})
	await _quadros(90)
	var v := vv.gente["tatu"]
	jogo.heroi.levar(v.lugar() + Vector2(0.2, 2.4))
	await _quadros(90)                          # a camera chega
	await _ir(v.lugar() + Vector2(0.2, 1.1))
	await _quadros(6)
	jogo._escolher(Mira.ENXADA)
	_certo(_na_mao_dela(), "chegou com a enxada na mao")
	await _dedo([jogo.hud._acao.get_global_rect().get_center()])
	var c: PainelConversa = jogo.telas[&"conversa"]
	_certo(c.visible and vv.sei["tatu"].conversa, "o botao grande abre a conversa, %s, ela em %s, ele em %s, %s" % [jogo.hud._acao_atual, jogo.heroi.lugar(), v.lugar(), v.fazendo()])
	if not c.visible:
		_fechar()
		return
	await _quadros(140)
	var cam: Camera3D = jogo.ambiente.camera
	var pe := cam.unproject_position(v.position)
	var cabeca := cam.unproject_position(v.topo())
	_certo(cabeca.y > 0.0 and pe.y < c._balao.get_global_rect().position.y + 12.0, "inteiro em cima do balao: da cabeca %s ao pe %s, balao em %s" % [cabeca, pe, c._balao.get_global_rect()])
	_certo(absf(v.giro) < 0.75, "olha para a camera, %.2f, %s em %s, ela em %s" % [v.giro, v.fila, v.lugar(), jogo.heroi.lugar()])
	var ate: Vector2 = v.lugar() - jogo.heroi.lugar()
	_certo(not _na_mao_dela() and absf(jogo.heroi._giro) <= 1.4 and signf(jogo.heroi._giro) == signf(ate.x), "ela guarda a enxada e vira para ele: giro %.2f, ele a %s" % [jogo.heroi._giro, ate])
	for i in 30:
		if not c.escrevendo() and not c._mais.visible and c.botoes.has(&"presentear"):
			break
		await _dedo([Vector2(500, 600)])
	await _quadros(50)
	await _apertar(c.botoes[&"presentear"])
	await _quadros(20)
	var b: VilaPresente = c.bandejas[&"presente"]
	await _apertar(b.casas[gosta])
	await _apertar(b.dar)
	var fez := {}
	for i in 420:
		await _quadros(1)
		if not fez.has(_gesto(v)):
			fez[_gesto(v)] = i
		if v.segurando():
			fez[&"segurou"] = true
	_certo(fez.has(&"presente") and fez.has(&"comemorar") and fez.has(&"segurou"), "pega o presente e comemora: %s" % fez)
	jogo._fechar_paineis()
	await _quadros(40)
	_certo(not vv.sei["tatu"].conversa and vv.vista._fora.is_empty() or vv.vista._volta, "voltou para a rotina")
	_certo(_na_mao_dela(), "e a enxada volta para a mao")
	_fechar()


## Subiu de nivel: o pulo mais alto de cada um cabe na tela, e o pe nao entra no balao da fala.
func teste_pulo_cabe_na_tela() -> void:
	var vv := await _vila(TODOS, 0.35, 22)
	jogo._por_lugar(false)
	var cam: Camera3D = jogo.ambiente.camera
	var c: PainelConversa = jogo.telas[&"conversa"]
	for id: String in TODOS:
		var v := vv.gente[id]
		if vv.sei[id].dentro:
			continue
		jogo.heroi.levar(vv.caminhos.perto_de(v.lugar() + v.frente() * 1.05, 0.24))
		await _quadros(4)
		jogo._mira = {acao = &"conversar", q = Grade.NADA, id = id}
		jogo._fazer(&"conversar")
		await _quadros(130)
		_certo(c.visible, "%s: abriu a conversa" % id)
		for i in 60:                            # ate ele chegar do lado da pessoa
			if VizinhoRoteiro._chegou(v):
				break
			await _quadros(5)
		await _quadros(10)
		vv._fato(&"subiu", {morador = id})
		vv.reagir(id, &"comemorar")
		var alto := INF
		var baixo := -INF
		for i in 150:
			await _quadros(1)
			alto = minf(alto, cam.unproject_position(v.topo()).y)
			baixo = maxf(baixo, cam.unproject_position(Vector3(v.lugar().x, 0, v.lugar().y)).y)
		_certo(alto > 0.0, "%s: a cabeca saiu da tela, %.0f, em %s, chao %.2f, sentado %s, camera %s, abriu %s, %s" % [id, alto, v.lugar(), v.chao, v.sentado, vv._quadro, vv._aberta, v.fila.map(func(x: Dictionary) -> StringName: return x.faz)])
		_certo(baixo < c._balao.get_global_rect().position.y + 12.0, "%s: o pe entrou no balao, %.0f" % [id, baixo])
		jogo._fechar_paineis()
		await _quadros(20)
	_fechar()


## Um aceno por encontro: chegou perto, acena; ficou ali, nao acena de novo; saiu e voltou, acena.
func teste_um_aceno_por_encontro() -> void:
	var vv := await _vila(["capivara"], 0.3, 22)
	var v := vv.gente["capivara"]
	Fotos.camera(jogo, v.lugar(), 40.0)
	vv.heroi = v.lugar() + Vector2(30, 0)
	_batidas(30)
	var acenos := [0]
	var acenando := [false]
	var contar := func(n: int, junto := false) -> void:
		for i in n:
			if junto:                           # ele segue a rotina, e a pessoa vai junto
				vv.heroi = v.lugar() + v.frente() * 1.8
			_batidas(1)
			var a := v.fazendo() == &"acenar" or v._cima == &"acenar"
			acenos[0] += int(a and not acenando[0])
			acenando[0] = a
	for volta in 2:
		contar.call(150, true)
		_igual(acenos[0], volta + 1, "acenos")
		vv.heroi = v.lugar() + Vector2(30, 0)
		contar.call(10)
	_fechar()


## Dezesseis na mesa, cada um no seu lugar, sem encostar.
func teste_dezesseis_na_mesa() -> void:
	var L := VizinhoRoteiro.MESA
	_igual(L.size(), 16, "lugares")
	for i in L.size():
		for j in i:
			_certo((L[i][0] as Vector2).distance_to(L[j][0]) > 0.8, "lugares %d e %d" % [i, j])
	var vv := await _vila(TODOS, 0.5, 22, false)
	Fotos._por_na_mesa(jogo.mundo)
	_certo(jogo.mundo.vila.porcoes_na_mesa() >= 16, "tem comida para todos: %d" % jogo.mundo.vila.porcoes_na_mesa())
	_na_hora(0.84)
	Fotos.camera(jogo, Vector2(0, 17), 40.0)
	var c := vv.roteiro.praca()
	var gestos := {}
	for n in 400:
		_batidas(1)
		for id in vv.gente:
			gestos[vv.gente[id]._cima] = true
	var sentados := 0
	for id in vv.gente:
		var v := vv.gente[id]
		sentados += int(v.sentado and v.lugar().distance_to(c) < 3.0)
		for outro in vv.gente:
			if outro > id:
				var d := v.lugar().distance_to(vv.gente[outro].lugar())
				_certo(d > v.raio() + vv.gente[outro].raio(), "%s encosta em %s: %.2f" % [id, outro, d])
	_igual(sentados, 16, "sentados na mesa")
	if sentados < 16:
		print("     mesa em ", c, " ", jogo.cenario.barreiras.filter(func(b: Dictionary) -> bool: return b.centro.distance_to(c) < 3.0))
		for i in 16:
			print("     lugar %d livre %s, custo %.1f, de %s" % [i, vv.caminhos.livre(c + L[i][0], 0.24), vv.caminhos.custo(c + L[i][0]), vv.roteiro._ocupa.get("mesa %d" % i, "-")])
	_certo(gestos.has(&"comer") and gestos.has(&"rir") and gestos.has(&"conversar"), "comem, riem e conversam: %s" % [gestos.keys()])
	_fechar()


## Na festa todos em volta da mesa, dancando e batendo palma no tempo da musica.
func teste_festa() -> void:
	for dia: int in [14, 42, 70, 98]:
		var vv := await _vila(TODOS, 0.5, dia, false)
		jogo.mundo.vila._abrir_festa()
		_certo(not jogo.mundo.vila.festa.is_empty(), "dia %d e de festa" % dia)
		_na_hora(0.5)
		Fotos.camera(jogo, Vector2(0, 17), 40.0)
		Som._musica[0].stop()                   # sem musica, conta pelas batidas: aqui elas correm mais que o relogio
		var gestos := {}
		for n in 300:
			_batidas(1)
			for id in vv.gente:
				gestos[vv.gente[id].fazendo()] = true
				gestos[vv.gente[id]._cima] = true
		for id in vv.gente:
			_certo(vv.gente[id].lugar().distance_to(vv.roteiro.praca()) < 5.0, "%s longe da festa: %s" % [id, vv.gente[id].lugar()])
			if vv.gente[id].fazendo() == &"dancar" and not vv.gente[id]._segura and not vv.gente[id].fila.is_empty() and int(vv.gente[id].fila[0].get("t", 0)) > 3:      # passada a troca de gesto
				var f: Callable = vv.gente[id].fila[0].fase
				var longe := absf(vv.gente[id]._k - f.call() * vv.gente[id]._c.n)
				_certo(minf(longe, vv.gente[id]._c.n - longe) <= 1.5, "%s danca fora do tempo" % id)
		_certo(gestos.has(&"dancar") and gestos.has(&"palma"), "dia %d: %s" % [dia, gestos.keys()])
		_certo(ResourceLoader.exists("res://arte/sons/musica_festa_%s.ogg" % jogo.mundo.vila.festa.id) or VizinhoRoteiro.ANDAR_DA_MUSICA.has("musica_festa_" + jogo.mundo.vila.festa.id), "andamento da musica de " + jogo.mundo.vila.festa.id)
		_fechar()


## Quem chega espera no portao com a malinha, acena, e quando a casa fica pronta corre ate ela.
func teste_portao() -> void:
	var vv := await _vila(["capivara", "tatu"], 0.3, 22)
	jogo.mundo.vila.esperando = "lobo"
	_na_hora(0.3)
	_certo(vv.gente.has("lobo"), "esta la")
	var v := vv.gente["lobo"]
	Fotos.camera(jogo, v.lugar(), 60.0)
	vv.heroi = v.lugar() + Vector2(0, -6)
	_certo(v.lugar().distance_to(vv.roteiro.portao()) < 0.5, "no portao: %s" % v.lugar())
	var acenou := false
	for n in 170:
		_batidas(1)
		acenou = acenou or v.fazendo() == &"acenar"
	_certo(acenou, "acena de longe")
	Fotos.por(jogo.mundo, "casa_lobo", Vector2(5, 14))
	jogo.mundo.vila.conferir()
	_certo(jogo.mundo.vila.chegou("lobo"), "mudou")
	_batidas(2)
	_certo(v.pressa or v.fazendo() == &"comemorar", "saiu correndo")
	var festejou := 0
	for n in 420:
		_batidas(1)
		if v.lugar().distance_to(vv.roteiro.porta("lobo")) < 2.0:
			festejou += int(v.fazendo() == &"comemorar")
	_certo(festejou > 10, "festejou na porta de casa: %d" % festejou)
	_certo(not v.pressa, "parou de correr")
	_fechar()


## A primeira chegada e com o jogo andando: vem de fora do portao, a pe, ate onde a pessoa a ve.
func teste_chega_andando() -> void:
	await _abrir()
	var vv: VilaViva = jogo.vila_viva
	var m: Mundo = jogo.mundo
	jogo.set_process(false)
	m.relogio.passos = 900
	jogo.heroi.levar(Vector2(-2, -2))
	vv.heroi = Vector2(-2, -2)
	jogo.ambiente.seguir(jogo.heroi.position, -1.0)
	_batidas(20)
	_certo(vv.gente.is_empty(), "ninguem ainda")
	m.vila.esperando = "capivara"
	var antes := Time.get_ticks_usec()
	m.vila.fato.emit(&"no_portao", {morador = "capivara"})
	print("     a primeira chegada nasce em %.1f ms" % ((Time.get_ticks_usec() - antes) / 1000.0))
	var de := vv.onde("capivara")
	_certo(de.is_finite() and de.y > 12.0, "a seta ja tem para onde apontar, do lado de fora: %s" % de)
	var v := vv.gente["capivara"]
	_certo(not jogo.ambiente.camera.is_position_in_frustum(v.position), "nasce onde ninguem ve")
	var p := vv.roteiro.portao()
	jogo.heroi.levar(Vector2(-1.5, 6.5))        # a pessoa vai esperar no portao
	vv.heroi = Vector2(-1.5, 6.5)
	jogo.ambiente.seguir(jogo.heroi.position, -1.0)
	var viu := {}
	var antes_em := de
	var levou := 0
	for n in 400:
		_batidas(1)
		var em := vv.onde("capivara")
		_certo(em.is_finite() and em.distance_to(antes_em) < 0.45, "sumiu ou pulou: de %s para %s" % [antes_em, em])
		_certo(em.y < 9.4 or absf(em.x) < 1.2 or em.y > 11.6, "passa por baixo do arco, e nao pelo poste: %s" % em)
		antes_em = em
		viu[_gesto(v)] = true
		_certo(_gesto(v) != &"acenar" or em.y < 8.8, "acenou escondida pelo arco, em %s" % em)
		if vv.sei["capivara"].balao == &"exclama":
			viu[&"exclama"] = true
		if v.andando() and em.y > 9.0:
			_certo(v.segurando(), "traz a malinha na mao")
		if em.distance_to(p) < 0.2 and levou == 0:
			levou = n
	print("     andou de fora ate a espera em %.1f s" % (levou / 12.0))
	_certo(levou > 0 and levou < 200, "chegou em %d batidas" % levou)
	_certo(viu.has(&"acenar") and viu.has(&"exclama") and viu.has(&"andar"), "anda, acena e chama: %s" % [viu.keys()])
	_certo(vv.roteiro._mala.distance_to(v.lugar()) < 0.8 and not v.segurando(), "a malinha ficou no chao, do lado: %s, ela em %s, na mao %s, %s" % [vv.roteiro._mala, v.lugar(), v.segurando(), v.fila])
	_fechar()


## Foi ate ela no caminho: ela para e conversa, com a malinha no chao, e depois segue para o portao.
func teste_conversa_no_caminho() -> void:
	await _abrir()
	var vv: VilaViva = jogo.vila_viva
	jogo.set_process(false)
	jogo.mundo.relogio.passos = 900
	jogo.mundo.vila.esperando = "capivara"
	jogo.mundo.vila.fato.emit(&"no_portao", {morador = "capivara"})
	jogo.heroi.levar(Vector2(-0.2, 9.2))
	vv.heroi = jogo.heroi.lugar()
	jogo.ambiente.seguir(jogo.heroi.position, -1.0)
	var v := vv.gente["capivara"]
	for n in 200:
		_batidas(1)
		if v.lugar().y < 10.3:
			break
	_certo(v.lugar().y < 10.4 and v.lugar().y > 9.0, "esta passando no portao: %s" % v.lugar())
	_igual(vv.perto(jogo.heroi.lugar(), (v.lugar() - jogo.heroi.lugar()).normalized()).get("id", ""), "capivara", "da para falar com ela ali mesmo")
	vv.encarar("capivara", jogo.heroi.lugar())
	_batidas(60)
	_certo(v.lugar().distance_to(vv.sei["capivara"].fim) < 0.15 and not v.andando(), "parou para conversar: %s" % v.lugar())
	_certo(vv.roteiro._mala.distance_to(v.lugar()) < 0.8 and not v.segurando(), "pos a malinha no chao")
	vv.encarar("", Vector2.INF)
	_batidas(160)
	_certo(v.lugar().distance_to(vv.roteiro.portao()) < 0.45, "seguiu para a espera: %s" % v.lugar())
	_certo(vv.roteiro._mala.distance_to(v.lugar()) < 0.8, "e levou a malinha: %s, na mao %s, %s" % [vv.roteiro._mala, v.segurando(), v.fila])
	_fechar()


## Canteiro, obra ou mais gente no lugar da espera: vai para o lado, dentro do portao e a vista.
func teste_espera_ocupada() -> void:
	var vv := await _vila(["capivara", "tatu"], 0.3, 22)
	var m: Mundo = jogo.mundo
	m.vila.esperando = "angola"
	_na_hora(0.3)
	var v := vv.gente["angola"]
	var p := vv.roteiro.portao()
	_certo(p.distance_to(VizinhoRoteiro.ESPERA) < 1.3 and v.lugar().distance_to(p) < 0.4, "espera em %s, esta em %s" % [p, v.lugar()])
	var q := Grade.quadrado(p)
	m.obras.por("lampiao", q, Vector2i.ONE)
	m.mudou_obra.emit(q)
	_batidas(200)
	var novo := vv.roteiro.portao()
	_certo(Grade.quadrado(novo) != q and vv.caminhos.livre(novo) and novo.y < 8.6 and novo.distance_to(p) < 2.5, "obra no lugar: foi para %s" % novo)
	_certo(v.lugar().distance_to(novo) < 0.45, "e esta la: %s" % v.lugar())
	m.obras.tirar(m.obras.todas("casa_capivara")[0].q)             # guardaram a casa da capivara
	m.mudou_obra.emit(Grade.NADA)
	_na_hora(0.3)
	var dela := vv.gente["capivara"].lugar()
	_certo(dela.distance_to(vv.roteiro.portao("capivara")) < 0.45 and dela.distance_to(v.lugar()) > 0.9 and dela.y < 8.7, "quem ficou sem casa espera ao lado: %s e %s" % [dela, v.lugar()])
	_fechar()


## Enfeite nao prende ninguem: com a casa toda cercada de flor, sai num pulinho, e nao numa fumacinha.
func teste_ninguem_fica_preso() -> void:
	var vv := await _vila(["capivara"], 0.35, 22)
	var m: Mundo = jogo.mundo
	var o := m.obras.em(m.vila.casa_de("capivara"))
	var canto := Grade.quadrado(Obras.meio(o)) - Vector2i(3, 3)
	for y in 7:
		for x in 7:
			var q := canto + Vector2i(x, y)
			if (x in [0, 6] or y in [0, 6]) and Grade.dentro(q) and m.obras.em(q).is_empty():
				m.obras.por("canteiro_rosa", q, Vector2i.ONE)
	vv.caminhos.sujar()
	var de := vv.roteiro._calcada("capivara", 0.0)
	var v := vv.gente["capivara"]
	v.assentar(&"parado")
	v.show()
	v.levar(de, 0.0)
	var faz := vv.roteiro._ir("capivara", vv.roteiro.praca()).map(func(a: Dictionary) -> StringName: return a.faz)
	_certo(&"pular" in faz and &"levar" not in faz, "sai pulando as flores: %s" % [faz])
	_fechar()


## Atras da propria casa: da a volta, e nao atravessa a parede.
func teste_sai_pelos_fundos() -> void:
	var vv := await _vila(TODOS, 0.35, 22)
	Fotos.camera(jogo, Vector2(0, 17), 60.0)
	for id: String in TODOS:
		var v := vv.gente[id]
		if not vv.roteiro.tem_casa(id) or int(jogo.mundo.obras.em(jogo.mundo.vila.casa_de(id)).giro) != 0:
			continue
		vv.sei[id].dentro = false
		vv.sei[id].janela = false
		v.assentar(&"parado")
		v.show()
		v.levar(vv.roteiro.da_casa(id, Vector2(-1.2, -1.45)), 0.0)
		v.mandar(vv.roteiro._ir(id, vv.roteiro._calcada(id, 0.0, 2.4)))
		vv.sei[id].parte_em = Compasso.n + 9999
	var atravessou := {}
	for n in 160:
		_batidas(1)
		for id in vv.gente:
			var l := vv.gente[id].lugar() - vv.roteiro.da_casa(id, Vector2.ZERO)
			if vv.sei[id].parte_em > Compasso.n + 5000 and absf(l.x) < 1.15 and absf(l.y) < 1.1:
				atravessou[id] = l
	_igual(atravessou, {}, "ninguem atravessa a propria casa")
	_fechar()


## A tarde do ataque alguem reforca a cerca; a noite estao todos dentro, espiando; de manha quem ajuda bate martelo ao lado da obra.
func teste_ataque() -> void:
	var vv := await _vila(TODOS, 0.5, 22, false)
	Fotos.situar(jogo.mundo, {ataque = "0"})
	_na_hora(0.72)
	Fotos.camera(jogo, Vector2.ZERO, 60.0)
	var quem := {}                              # quem bate -> onde estava batendo: depois ele segue para outra cerca
	for n in 200:
		_batidas(1)
		for id in vv.gente:
			if vv.gente[id]._cima == &"martelo":
				quem[id] = vv.gente[id].lugar()
	var batem := quem.keys()
	_igual(batem.size(), 2, "reforcam a cerca")
	for id: String in batem:
		var perto := INF
		for o: Dictionary in jogo.mundo.obras.todas("cerca"):
			perto = minf(perto, Obras.meio(o).distance_to(quem[id]))
		_certo(perto < 1.2, "%s longe da cerca: %.2f" % [id, perto])
	_na_hora(1.05)
	var espiaram := {}
	for n in 260:
		_batidas(1)
		for id in vv.gente:
			_certo(vv.sei[id].dentro and vv.onde(id) == Vector2.INF, id + " na rua")
			if vv.gente[id].visible:
				espiaram[id] = true
	_certo(espiaram.size() >= 10, "espiam pela janela: %s" % [espiaram.keys()])
	_igual(vv.perto(vv.roteiro.porta("tatu"), Vector2(0, -1)), {}, "ninguem para conversar")
	jogo.mundo.vila.ataque_em = -1
	jogo.mundo.vila.tarefas["tatu"] = jogo.mundo.obras.todas("cerca")[0].q
	jogo.mundo.relogio.dia += 1
	jogo.mundo.relogio.passos = 0
	vv.refazer()
	for n in 700:
		_batidas(1)
		if vv.gente["tatu"]._cima == &"martelo":
			break
	_igual(vv.gente["tatu"]._cima, &"martelo", "tatu bate martelo")
	_certo(vv.gente["tatu"].lugar().distance_to(Obras.meio(jogo.mundo.obras.todas("cerca")[0])) < 1.2, "ao lado da obra")
	vv.recolher(true)
	for id in vv.gente:
		_certo(vv.em_casa(id), id + " recolhido")
	jogo.mundo.relogio.passos = 1200
	vv.recolher(false)
	_certo(vv.gente.values().any(func(v: Vizinho) -> bool: return v.visible), "voltaram")
	_fechar()


## Sentado, o gesto vai ate o fim mesmo quando a hora de comer ou de descer do banco chega no meio dele.
func teste_gesto_sentado_nao_corta() -> void:
	var vv := await _vila(["sapo"], 0.35, 22)
	Fotos.camera(jogo, vv.gente.sapo.lugar(), 30.0)
	vv.sei.sapo.parte_em = Compasso.n + 9999
	var v := vv.gente["sapo"]
	var inteiro: int = v.clipe(v._molde, v.id, &"comemorar").n * 2
	for x: Array in [["comer", {faz = &"ficar", nome = &"sentar", cima = &"comer", poses = 40}], ["sentar", {faz = &"ficar", nome = &"sentar", poses = 40}], ["descer", {faz = &"pular", p = v.lugar(), giro = 0.0, alto = 0.0}]]:
		v.mandar([])
		v.assentar(&"sentar")
		v.mandar([{faz = &"ficar", nome = &"sentar", cima = &"palma", fase_cima = func() -> float: return 0.5, poses = 6}, x[1]] as Array[Dictionary])
		_batidas(5)
		v.gesto(&"comemorar", 2)
		var durou := 0
		for n in 80:
			_batidas(1)
			durou += int(v._cima == &"comemorar")
		_certo(absi(durou - inteiro) <= 2, "%s: a comemoracao durou %d poses, de %d" % [x[0], durou, inteiro])
	_fechar()


## A terra vizinha revive: quem esta por perto vira para ver e comemora.
func teste_terra_revive() -> void:
	var vv := await _vila(TODOS, 0.55, 22)
	Fotos.camera(jogo, Vector2(0, 17), 60.0)
	_batidas(200)
	var area := Rect2(-16, 24, 32, 8)
	jogo.cenario.comecou_festa.emit("teste", area)
	var esperados := vv._festejam.keys()
	_certo(esperados.size() >= 6, "quem esta perto vai ver: %s" % [esperados])
	var viram := {}
	for n in 70:
		_batidas(1)
		for id: String in esperados:
			if _gesto(vv.gente[id]) == &"comemorar":
				viram[id] = true
	_igual(viram.size(), esperados.size(), "todos comemoram, faltou %s" % [esperados.filter(func(id: String) -> bool: return not viram.has(id)).map(func(id: String) -> Array: return [id, vv.gente[id].fila, vv.sei[id].dentro, vv.sei[id].chave])])
	_certo(vv._festejam.is_empty(), "e acabou")
	_fechar()


## As sombras de todos saem num desenho so, no lugar de cada um, e so de quem esta a vista.
func teste_sombra_de_todos() -> void:
	var vv := await _vila(TODOS, 0.6, 22)
	Fotos.camera(jogo, Vector2(0, 17), 60.0)
	_batidas(30)
	_igual(vv._sombra._malha.get_surface_count(), 1, "uma malha")
	_certo(vv._sombra._quem.size() >= 9, "sombra de quem esta na rua: %d" % vv._sombra._quem.size())
	for v in vv._sombra._quem:
		_igual(v._corpo.cast_shadow, GeometryInstance3D.SHADOW_CASTING_SETTING_OFF, "%s: o corpo nao faz outra" % v.id)
		var caixa := AABB(v.silhueta()[0], Vector3.ZERO)
		for p in v.silhueta():
			caixa = caixa.expand(p)
		_certo(caixa.size.y > 0.6 and caixa.size.y < 2.6 and absf(caixa.get_center().x - v.lugar().x) < 0.6 and absf(caixa.get_center().z - v.lugar().y) < 0.7, "%s: a silhueta cai fora do corpo, %s" % [v.id, caixa])
	Fotos.camera(jogo, Vector2(-20, -8), 4.0)
	_batidas(8)
	_certo(not vv._sombra.visible or vv._sombra._quem.size() < 4, "longe da vista nao faz sombra")
	_fechar()


## Quem senta no balanco, na rede ou na cadeira vai junto com a peca, que quem mexe e a oficina.
func teste_balanco_leva_junto() -> void:
	var vv := await _vila(["quati", "sapo"], 0.55, 22)
	Fotos.camera(jogo, Vector2(0, 17), 60.0)
	var vistos := 0
	for a: Dictionary in vv.roteiro._assentos:
		if not a.tipo in ["balanco", "rede", "cadeira_balanco"]:
			continue
		var v := vv.gente["quati"]
		vv.sei["quati"].conversa = true         # ninguem pensa por ele
		vv.roteiro._ocupa.clear()
		vv.roteiro._ocupa[a.nome] = "quati"
		v.mandar([{faz = &"ficar", nome = &"sentar"}] as Array[Dictionary])
		v.assentar(&"sentar")
		v.levar(a.p, a.giro, a.alto)
		var o: Dictionary = jogo.mundo.obras.em(a.q)
		var mexe: Dictionary = Oficina._o_que_mexe(Acervo.peca_de(o.id))
		var longe := 0.0
		for n in 30:
			_batidas(1)
			var meio := Obras.meio(o)
			var parada := Transform3D(Basis(Vector3.UP, -int(o.giro) * PI / 2), Vector3(meio.x, 0, meio.y)) * Transform3D(Basis.IDENTITY, Vector3(mexe.ponto[0], mexe.ponto[1], mexe.ponto[2]))
			var agora := INF
			for c: Array in jogo.oficina._vivas.copias(mexe.peca):
				var t: Transform3D = c[0]
				if t.origin.distance_to(parada.origin) < 0.6:
					agora = minf(agora, (v.embalo * parada.origin).distance_to(t.origin) + ((v.embalo * parada).basis.y - t.basis.y).length())
			longe = maxf(longe, agora)
		_certo(longe < 0.03, "%s: a peca e quem senta se separam %.3f" % [a.tipo, longe])
		vistos += 1
	_igual(vistos, 3, "balanco, rede e cadeira")
	_fechar()


## Salvar no meio do caminho e abrir de novo: cada um aparece num lugar que vale.
func teste_salvar_no_meio() -> void:
	var vv := await _vila(TODOS, 0.69, 22)
	_batidas(100)
	jogo.mundo.relogio.passos = int(0.705 * jogo.mundo.relogio.duracao_dia)
	_batidas(60)
	_certo(vv.gente.values().any(func(v: Vizinho) -> bool: return v.andando()), "alguem no caminho")
	_certo(jogo.gravar(), "gravou")
	jogo.free()
	await _abrir(false)
	vv = jogo.vila_viva
	_igual(vv.gente.size(), TODOS.size(), "todos voltaram")
	for id in vv.gente:
		_igual(_dentro_de_algo(vv, id), "", id)
	_batidas(30)
	_fechar()


## Cinquenta vezes de novo, e nenhum no a mais.
func teste_refazer_nao_deixa_resto() -> void:
	var vv := await _vila(TODOS, 0.5, 22)
	_batidas(40)
	await _quadros(2)
	var antes := vv.find_children("*", "", true, false).size()
	for i in 50:
		_na_hora([0.05, 0.35, 0.6, 0.84, 1.1][i % 5])
		_batidas(3)
	_na_hora(0.5)
	_batidas(40)
	await _quadros(2)
	var depois := vv.find_children("*", "", true, false).size()
	_certo(depois <= antes + TODOS.size() + VizinhoRoteiro.MESA.size(), "nos: %d antes, %d depois" % [antes, depois])   # o que cada um segura e as pecas soltas sao feitos uma vez so
	for i in 50:
		_na_hora([0.05, 0.35, 0.6, 0.84, 1.1][i % 5])
		_batidas(3)
	_na_hora(0.5)
	_batidas(40)
	await _quadros(2)
	_igual(vv.find_children("*", "", true, false).size(), depois, "nos depois de outras cinquenta")
	_fechar()


## Quanto custa: a batida com todos a vista, e com todos longe da camera.
func teste_peso() -> void:
	for h: float in [0.35, 0.6, 0.76, 0.84]:
		var vv := await _vila(TODOS, h, 22)
		_batidas(200)
		for longe: bool in [false, true]:
			Fotos.camera(jogo, Vector2(0, 17) if not longe else Vector2(200, 200), 60.0)
			_batidas(4)
			var t := Time.get_ticks_usec()
			var pior := 0
			for i in 240:
				var a := Time.get_ticks_usec()
				_batidas(1)
				pior = maxi(pior, Time.get_ticks_usec() - a)
			var media := (Time.get_ticks_usec() - t) / 240.0
			print("     hora %.2f %s: %.2f ms por batida (pior %.1f), %.2f ms por quadro" % [h, "longe" if longe else "perto", media / 1000.0, pior / 1000.0, media / 5000.0])
			_certo(media / 5000.0 < 1.5, "pesado: %.2f ms por quadro" % (media / 5000.0))
		_fechar()
