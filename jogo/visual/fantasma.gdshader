// A previa do que vai ser construido: a peca meio transparente, verde quando cabe e vermelha quando nao.
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_always, shadows_disabled;

uniform vec4 tinta : source_color = vec4(0.36, 0.67, 0.38, 0.6);

void fragment() {
	float luz = 0.62 + 0.38 * clamp(dot(NORMAL, normalize(vec3(0.3, 0.7, 0.6))), 0.0, 1.0);
	ALBEDO = mix(COLOR.rgb, tinta.rgb, 0.55) * luz;
	ALPHA = tinta.a;
}
