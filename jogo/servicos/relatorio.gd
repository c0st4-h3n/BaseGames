class_name Relatorio
extends RefCounted
## Anota no proprio aparelho o que importa para o teste. Nada sai daqui sozinho: a pessoa copia e cola se quiser.

const PRIMEIROS: Array[StringName] = [&"colheu", &"plantou", &"regou", &"vendeu", &"comprou", &"abriu", &"dormiu", &"comprou_terra",
	&"construiu", &"abasteceu", &"produziu", &"pesquisou", &"entregou", &"defendeu", &"viu_replay", &"reforcou", &"consertou"]

var segundos := 0.0                             ## jogando, somando todas as vezes que abriu
var aberturas := 0
var primeira := {}                              ## fato -> segundos de jogo na primeira vez
var vezes := {}
var ritmo := [0.0, 0]                           ## soma dos intervalos entre duas acoes seguidas na roca, e quantos
var folego: Folego                              ## calor, bateria e economia desta vez
var pior_ms := 0.0
var gravacoes := 0
var gravacoes_ruins := 0
var pior_gravacao := 0.0                        ## milissegundos
var noites: Array = []                          ## um por ataque: o estrago, se viu o replay e se mexeu na defesa no dia seguinte
var resposta := ""                              ## "Se tivesse mais dez dias, voce jogaria agora?"
var _fps := [0.0, 0, 0.0]                       ## durante o ataque ao vivo: tempo, quadros e o pior segundo
var _ultima_acao := -100.0
var _quadros := 0
var _lentos := 0


func ouvir(nome: StringName, dados := {}) -> void:
	if nome == &"defendeu":
		noites.append({dia = dados.dia, vieram = dados.vieram, cairam = dados.cairam, plantas = dados.plantas, maquinas = dados.maquinas, replay = false, defesa = false,
			fps = roundi(_fps[2])})
		_fps = [0.0, 0, 0.0]
	elif not noites.is_empty():
		if nome == &"viu_replay":
			noites[-1].replay = true
		elif nome in [&"construiu", &"moveu", &"comprou_peca"] and dados.get("peca", "") in ["besta", "cerca", "virote"]:
			noites[-1].defesa = true
	vezes[String(nome)] = int(vezes.get(String(nome), 0)) + 1
	if not primeira.has(String(nome)):
		primeira[String(nome)] = snappedf(segundos, 0.1)
	if nome in [&"colheu", &"plantou", &"regou", &"abriu"]:
		# parada longa e a pessoa pensando ou passeando, nao trabalhando
		if segundos - _ultima_acao < 4.0:
			ritmo[0] += segundos - _ultima_acao
			ritmo[1] += 1
		_ultima_acao = segundos


## Quadros por segundo no ataque ao vivo: guarda o pior segundo.
func no_ataque(delta: float) -> void:
	_fps[0] += delta
	_fps[1] += 1
	if _fps[0] >= 1.0:
		var f: float = _fps[1] / _fps[0]
		_fps[2] = f if _fps[2] == 0.0 else minf(_fps[2], f)
		_fps[0] = 0.0
		_fps[1] = 0


func quadro(ms: float) -> void:
	_quadros += 1
	if ms > Medidor.LENTO:
		_lentos += 1
	pior_ms = maxf(pior_ms, ms)


func gravou(deu: bool, ms: float) -> void:
	gravacoes += 1
	if not deu:
		gravacoes_ruins += 1
	pior_gravacao = maxf(pior_gravacao, ms)


func para_dados() -> Dictionary:
	return {segundos = segundos, aberturas = aberturas, primeira = primeira, vezes = vezes, ritmo = ritmo, noites = noites, resposta = resposta}


func de_dados(d: Dictionary) -> void:
	segundos = d.segundos if d.get("segundos") is float else 0.0
	aberturas = Mundo.numero(d.get("aberturas"))
	if d.get("primeira") is Dictionary and d.get("vezes") is Dictionary:
		primeira = d.primeira
		vezes = d.vezes
	if d.get("noites") is Array:
		noites = (d.noites as Array).filter(func(x: Variant) -> bool: return x is Dictionary and x.has_all(["dia", "vieram", "cairam", "plantas", "maquinas", "replay", "defesa", "fps"]))
	resposta = str(d.get("resposta", ""))
	var r: Variant = d.get("ritmo")
	if r is Array and r.size() == 2 and r[0] is float and r[1] is float:
		ritmo = [r[0], int(r[1])]


func texto(mundo: Mundo) -> String:
	var l: Array[String] = [
		"FAZENDA DE MASSINHA %s" % ProjectSettings.get_setting("application/config/version"),
		"Aparelho: %s | %s | %s" % [OS.get_model_name(), OS.get_version_alias(), RenderingServer.get_video_adapter_name()],
		"Dia %d | %d moedas | %d canteiros | jogou %s, abriu %d vezes" % [mundo.relogio.dia, mundo.economia.moedas, mundo.cultivos.canteiros.size(), tempo(segundos), aberturas],
	]
	var p: Array[String] = []
	for f in PRIMEIROS:
		p.append("%s %s" % [f, tempo(primeira[String(f)]) if primeira.has(String(f)) else "ainda não"])
	l.append("Primeira vez que: " + ", ".join(p))
	var v: Array[String] = []
	for f in PRIMEIROS:
		v.append("%s %d" % [f, vezes.get(String(f), 0)])
	l.append("Quantas vezes: " + ", ".join(v))
	for n: Dictionary in noites:
		l.append("Noite %d: %d de %d caíram, perdeu %s e %s, %s o replay, %s na defesa%s" % [n.dia, n.cairam, n.vieram,
			PainelManha._quantas(n.plantas, "planta", "plantas"), PainelManha._quantas(n.maquinas, "máquina", "máquinas"),
			"viu" if n.replay else "não viu", "mexeu" if n.defesa else "não mexeu", ", pior segundo com %d quadros" % n.fps if n.fps > 0 else ", dormindo"])
	if resposta != "":
		l.append("Mais dez dias, jogaria agora? " + resposta)
	if ritmo[1] > 0:
		l.append("Ritmo na roça: %.2f s por ação" % (ritmo[0] / ritmo[1]))
	l.append("Quadros lentos nesta vez: %.2f%% | pior %.0f ms" % [100.0 * _lentos / maxi(1, _quadros), pior_ms])
	if folego != null:
		l.append(folego.texto())
	l.append("Gravou %d vezes, %d falhas, a mais demorada %.0f ms" % [gravacoes, gravacoes_ruins, pior_gravacao])
	return "\n".join(l)


static func tempo(s: float) -> String:
	return "%d min %02d s" % [int(s) / 60, int(s) % 60] if s >= 60 else "%d s" % int(s)
