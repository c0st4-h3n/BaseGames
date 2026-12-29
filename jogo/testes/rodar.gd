extends Node
## Testes sem tela. Uso: godot --headless --fixed-fps 60 --path jogo res://testes/rodar.tscn [-- so=salvar]
## O que demora fica fora da lista e so roda quando pedido, uma parte por vez: so=jornada_longa:estacao

const ARQUIVOS := ["regras", "fabrica", "partida", "ataque", "combate", "salvar", "jogo", "telas", "dez_dias", "revisao", "folego", "da_prova", "textos", "pecas_da_roca", "vila", "casa_e_roupa", "falas", "ajuda", "sons", "mapa", "pecas_da_criacao", "pecas_de_enfeite", "estacoes", "criacao", "terras", "guia", "caos", "equilibrio", "noite", "telas_vila", "telas_fazenda", "moradores", "boneco", "jornada"]

var _escuta := Escuta.new()


func _ready() -> void:
	get_window().size = Vector2i(1600, 720)         # sem tela, a janela nasce quadrada
	var so := ""
	for x in OS.get_cmdline_user_args():
		if x.begins_with("so="):
			so = x.trim_prefix("so=")
	# nunca encostar na partida de quem esta desenvolvendo
	Salvamento.pasta = "user://teste%s/" % so.replace(":", "_")     # cada parte na sua pasta, para rodar juntas
	DirAccess.make_dir_recursive_absolute(Salvamento.pasta)
	OS.add_logger(_escuta)
	var falhas := 0
	var feitos := 0
	var parte := so.get_slice(":", 1) if ":" in so else ""
	so = so.get_slice(":", 0)
	for arquivo: String in ARQUIVOS + ([so] if so != "" and so not in ARQUIVOS else []):
		if so != "" and so != arquivo:
			continue
		var roteiro := load("res://testes/%s.gd" % arquivo) as GDScript
		if roteiro == null or not roteiro.can_instantiate():        # nao compila: falha ja, sem esperar o tempo acabar
			falhas += 1
			continue
		var t: Node = roteiro.new()
		add_child(t)
		for m in t.get_script().get_script_method_list():
			if not (m.name as String).begins_with("teste_") or (parte != "" and m.name != "teste_" + parte):
				continue
			var antes: int = t.falhas
			var hora := Time.get_ticks_msec()
			_escuta.erros = 0
			await t.call(m.name)
			if _escuta.erros > 0:                   # erro de script para o teste no meio, e o resto dele nunca conferiu nada
				t.falhas += 1
				printerr("   falhou: %d erro%s de script no meio do teste" % [_escuta.erros, "s" if _escuta.erros > 1 else ""])
			print("%s  %-10s %-34s %5d ms" % ["ok   " if t.falhas == antes else "FALHA", arquivo, (m.name as String).trim_prefix("teste_"), Time.get_ticks_msec() - hora])
		falhas += t.falhas
		feitos += t.feitos
		t.queue_free()
	OS.remove_logger(_escuta)
	print("%d conferencias, %d falhas" % [feitos, falhas])
	get_tree().quit(1 if falhas > 0 or feitos == 0 else 0)


class Escuta extends Logger:
	var erros := 0

	func _log_error(_funcao: String, _arquivo: String, _linha: int, _codigo: String, _razao: String, _editor: bool, tipo: int, _rastro: Array[ScriptBacktrace]) -> void:
		if tipo == ERROR_TYPE_SCRIPT:
			erros += 1
