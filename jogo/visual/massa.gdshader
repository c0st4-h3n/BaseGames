// A massinha. Um material so para o jogo inteiro: a cor vem do vertice e o relevo de uma textura repetida.
shader_type spatial;
render_mode diffuse_lambert_wrap, specular_schlick_ggx, cull_back;

#include "res://visual/massa.gdshaderinc"
