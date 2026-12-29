// Quanto a massa anda de uma pose para outra em quem esta vivo, em metros.
// Empurra pela posicao, nao pela normal: assim uma quina nunca abre fresta.
vec3 remexida(vec3 ponto, float quando) {
	vec3 q = ponto * 5.0 + vec3(quando * 1.7, quando * 2.3, quando * 0.9);
	return (sin(q.yzx + 1.3 * sin(q.zxy)) + 0.5 * sin(q.zxy * 1.9 + q)) * 0.006;
}
