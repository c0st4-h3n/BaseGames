// Renderer, pós-processamento "pesadelo lúcido" e qualidade adaptativa.
//
// Duas rotas de imagem com a mesma curva de tom e o mesmo grading (GRADE), aplicados uma única vez:
//  - direta (low): cada material já escreve com tom + grading + sRGB no canvas; um quad barato põe a vinheta por cima;
//  - composta (medium e high): cena em HDR (half float, MSAA) -> bloom com halação -> UM passe final com respiração,
//    aberração cromática nas bordas, tom, grading, vinheta, grão e sRGB.
// Grading: esmaga os pretos, preserva ouro, sangue e osso e drena qualquer outra cor.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { Pass, FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
import { clamp } from '../../shared/util.js';

const TONE_BODY = /* glsl */`
  color *= toneMappingExposure;
  float peak = max( color.r, max( color.g, color.b ) );
  const float start = 0.68;
  if ( peak < start ) return color;
  const float d = 1.0 - start;
  float np = 1.0 - d * d / ( peak + d - start );
  color *= np / peak;
  float g = 1.0 - 1.0 / ( 0.12 * ( peak - np ) + 1.0 );
  return mix( color, vec3( np ), g );
`;
const GRADE = /* glsl */`
  float l = dot( c, vec3( 0.2627, 0.678, 0.0593 ) ), m = max( c.r, max( c.g, c.b ) ) + 1e-4;
  // calor: ouro e sangue ~0.9, osso ~0.2, azul/ciano/verde < 0.05 -> estes viram prata suja
  float warm = ( c.r - c.b ) / m * smoothstep( 0.99, 0.84, c.g / ( c.r + 1e-4 ) );
  c = max( mix( vec3( l ), c, mix( 0.38, 1.14, smoothstep( 0.02, 0.3, warm ) ) ), 0.0 );
  c *= l / ( l + 0.014 ) * mix( 0.74, 1.08, smoothstep( 0.02, 0.5, l ) );    // pé da curva: preto de verdade e meios-tons baixos, mantendo o matiz
  c *= mix( vec3( 1.0, 0.95, 0.93 ), vec3( 1.03, 1.0, 0.93 ), smoothstep( 0.02, 0.5, l ) ); // sombra vinho, luz pergaminho
  return c;
`;
{
  const K = THREE.ShaderChunk;
  K.tonemapping_pars_fragment = K.tonemapping_pars_fragment.replace('vec3 CustomToneMapping( vec3 color ) { return color; }', `
    vec3 vdcTone( vec3 color ) {${TONE_BODY}}
    vec3 vdcGrade( vec3 c ) {${GRADE}}
    vec3 CustomToneMapping( vec3 color ) { return vdcGrade( vdcTone( color ) ); }`);
  // na rota direta a névoa entra depois do sRGB: a cor dela passa pelo mesmo grading para não destoar
  K.fog_fragment = K.fog_fragment.replace('mix( gl_FragColor.rgb, fogColor, fogFactor )', 'mix( gl_FragColor.rgb, VDC_FOG, fogFactor )');
  K.fog_pars_fragment += `
#if defined( TONE_MAPPING )
  #define VDC_FOG pow( vdcGrade( pow( fogColor, vec3( 2.2 ) ) ), vec3( 0.4545 ) )
#else
  #define VDC_FOG fogColor
#endif
`;
}

const VERT = 'precision highp float; in vec3 position; in vec2 uv; out vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 1.0, 1.0); }';
// vinheta em elipse, mais pesada embaixo dos cantos; `v` 0..1
const VIGN = 'float vign( vec2 q ){ float r = dot( q * vec2( 1.0, 0.92 ), q ) * 2.0; return smoothstep( 0.1, 1.0, r ); }';

/** Passe final único: respiração + aberração + tom + grading + vinheta + grão/dither + sRGB. */
class FinalPass extends Pass {
  constructor() {
    super();
    this.uniforms = { tDiffuse: { value: null }, toneMappingExposure: { value: 1 }, uVignette: { value: 0.8 }, uHurt: { value: 0 }, uTime: { value: 0 }, uGrain: { value: 1 }, uFx: { value: 1 }, uBreath: { value: 0 } };
    this.material = new THREE.RawShaderMaterial({
      name: 'VdcFinal', glslVersion: THREE.GLSL3, uniforms: this.uniforms, depthTest: false, depthWrite: false, vertexShader: VERT,
      fragmentShader: `precision highp float; precision highp sampler2D;
        uniform sampler2D tDiffuse; uniform float toneMappingExposure, uVignette, uHurt, uTime, uGrain, uFx, uBreath; in vec2 vUv; out vec4 o;
        vec3 tone( vec3 color ){ ${TONE_BODY} }
        vec3 grade( vec3 c ){ ${GRADE} }
        ${VIGN}
        float hash( vec2 p ){ vec3 k = fract( vec3( p.xyx ) * 0.1031 ); k += dot( k, k.yzx + 33.33 ); return fract( ( k.x + k.y ) * k.z ); }
        void main(){
          vec2 q = vUv - 0.5; float r = dot( q, q ) * 2.0;
          // o mundo respira: as bordas são puxadas para dentro e soltas bem devagar (nunca amostra fora do quadro)
          q *= 1.0 - ( 0.010 + 0.010 * uBreath ) * r * uFx - 0.0025 * uBreath * uFx;
          vec2 uv = q + 0.5, ca = q * ( r * r * ( 0.0055 + 0.006 * uHurt ) ) * uFx;
          vec3 c = texture( tDiffuse, uv ).rgb;
          c.r = texture( tDiffuse, uv - ca ).r; c.b = texture( tDiffuse, uv + ca * 0.8 ).b;
          c = grade( tone( max( c, 0.0 ) ) );
          float v = vign( vUv - 0.5 ) * uVignette;
          c *= 1.0 - v; c *= mix( vec3( 1.0 ), vec3( 1.0, 0.8, 0.72 ), v );
          c = mix( c, vec3( 0.42, 0.006, 0.012 ), uHurt * smoothstep( 0.16, 0.95, r ) * 0.5 );
          c = mix( c * 12.92, 1.055 * pow( max( c, 1e-5 ), vec3( 1.0 / 2.4 ) ) - 0.055, step( 0.0031308, c ) );
          float l = dot( c, vec3( 0.333 ) ), n = hash( gl_FragCoord.xy + floor( uTime * 18.0 ) * vec2( 37.0, 17.0 ) ) - 0.5;
          o = vec4( c + n * ( 1.0 / 255.0 + uGrain * 0.042 * ( 0.35 + 0.65 * smoothstep( 0.0, 0.25, l ) ) * ( 1.0 - 0.75 * smoothstep( 0.35, 0.9, l ) ) ), 1.0 );
        }`,
    });
    this.quad = new FullScreenQuad(this.material);
  }
  render(renderer, _w, readBuffer) {
    this.uniforms.tDiffuse.value = readBuffer.texture;
    this.uniforms.toneMappingExposure.value = renderer.toneMappingExposure;
    renderer.setRenderTarget(this.renderToScreen ? null : _w);
    this.quad.render(renderer);
  }
  dispose() { this.material.dispose(); this.quad.dispose(); }
}
/** Vinheta da rota direta: um quad translúcido por cima da cena. */
function makeVeil() {
  const u = { uHurt: { value: 0 } };
  const m = new THREE.RawShaderMaterial({
    name: 'VdcVeil', glslVersion: THREE.GLSL3, uniforms: u, depthTest: false, depthWrite: false, transparent: true, vertexShader: VERT,
    fragmentShader: `precision mediump float; uniform float uHurt; in vec2 vUv; out vec4 o; ${VIGN}
      void main(){ float v = vign( vUv - 0.5 ); float h = uHurt * v * 0.55; o = vec4( vec3( 0.5, 0.02, 0.03 ) * h, 1.0 - ( 1.0 - v * 0.62 ) * ( 1.0 - h ) ); }`,
  });
  return { u, quad: new FullScreenQuad(m) };
}

/** Bloom em meia resolução do padrão (o borrão esconde a diferença e custa ~1/4). */
class CheapBloom extends UnrealBloomPass {
  constructor(res, strength, radius, threshold) {
    super(res, strength, radius, threshold);
    // joelho suave e teto: chamas somadas (HDR alto) brilham sem lavar a tela inteira
    this.materialHighPassFilter.fragmentShader = this.materialHighPassFilter.fragmentShader
      .replace('float v = luminance( texel.xyz );', 'float v = max( texel.r, max( texel.g, texel.b ) ); texel.rgb *= min( 1.0, 1.5 / max( v, 1e-4 ) );');
    this.highPassUniforms.smoothWidth.value = 0.55;
    this.compositeMaterial.uniforms.bloomFactors.value = [1.0, 0.72, 0.4, 0.2, 0.09];
    // halação de película: quanto mais longe da fonte, mais o brilho sangra para o vermelho
    this.bloomTintColors = [[1, 1, 1], [1, 0.9, 0.74], [1, 0.72, 0.48], [1, 0.46, 0.26], [1, 0.26, 0.15]].map((c) => new THREE.Vector3(...c));
  }
  setSize(w, h) { super.setSize(Math.max(2, w >> 1), Math.max(2, h >> 1)); }
}

const QUALITIES = ['low', 'medium', 'high'];

export function createPipeline(ctx) {
  const { state, bus, canvas, params } = ctx;
  const touch = state.isTouch;
  const forced = params.get('q');
  const startsLow = (forced || state.settings.quality) === 'low';
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: startsLow || touch, alpha: false, stencil: false, powerPreference: 'high-performance' });
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.CustomToneMapping;
  renderer.toneMappingExposure = 1;
  renderer.shadowMap.type = THREE.PCFShadowMap; // quem liga sombras (se quiser) é o módulo world
  renderer.info.autoReset = false;
  renderer.setClearColor(0x050304, 1);

  const scene = new THREE.Scene();
  const overlay = new THREE.Scene(); // placas: desenhadas depois do pós-processamento, nítidas e sem tone mapping
  overlay.matrixWorldAutoUpdate = false;
  const camera = new THREE.PerspectiveCamera(55, 1, 0.15, 900);
  scene.add(camera);

  // ---- degraus da qualidade automática: do mais barato ao mais caro
  const dpr = () => window.devicePixelRatio || 1;
  const LADDER = touch
    ? [['low', 0.8], ['low', 1.0], ['medium', 1.0], ['medium', 1.25], ['medium', 1.5], ['medium', 2.0], ['high', 2.0]]
    : [['low', 0.75], ['low', 1.0], ['medium', 1.0], ['medium', 1.25], ['high', 1.5], ['high', 2.0]];
  const FIXED = touch ? { low: 1.0, medium: 1.5, high: 2.0 } : { low: 1.0, medium: 1.25, high: 2.0 };
  let step = touch ? 4 : 3, ceil = LADDER.length - 1;
  let auto = true, quality = 'medium', cap = 1, pr = 0, w = 0, h = 0;
  let phase = 0, composer = null, bloom = null, final = null, rp = null;

  const usesComposer = (q) => q !== 'low', veil = makeVeil(), calmMotion = !!window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;

  function dropComposer() {
    if (!composer) return;
    bloom.dispose(); final.dispose(); composer.renderTarget1.dispose(); composer.renderTarget2.dispose(); composer.dispose();
    composer = bloom = final = rp = null;
  }
  function buildComposer() {
    dropComposer();
    const rt = new THREE.WebGLRenderTarget(Math.max(2, w * pr), Math.max(2, h * pr), { type: THREE.HalfFloatType, samples: quality === 'high' ? 4 : 2, stencilBuffer: false });
    composer = new EffectComposer(renderer, rt);
    composer.renderTarget1.samples = 0; // a cena e o bloom usam só o renderTarget2 (readBuffer); o 1 nunca chega a ser alocado
    rp = new RenderPass(scene, camera);
    bloom = new CheapBloom(new THREE.Vector2(w, h), 0.26, 0.2, 1.15);
    final = new FinalPass();
    composer.addPass(rp); composer.addPass(bloom); composer.addPass(final);
    composer.setPixelRatio(pr); composer.setSize(w, h);
  }

  function apply(q, c) {
    const qChanged = q !== quality || pr === 0;
    quality = q; cap = c;
    resize(true);
    if (usesComposer(q)) { if (!composer || qChanged) buildComposer(); } else dropComposer();
    if (qChanged) { state.quality = q; bus.emit('quality:changed', { quality: q }); }
    calm = performance.now() + 1500;
  }
  function resize(force) {
    const nw = Math.max(1, canvas.clientWidth || innerWidth), nh = Math.max(1, canvas.clientHeight || innerHeight);
    const npr = Math.min(dpr(), cap);
    if (!force && nw === w && nh === h && npr === pr) return;
    if (nw === w && nh === h && npr === pr) return;
    w = nw; h = nh; pr = npr;
    renderer.setPixelRatio(pr); renderer.setSize(w, h, false);
    if (composer) { composer.setPixelRatio(pr); composer.setSize(w, h); }
    camera.aspect = w / h; camera.updateProjectionMatrix();
    api.onResize?.(w, h);
  }

  // ---- medição do tempo de quadro (janela de 1,5 s, ignorando picos isolados)
  let last = 0, sum = 0, n = 0, slow = 0, good = 0, bad = 0, calm = 0, fps = 60, upAt = 0;
  function measure(now) {
    const ms = now - last; last = now;
    if (ms <= 0 || ms > 1200) { sum = n = slow = 0; return; }
    sum += ms; n++; if (ms > 26) slow++;
    if (sum < 1500) return;
    const avg = sum / n, slowFrac = slow / n; fps = 1000 / avg; sum = n = slow = 0;
    if (!auto || now < calm || document.hidden) { good = bad = 0; return; }
    const target = touch ? 27 : 21;
    if (avg > target || slowFrac > (touch ? 0.45 : 0.3)) { bad++; good = 0; } else if (avg < (touch ? 21 : 17.8) && slowFrac < 0.06) { good++; bad = 0; } else { good = Math.max(0, good - 1); bad = 0; }
    if ((bad >= 2 || avg > 60) && step > 0) {
      if (now - upAt < 20000) ceil = step - 1; // o degrau que acabamos de subir não coube: não tenta de novo
      step = avg > 60 ? Math.max(0, step - 2) : step - 1; good = bad = 0; apply(...LADDER[step]);
    } else if (good >= 5 && step < ceil) {
      if (Math.min(dpr(), LADDER[step + 1][1]) === pr && LADDER[step + 1][0] === quality) { ceil = step; return; } // nada a ganhar nesta tela
      step++; good = 0; upAt = now; apply(...LADDER[step]);
    }
  }

  function readSettings() {
    const s = forced || state.settings.quality || 'auto';
    if (QUALITIES.includes(s)) { auto = false; if (quality !== s || pr === 0) apply(s, FIXED[s]); } else if (!auto || pr === 0) { auto = true; apply(...LADDER[step]); }
  }

  const api = {
    renderer, scene, camera, overlay, onResize: null,
    get size() { return api._size.set(w, h); }, _size: new THREE.Vector2(),
    hurt: 0,
    start() {
      readSettings();
      bus.on('settings:changed', readSettings);
      bus.on('zone:loading', () => { calm = performance.now() + 6000; });
      bus.on('zone:ready', () => { calm = performance.now() + 3500; });
      const onSize = () => resize(false);
      if (window.ResizeObserver) new ResizeObserver(onSize).observe(canvas);
      addEventListener('resize', onSize); addEventListener('orientationchange', () => setTimeout(onSize, 150));
      document.addEventListener('visibilitychange', () => { last = performance.now(); calm = last + 2000; });
    },
    setQuality(q) { state.settings.quality = q; readSettings(); },
    render(dt) {
      const now = performance.now(); measure(now);
      if (document.hidden) return;
      renderer.info.reset();
      if (composer) {
        const u = final.uniforms, st = state.settings, fx = st.postfx === false || st.postfx === 'off' ? 0 : 1, t = now * 0.001;
        u.uHurt.value = api.hurt; u.uTime.value = t % 1000; u.uFx.value = fx; u.uGrain.value = fx && st.grain !== false ? 1 : 0;
        // respiração: inspira devagar, segura, solta; ofega com a vida baixa
        phase += dt * (1.05 + api.hurt * 2.4); const b = Math.sin(phase); u.uBreath.value = calmMotion ? 0 : (0.5 + 0.5 * b + 0.16 * Math.sin(phase * 2)) * (1 + api.hurt);
        bloom.enabled = fx > 0;
        composer.render(dt);
        renderer.setRenderTarget(null);
      } else { renderer.render(scene, camera); renderer.autoClear = false; veil.u.uHurt.value = api.hurt; veil.quad.render(renderer); }
      renderer.autoClear = false;
      renderer.render(overlay, camera);
      renderer.autoClear = true;
    },
    stats() {
      const i = renderer.info;
      return { quality, auto, step, pixelRatio: pr, width: w, height: h, fps: +fps.toFixed(1), calls: i.render.calls, triangles: i.render.triangles, geometries: i.memory.geometries, textures: i.memory.textures, programs: i.programs?.length || 0, bloom: !!composer };
    },
    get bloom() { return bloom; },
  };
  return api;
}
