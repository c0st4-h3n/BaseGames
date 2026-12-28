class_name Prova
extends RefCounted
## A medicao automatica: passa por varias situacoes e escreve um relatorio. Nada sai do aparelho sozinho.

const AQUECER := 2.0                            ## segundos ignorados depois de trocar de situacao
const MEDIR := 8.0
## Segurar 30: media de 30 (com folga de arredondamento) e o 1% pior sem perder nenhuma troca de tela.
## Um quadro certinho de 30 leva 33 ms; perder uma troca leva 42 ms ou mais, em tela de 60, 90 ou 120 Hz. O corte fica no meio.
const META := 29.5
const META_PIOR := 27.0

## Partem todas de "tudo ligado, de noite, 18 Ressecados" e mudam uma coisa por vez.
const PIOR := {&"noite": true, &"inimigos": 18, &"desfoque": true, &"sombra": true, &"brilho": true, &"suavizar": 1,
	&"nitidez": 1.0, &"mato": true, &"mexida": 1.0, &"poses": 12.0, &"passos": false}
const CASOS := [
	["Fazenda calma, de dia", {&"noite": false, &"inimigos": 0, &"brilho": false}],
	["Pior ataque, tudo ligado", {}],
	["  sem desfoque", {&"desfoque": false}],
	["  sem brilho", {&"brilho": false}],
	["  sem sombras", {&"sombra": false}],
	["  3D a 80%", {&"nitidez": 0.8}],
	["  80 Ressecados", {&"inimigos": 80}],
	["Leve: sem desfoque e brilho, 3D a 80%", {&"desfoque": false, &"brilho": false, &"nitidez": 0.8}],
]

var resultados: Array[Dictionary] = []


static func situacao(i: int) -> Dictionary:
	var s := PIOR.duplicate()
	s.merge(CASOS[i][1], true)
	return s


func passou() -> bool:
	return resultados.size() > 1 and _segura(resultados[1])


static func _segura(r: Dictionary) -> bool:
	return r.fps >= META and r.fps_1 >= META_PIOR


func veredito() -> String:
	var r := resultados[1]
	if _segura(r):
		return "Passou! O pior ataque segura 30 ou mais."
	if r.fps >= META:
		return "Quase: a média passa de 30, mas tem engasgo."
	var leve := resultados[7]
	if _segura(leve):
		return "No máximo não dá, mas no leve roda bem."
	return "Pesado para este celular."


func tabela() -> String:
	var linhas: Array[String] = []
	for i in resultados.size():
		var r := resultados[i]
		linhas.append("%s:  %d  (mínimo %d)" % [(CASOS[i][0] as String).replace("  ", "– "), roundi(r.fps), roundi(r.fps_1)])
	return "\n".join(linhas)


func relatorio(tela: Vector2i, hz: float) -> String:
	var l: Array[String] = [
		"PROVA DA MASSINHA %s" % ProjectSettings.get_setting("application/config/version"),
		"Aparelho: %s | Android %s" % [OS.get_model_name(), OS.get_version()],
		"Chip: %s | GPU: %s (%s)" % [OS.get_processor_name(), RenderingServer.get_video_adapter_name(), RenderingServer.get_video_adapter_api_version()],
		"Renderizador: %s | Tela: %dx%d a %d Hz | Memória: %d MB" % [RenderingServer.get_current_rendering_method(), tela.x, tela.y, roundi(hz), OS.get_memory_info().physical / 1048576],
		"situação | média | 1% pior | pior quadro ms | GPU ms",
	]
	for i in resultados.size():
		var r := resultados[i]
		l.append("%s | %.1f | %.1f | %.1f | %.1f" % [(CASOS[i][0] as String).strip_edges(), r.fps, r.fps_1, r.pior, r.gpu])
	l.append(veredito())
	return "\n".join(l)
