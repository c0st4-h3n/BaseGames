// Renderer, pós-processamento e qualidade adaptativa.
//
// Duas rotas de imagem que devem parecer iguais em tons médios/escuros:
//  - direta (low, e medium no celular): materiais escrevem já com tone mapping + sRGB no canvas;
//  - composta (high, e medium no PC): cena em HDR (half float, MSAA) -> bloom -> passe final (tone mapping, vinheta, sRGB).
// A curva de tom é própria: identidade nos escuros/médios (as cores de vértice saem como o artista pintou e a névoa
// fica igual nas duas rotas) e um ombro suave nos claros, preservando o matiz das brasas e runas.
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
THREE.ShaderChunk.tonemapping_pars_fragment = THREE.ShaderChunk.tonemapping_pars_fragment
  .replace('vec3 CustomToneMapping( vec3 color ) { return color; }', `vec3 CustomToneMapping( vec3 color ) {${TONE_BODY}}`);

/** Passe final: tone mapping + leve contraste + vinheta fria + dither (evita faixas na névoa escura) + sRGB. */
class FinalPass extends Pass {
  constructor() {
    super();
    this.uniforms = { tDiffuse: { value: null }, toneMappingExposure: { value: 1 }, uVignette: { value: 0.42 }, uHurt: { value: 0 }, uTime: { value: 0 } };
    this.material = new THREE.RawShaderMaterial({
      name: 'VdcFinal', glslVersion: THREE.GLSL3, uniforms: this.uniforms, depthTest: false, depthWrite: false,
      vertexShader: `precision highp float; in vec3 position; in vec2 uv; out vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 1.0, 1.0); }`,
      fragmentShader: `precision highp float; precision highp sampler2D;
        uniform sampler2D tDiffuse; uniform float toneMappingExposure, uVignette, uHurt, uTime; in vec2 vUv; out vec4 o;
        vec3 tone( vec3 color ){ ${TONE_BODY} }
        void main(){
          vec3 c = tone( max( texture( tDiffuse, vUv ).rgb, 0.0 ) );
          vec2 q = vUv - 0.5; float r = dot( q, q ) * 2.0;
          float v = smoothstep( 0.18, 1.05, r );
          c *= mix( vec3( 1.0 ), vec3( 0.42, 0.45, 0.58 ), v * uVignette * 1.6 );
          c = mix( c, vec3( 0.55, 0.02, 0.03 ), uHurt * smoothstep( 0.2, 1.0, r ) * 0.32 );
          c = mix( c * 12.92, 1.055 * pow( max( c, 1e-5 ), vec3( 1.0 / 2.4 ) ) - 0.055, step( 0.0031308, c ) );
          float n = fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) );
          o = vec4( c + ( n - 0.5 ) / 255.0, 1.0 );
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

/** Bloom em meia resolução do padrão (o borrão esconde a diferença e custa ~1/4). */
class CheapBloom extends UnrealBloomPass {
  constructor(res, strength, radius, threshold) {
    super(res, strength, radius, threshold);
    // joelho suave e teto: chamas somadas (HDR alto) brilham sem lavar a tela inteira
    this.materialHighPassFilter.fragmentShader = this.materialHighPassFilter.fragmentShader
      .replace('float v = luminance( texel.xyz );', 'float v = max( texel.r, max( texel.g, texel.b ) ); texel.rgb *= min( 1.0, 1.5 / max( v, 1e-4 ) );');
    this.highPassUniforms.smoothWidth.value = 0.55;
    this.compositeMaterial.uniforms.bloomFactors.value = [1.0, 0.75, 0.42, 0.2, 0.08];
  }
  setSize(w, h) { super.setSize(Math.max(2, w >> 1), Math.max(2, h >> 1)); }
}

const QUALITIES = ['low', 'medium', 'high'];

export function createPipeline(ctx) {
  const { state, bus, canvas, params } = ctx;
  const touch = state.isTouch;
  const forced = params.get('q');
  const startsLow = (forced || state.settings.quality) === 'low';
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: touch || startsLow, alpha: false, stencil: false, powerPreference: 'high-performance' });
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.CustomToneMapping;
  renderer.toneMappingExposure = 1;
  renderer.shadowMap.type = THREE.PCFShadowMap; // quem liga sombras (se quiser) é o módulo world
  renderer.info.autoReset = false;
  renderer.setClearColor(0x0b0c11, 1);

  const scene = new THREE.Scene();
  const overlay = new THREE.Scene(); // placas: desenhadas depois do pós-processamento, nítidas e sem tone mapping
  overlay.matrixWorldAutoUpdate = false;
  const camera = new THREE.PerspectiveCamera(55, 1, 0.15, 900);
  scene.add(camera);

  // ---- degraus da qualidade automática: do mais barato ao mais caro
  const dpr = () => window.devicePixelRatio || 1;
  const LADDER = touch
    ? [['low', 0.8], ['low', 1.0], ['low', 1.3], ['medium', 1.5], ['medium', 2.0]]
    : [['low', 0.75], ['low', 1.0], ['medium', 1.0], ['medium', 1.25], ['high', 1.5], ['high', 2.0]];
  const FIXED = touch ? { low: 1.0, medium: 1.5, high: 2.0 } : { low: 1.0, medium: 1.25, high: 2.0 };
  let step = touch ? 2 : 3, ceil = LADDER.length - 1;
  let auto = true, quality = 'medium', cap = 1, pr = 0, w = 0, h = 0;
  let composer = null, bloom = null, final = null, rp = null;

  const usesComposer = (q) => q === 'high' || (q === 'medium' && !touch);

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
    bloom = new CheapBloom(new THREE.Vector2(w, h), 0.34, 0.1, 1.0);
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
        final.uniforms.uHurt.value = api.hurt;
        composer.render(dt);
        renderer.setRenderTarget(null);
      } else renderer.render(scene, camera);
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
