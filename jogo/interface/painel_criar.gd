class_name PainelCriar
extends Painel
## Montar o personagem, na primeira vez, e o guarda-roupa, depois.


func montar(de: Mundo) -> void:
	super(de)
	provisoria("Personagem")
