/* Motor visual da Ceia Profana. Tudo em espaço gama, como nos jogos de 1999-2001:
   textura borrada (bilinear) x luz por vértice, névoa colorida, sombras que puxam para o verde e luzes para o violeta. */
'use strict';
const ENG = (() => {
  THREE.ColorManagement.enabled = false;
  const V3 = (x, y, z) => new THREE.Vector3(x, y, z), C = (r, g, b) => new THREE.Vector3(r, g, b);
  const NP = 6;
  const U = {                                   // uniformes compartilhados por todos os materiais
    uFogC: { value: C(.20, .13, .34) }, uFogC2: { value: C(.185, .155, .40) }, uFog: { value: new THREE.Vector2(5, 60) }, uFogDir: { value: V3(0, 0, -1) },
    uMoon: { value: V3(0, 1, 0) }, uMoonC: { value: C(.62, .47, 1.12) }, uSkyC: { value: C(.115, .125, .27) }, uGndC: { value: C(.02, .10, .075) },
    uPP: { value: Array.from({ length: NP }, () => new THREE.Vector4(0, -99, 0, 1)) }, uPC: { value: Array.from({ length: NP }, () => C(0, 0, 0)) },
    uTime: { value: 0 }, uDet: { value: (() => { const t = new THREE.DataTexture(new Uint8Array([128, 128, 128, 255]), 1, 1); t.needsUpdate = true; return t; })() }, uSkyT: { value: C(1, 1, 1) }, uRig: { value: 1 }, uCamI: { value: new THREE.Matrix4() }
  };
  const LIGHT = `
  uniform vec3 uMoon,uMoonC,uSkyC,uGndC; uniform vec4 uPP[${NP}]; uniform vec3 uPC[${NP}]; uniform float uRig;
  vec3 pts(vec3 p, vec3 n, float wrap){ vec3 s=vec3(0.); for(int i=0;i<${NP};i++){ vec3 d=uPP[i].xyz-p; float l=length(d); float a=max(0.,1.-l/uPP[i].w); s+=uPC[i]*a*a*max(0.,(dot(n,d/max(l,.001))+wrap)/(1.+wrap)); } return s; }`;
  const CAP = `vec3 cap(vec3 c, float k){ float m=max(c.r,max(c.g,c.b)); return c*((m>k?k+(m-k)/(1.+(m-k)*2.7):m)/max(m,.001)); }`;
  const FOG = `
  uniform vec3 uFogC,uFogC2,uFogDir; uniform vec2 uFog;
  vec3 fog(vec3 c, vec3 wp, float amt){ vec3 d=wp-cameraPosition; float l=length(d); float f=clamp((l-uFog.x)/(uFog.y-uFog.x),0.,1.); f=1.-(1.-f)*(1.-f); float m=dot(normalize(d),uFogDir)*.5+.5; return mix(c,mix(uFogC,uFogC2,m*m),f*amt); }`;
  /* personagens: iluminação de Gouraud. A lanterna do jogador pinta de verde o lado esquerdo; a lua, de violeta o direito. */
  function charMat(map, o = {}) {
    return new THREE.ShaderMaterial({
      uniforms: { ...U, map: { value: map }, uFlash: { value: 0 }, uFade: { value: 0 }, uGlow: { value: 1 }, uKey: { value: o.key ?? 1 }, uFill: { value: o.fill ?? 1 }, uWarm: { value: o.warm ?? 0 } },
      vertexShader: `attribute float glow; varying vec2 vUv; varying vec3 vL; varying vec3 vW; varying float vG; ${LIGHT} uniform float uKey,uFill,uWarm;
      #include <common>
      #include <skinning_pars_vertex>
      void main(){ vUv=uv; vG=glow;
        #include <beginnormal_vertex>
        #include <skinbase_vertex>
        #include <skinnormal_vertex>
        #include <begin_vertex>
        #include <skinning_vertex>
        vec4 w=modelMatrix*vec4(transformed,1.); vW=w.xyz; vec3 n=normalize(mat3(modelMatrix)*objectNormal); vec3 v=normalize(mat3(viewMatrix)*n);
        float gr=max(0.,dot(v,normalize(vec3(-.80,-.16,.56)))+.12)/1.12, vi=max(0.,dot(v,normalize(vec3(.74,.52,.36)))), tp=max(0.,dot(v,normalize(vec3(-.1,.95,.25))));
        vL=mix(vec3(.004,.05,.035),vec3(.045,.06,.15),n.y*.5+.5) + uFill*vec3(.02,.47,.31)*gr + uKey*vec3(.42,.31,.86)*pow(vi,1.55) + vec3(.03,.05,.12)*tp + uWarm*vec3(.42,.17,.11)*(.35+.65*max(0.,v.z)) + min(pts(w.xyz,n,.25)*.42,vec3(.30));
        gl_Position=projectionMatrix*viewMatrix*w; }`,
      fragmentShader: `uniform sampler2D map,uDet; uniform float uFlash,uFade,uTime,uGlow; varying vec2 vUv; varying vec3 vL; varying vec3 vW; varying float vG; ${CAP} ${FOG}
      void main(){ vec3 t=texture2D(map,vUv).rgb; float d=texture2D(uDet,vUv*5.).r*2.; vec3 c=cap(t*vL*2.45*mix(1.,d,.72),.37); c=mix(c,t*1.18*uGlow,vG); c+=uFlash*vec3(.9,.35,.45)*(t+.25);
        if(uFade>0.){ float h=fract(sin(dot(floor(vW*22.),vec3(12.9,78.2,37.7)))*43758.5); if(h<uFade) discard; c+=vec3(.2,1.,.7)*smoothstep(.12,.0,h-uFade)*step(.001,uFade); }
        gl_FragColor=vec4(fog(c,vW,1.-vG*.6),1.); }`,
      side: o.side ?? THREE.FrontSide
    });
  }
  /* cenário: luz da lua fixa no mundo + lanterna, com oclusão pintada nos vértices */
  function worldMat(map, o = {}) {
    return new THREE.ShaderMaterial({
      uniforms: { ...U, map: { value: map }, uFogAmt: { value: o.fog ?? 1 }, uCut: { value: o.cut ?? 0 }, uTint: { value: o.tint ?? C(1, 1, 1) }, uSway: { value: o.sway ?? 0 }, uEmit: { value: o.emit ?? 0 }, uBias: { value: o.bias ?? .5 }, uSwayF: { value: o.sway ?? 0 }, map2: { value: o.map2 ?? null } },
      defines: o.map2 ? { MIX: 1 } : {},
      vertexShader: `attribute float ao; varying vec2 vUv;
      #ifdef MIX
      attribute float glow; varying float vM;
      #endif
      varying vec3 vN,vW,vC; uniform float uSway,uTime; void main(){ vUv=uv; vC=vec3(ao);
        #ifdef MIX
        vM=glow;
        #endif
        vec4 w=modelMatrix*vec4(position,1.); w.x+=uSway*sin(uTime*1.3+w.x*.7+w.z*.5)*uv.y*.06; vW=w.xyz; vN=mat3(modelMatrix)*normal; gl_Position=projectionMatrix*viewMatrix*w; }`,
      fragmentShader: `uniform sampler2D map; uniform float uFogAmt,uCut,uEmit,uBias,uSwayF; uniform vec3 uTint; varying vec2 vUv; varying vec3 vN,vW,vC; ${LIGHT} ${CAP} ${FOG}
      
      #ifdef MIX
      uniform sampler2D map2; varying float vM;
      #endif
      void main(){ vec4 t=texture2D(map,vUv,uBias);
        #ifdef MIX
        vec4 t2=texture2D(map2,vUv*1.3,uBias); t=mix(t2,t,smoothstep(.36,.62,vM+(t.g-t2.g)*.55));
        #endif
        if(uSwayF>0.) t.a*=smoothstep(.0,.22,vUv.y+(t.g-.16)*.8); if(uCut>0.&&t.a<uCut) discard; vec3 n=normalize(vN); if(!gl_FrontFacing) n=-n;
        vec3 l=mix(uGndC,uSkyC,n.y*.5+.5)*1.05 + uMoonC*max(0.,dot(n,uMoon))*.62 + vec3(.02,.12,.12)*max(0.,dot(n,normalize(vec3(-uMoon.x,.15,-uMoon.z)))) + pts(vW,n,.35);
        vec3 c=cap(t.rgb*uTint*l*vC*2.3,.29); c=mix(c,t.rgb*uTint*1.3*vC,uEmit); gl_FragColor=vec4(fog(c,vW,uFogAmt),1.); }`,
      side: o.side ?? THREE.FrontSide, alphaToCoverage: false
    });
  }
  function skyMesh(tex) {
    const m = new THREE.Mesh(new THREE.SphereGeometry(400, 48, 24), new THREE.ShaderMaterial({
      uniforms: { ...U, map: { value: tex }, uOff: { value: 0 } }, side: THREE.BackSide, depthWrite: false, depthTest: false,
      vertexShader: `varying vec3 d; void main(){ d=position; vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.); gl_Position=p.xyww; }`,
      fragmentShader: `uniform sampler2D map; uniform vec3 uSkyT; uniform float uTime,uOff; varying vec3 d; void main(){ vec3 n=normalize(d); float u=atan(n.x,-n.z)/6.2831853+uOff; float e=asin(clamp(n.y,-1.,1.))/1.5707963; float v=(e+.06)/1.06; vec2 dx=dFdx(vec2(n.x,n.z)); vec3 c=textureLod(map,vec2(u+uTime*.0006,clamp(v,.004,.996)),0.).rgb; gl_FragColor=vec4(c*uSkyT*1.12,1.); }`
    })); m.frustumCulled = false; m.renderOrder = -10; return m;
  }
  function addSprite(tex, size, col = 0xffffff, fog = false) {
    const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, color: col, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, fog: false })); m.scale.set(size, size, 1); return m;
  }
  /* pós: brilho suave + tonalização (preto esmagado e esverdeado, luzes violetas) */
  function makePost(renderer) {
    const mk = (w, h, s) => new THREE.WebGLRenderTarget(w, h, { samples: s, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: s > 0 || s === -1 });
    let main = mk(4, 4, 4), a = mk(4, 4, 0), b = mk(4, 4, 0); const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), sc = new THREE.Scene(); sc.add(q); q.frustumCulled = false;
    const vs = `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`, M = (u, f) => new THREE.ShaderMaterial({ uniforms: u, vertexShader: vs, fragmentShader: 'varying vec2 vUv;' + f, depthTest: false, depthWrite: false });
    const bp = M({ t: { value: null }, px: { value: new THREE.Vector2() } }, `uniform sampler2D t; uniform vec2 px; void main(){ vec3 c=vec3(0.); for(int x=-1;x<2;x++)for(int y=-1;y<2;y++) c+=texture2D(t,vUv+vec2(x,y)*px*1.4).rgb; c/=9.; float m=max(c.r,max(c.g,c.b)); gl_FragColor=vec4(c*smoothstep(.62,1.05,m),1.); }`);
    const bl = M({ t: { value: null }, d: { value: new THREE.Vector2() } }, `uniform sampler2D t; uniform vec2 d; void main(){ vec3 c=texture2D(t,vUv).rgb*.2; c+=(texture2D(t,vUv+d*1.4).rgb+texture2D(t,vUv-d*1.4).rgb)*.17; c+=(texture2D(t,vUv+d*3.3).rgb+texture2D(t,vUv-d*3.3).rgb)*.12; c+=(texture2D(t,vUv+d*5.6).rgb+texture2D(t,vUv-d*5.6).rgb)*.08; c+=(texture2D(t,vUv+d*8.5).rgb+texture2D(t,vUv-d*8.5).rgb)*.035; gl_FragColor=vec4(c,1.); }`);
    const G = { t: { value: null }, b: { value: null }, uHurt: { value: 0 }, uFadeB: { value: 0 }, uSat: { value: 1.08 }, uCon: { value: 1.14 }, uExp: { value: 1.0 }, uSplit: { value: 1 } };
    const fin = M(G, `uniform sampler2D t,b; uniform float uHurt,uFadeB,uSat,uCon,uExp,uSplit;
      void main(){ vec3 c=texture2D(t,vUv).rgb*uExp; float l=dot(c,vec3(.3,.59,.11));
        c=mix(vec3(l),c,uSat); c*=mix(vec3(1.),mix(vec3(.62,1.10,.98),vec3(1.04,.94,1.10),smoothstep(.02,.34,l)),uSplit);
        c=max(c,0.); c=.42*pow(c/.42,vec3(uCon)); c+=texture2D(b,vUv).rgb*vec3(.42,.42,.55);
        vec2 q=vUv-.5; float v=1.-dot(q,q)*.55; c*=v; c=mix(c,vec3(.45,.02,.10)*(.4+l),uHurt*smoothstep(.15,.65,length(q))); gl_FragColor=vec4(c*(1.-uFadeB),1.); }`);
    const pass = (m, rt) => { q.material = m; renderer.setRenderTarget(rt); renderer.render(sc, cam); };
    return {
      G, size(w, h) { main.setSize(w, h); a.setSize(w >> 2, h >> 2); b.setSize(w >> 2, h >> 2); },
      render(scene, camera, over) {
        renderer.setRenderTarget(main); renderer.autoClear = true; renderer.render(scene, camera);
        if (over) { renderer.autoClear = false; renderer.clearDepth(); renderer.render(over.scene, over.camera); renderer.autoClear = true; }
        bp.uniforms.t.value = main.texture; bp.uniforms.px.value.set(1 / main.width, 1 / main.height); pass(bp, a);
        for (let i = 0; i < 2; i++) { const s = 1 + i * 1.6; bl.uniforms.t.value = a.texture; bl.uniforms.d.value.set(s / a.width, 0); pass(bl, b); bl.uniforms.t.value = b.texture; bl.uniforms.d.value.set(0, s / a.height); pass(bl, a); }
        G.t.value = main.texture; G.b.value = a.texture; pass(fin, null);
      }
    };
  }
  /* carregamento: texturas via fetch + ImageBitmap, malhas em JSON */
  let base = 'assets/', got = 0, onBytes = null; const seen = {};
  async function get(n) {
    const r = await fetch(base + n); if (!r.ok) throw new Error(n + ' ' + r.status); if (!r.body || !onBytes) return r.blob();
    const rd = r.body.getReader(), parts = []; for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); got += value.length; onBytes(got); } return new Blob(parts);
  }
  async function tex(name, o = {}) {
    const bmp = await createImageBitmap(await get(name), { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
    const t = new THREE.Texture(bmp); t.flipY = false; t.wrapS = t.wrapT = o.clamp ? THREE.ClampToEdgeWrapping : THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = o.nomip ? THREE.LinearFilter : THREE.LinearMipmapLinearFilter; t.generateMipmaps = !o.nomip; t.anisotropy = o.aniso ?? 4; t.needsUpdate = true; return t;
  }
  const json = async n => JSON.parse(await (await get(n)).text());
  function geom(d) {
    const g = new THREE.BufferGeometry(), F = (a, n) => new THREE.BufferAttribute(new Float32Array(a), n);
    g.setAttribute('position', F(d.p, 3)); g.setAttribute('normal', F(d.n, 3)); g.setAttribute('uv', F(d.uv, 2)); if (d.g) g.setAttribute('glow', F(d.g, 1)); if (d.c) g.setAttribute('color', F(d.c, 3)); g.setIndex(d.i);
    if (d.j && d.j.length) { const n = d.p.length / 3, j = new Uint16Array(n * 4), w = new Float32Array(n * 4); for (let i = 0; i < n; i++) { j[i * 4] = d.j[i * 2]; j[i * 4 + 1] = d.j[i * 2 + 1]; w[i * 4] = d.w[i * 2]; w[i * 4 + 1] = d.w[i * 2 + 1]; } g.setAttribute('skinIndex', new THREE.BufferAttribute(j, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(w, 4)); }
    return g;
  }
  function geomW(d) {
    const g = new THREE.BufferGeometry(), F = (a, n, k) => { const f = new Float32Array(a.length); for (let i = 0; i < f.length; i++) f[i] = a[i] * k; return new THREE.BufferAttribute(f, n); };
    g.setAttribute('position', F(d.p, 3, .01)); g.setAttribute('normal', F(d.n, 3, .02)); g.setAttribute('uv', F(d.uv, 2, .005)); g.setAttribute('ao', F(d.c, 1, .02)); if (d.g) g.setAttribute('glow', F(d.g, 1, .05)); g.setIndex(d.i); return g;
  }
  async function loadChar(name) { return seen[name] ??= (async () => { const [d, t] = await Promise.all([json(name + '.json'), tex(name + '.jpg', { aniso: 8 })]); return { d, g: geom(d), t }; })(); }
  const qa = new THREE.Quaternion(), qb = new THREE.Quaternion();
  class Char {
    constructor(k, o = {}) {
      this.d = k.d; this.mat = charMat(k.t, o); this.root = new THREE.Group(); this.bones = {}; const bs = k.d.bones.map(([n]) => { const b = new THREE.Bone(); b.name = n; this.bones[n] = b; return b; });
      k.d.bones.forEach(([n, p, h], i) => { const q = p >= 0 ? k.d.bones[p][2] : [0, 0, 0]; bs[i].position.set(h[0] - q[0], h[1] - q[1], h[2] - q[2]); if (p >= 0) bs[p].add(bs[i]); });
      this.list = bs; this.base = bs[0].position.clone(); this.mesh = new THREE.SkinnedMesh(k.g, this.mat); this.mesh.add(bs[0]); this.mesh.updateMatrixWorld(true); this.mesh.bind(new THREE.Skeleton(bs)); this.mesh.frustumCulled = false; this.root.add(this.mesh);
      this.cur = null; this.t = 0; this.prev = null; this.mixT = 1; this.speed = 1; this.done = false; this.add = {};
    }
    play(n, o = {}) { if (!this.d.anims[n]) n = 'idle'; if (this.cur === n && !o.force) return; this.prev = this.pose(); this.mixT = 0; this.mixD = o.mix ?? .18; this.cur = n; this.t = o.at ?? 0; this.speed = o.speed ?? 1; this.done = false; }
    pose() { return this.list.map(b => b.quaternion.clone()); }
    update(dt) {
      const a = this.d.anims[this.cur]; if (!a) return; this.t += dt * this.speed; this.mixT = Math.min(1, this.mixT + dt / (this.mixD || .18)); let p = this.t / a.d; if (a.loop) p %= 1; else if (p >= 1) { p = 1; this.done = true; } this.p = p;
      const f = p * a.n, i = Math.min(a.n - 1, Math.floor(f)), k = f - i;
      this.list.forEach((b, x) => { const q = a.q[x]; if (q) { qa.fromArray(q, i * 4); qb.fromArray(q, i * 4 + 4); qa.slerp(qb, k); } else qa.identity(); if (this.mixT < 1 && this.prev) { b.quaternion.copy(this.prev[x]).slerp(qa, this.mixT); } else b.quaternion.copy(qa); const e = this.add[b.name]; if (e) b.quaternion.multiply(e); });
      const r = a.r; this.list[0].position.set(this.base.x + r[i * 3] * (1 - k) + r[i * 3 + 3] * k, this.base.y + r[i * 3 + 1] * (1 - k) + r[i * 3 + 4] * k, this.base.z + r[i * 3 + 2] * (1 - k) + r[i * 3 + 5] * k);
    }
  }
  function setPoints(list) { for (let i = 0; i < NP; i++) { const l = list[i]; if (l) { U.uPP.value[i].set(l.p.x, l.p.y, l.p.z, l.r); U.uPC.value[i].set(l.c[0] * l.k, l.c[1] * l.k, l.c[2] * l.k); } else { U.uPP.value[i].set(0, -99, 0, 1); U.uPC.value[i].set(0, 0, 0); } } }
  return { U, NP, charMat, worldMat, skyMesh, addSprite, makePost, tex, json, geom, geomW, loadChar, Char, setPoints, set base(b) { base = b; }, set onBytes(f) { onBytes = f; }, V3, C };
})();
