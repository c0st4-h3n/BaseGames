// O papel de parede e o piso, em metros. Serve ao quarto e as amostras da tela de arrumar.

float sorte(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float bola(vec2 p, float r, float macio) { return 1.0 - smoothstep(r - macio, r + macio, length(p)); }

// Quanto deste ponto da parede leva a cor do desenho. `p` em metros.
float no_papel(int qual, vec2 p, float m) {
	if (qual == 1) {
		float f = abs(fract(p.x / 0.36) - 0.5);
		return 1.0 - smoothstep(0.13 - m, 0.13 + m, f);
	}
	if (qual == 4) {
		vec2 f = abs(fract(p / 0.40) - 0.5);
		vec2 l = 1.0 - smoothstep(vec2(0.14 - m), vec2(0.14 + m), f);
		return (l.x + l.y) * 0.5;
	}
	vec2 passo = qual == 2 ? vec2(0.26, 0.23) : vec2(0.42, 0.36);
	vec2 q = p / passo;
	q.x += 0.5 * mod(floor(q.y), 2.0);
	vec2 c = floor(q);
	vec2 d = (fract(q) - 0.5) * passo;
	d += (vec2(sorte(c), sorte(c + 7.0)) - 0.5) * 0.02;
	if (qual == 2) { return bola(d, 0.042, 0.004 + m * 0.2); }
	if (qual == 3) {
		float a = atan(d.y, d.x) + sorte(c + 3.0) * 3.0;
		float r = 0.048 + 0.022 * cos(a * 5.0);
		return bola(d, r, 0.004 + m * 0.2) * (1.0 - 0.85 * bola(d, 0.020, 0.004));
	}
	if (qual == 5) {
		vec2 h = vec2(abs(d.x), d.y - 0.012);
		h.y -= sqrt(h.x) * 0.18;
		return 1.0 - smoothstep(0.050, 0.058, length(h * vec2(1.0, 1.12)));
	}
	return 0.0;
}

// {cor, quanto de luz sobra na fresta}
vec4 no_piso(int qual, vec2 p, vec3 tabua) {
	if (qual == 2) {                            // ladrilho de cozinha de vo: dois tons e um miolo
		vec2 q = p / 0.5;
		vec2 c = floor(q);
		vec2 d = abs(fract(q) - 0.5);
		float par = mod(c.x + c.y, 2.0);
		vec3 a = mix(vec3(0.90, 0.80, 0.62), vec3(0.18, 0.42, 0.42), par);
		vec3 b = mix(vec3(0.18, 0.42, 0.42), vec3(0.90, 0.80, 0.62), par);
		float mio = 1.0 - smoothstep(0.16, 0.18, d.x + d.y);
		float canto = smoothstep(0.76, 0.78, d.x + d.y);
		vec3 cor = mix(a, b, max(mio * 0.85, canto * 0.85));
		cor = mix(cor, vec3(0.80, 0.24, 0.13), 1.0 - smoothstep(0.055, 0.075, d.x + d.y));
		return vec4(cor * (0.95 + 0.1 * sorte(c)), smoothstep(0.482, 0.468, max(d.x, d.y)));
	}
	if (qual == 3) {                            // vermelhao: cimento queimado, em placas grandes
		vec2 q = p / vec2(2.0, 1.5);
		vec2 d = abs(fract(q) - 0.5) * vec2(2.0, 1.5);
		float nuvem = sin(p.x * 2.3 + sin(p.y * 1.7)) * sin(p.y * 2.9 + 1.3 * sin(p.x * 1.1));
		return vec4(vec3(0.52, 0.105, 0.065) * (1.0 + 0.09 * nuvem), 1.0 - 0.6 * smoothstep(0.012, 0.004, min(1.0 - d.x, 0.75 - d.y)));
	}
	if (qual == 4) {                            // taco: quadrados de quatro ripas, um deitado e um em pe
		vec2 q = p / 0.6;
		vec2 c = floor(q);
		vec2 d = fract(q);
		if (mod(c.x + c.y, 2.0) > 0.5) { d = d.yx; }
		float r = floor(d.y * 4.0);
		float t = sorte(c * 5.0 + r);
		vec2 b = vec2(min(d.x, 1.0 - d.x) * 4.0, min(fract(d.y * 4.0), 1.0 - fract(d.y * 4.0)));
		return vec4(mix(vec3(0.40, 0.19, 0.075), vec3(0.58, 0.31, 0.13), t), smoothstep(0.02, 0.09, min(b.x, b.y)));
	}
	if (qual == 5) {                            // pedra chata, cada uma de um tamanho
		vec2 q = p / 0.72;
		vec2 c = floor(q);
		vec2 f = fract(q);
		float a = 9.0; float b = 9.0; vec2 quem = c;
		for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
			vec2 o = vec2(float(x), float(y));
			vec2 s = o + 0.5 + 0.62 * (vec2(sorte(c + o), sorte(c + o + 31.0)) - 0.5);
			float d = length(s - f);
			if (d < a) { b = a; a = d; quem = c + o; } else if (d < b) { b = d; }
		}
		return vec4(mix(vec3(0.42, 0.40, 0.37), vec3(0.62, 0.57, 0.50), sorte(quem + 5.0)), smoothstep(0.02, 0.10, b - a));
	}
	return vec4(qual == 1 ? mix(vec3(0.80, 0.66, 0.46), vec3(0.88, 0.78, 0.60), clamp(tabua.g * 3.0 - 0.4, 0.0, 1.0)) : tabua, 1.0);
}
