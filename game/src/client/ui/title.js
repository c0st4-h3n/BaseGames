// Cenário da tela de título: sol negro em eclipse com o Olho que se abre e segue o jogador (shader próprio, meia
// resolução, ~30 qps), mãos colossais e velas (imagens do title-art.js) e cinza caindo (CSS).
import { h } from './dom.js';
import { makeRng } from '../../shared/util.js';
import { HANDS, CANDLES } from './title-art.js';

const VS = 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}';
const FS = `precision highp float;
uniform vec2 uRes,uC,uLook;uniform float uR,uT,uOpen,uPow,uDim,uLine;
float h3(vec3 p){p=fract(p*.3183099+vec3(.1,.2,.3));p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
 return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fb(vec3 p){return n3(p)*.55+n3(p*2.1)*.29+n3(p*4.3)*.16;}
void main(){
 vec2 f=gl_FragCoord.xy,p=(f-uC)/uR;float r=length(p);vec2 d=p/max(r,1e-3);
 // vazio carmesim com nuvens iluminadas por trás
 float cl=fb(vec3(p*.55+vec2(uT*.012,0.),uT*.02)),c2=fb(vec3(p*1.3-vec2(uT*.02,3.),2.));
 vec3 col=vec3(.030,.010,.010)+vec3(.22,.028,.026)*pow(cl,2.6)*(1.6/(.7+r*.42))+vec3(.24,.12,.04)*pow(cl*c2*1.9,3.)*exp(-r*.32)*uPow;
 // estrelas que piscam em uníssono
 vec2 g=floor(f/7.);float s=h3(vec3(g,7.));vec2 q=fract(f/7.)-.5;col+=vec3(1.,.8,.5)*step(.9935,s)*smoothstep(.3,.0,length(q))*(.28+.4*pow(.5+.5*sin(uT*.7),6.))*smoothstep(1.3,3.,r);
 // coroa
 float n=fb(vec3(d*2.3,r*.75-uT*.07)),ray=pow(n3(vec3(d*6.5,uT*.05)),2.)*.8+pow(n3(vec3(d*17.,uT*.09+4.)),3.)*.6;
 float o=max(r-1.,0.),cor=exp(-o*mix(7.5,1.7,n))*(.45+ray*1.5);
 cor+=exp(-o*24.)*1.15;cor+=.16*exp(-o*1.05);
 float br=1.+.07*sin(uT*.8);
 vec3 gold=mix(vec3(.62,.22,.045),vec3(1.,.72,.30),clamp(cor*1.1,0.,1.));gold=mix(gold,vec3(1.,.95,.8),clamp(cor-1.05,0.,1.));
 col+=gold*cor*uPow*br;col+=vec3(.42,.02,.03)*exp(-o*.62)*.42*uPow;
 // cruz de luz fina: relicário
 col+=vec3(1.,.7,.3)*(exp(-abs(p.y)*46.)*exp(-abs(p.x)*.62)+exp(-abs(p.x)*46.)*exp(-abs(p.y)*.8))*.16*uPow;
 // disco
 float disc=smoothstep(1.+1.3/uR,1.-1.3/uR,r);vec3 in_=vec3(.008,.004,.004)+vec3(.09,.03,.012)*smoothstep(.80,1.,r)*uPow;
 // anel gravado
 float a=atan(p.y,p.x),tk=smoothstep(.055,.0,abs(fract(a*11.459)-.5)*1.);
 in_+=vec3(.75,.48,.17)*(smoothstep(.007,.0,abs(r-.90))*.55+tk*smoothstep(.905,.915,r)*smoothstep(.965,.955,r)*.6)*uPow;
 // o Olho
 float w=.74,xx=p.x/w,lid=.40*max(0.,1.-xx*xx)*uOpen,ed=step(abs(xx),1.);
 float up=lid-p.y,lo=p.y+lid*.92,ins=ed*smoothstep(0.,.012,min(up,lo));
 vec2 e=p-uLook*vec2(.19,.08)*uOpen;float er=length(e);vec2 ed2=e/max(er,1e-3);
 float fib=n3(vec3(ed2*8.,er*5.))*.6+n3(vec3(ed2*21.,er*3.))*.5;
 vec3 scl=vec3(.17,.028,.025)*(.5+.9*n3(vec3(p*8.,1.)))+vec3(.34,.07,.05)*pow(n3(vec3(p*vec2(5.,13.),3.)),4.);scl*=1.-.75*smoothstep(.2,.72,abs(p.x));
 float ir=.285;vec3 iris=mix(vec3(1.,.80,.36),vec3(.55,.20,.03),smoothstep(.09,ir,er))*(.35+1.05*fib);iris+=vec3(1.,.9,.6)*smoothstep(.03,.0,abs(er-.125))*.7;iris*=smoothstep(ir,ir-.035,er);
 vec3 ey=mix(scl,iris,smoothstep(ir+.008,ir-.004,er));ey*=smoothstep(.098,.112,er);
 ey+=vec3(1.,.96,.85)*smoothstep(.030,.012,length(e-vec2(-.085,.095)))*.95;
 ey*=.35+.65*smoothstep(0.,.17,up);ey+=vec3(1.,.55,.16)*.28*exp(-er*6.);
 in_=mix(in_,ey,ins*smoothstep(0.,.08,uOpen));
 float ln=min(abs(up),abs(lo));in_+=vec3(1.,.72,.32)*(smoothstep(.016,.002,ln)*1.1+exp(-ln*24.)*.32)*ed*smoothstep(1.02,.90,abs(xx))*uPow*uLine;
 // cílios de luz
 float la=smoothstep(.10,.0,abs(fract(p.x*9.+.5)-.5)),lh=.10+.05*cos(p.x*4.);in_+=vec3(.9,.6,.25)*la*ed*step(abs(xx),.93)*smoothstep(.02,.03,p.y-lid)*smoothstep(lh,lh-.03,p.y-lid)*.6*uOpen;
 // lágrima de sangue
 float ty=-lid*.92-p.y,tw=.016+.006*sin(p.y*30.+1.);in_+=vec3(.85,.04,.06)*smoothstep(tw,tw*.3,abs(p.x-.02))*smoothstep(0.,.02,ty)*smoothstep(.0,.2,1.-r)*(.55+.45*sin(uT*1.3+p.y*9.))*uOpen;
 col=mix(col,in_,disc);
 col*=uDim;col+=(h3(vec3(f,fract(uT)))-.5)/170.;
 gl_FragColor=vec4(max(col,0.),1.);}`;

export function createScene() {
  const cv = h('canvas.ts-sky'), hands = h('div.ts-hands', null, h('img', { src: HANDS, alt: '', draggable: false })), r = makeRng(9);
  const FL = [[14.1, 12, 1.1], [19.1, 34.1, 1], [27.7, 25, 1], [27.9, 51.7, 1.1], [37.5, 39.7, 1], [42.3, 59.2, .9], [48.9, 49.9, .9], [56.6, 61.9, .9], [63.9, 56.2, .8], [71.7, 66.2, .8], [5, 45, 1], [79.7, 62.7, .7], [87.8, 68.5, .7]];
  const candles = (c) => h('div.ts-candles.' + c, null, h('img', { src: CANDLES, alt: '', draggable: false }), FL.map(([x, y, s], i) => h('i', { style: { left: x + '%', top: y + '%', '--s': String(s), '--d': (1.1 + r() * 1.5).toFixed(2) + 's', '--w': (-r() * 3).toFixed(2) + 's' } })));
  const motes = h('div.motes', null, Array.from({ length: 30 }, (_, i) => h('i' + (i % 5 === 0 ? '.pt' : i % 3 === 0 ? '.gd' : ''), { style: { left: (r() * 110 - 5).toFixed(1) + '%', '--s': (1.6 + r() * 2.6).toFixed(1) + 'px', '--d': (13 + r() * 16).toFixed(1) + 's', '--w': (-r() * 29).toFixed(1) + 's', '--x': ((r() - .5) * 220).toFixed(0) + 'px' } })));
  const el = h('div.ts', null, cv, h('div.ts-sun0'), hands, candles('a'), candles('b'), h('div.ts-fade'), motes);
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let gl = null, U = {}, alive = true, mode = 'title', W = 0, H = 0, S = 1, last = 0, t = 4, open = 0, want = 0, line = 1, pow = .12, powT = .12, lx = 0, ly = 0, tx = 0, ty = 0, idle = 0, blink = 6, cur = null, anchor = null;
  try {
    gl = cv.getContext('webgl', { alpha: false, antialias: false, depth: false, powerPreference: 'low-power' });
    if (gl) {
      const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; }, pr = gl.createProgram();
      gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr);
      if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(pr) || 'shader');
      gl.useProgram(pr); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.bindAttribLocation(pr, 0, 'a'); const loc = gl.getAttribLocation(pr, 'a'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
      for (const k of ['uRes', 'uC', 'uLook', 'uR', 'uT', 'uOpen', 'uPow', 'uDim', 'uLine']) U[k] = gl.getUniformLocation(pr, k);
    }
  } catch (e) { console.warn('[ui] céu do título sem shader', e); gl = null; }
  if (!gl) { cv.hidden = true; el.classList.add('flat'); }

  /** Posição do sol (px CSS) para cada modo e orientação. */
  function place() {
    const port = H > W, low = H < 540 && !port;
    if (mode === 'title') { const R = port ? Math.min(W * .235, H * .125) : Math.min(H * .19, W * .12); return { x: W / 2, y: H * (port ? .445 : low ? .47 : .455), R, dim: 1 }; }
    const b = anchor?.getBoundingClientRect(), v = b && b.width ? b : { left: 0, top: 0, width: W, height: H * .5 };
    return { x: v.left + v.width / 2, y: v.top + v.height * (mode === 'near' ? .42 : .45), R: Math.min(v.width * .35, v.height * .40), dim: mode === 'near' ? .6 : .68 };
  }
  function size() {
    W = el.clientWidth || innerWidth; H = el.clientHeight || innerHeight; const px = W * H; S = Math.min(devicePixelRatio || 1, Math.max(.5, Math.min(1, Math.sqrt(420000 / px))));
    if (gl) { cv.width = Math.round(W * S); cv.height = Math.round(H * S); gl.viewport(0, 0, cv.width, cv.height); }
  }
  function layout(p) { const k = p.R / 190; hands.style.transform = `translate3d(${(p.x - 600 * k).toFixed(1)}px,${(p.y - 232 * k).toFixed(1)}px,0) scale(${k.toFixed(4)})`; el.style.setProperty('--sx', p.x + 'px'); el.style.setProperty('--sy', p.y + 'px'); el.style.setProperty('--sr', p.R + 'px'); }
  const look = (e) => { const p = cur; if (!p) return; tx = Math.max(-1, Math.min(1, (e.clientX - p.x) / (W * .4))); ty = Math.max(-1, Math.min(1, -(e.clientY - p.y) / (H * .4))); idle = 3.5; };
  addEventListener('pointermove', look); addEventListener('pointerdown', look);

  function frame(now) {
    if (!alive) return; requestAnimationFrame(frame);
    const dt = (now - last) / 1000; if (dt < .03 && W) return; last = now; const d = Math.min(.1, dt || 0);
    if (!W || el.clientWidth !== W || el.clientHeight !== H) { size(); cur = null; }
    const to = place(), e = 1 - Math.exp(-d * 2.6); if (!cur) cur = { ...to }; else for (const k in to) cur[k] += (to[k] - cur[k]) * e;
    layout(cur); t += d; pow += (powT - pow) * (1 - Math.exp(-d * 1.8));
    if ((idle -= d) < 0) { idle = 2.2 + Math.random() * 3.5; tx = (Math.random() - .5) * 1.5; ty = (Math.random() - .6) * 1.1; }
    const le = 1 - Math.exp(-d * 5); lx += (tx - lx) * le; ly += (ty - ly) * le;
    if (want && (blink -= d) < 0) blink = 4 + Math.random() * 6; const bl = blink < .32 ? Math.abs(blink / .16 - 1) : 1;
    { const w = mode === 'title' ? want : 0; open += (w - open) * (1 - Math.exp(-d * (w ? 1.5 : 3))); line += ((mode === 'title' ? 1 : 0) - line) * (1 - Math.exp(-d * 3)); }
    if (gl) { gl.uniform2f(U.uRes, cv.width, cv.height); gl.uniform2f(U.uC, cur.x * S, (H - cur.y) * S); gl.uniform1f(U.uR, cur.R * S); gl.uniform2f(U.uLook, lx, ly); gl.uniform1f(U.uT, calm ? 4 : t); gl.uniform1f(U.uOpen, Math.max(0, open * bl)); gl.uniform1f(U.uPow, pow); gl.uniform1f(U.uDim, cur.dim); gl.uniform1f(U.uLine, line); gl.drawArrays(gl.TRIANGLES, 0, 3); }
  }
  requestAnimationFrame(frame);
  return {
    el, setMode(m, a) { mode = m; if (a) anchor = a; el.dataset.mode = m; },
    /** Carregamento 0..1: a coroa cresce; pronto = o Olho se abre. */
    progress(p) { powT = .14 + p * .86; }, awake() { powT = 1; want = 1; blink = 5; },
    shut() { want = 0; }, dispose() { alive = false; removeEventListener('pointermove', look); removeEventListener('pointerdown', look); try { gl?.getExtension('WEBGL_lose_context')?.loseContext(); } catch { /* ok */ } },
  };
}
