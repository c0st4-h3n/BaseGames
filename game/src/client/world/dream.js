// O horizonte impossível: silhuetas colossais, torres penduradas de cabeça para baixo, escadas e ruínas à deriva e
// correntes que descem das nuvens. Ficam ancoradas à câmera com um pouco de paralaxe, então parecem infinitamente
// longe; uma InstancedMesh por prop, sem névoa de cena (a bruma é calculada pela altura).
import * as THREE from 'three';
import { propSource } from './props.js';
import { pick } from './uniforms.js';
import { cur } from './moods.js';

// [prop, azimute° (0 = norte, + = esquerda), distância, y da origem, escala, {flip, tilt, bob, face}]
const COMMON = [
  // mãos do tamanho de montanhas, abertas para o sol negro
  ['hand_colossal', 27, 215, -34, 7.2, { tilt: -0.16 }], ['hand_colossal', -25, 225, -36, 7, { tilt: 0.18 }], ['hand_colossal', 118, 230, -40, 8, { tilt: 0.1 }], ['hand_colossal', -138, 210, -36, 7.4, { tilt: -0.2 }],
  // catedral no horizonte
  ['spire_black', 11, 238, -44, 2.6], ['spire_black', 15.5, 246, -46, 3.4], ['spire_black', 20, 240, -46, 2.3], ['spire_black', -11, 238, -42, 2.5], ['spire_black', -15, 246, -46, 3.2], ['spire_black', -19, 236, -50, 2.4],
  ['spire_black', 48, 230, -44, 3], ['spire_black', 80, 240, -40, 3.6], ['spire_black', 86, 246, -46, 2.8], ['spire_black', -78, 240, -40, 3.4], ['spire_black', -84, 230, -46, 2.6], ['spire_black', 150, 240, -44, 3.2], ['spire_black', 158, 236, -46, 2.6], ['spire_black', -172, 240, -42, 3.5], ['spire_black', -106, 236, -44, 2.8],
  // torres invertidas, penduradas no teto do sonho
  ['spire_black', 38, 175, 112, 2.3, { flip: 1 }], ['spire_black', 43, 190, 122, 3, { flip: 1 }], ['spire_black', -36, 180, 118, 2.7, { flip: 1 }], ['spire_black', -88, 170, 108, 2.4, { flip: 1 }], ['spire_black', 96, 170, 112, 2.6, { flip: 1 }], ['spire_black', 170, 180, 116, 3, { flip: 1 }], ['spire_black', -150, 175, 112, 2.4, { flip: 1 }],
  // escadas, ruínas e pedras à deriva
  ['stair_floating', 20, 150, 46, 3.4, { bob: 1.6 }], ['stair_floating', 24.5, 156, 58, 3.4, { bob: 1.6 }], ['stair_floating', 30, 160, 71, 3.2, { bob: 1.6 }], ['stair_floating', -44, 140, 40, 3, { bob: 1.4 }], ['stair_floating', 130, 150, 44, 3.4, { bob: 1.4 }],
  ['ruin_floating', -20, 150, 50, 2.6, { bob: 2, tilt: 0.2 }], ['ruin_floating', 50, 165, 64, 3.4, { bob: 2.2, tilt: -0.25 }], ['ruin_floating', -70, 150, 48, 3, { bob: 2, tilt: 0.3 }], ['ruin_floating', 100, 150, 40, 2.8, { bob: 2 }], ['ruin_floating', 178, 150, 48, 3.2, { bob: 2, tilt: 0.2 }],
  ['rock_floating', -14, 140, 60, 3.6, { bob: 1.8, tilt: 0.4 }], ['rock_floating', -27, 165, 74, 5, { bob: 2, tilt: 0.2 }], ['rock_floating', 13, 170, 82, 5, { bob: 2, tilt: 0.6 }], ['rock_floating', 72, 140, 38, 4.4, { bob: 1.6 }], ['rock_floating', -62, 160, 62, 5.4, { bob: 1.6, tilt: 0.5 }], ['rock_floating', 112, 150, 58, 5, { bob: 2 }], ['rock_floating', -120, 150, 46, 5.5, { bob: 2, tilt: 0.3 }], ['rock_floating', 145, 160, 66, 5, { bob: 2 }],
  // correntes que descem das nuvens
  ['chain_censer', -9, 135, 22, 6], ['chain_censer', 33, 130, 12, 6], ['chain_censer', -58, 130, 14, 6], ['chain_censer', 105, 130, 14, 6], ['chain_censer', 160, 125, 16, 6], ['chain_censer', -160, 130, 18, 6],
];

export function createDream(zone, quality) {
  const group = new THREE.Group(); group.name = 'horizonte'; const by = new Map(), low = quality === 'low';
  for (const o of COMMON) { if (low && /ruin|rock/.test(o[0])) continue; let l = by.get(o[0]); if (!l) by.set(o[0], l = []); l.push(o); }
  const uAnchor = { value: new THREE.Vector3() }, uni = { ...pick('uTime', 'uGold', 'uHor', 'uSunAt', 'uFlick'), uAnchor, uTop: { value: cur.mid }, uFogC: { value: cur.fog }, uGlowK: { value: 1 } };
  const mat = new THREE.ShaderMaterial({ uniforms: uni, side: THREE.DoubleSide,
    vertexShader: /* glsl */`attribute float aGlow; attribute float aBob; varying float vG, vH; varying vec3 vN, vV; varying vec3 vC; uniform float uTime; uniform vec3 uAnchor; 
      void main(){ vec4 w = instanceMatrix * vec4( position, 1.0 ); float ph = instanceMatrix[3].x * 0.7 + instanceMatrix[3].z; w.y += aBob * sin( uTime * 0.21 + ph ); vH = w.y; w.xyz += uAnchor; vN = normalize( mat3( instanceMatrix ) * normal ); vV = w.xyz - cameraPosition; vG = aGlow; vC = color; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: /* glsl */`varying float vG, vH; varying vec3 vN, vV, vC; uniform vec3 uGold, uHor, uSunAt, uTop, uFogC; uniform float uFlick;
      void main(){ vec3 V = normalize( vV ), N = normalize( vN ); float s = max( dot( V, uSunAt ), 0.0 );
        vec3 c = uTop * 0.32 + vC * uHor * 0.16; c *= 0.7 + 0.5 * max( N.y, 0.0 );
        float rim = pow( 1.0 - abs( dot( N, V ) ), 2.0 ); c += uGold * rim * ( 0.05 + 0.75 * pow( s, 9.0 ) ) + uGold * max( dot( N, uSunAt ), 0.0 ) * 0.05; // recortadas pela coroa
        c = mix( c, uHor * 0.85, smoothstep( 46.0, -16.0, vH ) * 0.8 * ( 0.45 + 0.55 * smoothstep( -0.2, 0.9, s ) ) ); c = mix( c, uFogC, smoothstep( 14.0, -14.0, vH ) );
        c = mix( c, uTop * 0.8, smoothstep( 74.0, 118.0, vH ) * 0.85 ); // somem nas nuvens
        c = mix( c, uGold * 1.7 * uFlick, vG * 0.85 );
        gl_FragColor = vec4( c, 1.0 );
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`, vertexColors: true });
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), sc = new THREE.Vector3(); let tris = 0;
  for (const [name, l] of by) {
    const src = propSource(name), g = new THREE.InstancedBufferGeometry(); g.index = src.geo.index; for (const k of ['position', 'normal', 'color', 'aGlow']) g.setAttribute(k, src.geo.attributes[k]);
    const bob = new Float32Array(l.length), m = new THREE.InstancedMesh(g, mat, l.length); g.instanceCount = l.length; m.name = 'ceu:' + name; m.frustumCulled = false; m.matrixAutoUpdate = false; m.renderOrder = 4;
    l.forEach(([, az, d, y, s, o = {}], i) => { const a = az * Math.PI / 180; e.set(o.flip ? Math.PI : 0, a + Math.PI + (o.bob ? 0.6 + i : 0), o.tilt || 0, 'YXZ'); m.setMatrixAt(i, M.compose(p.set(Math.sin(a) * d, y, Math.cos(a) * d), q.setFromEuler(e), sc.set(name === 'chain_censer' ? s * 1.7 : s, s, name === 'chain_censer' ? s * 1.7 : s))); bob[i] = o.bob || 0; });
    g.setAttribute('aBob', new THREE.InstancedBufferAttribute(bob, 1)); group.add(m); tris += src.tris * l.length;
  }
  return { group, tris, update(cam) { const c = cam.matrixWorld.elements; uAnchor.value.set(c[12] * 0.86, c[13] * 0.5, c[14] * 0.86); },
    dispose() { for (const m of group.children) { m.geometry.index = null; for (const k of ['position', 'normal', 'color', 'aGlow']) m.geometry.deleteAttribute(k); m.dispose(); m.geometry.dispose(); } mat.dispose(); } };
}
