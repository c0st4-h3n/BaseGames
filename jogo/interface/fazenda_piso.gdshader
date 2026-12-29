// O quadrado embaixo da peca escolhida: verde, vermelho ou mel, de canto redondo.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;

uniform vec4 cor : source_color = vec4(0.36, 0.67, 0.38, 1.0);
uniform vec2 lado = vec2(1.0);

void fragment() {
	vec2 p = abs(UV - 0.5) * lado - lado * 0.5 + 0.22;
	float d = length(max(p, vec2(0.0))) + min(max(p.x, p.y), 0.0) - 0.18;
	float dentro = 1.0 - smoothstep(-0.02, 0.015, d);
	float borda = dentro * smoothstep(-0.11, -0.085, d);
	ALBEDO = mix(cor.rgb, vec3(1.0, 0.97, 0.9), borda * 0.55);
	ALPHA = dentro * mix(0.42, 0.95, borda);
}
