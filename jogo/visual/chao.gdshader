// O chao vivo: a mesma massinha, com a cor da grama vinda de fora. Trocar a estacao e trocar um numero, sem refazer malha.
// A cor do vertice e so claro e escuro: manchas da grama e a sombra de contato pintada.
shader_type spatial;
render_mode diffuse_lambert_wrap, specular_schlick_ggx, cull_back;

uniform vec3 grama : source_color = vec3(0.549, 0.769, 0.396);
uniform sampler2D relevo : hint_normal, filter_linear_mipmap, repeat_enable;
uniform float forca_relevo : hint_range(0.0, 2.0) = 0.8;

void fragment() {
	ALBEDO = COLOR.rgb * grama;
	NORMAL_MAP = texture(relevo, UV).rgb;
	NORMAL_MAP_DEPTH = forca_relevo;
	ROUGHNESS = 0.62;
	SPECULAR = 0.35;
}
