// A previa ao construir: a peca de verdade, com a cor escolhida, piscando de leve. Vermelha quando nao cabe.
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;

uniform vec4 tom : source_color = vec4(1.0);       // a cor da parte que se pinta (UV2.x = 1)
uniform vec4 ruim : source_color = vec4(0.91, 0.38, 0.29, 1.0);
uniform float cabe = 1.0;

void vertex() {
	COLOR.rgb *= mix(vec3(1.0), tom.rgb, UV2.x);
}

void fragment() {
	float luz = 0.6 + 0.42 * clamp(dot(NORMAL, normalize(vec3(0.3, 0.7, 0.6))), 0.0, 1.0);
	float pisca = 0.5 + 0.5 * sin(TIME * 5.0);
	vec3 bom = mix(COLOR.rgb, vec3(1.0, 0.98, 0.9), 0.05 + 0.13 * pisca);
	ALBEDO = mix(mix(COLOR.rgb, ruim.rgb, 0.62), bom, cabe) * luz;
}
