// Malhas de efeito 3D (arcos de corte, pilares, ondas, espinhos, sóis negros, véus, rasgos, clarão de tela): uma grade instanciada
// cuja forma é calculada no vertex shader conforme o tipo. 1 draw call.
import * as THREE from 'three';
import { fxMaterial } from './common.js';

export const MK = { SLASH: 0, PILLAR: 1, HELIX: 2, STARS: 3, BEAM: 4, SCREEN: 5, WALL: 7, SPIN: 8, CLAW: 9, ORB: 10, DISC: 11, SHELL: 12, RIFT: 13, CUT: 14 };
const CAP = 96, RES = 2, STRIDE = 24, SU = 36, SV = 6; // os RES primeiros lugares são só de SCREEN (escurece ANTES dos demais efeitos)
const VERT = /* glsl */`
attribute vec4 aA; attribute vec4 aQ; attribute vec4 aP; attribute vec4 aD; attribute vec4 aE; attribute vec4 aX;
flat varying vec4 vK; flat varying vec3 vC0; flat varying vec3 vC1; flat varying vec4 vE; varying vec2 vUv; varying vec3 vN; varying float vFog;
vec3 qrot(vec4 q, vec3 v) { return v + 2.0 * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
void main() {
  float age = uTime - aD.x, t = age / aD.y; float k = aA.w;
  if (t < 0.0 || t >= 1.0) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; }
  float u = position.x, v = position.y; vec3 l = vec3(0.0); vec3 n = vec3(0.0, 1.0, 0.0); vec4 mv;
  if (k == 0.0 || k == 9.0) {        // arco de corte: P = (raio interno, raio externo, ângulo inicial, varredura) X.x = elevação
    float a = aP.z + u * aP.w; float tp = pow(max(sin(3.14159 * clamp(u * 0.94 + 0.03, 0.0, 1.0)), 0.0), 0.6);
    float g = 0.9 + 0.14 * sqrt(t); float r = mix(mix(aP.y, aP.x, tp), aP.y, v) * g;
    l = vec3(sin(a) * r, aX.x * (v - 0.5) * tp + aX.y * r * r, cos(a) * r);
  } else if (k == 8.0) {             // lâmina giratória: P = (ri, ro, fase, vel. angular) X.x = comprimento do rastro (rad) X.y = altura
    float a = aP.z + aP.w * age - sign(aP.w) * (1.0 - u) * aX.x; float tp = pow(u, 0.5) * sqrt(smoothstep(1.0, 0.82, u)); float r = mix(mix(aP.y, aP.x, tp), aP.y, v);
    float gr = smoothstep(0.0, 0.14, t); r *= 0.35 + 0.65 * gr;
    l = vec3(sin(a) * r, aX.y + 0.18 * sin(a * 2.0 + aP.z) + (1.0 - u) * aX.z, cos(a) * r);
  } else if (k == 1.0 || k == 3.0 || k == 7.0) { // cilindros: P = (raio base, raio topo, altura, -)
    float a = u * 6.283185; float R = mix(aP.x, aP.y, v), h = aP.z;
    if (k == 7.0) { float e = 1.0 - pow(1.0 - t, 2.6); R = aP.x * e * 0.94 * (1.0 + 0.12 * v); h *= (1.0 - t * 0.75) * smoothstep(0.0, 0.08, t); }
    else if (k == 1.0) { h *= 0.35 + 0.65 * smoothstep(0.0, 0.16, t); R *= mix(1.35, 1.0, smoothstep(0.0, 0.2, t)) * mix(1.0, aP.w, smoothstep(0.35, 1.0, t)); }
    l = vec3(sin(a) * R, v * h, cos(a) * R); n = vec3(sin(a), 0.0, cos(a));
  } else if (k == 2.0) {             // fita helicoidal: P = (r0, r1, altura, voltas) X.x = largura X.y = giro
    float a = u * 6.283185 * aP.w + aX.y * age + aX.z; float tp = sin(3.14159 * u); float R = mix(aP.x, aP.y, u);
    l = vec3(sin(a) * R, u * aP.z * smoothstep(0.0, 0.5, t) + (v - 0.5) * aX.x * tp, cos(a) * R);
  } else if (k == 12.0) {            // casulo/véu: P = (raio, altura, crescimento ao estilhaçar, -)
    float a = u * 6.283185, la = v * 3.14159; float fold = 1.0 + 0.07 * sin(a * 7.0 + age * 0.9) * sin(la); float sr = sin(la) * fold; float gr = mix(0.55, 1.0, smoothstep(0.0, 0.22, age)) * (1.0 + aP.z * (1.0 - pow(1.0 - t, 2.5)));
    l = vec3(sin(a) * sr * aP.x, (0.5 - 0.5 * cos(la)) * aP.y - 0.08, cos(a) * sr * aP.x) ; l.xz *= gr; l.y = (l.y - aP.y * 0.5) * gr + aP.y * 0.5; n = normalize(vec3(sin(a) * sr, -cos(la) * 0.7, cos(a) * sr));
  }
  if (k == 5.0) { gl_Position = vec4(u * 2.0 - 1.0, v * 2.0 - 1.0, 0.0, 1.0); vFog = 1.0; }
  else {
    if (k == 10.0) {                 // orbe de frente para a câmera: P.x = raio, P.y = raio final, P.z = pulso
      mv = viewMatrix * vec4(aA.xyz, 1.0); float dd = length(mv.xyz); mv.xyz *= 1.0 - min(0.5, dd * 0.4) / dd; mv.xy += (vec2(u, v) - 0.5) * 2.0 * mix(aP.x, aP.y, t) * (1.0 + aP.z * sin(age * 31.0));
    } else if (k == 11.0) {          // disco de eclipse: P = (raio do quad no início, no fim, -, raios) ; o disco negro ocupa 0.42 do quad
      mv = viewMatrix * vec4(aA.xyz, 1.0); float g = min(1.0, t * aX.y); g = 1.0 - pow(1.0 - g, 3.0); mv.xy += (vec2(u, v) - 0.5) * 2.0 * mix(aP.x, aP.y, g) * (1.0 + 0.015 * sin(age * 3.1));
    } else if (k == 13.0) {          // rasgo vertical: P = (meia largura, meia altura, inclinação, -), sempre de frente
      vec3 rt = vec3(viewMatrix[0][0], 0.0, viewMatrix[2][0]); rt = normalize(rt); vec2 q = (vec2(u, v) - 0.5) * 2.0; vec2 o = q * aP.xy; float sr = sin(aP.z), cr = cos(aP.z);
      mv = viewMatrix * vec4(aA.xyz + rt * (o.x * cr - o.y * sr) + vec3(0.0, o.x * sr + o.y * cr, 0.0), 1.0);
    } else if (k == 14.0) {          // risco de corte na tela: P = (meia extensão, meia espessura, ângulo, curvatura)
      mv = viewMatrix * vec4(aA.xyz, 1.0); float dd = length(mv.xyz); mv.xyz *= 1.0 - min(1.1, dd * 0.4) / dd; vec2 q = (vec2(u, v) - 0.5) * 2.0; vec2 o = vec2(q.x * aP.x, q.y * aP.y + aP.w * (1.0 - q.x * q.x)); float sr = sin(aP.z), cr = cos(aP.z);
      mv.xy += vec2(o.x * cr - o.y * sr, o.x * sr + o.y * cr);
    } else if (k == 4.0) {                  // feixe: Q.xyz = vetor até o fim; P.x = largura
      vec3 c = aA.xyz + aQ.xyz * u; vec3 toC = normalize(cameraPosition - c); vec3 sd = normalize(cross(aQ.xyz, toC)); l = c + sd * (v - 0.5) * 2.0 * aP.x;
      mv = viewMatrix * vec4(l, 1.0);
    } else mv = viewMatrix * vec4(aA.xyz + qrot(aQ, l), 1.0);
    vN = normalize((viewMatrix * vec4(qrot(aQ, n), 0.0)).xyz); vN.z = k == 1.0 || k == 12.0 ? dot(vN, normalize(-mv.xyz)) : vN.z;
    float d = length(mv.xyz); vFog = fogKeep(d); if (k == 1.0 || k == 12.0 || k == 7.0 || k == 8.0) vFog *= smoothstep(0.8, 5.0, d); gl_Position = projectionMatrix * mv; // colado na câmera não lava a tela
  }
  vUv = vec2(u, v); vK = vec4(k, t, aD.z, age); vC0 = unpackC(aE.x); vC1 = unpackC(aE.y); vE = vec4(aE.z, aE.w, aX.w, k == 14.0 ? aX.x : aP.w);
}`;
const FRAG = /* glsl */`
flat varying vec4 vK; flat varying vec3 vC0; flat varying vec3 vC1; flat varying vec4 vE; varying vec2 vUv; varying vec3 vN; varying float vFog;
void main() {
  int k = int(vK.x + 0.5); float t = vK.y, seed = vK.z, age = vK.w; float u = vUv.x, v = vUv.y; vec3 col = vC0; float a = 0.0; float add = vE.y, I = vE.x;
  if (k == 0) {
    float h = 1.18 * (1.0 - pow(1.0 - min(t / 0.42, 1.0), 2.2)); float b = h - u - (1.0 - v) * 0.1; if (b < 0.0) discard;
    float trail = exp(-b * (1.1 + 1.6 * t)); float str = vnoise(vec2(u * 2.2 + seed * 13.0 - t * 1.5, v * 13.0 + seed * 7.0)); float str2 = vnoise(vec2(u * 7.0 + seed, v * 5.0));
    float edge = pow(v, 5.0); float body = pow(v, 1.05) * (0.4 + 0.95 * str);
    float er = smoothstep(t * 1.25 - 0.35, t * 1.25 - 0.05, str * 0.55 + str2 * 0.25 + 0.3 * v);
    float tip = exp(-b * 16.0); float ends = smoothstep(0.0, 0.06, u) * smoothstep(1.0, 0.96, u);
    a = (edge * 1.1 + body * 0.75 + tip * 0.6 * v) * smoothstep(0.0, 0.05, b) * trail * er * ends * (1.0 - smoothstep(0.55, 1.0, t)) * smoothstep(1.0, 0.97, v);
    col = mix(vC1, vC0, sat(body * 0.9 + edge)); col += (edge * 0.7 + tip * 0.6) * (1.0 - t) * (vC0 * 0.85 + 0.08); 
    add = mix(add, 1.0, edge);
  } else if (k == 9) {                                        // garras: 3-4 riscos paralelos
    float h = 1.2 * (1.0 - pow(1.0 - min(t / 0.38, 1.0), 2.0)); float b = h - u; if (b < 0.0) discard; float nCl = vE.z;
    float f = fract(v * nCl) - 0.5; float w = 0.34 * pow(max(sin(3.14159 * u), 0.0), 0.7); float l = smoothstep(w, w * 0.25, abs(f)); float core = smoothstep(w * 0.45, 0.0, abs(f));
    a = l * exp(-b * 1.6) * (1.0 - smoothstep(0.5, 1.0, t)); col = mix(vC1, vC0, l) + core * 0.8; 
  } else if (k == 8) {
    float str = vnoise(vec2(u * 3.0 + seed * 5.0 - age * 2.0, v * 11.0)); float edge = pow(v, 6.0); float env = smoothstep(0.0, 0.1, t) * (1.0 - smoothstep(0.82, 1.0, t)); float hd = exp(-(1.0 - u) * 9.0);
    a = (edge * 1.2 + pow(v, 1.6) * (0.2 + 0.9 * str) * 0.75 + hd * v * 0.5) * pow(u, 1.5) * env * smoothstep(1.0, 0.97, v) * smoothstep(1.0, 0.985, u); col = mix(vC1, vC0, sat(edge + u * 0.6)) + (edge + hd * v) * 0.4 * u * vC0; add = mix(add, 1.0, edge);
  } else if (k == 1) {
    float fr = pow(abs(vN.z), 1.6); float s1 = vnoise(vec2(u * 26.0, v * 2.2 - age * 3.2 + seed)); float s2 = vnoise(vec2(u * 60.0, v * 1.2 - age * 5.0));
    float env = smoothstep(0.0, 0.07, t) * pow(1.0 - t, 1.1); a = fr * smoothstep(0.0, 0.05, v) * pow(1.0 - v, 1.5) * (0.28 + 0.95 * smoothstep(0.35, 0.8, s1) + 0.45 * smoothstep(0.6, 0.9, s2)) * env; col = mix(vC0, vC1, v) + fr * fr * (1.0 - v) * 0.15 * vC0; add = min(add, 0.78);
  } else if (k == 7) {
    float n1 = vnoise(vec2(sin(u * 6.2832) * 7.0 + seed, cos(u * 6.2832) * 7.0 + age * 2.0)); float n2 = vnoise(vec2(u * 60.0, v * 3.0 - age * 6.0));
    float fl = smoothstep(v - 0.05, v + 0.5, (0.35 + 0.9 * n1) * (0.6 + 0.6 * n2)); a = fl * smoothstep(0.0, 0.14, v) * pow(1.0 - v, 1.3) * pow(1.0 - t, 1.3); col = mix(vC0, vC1, v * 1.3) + pow(1.0 - v, 6.0) * 0.4;
  } else if (k == 2) {
    float w = abs(v - 0.5) * 2.0; float sw = smoothstep(0.0, 0.25, t * 1.6 - u * 0.6) ; a = exp(-w * w * 5.0) * sin(3.14159 * u) * sw * (1.0 - smoothstep(0.55, 1.0, t)); col = mix(vC1, vC0, exp(-w * w * 12.0)) + exp(-w * w * 40.0) * 0.6;
  } else if (k == 3) {
    float x = fract(u * 4.0 + age * 0.75) - 0.5, y = (v - 0.5); vec2 p = vec2(x * 1.7, y * 1.05 + 0.0); float an = atan(p.x, p.y); float f = abs(mod(an, 1.25664) - 0.62832); float r = length(p); 
    float R = mix(0.17, 0.44, 1.0 - 0.0) ; float edge = mix(0.17, 0.42, pow(f / 0.62832, 1.15)); edge = 0.17 + 0.25 * pow(1.0 - f / 0.62832, 1.15); edge = 0.59 - edge; float s = smoothstep(0.03, -0.03, r - (0.59 - edge));
    float ol = smoothstep(0.09, 0.02, r - (0.59 - edge)); float env = smoothstep(0.0, 0.06, t) * (1.0 - smoothstep(0.93, 1.0, t)); float back = gl_FrontFacing ? 1.0 : 0.55;
    a = max(s, ol * 0.75) * env * back; col = mix(vC1 * 0.15, mix(vC1, vC0, sat(1.2 - r * 2.6)) * 1.6, s); add = 0.0;
  } else if (k == 4) {
    float w = abs(v - 0.5) * 2.0; float n = vnoise(vec2(u * 9.0 - age * 9.0, v * 4.0 + seed)); a = (exp(-w * w * 9.0) * (0.45 + 0.8 * n)) * (1.0 - t) * smoothstep(0.0, 0.1, u) * smoothstep(1.0, 0.92, u); col = mix(vC1, vC0, exp(-w * w * 14.0)) + exp(-w * w * 60.0) * vC0;
    if (vE.z > 0.5) { // raio de eclipse: miolo negro, bordas de ouro
      float wv = (n - 0.5) * 0.22, x = abs((v - 0.5) * 2.0 + wv); float th = (1.0 - t * t) * smoothstep(0.0, 0.10, t); float blk = smoothstep(0.34 * th, 0.24 * th, x); float gl = exp(-abs(x - 0.33 * th) * 20.0) * 1.5 + exp(-max(x - 0.3 * th, 0.0) * 5.0) * 0.45 * th * smoothstep(0.18, 0.32, x / max(th, 0.05)); gl *= smoothstep(1.0, 0.7, x) * (1.0 - t); float e = smoothstep(0.0, 0.03, u); a = max(blk * th, sat(gl)) * e * vFog; if (a < 0.004) discard; fxOut(mix(vC1, vC0, sat(gl)) * I * gl / max(max(blk * th, sat(gl)), 0.001), a, sat(1.0 - blk)); return; }
  } else if (k == 5) {                                        // I < 0: sustenta (escurecimento longo) em vez de clarão
    vec2 q = (vUv - 0.5) * 2.0; float r = dot(q, q) * 0.5; a = mix(vE.z, vE.w, sat(r * 1.3)) * (I < 0.0 ? smoothstep(0.0, 0.16, t) * (1.0 - smoothstep(0.78, 1.0, t)) : pow(1.0 - t, 2.0) * smoothstep(0.0, 0.05, t + 0.02)); I = abs(I);
  } else if (k == 11) {                                       // sol negro. vE.z = opacidade do disco (>1: o Olho se abre) ; vE.w = força dos raios
    vec2 q = (vUv - 0.5) * 2.0; float r = length(q), R = 0.42, d = r - R; vec2 dir = q / max(r, 0.001); float an = atan(q.y, q.x); float aa = fwidth(r) + 0.004;
    float env = smoothstep(0.0, 0.05, t) * (1.0 - smoothstep(0.86, 1.0, t)); float disc = smoothstep(aa, -aa, d) * min(vE.z, 1.0);
    float n = vnoise(dir * 3.2 + vec2(seed * 9.0, age * 0.55)) * 0.6 + vnoise(dir * 8.0 - vec2(age * 0.8, seed * 4.0)) * 0.4; float o = max(d, 0.0) / (1.0 - R);
    float k16 = abs(fract(an / 6.28318 * 16.0 + age * 0.03) - 0.5) * 2.0, k8 = abs(fract(an / 6.28318 * 8.0 + age * 0.03) - 0.5) * 2.0;
    float rays = (smoothstep(0.86, 1.0, k16) * exp(-o * 5.0) + smoothstep(0.93, 1.0, k8) * exp(-o * 2.4) * 1.3) * vE.w;
    float g = (exp(-o * 26.0) * 1.5 + exp(-o * 5.5) * (0.25 + 1.0 * n * n) + pow(n, 3.0) * exp(-o * 2.6) * 1.3 + rays) * smoothstep(-aa, aa, d) * smoothstep(1.0, 0.78, r);
    g *= mix(0.12, 1.0, smoothstep(-0.92, -0.45, q.y)); // some antes de encostar no chão
    g += exp(-abs(d) * 70.0) * 0.9; vec3 gc = mix(vC1, vC0, sat(exp(-o * 9.0) + rays * 0.5));
    if (vE.z > 1.5) { float op = smoothstep(0.3, 0.42, t) * (1.0 - smoothstep(0.82, 0.92, t)); vec2 e = q / R; float lid = 0.62 * op * (1.0 - e.x * e.x * 1.25); float ld = lid - abs(e.y); float rr = length(e); float ir = 0.9 * exp(-pow((rr - 0.36) * 20.0, 2.0)) + (0.30 + 0.5 * vnoise(vec2(an * 6.0, rr * 3.0))) * smoothstep(0.36, 0.30, rr); float sl = smoothstep(0.075, 0.03, abs(e.x) * (1.0 + 2.2 * abs(e.y)));
      float eye = (exp(-abs(ld) * 26.0) * step(abs(e.x), 0.9) * op + step(0.0, ld) * (ir * (1.0 - sl) + 0.025)) * step(rr, 0.98); g = max(g, eye); gc = mix(gc, mix(vC0, vec3(0.8, 0.02, 0.02), smoothstep(0.34, 0.30, rr)), step(rr, 0.9)); }
    g *= env; a = max(disc * env, sat(g)); a *= vFog; if (a < 0.004) discard; fxOut(gc * I * g / max(a, 0.001), a, sat(1.0 - disc * 1.2)); return;
  } else if (k == 12) {                                       // véu de ouro: contorno, dobras e treliça sagrada
    float fr = pow(1.0 - abs(vN.z), 1.8); vec2 c = vec2(u * 14.0, v * 7.0); float l1 = abs(fract(c.x + c.y) - 0.5), l2 = abs(fract(c.x - c.y) - 0.5); float ln = max(smoothstep(0.44, 0.5, l1), smoothstep(0.44, 0.5, l2));
    vec2 id = floor(vec2(c.x + c.y, c.x - c.y)); float h = hash2(id + 3.0); float shine = pow(0.5 + 0.5 * sin(h * 6.28 + age * 2.2 - v * 7.0), 6.0); float folds = vnoise(vec2(sin(u * 6.2832) * 5.0 + 9.0, cos(u * 6.2832) * 5.0 + v * 1.6 - age * 0.5));
    float burst = vE.w; float env = smoothstep(0.0, 0.25, age) ; if (burst > 0.5) { env = (1.0 - t) * step(t * 1.15, h + 0.25) * 1.5; ln = max(ln, shine); } else env *= 1.0 - smoothstep(0.97, 1.0, t);
    a = (fr * 0.62 + ln * (0.10 + 0.45 * fr) + shine * 0.13 + smoothstep(0.55, 0.9, folds) * 0.14) * env * smoothstep(0.0, 0.08, v) * smoothstep(1.0, 0.93, v); if (!gl_FrontFacing) a *= 0.5; col = mix(vC1, vC0, sat(fr + ln * 0.6)); 
  } else if (k == 13) {                                       // rasgo no véu: fenda negra com fio de luz
    vec2 q = (vUv - 0.5) * 2.0; float op = smoothstep(0.0, 0.22, t) * (1.0 - smoothstep(0.5, 0.98, t)); float w = 0.46 * op * pow(max(1.0 - q.y * q.y, 0.0), 0.9); w *= 0.72 + 0.56 * vnoise(vec2(q.y * 5.0 + seed * 20.0, age * 5.0)); float d = abs(q.x + 0.12 * sin(q.y * 4.0 + seed * 9.0)) - w;
    float g = (exp(-abs(d) * 34.0) * 1.4 + exp(-max(d, 0.0) * 6.0) * 0.4 * smoothstep(-0.03, 0.02, d)) * step(0.002, op) * smoothstep(1.0, 0.8, abs(q.y)) * smoothstep(1.0, 0.75, abs(q.x)) * smoothstep(0.0, 0.05, op); float blk = smoothstep(0.02, -0.03, d) * step(0.01, w);
    a = max(blk, sat(g)) * vFog; if (a < 0.004) discard; fxOut(mix(vC1, vC0, sat(exp(-abs(d) * 30.0))) * I * g / max(a, 0.001), a, sat(1.0 - blk)); return;
  } else if (k == 14) {                                       // corte: fio de osso, borda colorida e sombra negra em volta
    float x = u * 2.0 - 1.0, y = abs(v - 0.5) * 2.0; float hd = 1.08 * (1.0 - pow(1.0 - min(t / 0.22, 1.0), 3.0)); float b = hd - u; if (b < 0.0) discard; float tail = smoothstep(0.35 + 0.65 * t, 1.0, t + u * 0.9); tail = 1.0 - (1.0 - tail) * smoothstep(0.35, 0.75, t);
    float prof = pow(max(1.0 - x * x, 0.0), 0.7) * (1.0 - smoothstep(0.35, 1.0, t)) * tail * mix(smoothstep(0.0, 0.35, b), 1.0, smoothstep(0.15, 0.25, t)); float core = smoothstep(prof * 0.24, prof * 0.10, y), edge = smoothstep(prof * 0.62, prof * 0.18, y), sh = smoothstep(prof * 1.0, prof * 0.4, y) * vE.w; if (prof < 0.02) discard; 
    a = max(max(core, edge * 0.92), sh * 0.7) * vFog; if (a < 0.004) discard; fxOut((mix(vC1, vC0, core) * edge * I + core * vC0 * 0.5) / max(max(edge, sh * 0.7), 0.05), a, 0.55 * edge); return;
  }
  if (k == 10) {
    vec2 q = (vUv - 0.5) * 2.0; float r = length(q), an = atan(q.y, q.x); float fl = pow(0.5 + 0.5 * sin(an * 5.0 + age * 7.0 + seed * 6.0), 2.0) * 0.5 + pow(0.5 + 0.5 * sin(an * 3.0 - age * 11.0), 3.0) * 0.5;
    float core = exp(-r * r * 42.0), halo = exp(-r * r * (7.5 - 3.0 * fl)); a = (core * 1.2 + halo * 0.55) * smoothstep(1.0, 0.7, r) * smoothstep(0.0, 0.12, t) * (1.0 - smoothstep(0.92, 1.0, t)); col = mix(vC1, vC0, halo) + core * 1.2;
  }
  a *= vFog; if (a < 0.004) discard;
  fxOut(col * I, a, add);
}`;

export function createMeshFx(scene) {
  const data = new Float32Array(CAP * STRIDE); const geo = new THREE.InstancedBufferGeometry();
  const nv = (SU + 1) * (SV + 1), p = new Float32Array(nv * 3), idx = []; let q = 0;
  for (let j = 0; j <= SV; j++) for (let i = 0; i <= SU; i++) { p[q++] = i / SU; p[q++] = j / SV; p[q++] = 0; }
  // ordem dos triângulos voltada para fora nos cilindros/espinhos
  for (let j = 0; j < SV; j++) for (let i = 0; i < SU; i++) { const a = j * (SU + 1) + i, b = a + SU + 1; idx.push(a, a + 1, b, a + 1, b + 1, b); }
  geo.setAttribute('position', new THREE.BufferAttribute(p, 3)); geo.setIndex(idx);
  const buf = new THREE.InstancedInterleavedBuffer(data, STRIDE, 1); buf.setUsage(THREE.DynamicDrawUsage);
  ['aA', 'aQ', 'aP', 'aD', 'aE', 'aX'].forEach((n, i) => geo.setAttribute(n, new THREE.InterleavedBufferAttribute(buf, 4, i * 4))); geo.instanceCount = 1;
  for (let i = 0; i < CAP; i++) { data[i * STRIDE + 12] = -1e4; data[i * STRIDE + 13] = 1; }
  const mat = fxMaterial(VERT, FRAG, {}); const mesh = new THREE.Mesh(geo, mat); mesh.frustumCulled = false; mesh.renderOrder = 20; mesh.name = 'vfx_meshes'; scene.add(mesh);
  const end = new Float64Array(CAP), gen = new Int32Array(CAP); const Q = new THREE.Quaternion(), E = new THREE.Euler(0, 0, 0, 'YXZ'); let now = 0, dirty = false, born = 0;
  const api = {
    mesh, dropped: 0,
    /** P = params (ver shader), X = extras. yaw/pitch/roll em rad. Devolve handle. */
    put(kind, x, y, z, yaw, pitch, roll, p0, p1, p2, p3, life, c0, c1, inten, add, x0 = 0, x1 = 0, x2 = 0, x3 = 0, delay = 0) {
      if (++born > CAP * 0.6) { api.dropped++; return 0; } // proteção: um quadro sozinho não enche a piscina
      const lo = kind === MK.SCREEN ? 0 : RES, hi = kind === MK.SCREEN ? RES : CAP; let s = -1; for (let i = lo; i < hi; i++) if (end[i] <= now) { s = i; break; }
      if (s < 0) { let be = Infinity; for (let i = lo; i < hi; i++) if (end[i] < be) { be = end[i]; s = i; } }
      gen[s] = (gen[s] + 1) & 0xffff; end[s] = now + delay + life; const o = s * STRIDE, d = data;
      d[o] = x; d[o + 1] = y; d[o + 2] = z; d[o + 3] = kind;
      if (kind === MK.BEAM) { d[o + 4] = yaw; d[o + 5] = pitch; d[o + 6] = roll; d[o + 7] = 0; }
      else { E.set(pitch, yaw, roll); Q.setFromEuler(E); d[o + 4] = Q.x; d[o + 5] = Q.y; d[o + 6] = Q.z; d[o + 7] = Q.w; }
      d[o + 8] = p0; d[o + 9] = p1; d[o + 10] = p2; d[o + 11] = p3; d[o + 12] = now + delay; d[o + 13] = life; d[o + 14] = Math.random();
      d[o + 16] = c0; d[o + 17] = c1; d[o + 18] = inten; d[o + 19] = add; d[o + 20] = x0; d[o + 21] = x1; d[o + 22] = x2; d[o + 23] = x3;
      dirty = true; return s + 1 + gen[s] * 128;
    },
    ok(h) { const s = (h % 128) - 1; return h > 0 && gen[s] === Math.floor(h / 128) && end[s] > now; },
    move(h, x, y, z) { if (!api.ok(h)) return false; const o = ((h % 128) - 1) * STRIDE; data[o] = x; data[o + 1] = y; data[o + 2] = z; dirty = true; return true; },
    kill(h) { if (!api.ok(h)) return; const s = (h % 128) - 1; end[s] = now; data[s * STRIDE + 12] = -1e4; dirty = true; },
    update(t, warm) {
      now = t; born = 0; let top = 0; for (let i = CAP - 1; i >= 0; i--) if (end[i] > t) { top = i + 1; break; }
      mesh.visible = warm || top > 0; geo.instanceCount = Math.max(1, top);
      if (dirty) { buf.clearUpdateRanges(); buf.needsUpdate = true; dirty = false; }
    },
    clear() { for (let i = 0; i < CAP; i++) { end[i] = 0; data[i * STRIDE + 12] = -1e4; } dirty = true; },
    alive() { let n = 0; for (let i = 0; i < CAP; i++) if (end[i] > now) n++; return n; },
  };
  return api;
}
