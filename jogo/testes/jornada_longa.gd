extends "res://testes/robo_dedo.gd"
## As jornadas compridas, uma parte por vez e em paralelo: rodar.tscn -- so=jornada_longa:cadeia


## So as dicas, ate a fazenda trabalhar sozinha (a volta de esteiras fechada), com outra semente de fazenda.
func teste_dica_ate_a_esteira() -> void:
	for semente: int in [5, 77]:
		await _comecar(semente)
		_ouvir_marcos()
		await _viver_pela_dica(func() -> bool: return marcos.has("entregou"), 20)
		_tabela(["vendeu repolho", "construiu moinho", "abasteceu moinho", "pegou moinho", "pesquisou forno", "construiu forno", "pesquisou esteira", "construiu esteira", "entregou broa", "entregou fuba", "vendeu fuba", "vendeu broa"])
		_certo(marcos.keys().any(func(k: String) -> bool: return k.begins_with("entregou")), "seguindo as dicas a volta de esteiras fecha ate o dia 20")
		await _conferir_guardado("depois das esteiras")
		await _terminar()
