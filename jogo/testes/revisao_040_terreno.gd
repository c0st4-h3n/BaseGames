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
