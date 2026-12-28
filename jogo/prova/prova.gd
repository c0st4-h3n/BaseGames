class_name Prova
extends RefCounted
## A medicao automatica: passa por varias situacoes e escreve um relatorio. Nada sai do aparelho sozinho.

const AQUECER := 3.0                            ## segundos ignorados depois de trocar de situacao
const GUARDADO := "user://ultimo_relatorio.txt"

## Segurar 30: media de 30 (com folga de arredondamento), no maximo 1% de quadros lentos e nenhum engasgo que se note de longe.
const META := 29.5
const META_LENTOS := 1.0
const META_PIOR := 100.0

## Partem todas de "tudo ligado, de noite, 18 Ressecados" e mudam uma coisa por vez.
const PIOR := {&"noite": true, &"inimigos": 18, &"desfoque": true, &"sombra": true, &"brilho": true, &"suavizar": 1,
	&"nitidez": 1.0, &"mato": true, &"mexida": 1.0, &"poses": 12.0, &"passos": false}
const CASOS := [                                ## nome, o que muda, segundos medindo
	["Fazenda calma, de dia", {&"noite": false, &"inimigos": 0, &"brilho": false}, 6.0],
	["Pior ataque, tudo ligado", {}, 20.0],
	["Sem desfoque", {&"desfoque": false}, 6.0],
	["Sem brilho", {&"brilho": false}, 6.0],
	["Sem sombras", {&"sombra": false}, 6.0],
	["3D a 80% do normal", {&"nitidez": 0.8}, 6.0],
	["80 Ressecados", {&"inimigos": 80}, 6.0],
	["Modo leve (sem desfoque e brilho, 3D a 80% do normal)", {&"desfoque": false, &"brilho": false, &"nitidez": 0.8}, 6.0],
	["Pior ataque de novo, já quente", {}, 12.0],
]
const FRIO := 1
const LEVE := 7
const QUENTE := 8

static var pressa := 1.0                        ## os testes automaticos encurtam a prova

var resultados: Array[Dictionary] = []
var renderizador := RenderingServer.get_current_rendering_method()


static func situacao(i: int) -> Dictionary:
	var s := PIOR.duplicate()
	s.merge(CASOS[i][1], true)
	return s


static func duracao() -> float:
	var s := 0.0
	for c: Array in CASOS:
		s += AQUECER + c[2]
	return s


static func segura(r: Dictionary) -> bool:
	return r.fps >= META and r.lentos <= META_LENTOS and r.pior <= META_PIOR


func passou() -> bool:
	return renderizador == "mobile" and resultados.size() == CASOS.size() and segura(resultados[FRIO]) and segura(resultados[QUENTE])


func veredito() -> String:
	if renderizador != "mobile":
		return "Este celular não abriu o modo gráfico do jogo (Vulkan)."
	var r := resultados[FRIO]
	if passou():
		return "Passou! O pior ataque segura 30 ou mais."
	if segura(r):
		return "Segura no começo, mas cai quando o celular esquenta."
	if r.fps >= META:
		return "Quase: a média passa de 30, mas tem engasgo."
	if segura(resultados[LEVE]):
		return "Com tudo ligado não dá, mas no modo leve roda bem."
	return "Pesado para este celular."


func tabela() -> Array[PackedStringArray]:
	var linhas: Array[PackedStringArray] = [["", "quadros/s", "lentos", "pior", "GPU"]]
	for i in resultados.size():
		var r := resultados[i]
		linhas.append(PackedStringArray([CASOS[i][0], "%d" % roundi(r.fps), _pt("%.1f%%" % r.lentos), "%d ms" % roundi(r.pior), _pt("%.1f ms" % r.gpu) if r.gpu > 0.0 else "–"]))
	return linhas


func relatorio(tela: Vector2i) -> String:
	var l: Array[String] = [
		"PROVA DA MASSINHA %s" % ProjectSettings.get_setting("application/config/version"),
		"Aparelho: %s | %s | build %s" % [OS.get_model_name(), OS.get_version_alias(), OS.get_version()],
		"Chip: %s | GPU: %s (%s)" % [OS.get_processor_name(), RenderingServer.get_video_adapter_name(), RenderingServer.get_video_adapter_api_version()],
		"Renderizador: %s | Tela: %dx%d | Memória: %s" % [renderizador, tela.x, tela.y, memoria()],
		"situação | quadros/s | % lentos | pior ms | GPU ms | tela Hz",
	]
	l.append("Limite de %d quadros | 3D normal em %d%% da tela" % [Folego.CHEIO, roundi(100.0 * Folego.nitidez(0, tela.y))])
	for i in resultados.size():
		var r := resultados[i]
		l.append("%s | %.1f | %.2f | %.1f | %.1f | %d" % [CASOS[i][0], r.fps, r.lentos, r.pior, r.gpu, r.get("hz", 0)])
	l.append(veredito())
	return "\n".join(l)


## No Android a Godot pode responder -1 aqui, entao a segunda tentativa le direto do sistema.
static func memoria() -> String:
	var mb: int = OS.get_memory_info().physical / 1048576
	if mb <= 0:
		mb = memoria_do_sistema()
	return "%d MB" % mb if mb > 0 else "não informada"


static func memoria_do_sistema() -> int:
	var f := FileAccess.open("/proc/meminfo", FileAccess.READ)
	if f == null:
		return 0
	# primeira linha: "MemTotal:   11543210 kB"
	return f.get_line().to_int() / 1024


static func _pt(numero: String) -> String:
	return numero.replace(".", ",")
