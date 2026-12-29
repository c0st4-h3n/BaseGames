// A pessoa atras de uma casa: so onde alguma coisa esta na frente (depth_test_inverted) e nunca onde o proprio corpo aparece (marca 1).
// Quem pinta deixa a marca 1: braco na frente do tronco nao escurece duas vezes, e a beirada so sobra para fora.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_test_inverted, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
stencil_mode read, write, compare_not_equal, 1;

global uniform float pose;
global uniform float massa_mexida;
uniform vec4 cor : source_color = vec4(1.0, 0.95, 0.84, 0.6);
uniform float grossura = 0.0;                   // metros que a beirada passa para fora do corpo
instance uniform float vivo : hint_range(0.0, 1.0) = 0.0; // a primeira, como em massa.gdshaderinc: as duas dividem o mesmo lugar

#include "res://visual/massa_remexida.gdshaderinc"

const float FOLGA = 0.35;                       // metros. O que esta mais perto que isto nao tampa: capim no pe, o chao na sola

void vertex() {
	vec3 v = VERTEX + remexida(VERTEX, pose) * vivo * massa_mexida;
	vec3 p = (MODELVIEW_MATRIX * vec4(v, 1.0)).xyz;
	// perto do chao engorda menos: a sola e fininha, e a quina dela abria uma fresta entre o recheio e a beirada
	p += normalize((MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz) * grossura * mix(0.55, 1.0, smoothstep(0.04, 0.2, VERTEX.y));
	p *= 1.0 - FOLGA / length(p);               // vem pela linha do olho: na tela nao sai do lugar
	VERTEX = p;
	POSITION = PROJECTION_MATRIX * vec4(p, 1.0);
}

void fragment() {
	ALBEDO = cor.rgb;
	ALPHA = cor.a;
}
