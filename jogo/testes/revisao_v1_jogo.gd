extends "res://testes/jogo_base.gd"
## O que a revisao da V1 quebrou, agora no jogo aberto. Cada teste e um defeito que ja existiu.

const AMIGOS := preload("res://testes/amigos.gd")


func _dormir_e_ouvir() -> String:
	jogo._dormir(true)
	while jogo._dormindo:
		await get_tree().process_frame
	return jogo._resumo[0]


## Quem ficou sem nada ganha a semente da estacao, e o recado diz qual e.
func teste_a_semente_na_porta() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	m.com_ataques = false
	AMIGOS.sozinho(m)
	for q in m.cultivos.canteiros.keys():
		m.cultivos.canteiros[q].cultivo = ""
	for estacao in 4:
		m.relogio.dia = 1 + estacao * Calendario.ESTACAO
		m.economia.moedas = 0
		for id in m.economia.sementes:
			m.economia.sementes[id] = 0
		var frase := await _dormir_e_ouvir()
		var veio := m.economia.sementes.keys().filter(func(id: String) -> bool: return m.economia.sementes[id] > 0)
		_igual(veio.size(), 1, "veio uma semente")
		_certo(("sementes de %s na" % m.ajustes.cultivo(veio[0]).nome.to_lower()) in frase, "veio %s, e a frase diz: %s" % [veio, frase])
	_fechar()


## O Quati vende da mochila e o Lobo traz semente enquanto a pessoa dorme: de manha ela fica sabendo.
func teste_o_que_os_vizinhos_fizeram_de_madrugada() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	m.com_ataques = false
	AMIGOS.sozinho(m)
	for id: String in ["capivara", "tatu", "quati", "lobo"]:
		AMIGOS.ensinar(m, id, 2)
	m.economia.pecas.mesa = 1
	m.economia.pecas.banca = 1
	var viz := Vizinhanca.new(m)
	viz._por("mesa")
	viz._por("banca")
	m.economia.mochila.ovo = 30
	m.vila.mesa = {"repolho": 6} as Dictionary[String, int]
	m.relogio.dia = 7                           # domingo: o Lobo volta na segunda
	var moedas := m.economia.moedas
	var frase := await _dormir_e_ouvir()
	var foram: int = 30 - m.economia.mochila.ovo
	_certo(foram > 0, "o Quati vendeu")
	_certo("O Nico vendeu %d ovos por %d moedas." % [foram, m.economia.moedas - moedas] in frase, "a frase: " + frase)
	_certo("O Rudá trouxe" in frase and "sementes de" in frase, "a frase: " + frase)
	_certo("regou" not in frase and "cerca" not in frase, "ninguem disso mora aqui: " + frase)
	AMIGOS.ensinar(m, "tamandua", 1)
	AMIGOS.ensinar(m, "onca", 1)
	m.com_ataques = true
	m.relogio.dia = Ataque.dia_do(m.semente, 6) - 3
	for q in m.cultivos.canteiros.keys().slice(0, 2):
		m.cultivos.canteiros[q].cultivo = "repolho"
		m.cultivos.canteiros[q].idade = 0
	var cercas: int = m.economia.pecas.cerca
	frase = await _dormir_e_ouvir()
	_certo("O Tião já regou 2 canteiros." in frase, "a frase: " + frase)
	_certo("A Iara viu poeira" in frase and "e deixou 6 cercas. Eles chegam depois de amanhã" in frase and m.economia.pecas.cerca == cercas + 6, "a frase: " + frase)
	_certo(jogo.hud._recado.get_global_rect().position.y > 330.0, "o recado cabe em cima da barra: %s" % jogo.hud._recado.get_global_rect())
	_igual(jogo.hud._em_folhas(frase).size(), 2, "o que os vizinhos fizeram vem numa segunda folha")
	var folhas: String = " ".join(jogo.hud._em_folhas(frase))
	_igual(folhas.replace("\n", " "), frase.replace("\n", " "), "e nada se perde na divisao")
	_fechar()
