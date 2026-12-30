extends Node
## Testes sem tela. Uso: godot --headless --fixed-fps 60 --path jogo res://testes/rodar.tscn [-- so=salvar]
## O que demora fica fora da lista e so roda quando pedido, uma parte por vez: so=jornada_longa:estacao

const ARQUIVOS := ["regras", "fabrica", "partida", "ataque", "combate", "salvar", "jogo", "telas", "dez_dias", "revisao", "folego", "da_prova", "textos", "pecas_da_roca", "vila", "casa_e_roupa", "falas", "ajuda", "sons", "mapa", "pecas_da_criacao", "pecas_de_enfeite", "estacoes", "criacao", "terras", "terreno", "empreitada", "familias", "parentes", "fazenda_antiga", "guia", "caos", "equilibrio", "noite", "telas_vila", "telas_fazenda", "telas_obras", "moradores", "boneco", "criar", "por_dentro", "lugar", "vizinhos", "jornada", "revisao_v1", "revisao_v1_jogo", "revisao_040", "revisao_040_telas", "revisao_040_terreno", "silhueta", "amostra", "partida_antiga"]


## Um erro de script interrompe o teste no meio sem nenhuma conferencia falhar. Aqui ele vira falha.
class Ouvido extends Logger:
	var erros: PackedStringArray = []
	var _um := Mutex.new()                      # quem avisa pode ser outra linha de execucao

	func _log_error(_funcao: String, arquivo: String, linha: int, codigo: String, motivo: String, _avisar: bool, tipo: int, _de_onde: Array[ScriptBacktrace]) -> void:
		if tipo == ERROR_TYPE_SCRIPT:
			_um.lock()
			erros.append("%s:%d %s" % [arquivo.get_file(), linha, motivo if motivo != "" else codigo])
			_um.unlock()


func _ready() -> void:
	var ouvido := Ouvido.new()
	OS.add_logger(ouvido)
	var so := ""
	var tamanho := Vector2i(1600, 720)
	for x in OS.get_cmdline_user_args():
		if x.begins_with("so="):
			so = x.trim_prefix("so=")
		if x.begins_with("tamanho="):               # tamanho=1600x1200: como num tablet
			tamanho = Vector2i(int(x.get_slice("=", 1).get_slice("x", 0)), int(x.get_slice("x", 1)))
	if DisplayServer.get_name() == "headless":
		get_window().size = tamanho                 # sem tela, a janela nasce quadrada. Com tela, vale o --resolution
	# nunca encostar na partida de quem esta desenvolvendo
	Salvamento.pasta = "user://teste%s/" % so.replace(":", "_")     # cada parte na sua pasta, para rodar juntas
	DirAccess.make_dir_recursive_absolute(Salvamento.pasta)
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
			var ja := ouvido.erros.size()
			await t.call(m.name)
			for e in ouvido.erros.slice(ja):
				t.falhas += 1
				print("   falhou: erro de script em ", e)
			print("%s  %-10s %-34s %5d ms" % ["ok   " if t.falhas == antes else "FALHA", arquivo, (m.name as String).trim_prefix("teste_"), Time.get_ticks_msec() - hora])
		falhas += t.falhas
		feitos += t.feitos
		t.queue_free()
	OS.remove_logger(ouvido)
	if feitos == 0 and falhas == 0:             # nome errado, ou a parte nao conferiu nada: verde aqui seria mentira
		falhas = 1
		print("   falhou: nada foi conferido em \"%s\"" % (so + (":" + parte if parte != "" else "")))
	print("%d conferencias, %d falhas" % [feitos, falhas])
	get_tree().quit(1 if falhas > 0 else 0)
