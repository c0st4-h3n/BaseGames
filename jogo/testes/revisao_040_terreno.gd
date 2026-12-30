extends "res://testes/jogo_base.gd"
## O que a revisao da 0.4 achou no terreno e na mira, um teste para cada conserto.

const E := preload("res://testes/vila_estados.gd")


## Quem estava onde nasce o lago do leste sai para um lugar de onde se anda. A taboa fecha um cantinho na beirada dele.
func teste_o_lago_nao_prende() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	m.com_ataques = false
	m.terras.vivas["leste"] = true
	jogo.cenario.viver(["leste"])
	await _quadros(2)
	jogo._por_lugar(false)
	for onde: Vector2 in [Vector2(20.75, 8.75), Vector2(21.0, 8.75), Vector2(21.0, 9.0), Vector2(20.75, 8.5), Vector2(21.5, 7.75), Vector2(20.5, 8.75)]:
		jogo.heroi._lugar = onde                # estava aqui, na terra em obra, quando ela reviveu
		jogo.heroi.position = Vector3(onde.x, 0, onde.y)
		jogo._festejou("leste")
		var ficou: Vector2 = jogo.heroi.lugar()
		_certo(await _ir(Vector2(18.0, 10.6), 0.3, 240) or await _ir(Vector2(18.0, 7.5), 0.3, 240), "de %s foi para %s e não sai de %s" % [onde, ficou, jogo.heroi.lugar()])
	_fechar()


## O parente que esta nas costas nao rouba o botao do que a pessoa esta olhando. De frente para ele, o botao e dele.
func teste_o_parente_nas_costas() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	preload("res://testes/fazenda_estados.gd").familia(m, "galinha", 3)
	jogo.vila_viva.refazer()
	jogo._escolher(Mira.MACHADO)
	var arbusto := Grade.NADA
	for k in m.objetos.em("fazenda"):
		var o := m.objetos.lista[k]
		if o.peca == "Arbusto" and m.objetos.perto(o.onde, 2.2).size() == 1 and not jogo.cenario.dentro(o.onde + Vector2(0, 1.1), 0.35) and not jogo.cenario.dentro(o.onde + Vector2(0, 2.0), 0.35):
			arbusto = k
			break
	_certo(arbusto != Grade.NADA and not jogo.vila_viva.filhos.is_empty(), "um arbusto sozinho e um parente")
	var onde: Vector2 = m.objetos.lista[arbusto].onde
	var id: String = jogo.vila_viva.filhos.keys()[0]
	jogo.vila_viva.set_process(false)
	jogo.vila_viva.sei[id].dentro = false
	jogo.vila_viva.sei[id].longe = false
	jogo.vila_viva.filhos[id].show()
	jogo.vila_viva.filhos[id].levar(onde + Vector2(0, 2.0))
	jogo.heroi.levar(onde + Vector2(0, 1.1))
	jogo.heroi._giro = PI
	jogo._mirar()
	_igual([jogo._mira.acao, jogo._mira.get("chave")], [Mira.CORTAR, arbusto], "ele está atrás: o botão é do arbusto. Pessoa em %s, parente em %s" % [jogo.heroi.lugar(), jogo.vila_viva.filhos[id].lugar()])
	jogo.heroi._giro = 0.0
	jogo._mirar()
	_igual([jogo._mira.acao, jogo._mira.get("parente", -1) >= 0], [&"conversar", true], "virada para ele: conversa")
	_fechar()


## Derrubou a árvore, entrou em casa e dormiu: de manha ela ja caiu. La fora tudo para enquanto a pessoa esta dentro.
func teste_a_queda_nao_fica_para_amanha() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	m.com_ataques = false
	E.morar(m, ["joao"], 5)
	var k: Vector2i = m.objetos.em("fazenda").filter(func(x: Vector2i) -> bool: return m.objetos.lista[x].peca == "Arvore")[0]
	jogo.heroi.levar(m.objetos.lista[k].onde + Vector2(0, 1.3))
	await _quadros(40)
	while m.objetos.de_pe(k):
		jogo._golpear(k)
	_certo(jogo.golpe.caindo(), "a árvore está caindo")
	jogo.por_dentro.entrar(jogo.heroi)
	await _quadros(90)
	_certo(jogo.por_dentro.aberto and jogo.golpe.caindo(), "a pessoa entrou, e lá fora parou")
	var dia: int = m.relogio.dia
	jogo._dormir(true)
	for i in 1200:
		await _quadros(1)
		if m.relogio.dia > dia and not jogo._dormindo:
			break
	_igual(m.relogio.dia, dia + 1, "dormiu")
	_certo(not jogo.golpe.caindo() and jogo.golpe.tocos() == 0, "de manhã não sobra árvore no ar nem toco")
	_fechar()


## O Joao tira a ultima arvore bem quando a pessoa passa pela porta: a festa espera ela sair. Comecando no meio do passo, os dois travavam.
func teste_a_festa_espera_quem_passa_pela_porta() -> void:
	for quando: int in [0, 6, 14, 24, 34, 50]:
		await _abrir()
		var m: Mundo = jogo.mundo
		m.com_ataques = false
		E.morar(m, ["joao"], 0)
		E.dar(m, {"madeira": 200, "pedra": 200, "tijolo": 50}, 90000)
		_certo(m.chamar("sul"), "o João começou o sul")
		while m.objetos.contagem("sul")[0] > 1:
			var j := m.objetos.proximo("sul")
			m.objetos.tirar(j)
			jogo.golpe.sumir(j)
		jogo.heroi.levar(jogo._lugar_porta)
		await _quadros(4)
		jogo.por_dentro.entrar(jogo.heroi)
		await _quadros(quando)
		m._joao_derrubou(m.objetos.proximo("sul"))
		_certo(m.terras.vivas.has("sul"), "a terra reviveu")
		await _quadros(400)
		if jogo.por_dentro.aberto:
			_certo(not jogo.cenario.festejando(), "%d quadros depois de abrir a porta: dentro de casa a festa espera" % quando)
			var antes: Vector2 = jogo.heroi.lugar()
			_empurrar(Vector2.UP)
			await _quadros(30)
			_empurrar(Vector2.ZERO)
			_certo(jogo.heroi.lugar().distance_to(antes) > 0.3, "%d quadros: a pessoa anda pela casa" % quando)
			jogo.por_dentro.sair()
		for i in 900:
			await _quadros(1)
			if jogo.cenario.vivas.has("sul") and not jogo.cenario.festejando() and not jogo.por_dentro.aberto:
				break
		_certo(jogo.cenario.vivas.has("sul") and not jogo.cenario.festejando() and not jogo.por_dentro.aberto, "%d quadros: e na saída a festa acontece" % quando)
		_fechar()
		await _quadros(3)


## De manha, na porta, a terra que o Joao acabou de noite revive. O botao de voltar do celular, duas vezes no meio da festa, trazia de volta
## os botoes, e o "Entrar" travava a pessoa dentro de casa.
func teste_o_voltar_no_meio_da_festa() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	m.com_ataques = false
	E.morar(m, ["joao"], 0)
	E.dar(m, {"madeira": 200, "pedra": 200, "tijolo": 50}, 90000)
	_certo(m.chamar("sul"), "o João começou o sul")
	while m.objetos.contagem("sul")[0] > 1:
		var j := m.objetos.proximo("sul")
		m.objetos.tirar(j)
		jogo.golpe.sumir(j)
	jogo.heroi.levar(jogo._lugar_porta)
	await _quadros(4)
	m._joao_derrubou(m.objetos.proximo("sul"))
	for i in 200:
		await _quadros(1)
		if jogo.cenario.festejando():
			break
	_certo(jogo.cenario.festejando(), "a festa começou")
	for i in 2:
		jogo.notification(NOTIFICATION_WM_GO_BACK_REQUEST)
		await _quadros(3)
	_certo(jogo.cenario.festejando() and not jogo._com_painel(), "abriu a pausa e fechou, e a festa continua")
	_certo(not jogo.hud._segunda.is_visible_in_tree(), "os botões não voltam antes da hora")
	jogo._agir_segunda()
	await _quadros(120)
	_certo(not jogo.por_dentro.aberto and not jogo.por_dentro.passando(), "e ninguém entra em casa no meio")
	for i in 900:
		await _quadros(1)
		if not jogo.cenario.festejando():
			break
	await _quadros(3)
	_certo(not jogo.cenario.festejando() and jogo.hud._acao.is_visible_in_tree(), "a festa acaba e os botões voltam")
	_fechar()


## A terra revive no dia do ataque: eles passam a entrar pela beirada nova, e as pegadas mudam para la na mesma hora.
func teste_as_pegadas_vao_para_a_beirada_nova() -> void:
	for pressa: bool in [false, true]:          # vendo a festa, ou abrindo o Construir antes dela
		await _abrir()
		var m: Mundo = jogo.mundo
		m.com_ataques = true
		var lado := -1
		for d in range(4, 200):
			var o := Ataque.do_dia(m.semente, d)
			if not o.is_empty() and (o.lados as Array).size() == 1 and Terras.VIZINHA[o.lados[0]] == "sul":
				m.relogio.dia = d
				lado = o.lados[0]
				break
		_certo(lado >= 0, "um dia em que eles vêm só do sul")
		jogo._avisar_ataque()
		_igual(m.sinal().get("quando"), "hoje", "é hoje")
		var antes := _onde_pisaram()
		_certo(antes != Vector2.ZERO, "tem pegada na beirada")
		m.terras.vivas["sul"] = true
		m.fato.emit(&"reviveu", {terra = "sul"})
		if pressa:
			jogo._sem_festa()
		for i in 900:
			await _quadros(1)
			if jogo.cenario.vivas.has("sul") and not jogo.cenario.festejando():
				break
		var agora := _onde_pisaram()
		var vao := Rect2(Mapa.vao(lado, m.terras)).get_center() - Vector2(Grade.FAZENDA) * 0.5
		_certo(agora.distance_to(vao) < antes.distance_to(vao) - 5.0, "as pegadas estavam em %s, eles entram por %s, e agora elas estão em %s" % [antes, vao, agora])
		_fechar()
		await _quadros(3)


func _onde_pisaram() -> Vector2:
	var c: Array = jogo.sinais._pegadas.copias("Pegada")
	var soma := Vector2.ZERO
	for x: Array in c:
		soma += Vector2(x[0].origin.x, x[0].origin.z)
	return soma / maxf(c.size(), 1.0)
