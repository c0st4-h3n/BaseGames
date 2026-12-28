extends "res://testes/base.gd"
## Tenta perder a partida de todo jeito.

var s := Salvamento.new()


func _texto(caminho: String) -> PackedByteArray:
	return FileAccess.get_file_as_bytes(caminho)


func _por(caminho: String, b: PackedByteArray) -> void:
	var f := FileAccess.open(caminho, FileAccess.WRITE)
	f.store_buffer(b)
	f.close()


func _limpo() -> void:
	s = Salvamento.new()
	s.apagar()


func teste_ida_e_volta() -> void:
	_limpo()
	_certo(s.ler().is_empty() and not s.existe(), "comeca sem nada")
	for i in 5:
		_certo(s.gravar({n = i, nome = "Abóbora × ção"}), "gravar %d" % i)
		_igual(int(Salvamento.new().ler().n), i, "le o ultimo")
	_certo(Salvamento.new().ler().nome == "Abóbora × ção", "acento")
	_certo(not FileAccess.file_exists(s.novo()), "nao deixa resto")


## Corta o arquivo em cada tamanho possivel: ou volta a partida certa, ou volta a reserva. Nunca lixo.
func teste_arquivo_cortado() -> void:
	_limpo()
	s.gravar({n = 1})
	s.gravar({n = 2})
	var inteiro := _texto(s.atual())
	for tam in inteiro.size():
		_por(s.atual(), inteiro.slice(0, tam))
		if int(Salvamento.new().ler().get("n", -1)) != 1:
			_certo(false, "cortado em %d bytes nao voltou para a reserva" % tam)
			return
	# um bit trocado em qualquer lugar
	for i in inteiro.size():
		var b := inteiro.duplicate()
		b[i] = b[i] ^ 4
		_por(s.atual(), b)
		if int(Salvamento.new().ler().get("n", -1)) != 1:
			_certo(false, "byte %d trocado passou" % i)
			return
	_certo(true, "")


## O processo morre em cada etapa da gravacao.
func teste_morte_no_meio() -> void:
	_limpo()
	s.gravar({n = 1})
	s.gravar({n = 2})
	s.gravar({n = 3})
	var tres := _texto(s.atual())
	var dois := _texto(s.reserva())
	# 1) morreu escrevendo o novo
	for tam: int in [0, 1, 32, 33, 40, tres.size() - 1]:
		_por(s.novo(), tres.slice(0, tam))
		_igual(int(Salvamento.new().ler().n), 3, "novo cortado em %d" % tam)
	# 2) o novo ficou inteiro, mas nada foi trocado de nome ainda
	var outro := Salvamento.new()
	outro.gravar({n = 4})
	var quatro := _texto(outro.atual())
	_por(s.atual(), tres); _por(s.reserva(), dois); _por(s.novo(), quatro)
	_igual(int(Salvamento.new().ler().n), 4, "novo inteiro e o mais recente")
	# 3) o atual virou reserva e o novo ainda nao virou atual
	DirAccess.rename_absolute(s.atual(), s.reserva())
	_igual(int(Salvamento.new().ler().n), 4, "sem atual")
	# e a proxima gravacao continua de onde parou
	var depois := Salvamento.new()
	depois.gravar({n = 5})
	_igual(int(Salvamento.new().ler().n), 5, "continua depois do susto")
	# atual estragado nunca pode ir parar em cima da reserva boa
	_por(s.atual(), PackedByteArray([1, 2, 3]))
	var bom := int(Salvamento.new().ler().n)
	var x := Salvamento.new()
	x.gravar({n = 6})
	_por(s.atual(), PackedByteArray())
	_igual(int(Salvamento.new().ler().n), bom, "a reserva boa sobreviveu")


## Sem lugar para escrever: diz que falhou e a partida antiga continua la.
func teste_sem_espaco() -> void:
	_limpo()
	s.gravar({n = 1})
	DirAccess.make_dir_absolute(s.novo())
	_certo(not s.gravar({n = 2}), "deveria dizer que nao gravou")
	DirAccess.remove_absolute(s.novo())
	_igual(int(Salvamento.new().ler().n), 1, "a antiga continua")
	_certo(s.gravar({n = 3}) and int(Salvamento.new().ler().n) == 3, "volta a gravar depois")


## Partida de uma versao mais nova: o jogo comeca outra, mas nao joga a antiga fora.
func teste_versao_mais_nova() -> void:
	_limpo()
	s.gravar({mundo = {versao = 99, canteiros = []}, n = 7})
	var antes := _texto(s.atual())
	s.separar("nao_lida")
	_certo(s.ler().is_empty(), "sai do caminho")
	_certo(_texto(Salvamento.pasta.path_join("fazenda_nao_lida.save")) == antes, "e continua guardada")


## A bateria acabou e os dois ultimos arquivos foram embora juntos: sobra a copia da noite.
func teste_copia_do_dia() -> void:
	_limpo()
	s.gravar({n = 1})
	s.guardar_dia(1)
	s.gravar({n = 2})
	s.guardar_dia(2)
	s.gravar({n = 3})
	s.gravar({n = 4})
	for c: String in [s.atual(), s.reserva()]:
		_por(c, PackedByteArray())
	_igual(int(Salvamento.new().ler().n), 2, "volta para a ultima noite")
	_por(s.copia_do_dia(2), PackedByteArray())
	_igual(int(Salvamento.new().ler().n), 1, "ou para a noite anterior")


func teste_tempo_de_gravar() -> void:
	_limpo()
	var m := Mundo.new(load("res://dados/ajustes.tres"), Grade.new())
	m.economia.terra = 36
	for i in 36:
		m.abrir(Vector2i(i % 8, i / 8))
	var t := Time.get_ticks_usec()
	for i in 50:
		s.gravar({mundo = m.para_dados()})
	var ms := (Time.get_ticks_usec() - t) / 50000.0
	print("       %.2f ms por gravacao, %d bytes" % [ms, _texto(s.atual()).size()])
	_certo(ms < 12.0, "gravar esta lento: %.1f ms" % ms)
