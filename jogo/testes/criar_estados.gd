extends RefCounted
## As cenas da tela de criar o personagem, do guarda-roupa e da costura, para as fotos (`foto.gd criar=...`) e os testes.

## Seis pessoas bem diferentes. Todo cabelo e toda roupa em todo corpo
const GENTE: Array[Dictionary] = [
	{corpo = 0, pele = 6, olhos = 0, marca = 0, cabelo = 3, cor_cabelo = 0, cabeca = "coroa_flor", tronco = "vestido", pernas = "jardineira", pes = "galocha", extra = "", cores = {"vestido": 3, "galocha": 0}, nome = "Pipoca"},
	{corpo = 3, pele = 0, olhos = 1, marca = 1, cabelo = 6, cor_cabelo = 5, cabeca = "", tronco = "sueter", pernas = "saia", pes = "botina", extra = "oculos", cores = {"sueter": 9}, nome = "Cris"},
	{corpo = 1, pele = 4, olhos = 0, marca = 2, cabelo = 1, cor_cabelo = 0, cabeca = "chapeu_palha", tronco = "camiseta", pernas = "jardineira", pes = "botina", extra = "", cores = {}, nome = "Duda"},
	{corpo = 2, pele = 7, olhos = 2, marca = 3, cabelo = 4, cor_cabelo = 6, cabeca = "", tronco = "camisa_xadrez", pernas = "bermuda", pes = "botina", extra = "cachecol", cores = {"camisa_xadrez": 2}, nome = "Ariel"},
	{corpo = 0, pele = 2, olhos = 3, marca = 0, cabelo = 5, cor_cabelo = 7, cabeca = "tiara_onca", tronco = "camiseta_listrada", pernas = "bermuda", pes = "galocha", extra = "", cores = {"bermuda": 4}, nome = "Nico"},
	{corpo = 3, pele = 5, olhos = 0, marca = 3, cabelo = 0, cor_cabelo = 1, cabeca = "chapeu_cangaceiro", tronco = "capa_chuva", pernas = "bermuda", pes = "", extra = "oculos", cores = {}, nome = "Bê"}]


static func virar(a: Aparencia, quem: int) -> void:
	var g := GENTE[quem]
	for campo: String in Aparencia.CAMPOS:
		a.set(campo, g[campo])
	for p in Aparencia.PARTES:
		if g[p] != "":
			a.armario[g[p]] = true
		a.veste[p] = g[p]
	a.cores.clear()
	a.cores.assign(g.cores)
	a.nome = g.nome
	a.mudou.emit()


## criar=<cena>: corpo, rosto, cabelo, roupa-<vaga>, nome, nome-teclado · gente-<0..5> · guarda-<vaga>, guarda-prova, guarda-pinta, guarda-pobre · loja-<vaga>, loja-prova, loja-tranca, loja-pobre · fim
static func cena(jogo: Node, nome: String) -> void:
	var m: Mundo = jogo.mundo
	var a := m.aparencia
	var p := nome.split("-")
	var q := p[1] if p.size() > 1 else ""
	var t := jogo.get_tree()
	var tela: PainelCriar = jogo.telas[&"criar"]
	var primeira := p[0] in ["corpo", "rosto", "cabelo", "roupa", "nome", "fim"]
	if not primeira:
		(load("res://testes/vila_estados.gd") as GDScript).cheia(m, 1 if q == "tranca" else 3)
		m.economia.moedas = 40 if q == "pobre" else 1240
		m.economia.mochila["tinta"] = 0 if q == "pobre" else 7
		virar(a, int(q) if p[0] == "gente" else 2)
		a.ganhar("gorro")
		a.ganhar("camiseta_listrada")
	a.feito = not primeira
	if p[0] == "loja":
		jogo._pediu(&"tela", {qual = &"criar", primeira = false})
	else:
		jogo._abrir_tela(&"criar", {primeira = primeira})
	for i in 50:
		await t.process_frame
	match p[0]:
		"corpo", "rosto", "cabelo", "nome":
			tela.ver(StringName(p[0]))
			if q == "teclado":
				a.mudar("nome", "Pipoca")
				tela.teclado = func() -> int: return 400
				(tela._campos.nome as LineEdit).grab_focus()
		"gente":
			tela.ver([&"corpo", &"cabelo", &"nome", &"rosto", &"roupa", &"corpo"][int(q)])
		"fim": tela.ver(&"nome")
	if q in ["cabeca", "tronco", "pernas", "pes", "extra"]:
		tela.vaga = q
		tela.ver(&"roupa")
	match q:
		"prova":
			tela.vaga = "tronco"
			tela.ver(&"roupa")
			tela._provar({roupa = "capa_chuva"})
		"tranca":
			tela.vaga = "cabeca"
			tela.ver(&"roupa")
			tela._provar({roupa = "chapeu_cangaceiro"})
		"pobre":
			tela.vaga = "tronco"
			tela.ver(&"roupa")
			tela._provar({roupa = "vestido"})
		"pinta":
			tela.vaga = "tronco"
			tela.ver(&"roupa")
			tela._pintar(4)


static func recorte(jogo: Node, lado: int) -> void:
	(load("res://testes/vila_estados.gd") as GDScript).recorte(jogo, lado)
