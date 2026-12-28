class_name Folego
extends RefCounted
## Cuida do calor e da bateria: desenha menos quando ninguem nota e alivia quando o Android avisa que o celular esquentou.

const CHEIO := 60                               ## quadros por segundo enquanto alguma coisa esta acontecendo
const CALMO := 30                               ## parado, ninguem ve a diferenca: a massinha muda de pose 12 vezes por segundo
const SOSSEGO := 3.0                            ## segundos sem ninguem mexer
const OLHAR := 10.0                             ## o Android pede para nao perguntar a temperatura mais que isso
const MARCA := "user://perguntando_calor"
const ESFRIAR := 60.0                           ## so volta ao normal depois de um minuto frio, para nao ficar mudando

## Graus que o Android usa: 0 frio, 1 leve, 2 moderado, 3 em diante o proprio aparelho corta velocidade.
const MORNO := 1
const QUENTE := 2

## Linhas do 3D em cada nivel de grafico. Tela com mais pontos que isso so gastaria: as letras e botoes seguem na nitidez cheia.
const LINHAS: Array[float] = [950.0, 800.0, 640.0]
const ESCALAS: Array[float] = [1.0, 0.8, 0.62]  ## em tela pequena, o quanto cada nivel baixa

signal mudou                                    ## esquentou ou esfriou: refazer a nitidez

var calor := 0                                  ## o que esta valendo agora
var primeiro := -1                              ## -1: o aparelho nao conta
var maior := -1
var bateria := [-1, -1]                         ## por cento: quando abriu e agora
var na_tomada := false
var _energia: Variant = null
var _pilha: Variant = null
var _quieto := 0.0
var _frio := 0.0
var _espera := 0.0
var _tempo := [0.0, 0.0]                        ## total e em 30 quadros


## So existe no Android. O caminho e o da documentacao da Godot (AndroidRuntime + getSystemService), sem plugin e sem permissao.
func ligar() -> void:
	# a marca so sobra se o app caiu aqui dentro da outra vez. Nesse aparelho, melhor jogar sem saber a temperatura
	if not Engine.has_singleton("AndroidRuntime") or FileAccess.file_exists(MARCA):
		return
	var marca := FileAccess.open(MARCA, FileAccess.WRITE)
	if marca == null:
		return
	marca.close()
	var contexto: Variant = Engine.get_singleton("AndroidRuntime").getApplicationContext()
	if contexto != null:
		usar(contexto.getSystemService("power"), contexto.getSystemService("batterymanager"))
	DirAccess.remove_absolute(MARCA)


func usar(energia: Variant, pilha: Variant) -> void:
	# getCurrentThermalStatus so existe do Android 10 em diante
	_energia = energia if energia != null and energia.has_java_method("getCurrentThermalStatus") else null
	_pilha = pilha if pilha != null and pilha.has_java_method("getIntProperty") and pilha.has_java_method("isCharging") else null
	_olhar()


func passar(delta: float, mexendo: bool) -> void:
	_quieto = 0.0 if mexendo else _quieto + delta
	var teto := CALMO if calor >= QUENTE or _quieto > SOSSEGO else CHEIO
	if Engine.max_fps != teto:
		Engine.max_fps = teto
	_tempo[0] += delta
	if teto == CALMO:
		_tempo[1] += delta
	_espera += delta
	if _espera >= OLHAR:
		_olhar()


func _olhar() -> void:
	var passou := _espera
	_espera = 0.0
	if _pilha != null:
		var carga: Variant = _pilha.getIntProperty(4)      # BATTERY_PROPERTY_CAPACITY
		if carga is int and carga >= 0 and carga <= 100:
			bateria[1] = carga
			if bateria[0] < 0:
				bateria[0] = carga
		na_tomada = na_tomada or _pilha.isCharging() == true
	if _energia == null:
		return
	var grau: Variant = _energia.getCurrentThermalStatus()
	if not grau is int or grau < 0:
		return
	if primeiro < 0:
		primeiro = grau
	maior = maxi(maior, grau)
	_frio = _frio + passou if grau < calor else 0.0
	if grau > calor or _frio >= ESFRIAR:
		_frio = 0.0
		calor = grau
		mudou.emit()


## Quanto do tamanho da tela o 3D usa. Morno ou mais, desce um nivel, mas o desfoque e as sombras ficam.
func escala(nivel: int, altura: float) -> float:
	return nitidez(mini(nivel + 1, LINHAS.size() - 1) if calor >= MORNO else nivel, altura)


static func nitidez(nivel: int, altura: float) -> float:
	return minf(ESCALAS[nivel], LINHAS[nivel] / maxf(altura, 1.0))


func texto() -> String:
	var l: Array[String] = ["Calor: o aparelho não conta" if primeiro < 0 else "Calor: abriu em %d, chegou a %d (0 frio, 1 morno, 2 quente)" % [primeiro, maior]]
	if bateria[0] >= 0:
		l.append("bateria de %d%% para %d%%%s" % [bateria[0], bateria[1], ", na tomada" if na_tomada else ""])
	l.append("%s aberto, %d%% do tempo economizando" % [Relatorio.tempo(_tempo[0]), roundi(100.0 * _tempo[1] / maxf(_tempo[0], 0.001))])
	return " | ".join(l)
