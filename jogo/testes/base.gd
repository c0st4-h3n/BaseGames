extends Node
## Base dos testes: toda funcao que comeca com teste_ roda sozinha.

var falhas := 0
var feitos := 0


func _certo(v: bool, aviso: String) -> void:
	feitos += 1
	if not v:
		falhas += 1
		printerr("   falhou: ", aviso)


func _igual(tenho: Variant, quero: Variant, aviso: String) -> void:
	_certo(tenho == quero, "%s: esperava %s, veio %s" % [aviso, quero, tenho])
