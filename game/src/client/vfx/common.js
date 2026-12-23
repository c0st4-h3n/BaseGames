// GLSL e utilidades comuns aos lotes de efeitos. Todos os materiais usam mistura PRÉ-MULTIPLICADA:
// rgb = cor*alpha, a = alpha*(1-add). Assim brilho aditivo (add=1) e fumaça/cinza (add=0) saem na MESMA draw call.
import * as THREE from 'three';

/** Uniformes compartilhados por referência entre todos os materiais de efeito. */
export const U = {
  uTime: { value: 0 },                          // relógio do vfx (s)
  uSelf: { value: new THREE.Vector3() },        // centro do corpo do jogador (alvo de orbes/moedas)
  uView: { value: new THREE.Vector2(1280, 720) }, // viewport em px CSS
};

export function fxUniforms(extra = {}) {
  return { ...U, ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), ...extra };
}

export const VERT_COMMON = /* glsl */`
uniform float uTime; uniform vec3 uSelf; uniform vec2 uView;
#ifdef USE_FOG
  #ifdef FOG_EXP2
    uniform float fogDensity;
  #else
    uniform float fogNear; uniform float fogFar;
  #endif
#endif
// quanto do efeito sobrevive à névoa (nunca some por completo: combate precisa ser legível)
float fogKeep(float depth) {
  #ifdef USE_FOG
    #ifdef FOG_EXP2
      float f = 1.0 - exp(-fogDensity * fogDensity * depth * depth);
    #else
      float f = smoothstep(fogNear, fogFar, depth);
    #endif
    return 1.0 - 0.8 * f;
  #else
    return 1.0;
  #endif
}
vec3 unpackC(float p) {
  vec3 c = vec3(floor(p / 65536.0), mod(floor(p / 256.0), 256.0), mod(p, 256.0)) / 255.0;
  return c * c * (0.3 + 0.7 * c); // ~sRGB -> linear
}
float hash1(float n) { return fract(sin(n * 12.9898) * 43758.547); }
`;

export const FRAG_COMMON = /* glsl */`
uniform float uTime;
float hash2(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float vnoise(vec2 p) {
  vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash2(i), hash2(i + vec2(1.0, 0.0)), f.x), mix(hash2(i + vec2(0.0, 1.0)), hash2(i + vec2(1.0, 1.0)), f.x), f.y);
}
float sat(float x) { return clamp(x, 0.0, 1.0); }
void fxOut(vec3 col, float a, float add) {
  // limitador que preserva o matiz: camadas aditivas somadas (e o bloom) não estouram para branco
  col = max(col, vec3(0.0)); float m = max(col.r, max(col.g, col.b)); col *= 1.15 / (1.0 + 0.42 * m); add *= 0.86;
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  a = sat(a);
  gl_FragColor = vec4(gl_FragColor.rgb * a, a * (1.0 - add));
}
`;

export function fxMaterial(vertexShader, fragmentShader, uniforms, opts = {}) {
  return new THREE.ShaderMaterial({
    uniforms: fxUniforms(uniforms),
    vertexShader: VERT_COMMON + vertexShader,
    fragmentShader: FRAG_COMMON + fragmentShader,
    transparent: true, depthWrite: false, depthTest: true, side: THREE.DoubleSide, forceSinglePass: true, fog: true,
    blending: THREE.CustomBlending, blendEquation: THREE.AddEquation,
    blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor,
    ...opts,
  });
}

export const rnd = (a, b) => a + Math.random() * (b - a);
export const TAU = Math.PI * 2;

/** Quad unitário [-1,1] para instâncias de billboard. */
export function quadGeometry() {
  const g = new THREE.InstancedBufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  return g;
}

/** Marca um trecho [i0, i1) de um InstancedInterleavedBuffer circular como sujo, sem alocar mais do que o three já aloca. */
export function flushRing(buf, stride, cap, from, count) {
  if (!count) return;
  // (o three limpa os trechos depois do upload; não limpar aqui, senão frames sem render perderiam dados)
  const end = from + count;
  if (count >= cap) { buf.clearUpdateRanges(); buf.addUpdateRange(0, cap * stride); }
  else if (end <= cap) buf.addUpdateRange(from * stride, count * stride);
  else { buf.addUpdateRange(from * stride, (cap - from) * stride); buf.addUpdateRange(0, (end - cap) * stride); }
  buf.needsUpdate = true;
}
