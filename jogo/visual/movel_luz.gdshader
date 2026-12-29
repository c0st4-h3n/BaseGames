// A luz que entra pela janela e deita no chao: quatro vidros tortos, com a beirada macia.
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never;

uniform vec4 cor : source_color = vec4(1.0, 0.85, 0.55, 0.4);
uniform float torto = 0.0;                      // para onde o sol empurra a luz

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	p.x -= torto * (p.y + 1.0) * 0.5;
	vec2 vidro = abs(abs(p / vec2(0.72, 0.86)) - 0.5) * 2.0;
	float m = 0.10 + 0.14 * UV.y;
	float dentro = smoothstep(0.92, 0.92 - m, vidro.x) * smoothstep(0.92, 0.92 - m, vidro.y);
	ALBEDO = cor.rgb;
	ALPHA = dentro * cor.a * (1.0 - 0.45 * UV.y);
}
