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
