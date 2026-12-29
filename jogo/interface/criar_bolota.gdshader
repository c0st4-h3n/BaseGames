// Uma bolota de massa: a cor vem de `self_modulate`. Torta, com a marca do dedo em cima. Uma so material para todas.
shader_type canvas_item;

uniform sampler2D relevo : hint_normal, filter_linear_mipmap, repeat_enable;

void fragment() {
	vec3 cor = COLOR.rgb;
	float s = fract(dot(cor, vec3(3.71, 7.13, 5.37))) * 6.2832;
	vec2 p = (UV * 2.0 - 1.0) * 1.12;
	p.y -= 0.03;
	float a = atan(p.y, p.x);
	float r = 0.93 + 0.022 * sin(a * 3.0 + s) + 0.014 * sin(a * 5.0 - s * 2.0);
	float l = length(p) / r;
	float f = fwidth(l);
	float z = sqrt(max(1.0 - l * l, 0.0));
	vec3 n = normalize(vec3(p / r, z + 0.12));
	// o dedo que amassou
	vec2 d = p - vec2(0.10 * cos(s), -0.10 + 0.06 * sin(s));
	float amassado = exp(-dot(d, d) * 5.5);
	n.xy -= d * amassado * 1.5;
	n.xy += (texture(relevo, UV * 0.42 + s).rg - 0.5) * 0.75;
	n = normalize(n);
	float luz = clamp(dot(n, normalize(vec3(-0.42, -0.62, 0.72))), 0.0, 1.0);
	vec3 h = normalize(normalize(vec3(-0.42, -0.62, 0.72)) + vec3(0.0, 0.0, 1.0));
	float brilho = pow(clamp(dot(n, h), 0.0, 1.0), 26.0) * 0.16;
	vec3 c = cor * (0.56 + 0.56 * luz) + brilho;
	c = mix(c, c * 0.72, smoothstep(0.80, 1.0, l));
	COLOR = vec4(c, COLOR.a * smoothstep(1.0 + f, 1.0 - f, l));
}
