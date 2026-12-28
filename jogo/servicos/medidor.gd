class_name Medidor
extends RefCounted
## Junta o tempo de cada quadro e resume: media, quadros lentos, pior engasgo e tempo da GPU.

## Um quadro certinho de 30 leva 33 ms. Perder uma troca de tela leva 42 ms ou mais, em tela de 60, 90 ou 120 Hz. O corte fica no meio.
const LENTO := 37.0

var quadros := PackedFloat32Array()             ## milissegundos
var gpu := PackedFloat32Array()


func anotar(ms: float, ms_gpu := 0.0) -> void:
	quadros.append(ms)
	if ms_gpu > 0.0:
		gpu.append(ms_gpu)


func resumo() -> Dictionary:
	if quadros.is_empty():
		return {fps = 0.0, lentos = 0.0, pior = 0.0, gpu = 0.0, quadros = 0}
	var soma := 0.0
	var pior := 0.0
	var lentos := 0
	for q in quadros:
		soma += q
		pior = maxf(pior, q)
		if q > LENTO:
			lentos += 1
	var g := 0.0
	for q in gpu:
		g += q
	return {
		fps = 1000.0 * quadros.size() / soma,
		lentos = 100.0 * lentos / quadros.size(),   # por cento
		pior = pior,
		gpu = g / gpu.size() if not gpu.is_empty() else 0.0,
		quadros = quadros.size(),
	}
