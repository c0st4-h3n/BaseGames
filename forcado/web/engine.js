/* Motor visual de Forcado. Tudo em espaço gama, como nos jogos de 1999-2001:
   textura borrada (bilinear) x luz por vértice, névoa colorida, sombras que puxam para o verde e luzes para o violeta. */
'use strict';
const ENG = (() => {
  THREE.ColorManagement.enabled = false;
  const V3 = (x, y, z) => new THREE.Vector3(x, y, z), C = (r, g, b) => new THREE.Vector3(r, g, b);
  const NP = 8;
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
  /* personagens: iluminação de Gouraud, com a cor de cada peça reforçada para não se perder na luz. A lanterna do jogador pinta de verde o lado esquerdo; a lua, de violeta o direito. */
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
      void main(){ vec3 t=texture2D(map,vUv).rgb; float d=texture2D(uDet,vUv*5.).r*2.; vec3 s=max(mix(vec3(dot(t,vec3(.33))),t,1.7),0.); vec3 c=cap(s*mix(vec3(dot(vL,vec3(.33))),vL,.88)*2.15*mix(1.,d,.26),.33); c=mix(c,t*1.18*uGlow,vG); c+=uFlash*vec3(.9,.35,.45)*(t+.25);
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
        mat4 mm=modelMatrix;
        #ifdef USE_INSTANCING
        mm=mm*instanceMatrix;
        #endif
        vec4 w=mm*vec4(position,1.); w.x+=uSway*sin(uTime*1.3+w.x*.7+w.z*.5)*uv.y*.06; vN=mat3(mm)*normal;
        #ifdef USE_INSTANCING
        if(uSway>0.){ vec2 d=w.xz-cameraPosition.xz; float r=length(d)+1e-3, q=smoothstep(1.7,.25,r)*clamp((w.y-mm[3].y)*1.4,0.,1.); w.xz+=d/r*q*(1.5-min(r,1.5))*.95; w.y=mix(w.y,mm[3].y+.12,q*.72); vC*=mix(.62,1.,smoothstep(.0,.9,w.y-mm[3].y))*mix(.72,1.,smoothstep(1.5,9.,r)); }
        #endif
        vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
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
  /* chão do mundo aberto: calçada, terra, trilha, mata e rocha num material só. mx = trilha, calçada, rocha, sombra. tin = tinta (128 = 1). A rocha é projetada também de lado, para a encosta não esticar */
  function chaoMat(q) {
    return new THREE.ShaderMaterial({
      uniforms: { ...U, tC: { value: q.c }, tT: { value: q.t }, tR: { value: q.r }, tM: { value: q.m }, tP: { value: q.p } },
      vertexShader: `attribute vec4 mx; attribute vec4 tin; varying vec2 vUv; varying vec3 vN,vW; varying vec4 vM; varying vec3 vT; varying float vH; void main(){ vUv=uv; vM=mx; vT=tin.rgb*1.9922; vH=position.y; vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; vN=normal; gl_Position=projectionMatrix*viewMatrix*w; }`,
      fragmentShader: `uniform sampler2D tC,tT,tR,tM,tP; varying vec2 vUv; varying vec3 vN,vW; varying vec4 vM; varying vec3 vT; varying float vH; ${LIGHT} ${CAP} ${FOG}
      void main(){ vec3 n=normalize(vN); float u=smoothstep(.12,.88,vM.y), b=mix(.3,2.1,u);
        vec3 a=texture2D(tR,vUv,b).rgb*vec3(1.,.9,1.), g=texture2D(tM,vUv*1.3,b).rgb*vec3(1.,.9,1.);
        if(u>.001){ a=mix(a,texture2D(tC,vUv,b).rgb*vec3(.68,.58,.70),u); g=mix(g,texture2D(tT,vUv*1.3,b).rgb*vec3(.68,.58,.70),u); }
        vec3 t=mix(g,a,smoothstep(.36,.62,vM.x+(a.g-g.g)*.55));
        if(vM.z>.01){ vec3 r=mix(texture2D(tP,vec2(abs(n.x)>abs(n.z)?vUv.y:vUv.x,vH*.24),.3).rgb,texture2D(tP,vUv*1.15,.3).rgb,smoothstep(.55,.85,n.y))*vec3(1.02,.98,1.12); t=mix(t,r,smoothstep(.30,.62,vM.z+(r.g-g.g)*.8)); }
        vec3 l=mix(uGndC,uSkyC,n.y*.5+.5)*1.05 + uMoonC*max(0.,dot(n,uMoon))*.62 + vec3(.02,.12,.12)*max(0.,dot(n,normalize(vec3(-uMoon.x,.15,-uMoon.z)))) + pts(vW,n,.35);
        t*=.42+.58*smoothstep(-1.15,-.45,vH); gl_FragColor=vec4(fog(cap(t*vT*l*vM.w*2.3,.29),vW,1.),1.); }`      // perto da água o chão é molhado e escuro
    });
  }
  /* água parada: espelho escuro com nata por cima. uDesl põe a textura no lugar certo do mundo quando o plano acompanha o jogador */
  function aguaMat(map) {
    return new THREE.ShaderMaterial({
      uniforms: { ...U, map: { value: map }, uTint: { value: new THREE.Color(.5, .8, .9) }, uDesl: { value: new THREE.Vector2() } }, transparent: true, depthWrite: false,
      vertexShader: `uniform vec2 uDesl; varying vec3 vW; varying vec2 q; void main(){ vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; q=position.xz+uDesl; gl_Position=projectionMatrix*viewMatrix*w; }`,
      fragmentShader: `uniform sampler2D map; uniform vec3 uTint,uSkyT; uniform float uTime; varying vec3 vW; varying vec2 q; ${LIGHT} ${CAP} ${FOG}
      void main(){ vec2 o=vec2(sin(uTime*.23+q.y*.35),cos(uTime*.19+q.x*.31))*.05; float a=texture2D(map,q*.11+o,.4).g, b=texture2D(map,q*.037-o*.7+.4,.8).g, k=a*b; vec3 v=normalize(cameraPosition-vW); float f=pow(1.-max(0.,v.y),3.);
        vec3 n=normalize(vec3((a-.4)*.35,1.,(b-.4)*.35)), h=normalize(uMoon+v); float d=length(cameraPosition-vW); vec3 c=mix(vec3(.010,.026,.030),mix(uFogC,uFogC2,.7)*(1.05+.35*b),f*.9)+uTint*smoothstep(.12,.46,k)*(uSkyC*.8+uMoonC*.16)*.75*smoothstep(46.,8.,d); c+=uMoonC*pow(max(0.,dot(n,h)),42.)*.55; c+=pts(vW,n,.5)*.22;
        gl_FragColor=vec4(fog(c,vW,1.),mix(.80,.97,f)); }`
    });
  }
  function skyMesh(tex) {
    const m = new THREE.Mesh(new THREE.SphereGeometry(400, 48, 24), new THREE.ShaderMaterial({
      uniforms: { ...U, map: { value: tex }, uOff: { value: 0 } }, side: THREE.BackSide, depthWrite: false, depthTest: false,
      vertexShader: `varying vec3 d; void main(){ d=position; vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.); gl_Position=p.xyww; }`,
      fragmentShader: `uniform sampler2D map; uniform vec3 uSkyT; uniform float uTime,uOff; varying vec3 d; void main(){ vec3 n=normalize(d); float u=atan(n.x,-n.z)/6.2831853+uOff; float e=asin(clamp(n.y,-1.,1.))/1.5707963; float v=(e+.06)/1.06; vec2 dx=dFdx(vec2(n.x,n.z)); vec3 c=textureLod(map,vec2(u+uTime*.0006,clamp(v,.004,.996)),0.).rgb; gl_FragColor=vec4(c*uSkyT*1.12,1.); }`
    })); m.frustumCulled = false; m.renderOrder = -10; return m;
  }
  let mSombra, gSombra; function sombra(r = .6) { mSombra ??= new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, vertexShader: 'varying vec2 u; void main(){ u=uv*2.-1.; gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.); }', fragmentShader: 'varying vec2 u; void main(){ float d=dot(u,u); gl_FragColor=vec4(.01,.0,.03,.62*pow(max(0.,1.-d),1.6)); }' }); const m = new THREE.Mesh(gSombra ??= new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), mSombra); m.scale.set(r, 1, r); m.renderOrder = 1; return m; }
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
  const cedo = {}; const adianta = n => cedo[n] ??= get(n).catch(() => { delete cedo[n]; return null; });      // baixa antes da hora e guarda
  async function get(n) {
    const r = await fetch(base + n); if (!r.ok) throw new Error(n + ' ' + r.status); if (!r.body || !onBytes) return r.blob();
    const rd = r.body.getReader(), parts = []; for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); got += value.length; onBytes(got); } return new Blob(parts);
  }
  async function tex(name, o = {}) {
    const bmp = await createImageBitmap(await get(name), { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
    const t = new THREE.Texture(bmp); t.flipY = false; t.wrapS = t.wrapT = o.clamp ? THREE.ClampToEdgeWrapping : THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = o.nomip ? THREE.LinearFilter : THREE.LinearMipmapLinearFilter; t.generateMipmaps = !o.nomip; t.anisotropy = o.aniso ?? 4; t.needsUpdate = true; return t;
  }
  const json = async n => JSON.parse(await ((await cedo[n]) ?? await get(n)).text()), semEsse = new Set(), tenta = async n => { if (semEsse.has(n)) return null; try { return await json(n); } catch { semEsse.add(n); return null; } };      // tenta: arquivo que pode não existir
  function geom(d) {
    const g = new THREE.BufferGeometry(), F = (a, n) => new THREE.BufferAttribute(new Float32Array(a), n);
    g.setAttribute('position', F(d.p, 3)); g.setAttribute('normal', F(d.n, 3)); g.setAttribute('uv', F(d.uv, 2)); if (d.g) g.setAttribute('glow', F(d.g, 1)); if (d.c) g.setAttribute('color', F(d.c, 3)); g.setIndex(d.i);
    if (d.j && d.j.length) { const n = d.p.length / 3, j = new Uint16Array(n * 4), w = new Float32Array(n * 4); for (let i = 0; i < n; i++) { j[i * 4] = d.j[i * 2]; j[i * 4 + 1] = d.j[i * 2 + 1]; w[i * 4] = d.w[i * 2]; w[i * 4 + 1] = d.w[i * 2 + 1]; } g.setAttribute('skinIndex', new THREE.BufferAttribute(j, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(w, 4)); }
    return g;
  }
  function geomW(d) {
    const g = new THREE.BufferGeometry(), F = (a, n, k) => { const f = new Float32Array(a.length); for (let i = 0; i < f.length; i++) f[i] = a[i] * k; return new THREE.BufferAttribute(f, n); };
    g.setAttribute('position', F(d.p, 3, .01)); g.setAttribute('normal', F(d.n, 3, .02)); g.setAttribute('uv', F(d.uv, 2, .005)); g.setAttribute('ao', F(d.c, 1, .02)); if (d.g) g.setAttribute('glow', F(d.g, 1, .05)); g.setIndex(ArrayBuffer.isView(d.i) ? new THREE.BufferAttribute(d.i, 1) : d.i); return g;
  }
  const temAsset = n => !!seen[n];
  async function loadChar(name) { return seen[name] ??= (async () => { const [d, t] = await Promise.all([json(name + '.json'), tex(name + '.jpg', { aniso: 8 })]); return { d, g: geom(d), t }; })(); }
  const qa = new THREE.Quaternion(), qb = new THREE.Quaternion();
  /* Personagem com esqueleto. Além das animações do Blender: molas (panos, orelhas, correntes), tranco ao apanhar, olhar e peças presas a ossos. */
  const eul = new THREE.Euler(), qm = new THREE.Quaternion(), qn = new THREE.Quaternion(), va = new THREE.Vector3(), vb = new THREE.Vector3(), vc = new THREE.Vector3();
  class Char {
    constructor(k, o = {}) {
      this.d = k.d; this.mat = charMat(k.t, o); this.root = new THREE.Group(); this.bones = {};
      const bs = k.d.bones.map(([n]) => { const b = new THREE.Bone(); b.name = n; this.bones[n] = b; return b; });
      k.d.bones.forEach(([n, p, h], i) => { const q = p >= 0 ? k.d.bones[p][2] : [0, 0, 0]; bs[i].position.set(h[0] - q[0], h[1] - q[1], h[2] - q[2]); if (p >= 0) bs[p].add(bs[i]); });
      this.list = bs; this.base = bs[0].position.clone(); this.mesh = new THREE.SkinnedMesh(k.g, this.mat); for (const b of bs) if (!b.parent) this.mesh.add(b); this.mesh.updateMatrixWorld(true); this.mesh.bind(new THREE.Skeleton(bs)); this.mesh.frustumCulled = false; this.root.add(this.mesh);
      this.cur = null; this.t = 0; this.p = 0; this.prev = null; this.prevR = null; this.mixT = 1; this.mixD = .18; this.speed = 1; this.done = false; this.add = {}; this.molas = []; this.tr = { x: 0, z: 0, vx: 0, vz: 0 };
      if (o.molas) for (const [n, m] of Object.entries(o.molas)) this.mola(n, m);
    }
    /* o: mix (s de transição), speed, at (s), force. Se a animação não existir, usa idle. */
    play(n, o = {}) { if (!this.d.anims[n]) n = 'idle'; if (this.cur === n && !o.force) { if (o.speed !== undefined) this.speed = o.speed; return; } this.prev = this.pose(); this.prevR = this.list[0].position.clone(); this.mixT = this.cur === null ? 1 : 0; this.mixD = o.mix ?? .18; this.cur = n; this.t = o.at ?? 0; this.speed = o.speed ?? 1; this.done = false; }
    tem(n) { return !!this.d.anims[n]; }
    dur(n) { return this.d.anims[n]?.d ?? 1; }
    pose() { return this.list.map(b => (b.userData.q ?? b.quaternion).clone()); }
    /* mola num osso: k rigidez, a amortecimento, g peso, f quanto obedece ao movimento, max graus */
    mola(n, m = {}) { const b = this.bones[n]; if (!b) return; const filho = this.list.find(x => x.parent === b); this.molas.push({ b, d: filho ? filho.position.clone() : new THREE.Vector3(0, -.3, 0), k: 60, a: 7, g: 0, f: 1, max: 60, p: null, v: new THREE.Vector3(), ...m }); }
    /* tranco: empurra tronco e cabeça na direção do golpe (radianos no mundo) sem parar a animação */
    tranco(yaw, f = 1) { const a = yaw - this.root.rotation.y; this.tr.vx += Math.cos(a) * f * 7; this.tr.vz -= Math.sin(a) * f * 7; }
    ponto(n, o, alvo = new THREE.Vector3()) { const b = this.bones[n] ?? this.list[0]; b.updateWorldMatrix(true, false); return alvo.set(...(o ?? [0, 0, 0])).applyMatrix4(b.matrixWorld); }
    prende(malha, n) { (this.bones[n] ?? this.list[0]).add(malha); return malha; }
    /* rosto: boca, olhos e caretas de web/rosto.js, postos antes do esqueleto. fixo: tempo exato em s (golpes guiados pela lógica) */
    update(dt, fixo) {
      const a = this.d.anims[this.cur]; if (!a) return; this.rosto?.quadro(dt); if (fixo !== undefined) this.t = fixo; else this.t += dt * this.speed; this.mixT = Math.min(1, this.mixT + dt / (this.mixD || .001)); let p = this.t / a.d; if (a.loop) p = ((p % 1) + 1) % 1; else if (p >= 1) { p = 1; this.done = true; } this.p = p;
      const f = p * a.n, i = Math.min(a.n - 1, Math.floor(f)), k = f - i, e = this.mixT * this.mixT * (3 - 2 * this.mixT), mis = this.mixT < 1 && this.prev, Q = a.s ?? 1;
      this.list.forEach((b, x) => { const q = a.q[x]; if (q) { qa.fromArray(q, i * 4).normalize(); qb.fromArray(q, i * 4 + 4).normalize(); qa.slerp(qb, k); } else qa.identity(); if (mis) qa.copy(qm.copy(this.prev[x]).slerp(qa, e)); (b.userData.q ??= new THREE.Quaternion()).copy(qa); b.quaternion.copy(qa); const s = this.add[b.name]; if (s) b.quaternion.multiply(s); });
      const r = a.r, L = (j) => (r[i * 3 + j] * (1 - k) + r[i * 3 + 3 + j] * k) * Q; va.set(this.base.x + L(0), this.base.y + L(1), this.base.z + L(2)); if (mis) va.lerpVectors(this.prevR, va, e); this.list[0].position.copy(va);
      const t = this.tr; if (t.x || t.z || t.vx || t.vz) { t.vx += (-t.x * 190 - t.vx * 15) * dt; t.vz += (-t.z * 190 - t.vz * 15) * dt; t.x += t.vx * dt; t.z += t.vz * dt; for (const [n, w] of [['chest', .75], ['head', -.35], ['hips', .25]]) { const b = this.bones[n]; if (b) b.quaternion.premultiply(qn.setFromEuler(eul.set(t.x * w, 0, t.z * w))); } }
      if (this.molas.length && dt > 0) this.fisica(Math.min(dt, .04));
    }
    fisica(dt) {
      this.root.updateMatrixWorld(true);
      for (const m of this.molas) { const b = m.b; b.updateWorldMatrix(false, false); va.copy(m.d).applyMatrix4(b.matrixWorld); if (!m.p || m.p.distanceToSquared(va) > 4) { m.p = va.clone(); m.v.set(0, 0, 0); continue; }
        m.v.addScaledVector(vb.subVectors(va, m.p), m.k * dt); m.v.y -= m.g * dt; m.v.multiplyScalar(Math.exp(-m.a * dt)); m.p.addScaledVector(m.v, dt); vc.setFromMatrixPosition(b.matrixWorld); const l = va.distanceTo(vc); vb.subVectors(m.p, vc); if (vb.lengthSq() < 1e-8) continue; vb.setLength(l); m.p.copy(vc).add(vb); va.sub(vc); const an = va.angleTo(vb), mx = m.max * Math.PI / 180;
        qa.setFromUnitVectors(va.normalize(), vb.normalize()); if (an > mx) { qa.slerp(qb.identity(), 1 - mx / an); } if (m.f < 1) qa.slerp(qb.identity(), 1 - m.f); b.parent.getWorldQuaternion(qm); b.getWorldQuaternion(qn); b.quaternion.copy(qm.invert().multiply(qa.multiply(qn))); b.updateMatrixWorld(true); } }
  }
  function setPoints(list) { for (let i = 0; i < NP; i++) { const l = list[i]; if (l) { U.uPP.value[i].set(l.p.x, l.p.y, l.p.z, l.r); U.uPC.value[i].set(l.c[0] * l.k, l.c[1] * l.k, l.c[2] * l.k); } else { U.uPP.value[i].set(0, -99, 0, 1); U.uPC.value[i].set(0, 0, 0); } } }
  return { U, NP, charMat, worldMat, chaoMat, aguaMat, tenta, adianta, skyMesh, addSprite, sombra, makePost, tex, json, geom, geomW, loadChar, temAsset, Char, setPoints, set base(b) { base = b; }, set onBytes(f) { onBytes = f; }, V3, C };
})();
