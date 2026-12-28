class_name Medidor
extends RefCounted
## Junta o tempo de cada quadro e resume: media, o 1% mais lento e o pior engasgo.

var quadros := PackedFloat32Array()             ## milissegundos
var gpu := PackedFloat32Array()


func anotar(ms: float, ms_gpu := 0.0) -> void:
	quadros.append(ms)
	if ms_gpu > 0.0:
		gpu.append(ms_gpu)


func resumo() -> Dictionary:
	if quadros.is_empty():
		return {fps = 0.0, fps_1 = 0.0, pior = 0.0, gpu = 0.0, quadros = 0}
	var ordem := quadros.duplicate()
	ordem.sort()
	var soma := 0.0
	for q in quadros:
		soma += q
	# media do 1% de quadros mais lentos (pelo menos um)
	var k := maxi(1, roundi(ordem.size() * 0.01))
	var lentos := 0.0
	for i in k:
		lentos += ordem[ordem.size() - 1 - i]
	var g := 0.0
	for q in gpu:
		g += q
	return {
		fps = 1000.0 * quadros.size() / soma,
		fps_1 = 1000.0 * k / lentos,
		pior = ordem[-1],
		gpu = g / gpu.size() if not gpu.is_empty() else 0.0,
		quadros = quadros.size(),
	}
