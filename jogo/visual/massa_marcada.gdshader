// A mesma massinha, para a pessoa, os baloes e a seta. Onde ela aparece fica a marca 1 (stencil), e a silhueta
// (silhueta.gdshader) nunca pinta em cima. So escreve, entao continua na passada das coisas opacas.
shader_type spatial;
render_mode diffuse_lambert_wrap, specular_schlick_ggx, cull_back;
stencil_mode write, compare_always, 1;

#include "res://visual/massa.gdshaderinc"
