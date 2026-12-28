class_name Salvamento
extends RefCounted
## Guarda e le a partida sem nunca ficar sem nenhum arquivo bom.
## 1) escreve num arquivo novo e le de volta para conferir; 2) o atual vira reserva; 3) o novo vira o atual.
## Se o aparelho desligar em qualquer ponto, sobra ao menos um inteiro, e `ler` pega o mais recente deles.

static var pasta := "user://"                 ## os testes trocam para nao mexer na partida de verdade
var _numero := 0                                ## cresce a cada gravacao: diz qual e a mais nova


func atual() -> String: return pasta.path_join("fazenda.save")
func reserva() -> String: return pasta.path_join("fazenda_reserva.save")
func novo() -> String: return pasta.path_join("fazenda_nova.save")


func gravar(dados: Dictionary) -> bool:
	if _numero == 0:
		ler()                                   # descobre em que numero parou
	var texto := JSON.stringify({numero = _numero + 1, dados = dados})
	var f := FileAccess.open(novo(), FileAccess.WRITE)
	if f == null:
		return false
	# a primeira linha e a soma de conferencia do resto
	var escreveu := f.store_string(texto.md5_text() + "\n" + texto)
	f.close()
	if not escreveu or _abrir(novo()).is_empty():
		return false
	if not _abrir(atual()).is_empty():
		DirAccess.rename_absolute(atual(), reserva())
	if DirAccess.rename_absolute(novo(), atual()) != OK:
		return false
	_numero += 1
	return true


## A partida mais recente que estiver inteira, ou vazio se nao houver nenhuma.
func ler() -> Dictionary:
	var melhor := {}
	for caminho: String in [atual(), novo(), reserva()]:
		var x := _abrir(caminho)
		if not x.is_empty() and (melhor.is_empty() or x.numero > melhor.numero):
			melhor = x
	if melhor.is_empty():
		return {}
	_numero = maxi(_numero, int(melhor.numero))
	return melhor.dados


func existe() -> bool:
	return FileAccess.file_exists(atual()) or FileAccess.file_exists(reserva()) or FileAccess.file_exists(novo())


## Uma partida que esta versao nao sabe ler (veio de uma versao mais nova, por exemplo) sai do caminho sem ser apagada.
func separar() -> void:
	for caminho: String in [atual(), novo(), reserva()]:
		if FileAccess.file_exists(caminho):
			DirAccess.rename_absolute(caminho, caminho.trim_suffix(".save") + "_nao_lida.save")


func apagar() -> void:
	for caminho: String in [atual(), novo(), reserva()]:
		if FileAccess.file_exists(caminho):
			DirAccess.remove_absolute(caminho)
	_numero = 0


func _abrir(caminho: String) -> Dictionary:
	if not FileAccess.file_exists(caminho):
		return {}
	var bruto := FileAccess.get_file_as_bytes(caminho)
	# arquivo cortado ou trocado pode nem ser texto valido: confere a soma antes de interpretar
	if bruto.size() < 34 or bruto[32] != 10:
		return {}
	var texto := bruto.slice(33).get_string_from_utf8()
	if texto.md5_text() != bruto.slice(0, 32).get_string_from_ascii():
		return {}
	var x: Variant = JSON.parse_string(texto)
	if not x is Dictionary or not x.get("dados") is Dictionary or not x.has("numero"):
		return {}
	return x
