/* ---------- camada 2D: balões, onomatopeias, efeitos ---------- */
const v3=new T.Vector3();let OFF=[0,0,0];
function scr(o,dy=0){o.getWorldPosition(v3);v3.y+=dy;v3.project(cam);return [(v3.x*.5+.5)*W,(-v3.y*.5+.5)*H]}
function scrP(x,y,z){v3.set(x,y,z).project(cam);return [(v3.x*.5+.5)*W,(-v3.y*.5+.5)*H,v3.z]}
function scrL(x,y,z){return scrP(x+OFF[0],y+OFF[1],z+OFF[2])}
function txt(s,cx,cy,size,rot=0,fill='#ffd23f',sh='#16161d'){fx.save();fx.translate(cx,cy);fx.rotate(rot);fx.font=`${size}px Bangers, Nunito, sans-serif`;fx.textAlign='center';fx.textBaseline='middle';fx.lineJoin='round';fx.lineWidth=size*.2;fx.strokeStyle='#16161d';fx.fillStyle=sh;fx.fillText(s,size*.07,size*.07);fx.strokeText(s,0,0);fx.fillStyle=fill;fx.fillText(s,0,0);fx.restore()}
function sfx(s,cx,cy,size,rot,fill,sh,lt,dur=.9){if(lt<0||lt>dur)return;const p=lt<.12?.4+lt/.12*.75:1.15-.15*sm(.12,.3,lt);fx.save();fx.globalAlpha=1-sm(dur-.2,dur,lt);fx.translate(cx,cy);fx.scale(p,p);txt(s,0,0,size,rot,fill,sh);fx.restore()}
function star(cx,cy,n,r1,r2,rot){fx.beginPath();for(let i=0;i<n*2;i++){const a=rot+i*Math.PI/n,r=i%2?r2:r1;fx.lineTo(cx+Math.cos(a)*r,cy+Math.sin(a)*r)}fx.closePath()}
function rays(cx,cy,col,alpha,rot,inner=120){fx.save();const R2=2200;fx.globalAlpha=alpha;fx.fillStyle=col;for(let i=0;i<18;i++){const a=rot+i/18*Math.PI*2;fx.beginPath();fx.moveTo(cx+Math.cos(a)*inner,cy+Math.sin(a)*inner);fx.lineTo(cx+Math.cos(a-.07)*R2,cy+Math.sin(a-.07)*R2);fx.lineTo(cx+Math.cos(a+.07)*R2,cy+Math.sin(a+.07)*R2);fx.closePath();fx.fill()}fx.restore()}
function wrap(s,maxw,size){fx.font=`${size}px Bangers, Nunito, sans-serif`;const ws=s.split(' '),ls=[];let l='';for(const w of ws){const tt=l?l+' '+w:w;if(fx.measureText(tt).width>maxw&&l){ls.push(l);l=w}else l=tt}ls.push(l);return ls}
function bubble(s,ax,ay,o={}){const size=o.size||74,lines=wrap(s,o.maxw||640,size),lh=size*1.05;fx.font=`${size}px Bangers, Nunito, sans-serif`;
  const tw=Math.max(...lines.map(l=>fx.measureText(l).width)),bw=tw+size*1.4,bh=lines.length*lh+size*.9;
  const sc=o.pop!==undefined?o.pop:1;const bx=clamp(o.x??ax,bw/2+30,W-bw/2-30),by=o.y??(ay-bh/2-130);
  fx.save();fx.translate(bx,by);fx.scale(sc,sc);fx.translate(-bx,-by);
  fx.lineWidth=10;fx.strokeStyle='#16161d';fx.fillStyle=o.fill||'#ffffff';
  fx.beginPath();fx.ellipse(bx,by,bw/2,bh/2,0,0,7);fx.fill();fx.stroke();
  fx.beginPath();const tx0=bx+(ax-bx)*.25;fx.moveTo(tx0-34,by+bh/2-14);fx.lineTo(ax,ay-30);fx.lineTo(tx0+30,by+bh/2-10);fx.closePath();fx.fill();fx.stroke();
  fx.beginPath();fx.ellipse(bx,by,bw/2-6,bh/2-6,0,0,7);fx.fill();
  fx.fillStyle=o.ink||'#16161d';fx.textAlign='center';fx.textBaseline='middle';lines.forEach((l,i)=>fx.fillText(l,bx,by+(i-(lines.length-1)/2)*lh+4));fx.restore()}
function narrBox(s,x=60,y=110,a=1,col='#ffd23f'){if(a<=0)return;fx.font='62px Bangers, Nunito, sans-serif';const w=fx.measureText(s).width+64;fx.save();fx.globalAlpha=a;fx.translate(x,y);fx.rotate(-.02);fx.translate(0,(1-a)*-30);fx.fillStyle=col;fx.strokeStyle='#16161d';fx.lineWidth=8;fx.fillRect(0,0,w,96);fx.strokeRect(0,0,w,96);fx.fillStyle='#16161d';fx.textBaseline='middle';fx.textAlign='left';fx.fillText(s,32,52);fx.restore()}
function speedLines(cx,cy,t,dens=90,alpha=.85,inner=420){let s2=Math.floor(t*14)*97+13;const r=()=>{s2=(s2*16807)%2147483647;return s2/2147483647};fx.fillStyle=`rgba(22,22,29,${alpha})`;
  for(let i=0;i<dens;i++){const a=r()*Math.PI*2,ri=inner+r()*260,w=.004+r()*.012;fx.beginPath();fx.moveTo(cx+Math.cos(a)*ri,cy+Math.sin(a)*ri);fx.lineTo(cx+Math.cos(a-w)*2600,cy+Math.sin(a-w)*2600);fx.lineTo(cx+Math.cos(a+w)*2600,cy+Math.sin(a+w)*2600);fx.closePath();fx.fill()}}
function vlines(t,alpha=.5,col='255,255,255',n=40){let s2=Math.floor(t*12)*31+7;const r=()=>{s2=(s2*16807)%2147483647;return s2/2147483647};fx.fillStyle=`rgba(${col},${alpha})`;for(let i=0;i<n;i++){const x=r()*W,y=r()*H,l=200+r()*500;fx.fillRect(x,y,3+r()*4,l)}}
function vignette(a,c='0,0,0'){const g=fx.createRadialGradient(W/2,H*.48,H*.22,W/2,H*.5,H*.78);g.addColorStop(0,`rgba(${c},0)`);g.addColorStop(1,`rgba(${c},${a})`);fx.fillStyle=g;fx.fillRect(0,0,W,H)}
function flash(a,c='255,255,255'){if(a<=0)return;fx.fillStyle=`rgba(${c},${a})`;fx.fillRect(0,0,W,H)}
function sparkles(cx,cy,t,col,n=22,d0=160,d1=360,sz=26){let s2=3;const r=()=>{s2=(s2*16807)%2147483647;return s2/2147483647};for(let i=0;i<n;i++){const a=r()*Math.PI*2,d=d0+r()*d1,tw=(Math.sin(t*6+i*1.7)+1)/2;star(cx+Math.cos(a)*d,cy+Math.sin(a)*d,4,sz*tw+6,8*tw+3,0);fx.fillStyle=col;fx.fill();fx.lineWidth=4;fx.strokeStyle='#16161d';fx.stroke()}}
function embers(cx,cy,t,n=40,spread=260,h=900){let s2=29;const r=()=>{s2=(s2*16807)%2147483647;return s2/2147483647};for(let i=0;i<n;i++){const sp=120+r()*260,ph=r()*10,u=((t*sp/h)+ph)%1;const x=cx+(r()-.5)*spread+Math.sin(t*2+i)*40*u,y=cy-u*h;const s=(1-u)*(6+r()*8);fx.globalAlpha=1-u;fx.fillStyle=i%3?'#ffb347':'#ffe066';fx.beginPath();fx.arc(x,y,s,0,7);fx.fill()}fx.globalAlpha=1}
function rain(t,a=.5){let s2=Math.floor(t*20)*13+3;const r=()=>{s2=(s2*16807)%2147483647;return s2/2147483647};fx.strokeStyle=`rgba(200,215,255,${a})`;fx.lineWidth=3;fx.beginPath();for(let i=0;i<140;i++){const x=r()*W*1.2,y=r()*H;fx.moveTo(x,y);fx.lineTo(x-30,y+120)}fx.stroke()}
function bolt(seed,x0,y0,y1,a){if(a<=0)return;let s2=seed;const r=()=>{s2=(s2*16807)%2147483647;return s2/2147483647};const pts=[[x0,y0]];let x=x0;for(let y=y0;y<y1;y+=60+r()*60){x+=(r()-.5)*160;pts.push([x,y])}
  fx.save();fx.globalAlpha=a;fx.lineJoin='round';[[34,'#16161d'],[20,'#fff6a0'],[8,'#ffffff']].forEach(([w,c])=>{fx.lineWidth=w;fx.strokeStyle=c;fx.beginPath();pts.forEach(([a2,b],i)=>i?fx.lineTo(a2,b):fx.moveTo(a2,b));fx.stroke()});fx.restore()}
function letterbox(a){if(a<=0)return;fx.fillStyle='#0c0a14';const h=150*a;fx.fillRect(0,0,W,h);fx.fillRect(0,H-h,W,h)}
function zzz(cx,cy,t){for(let i=0;i<3;i++){const u=((t*.6)+i/3)%1;fx.globalAlpha=1-u;txt('Z',cx+u*80+i*10,cy-u*200,50+i*16,.2,'#c9e0ff','#16161d')}fx.globalAlpha=1}

/* ---------- amigos imaginários: desenho a giz de cera, 2D, com "line boil" ---------- */
const CPAT=new Map();
function cpat(x,col){let m=CPAT.get(x);if(!m){m={};CPAT.set(x,m)}if(m[col])return m[col];const c=document.createElement('canvas');c.width=c.height=72;const q=c.getContext('2d');q.fillStyle=col;q.fillRect(0,0,72,72);let sd=17;const r=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};q.globalCompositeOperation='destination-out';for(let i=0;i<420;i++){q.fillStyle=`rgba(0,0,0,${.25+r()*.6})`;q.fillRect(r()*72,r()*72,1+r()*3,1+r()*1.2)}return m[col]=x.createPattern(c,'repeat')}
let JS=1;const jr=()=>{JS=(JS*16807)%2147483647;return JS/2147483647-.5};let GA=1;
function ellP(cx,cy,rx,ry,n=28,wob=0,ph=0){const p=[];for(let i=0;i<n;i++){const a=i/n*Math.PI*2,k=1+wob*Math.sin(a*3+ph)+wob*.6*Math.sin(a*5+ph*2);p.push([cx+Math.cos(a)*rx*k,cy+Math.sin(a)*ry*k])}return p}
function spiralP(cx,cy,r0,r1,turns){const p=[],n=Math.floor(turns*18);for(let i=0;i<=n;i++){const u=i/n,a=u*turns*Math.PI*2;const r=r0+(r1-r0)*u;p.push([cx+Math.cos(a)*r,cy+Math.sin(a)*r])}return p}
function cStroke(x,pts,col,w,closed=false,j=2.4){x.lineCap='round';x.lineJoin='round';const pt=cpat(x,col);for(let p=0;p<2;p++){x.strokeStyle=pt;x.lineWidth=w*(p?.55:1);x.globalAlpha=GA*(p?.75:.95);x.beginPath();pts.forEach(([a,b],i)=>{const px=a+jr()*j*(p+1),py=b+jr()*j*(p+1);i?x.lineTo(px,py):x.moveTo(px,py)});if(closed)x.closePath();x.stroke()}x.globalAlpha=GA}
function cFill(x,pts,col,dens=8,ang=.7,al=.9){let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;pts.forEach(([a,b])=>{x0=Math.min(x0,a);y0=Math.min(y0,b);x1=Math.max(x1,a);y1=Math.max(y1,b)});
  x.save();x.beginPath();pts.forEach(([a,b],i)=>i?x.lineTo(a,b):x.moveTo(a,b));x.closePath();x.clip();
  x.globalAlpha=GA*al*.35;x.fillStyle=cpat(x,col);x.fill();
  const cx=(x0+x1)/2,cy=(y0+y1)/2,R=Math.hypot(x1-x0,y1-y0)/2+6;x.translate(cx,cy);x.rotate(ang);x.strokeStyle=cpat(x,col);x.lineWidth=dens*1.55;x.lineCap='round';x.globalAlpha=GA*al;x.beginPath();let d=1;for(let y=-R;y<=R;y+=dens){x.lineTo(-R*d+jr()*5,y+jr()*3);x.lineTo(R*d+jr()*5,y+dens*.5+jr()*3);d=-d}x.stroke();x.restore();x.globalAlpha=GA}
function cDot(x,cx,cy,r,col){x.fillStyle=col;x.globalAlpha=GA;x.beginPath();x.arc(cx+jr()*1.5,cy+jr()*1.5,r,0,7);x.fill()}
function cEye(x,cx,cy,r,look,line,blink=0){const e=ellP(cx,cy,r,r*(1-blink*.9),18);x.fillStyle='#ffffff';x.globalAlpha=GA;x.beginPath();e.forEach(([a,b],i)=>i?x.lineTo(a,b):x.moveTo(a,b));x.closePath();x.fill();cStroke(x,e,line,Math.max(5,r*.28),true,1.6);if(blink<.6){cDot(x,cx+look[0]*r*.38,cy+look[1]*r*.38,r*.46,'#16161d');cDot(x,cx+look[0]*r*.38+r*.16,cy+look[1]*r*.38-r*.18,r*.15,'#ffffff')}}
function arm(x,sx,sy,ex,ey,hx,hy,col,w){cStroke(x,[[sx,sy],[ex,ey],[hx,hy]],col,w);const a=Math.atan2(hy-ey,hx-ex);[-.7,0,.7].forEach(d=>cStroke(x,[[hx,hy],[hx+Math.cos(a+d)*w*1.6,hy+Math.sin(a+d)*w*1.6]],col,w*.7))}
function mouthP(x,expr,cx,cy,w,line,tooth){if(expr==='uau'||expr==='medo2'){const m=ellP(cx,cy+6,w*.28,w*.36,14);x.fillStyle='#4a1030';x.globalAlpha=GA;x.beginPath();m.forEach(([a,b],i)=>i?x.lineTo(a,b):x.moveTo(a,b));x.fill();cStroke(x,m,line,6,true);return}
  if(expr==='medo'){cStroke(x,[[cx-w*.5,cy+8],[cx-w*.25,cy],[cx,cy+8],[cx+w*.25,cy],[cx+w*.5,cy+8]],line,6);return}
  if(expr==='triste'){cStroke(x,[[cx-w*.45,cy+12],[cx,cy-2],[cx+w*.45,cy+12]],line,7);return}
  const pts=[];for(let i=0;i<=10;i++){const u=i/10;pts.push([cx-w*.5+u*w,cy+Math.sin(u*Math.PI)*w*.32])}
  x.fillStyle='#4a1030';x.globalAlpha=GA;x.beginPath();pts.forEach(([a,b],i)=>i?x.lineTo(a,b):x.moveTo(a,b));x.closePath();x.fill();cStroke(x,pts.concat([pts[0]]),line,7);
  if(tooth){x.fillStyle='#ffffff';x.fillRect(cx+w*.06,cy+1,w*.16,w*.18);cStroke(x,[[cx+w*.06,cy+1],[cx+w*.06,cy+w*.19],[cx+w*.22,cy+w*.19],[cx+w*.22,cy+1]],line,4)}}
const FPAL={rabisco:{line:'#5a22c9',fill:'#a98bff',acc:'#ffd23f',acc2:'#d9822b'},girafa:{line:'#b05a1a',fill:'#ffc93c',acc:'#c8742a'},baleia:{line:'#2a5aa8',fill:'#6fb8ff',acc:'#d6ecff'},robo:{line:'#34406a',fill:'#b9c4d6',acc:'#ff3b3b'},dino:{line:'#2f8a3b',fill:'#7fdc6a',acc:'#ffd23f'},gato:{line:'#b85a10',fill:'#ff9a3c',acc:'#ffffff'},coelho:{line:'#c23a66',fill:'#ffb3c9',acc:'#ffffff'},estrela:{line:'#c98a10',fill:'#ffe066',acc:'#ff8a1f'}};
function F_body(x,pts,P2,o,w=10){if(o.mode!=='linha')cFill(x,pts,P2.fill,o.mode==='cor'?7:15,.7,o.mode==='cor'?.95:.6);cStroke(x,pts,P2.line,w,true)}
const FRIEND={
 rabisco(x,o,P2){const t=o.t,lk=o.look||[0,0],ex=o.expr||'feliz';
  const sq=Math.sin(t*4.5)*.035;x.scale(1+sq,1-sq);
  cStroke(x,[[-26,-26],[-30,-6],[-48,-2]],P2.line,10);cStroke(x,[[26,-26],[31,-6],[50,-2]],P2.line,10);
  const ps=o.pose||'idle',wv=Math.sin(t*10)*14;
  const AR={idle:[[-70,-104,-96,-74,-108,-46],[70,-104,96,-74,108,-46]],tchau:[[-70,-104,-96,-74,-108,-46],[70,-110,104,-150,126+wv*.3,-196+wv]],cima:[[-70,-110,-100,-160,-112+wv*.3,-206],[70,-110,100,-160,112-wv*.3,-206]],abre:[[-70,-104,-120,-110,-160,-96+wv*.2],[70,-104,120,-110,160,-96-wv*.2]],
   alcanca:[[-70,-104,-96,-74,-108,-46],[70,-110,120,-130,170,-150]],medo:[[-70,-104,-52,-70,-20,-90],[70,-104,52,-70,20,-90]],danca:[[-70,-110,-110,-140+wv,-104,-190+wv],[70,-104,104,-70-wv,124,-40-wv]],segura:[[-70,-104,-96,-74,-108,-46],[70,-104,104,-90,130,-96]]};
  const A=AR[ps]||AR.idle;
  const body=ellP(0,-104,74,84,30,.06,1.3);F_body(x,body,P2,o,11);
  cStroke(x,spiralP(-6,-74,3,22,2.2),P2.line,6);
  [-1,1].forEach(s=>{const h=[[s*32,-172],[s*50,-212],[s*58,-162]];if(o.mode!=='linha')cFill(x,h,P2.fill,7,.7,.9);cStroke(x,h,P2.line,8,true)});
  x.save();x.translate(6,-186);x.rotate(.16);const cr=[[-34,6],[-32,-26],[-16,-8],[0,-36],[16,-8],[32,-26],[34,6]];if(o.mode!=='linha')cFill(x,cr,P2.acc,6,.4,.95);cStroke(x,cr,P2.acc2||P2.line,7,true);cDot(x,0,-30,5,'#ff3b3b');x.restore();
  const bl=o.blink??(((t+.7)%3.1)<.13?1:0);cEye(x,-28,-132,20,lk,P2.line,bl);cEye(x,27,-136,26,lk,P2.line,bl);
  if(ex==='medo'||ex==='triste'){cStroke(x,[[-46,-162],[-14,-154]],P2.line,6);cStroke(x,[[10,-160],[46,-170]],P2.line,6)}
  mouthP(x,ex,2,-90,58,P2.line,true);
  arm(x,...A[0],P2.line,9);arm(x,...A[1],P2.line,9)},
 girafa(x,o,P2){const t=o.t,lk=o.look||[0,0];const nk=Math.sin(t*1.8)*.06;
  [-42,-18,20,44].forEach((lx,i)=>cStroke(x,[[lx,-62],[lx+Math.sin(t*3+i)*3,0]],P2.line,10));
  const body=ellP(0,-82,64,38,26,.04);F_body(x,body,P2,o);
  x.save();x.translate(38,-104);x.rotate(nk);const neck=[[-12,0],[12,-6],[34,-118],[16,-122]];F_body(x,neck,P2,o,9);
  const hd=ellP(32,-138,34,22,20,.04);F_body(x,hd,P2,o,9);[[18,-156],[40,-160]].forEach(([a,b])=>{cStroke(x,[[a,b],[a-2,b-22]],P2.line,7);cDot(x,a-2,b-24,7,P2.acc)});
  cEye(x,40,-144,10,lk,P2.line);mouthP(x,'feliz',46,-128,22,P2.line,false);[[10,-40],[20,-80],[6,-100]].forEach(([a,b])=>cDot(x,a,b,8,P2.acc));x.restore();
  [[-30,-90],[0,-74],[26,-96],[-6,-100],[36,-76]].forEach(([a,b])=>cDot(x,a,b,9,P2.acc));
  cStroke(x,[[-62,-88],[-80,-60]],P2.line,6)},
 baleia(x,o,P2){const t=o.t,lk=o.look||[0,0];const tl=Math.sin(t*3)*14;
  const tail=[[-104,-88],[-150,-120+tl],[-140,-84],[-154,-50+tl],[-104,-74]];F_body(x,tail,P2,o,9);
  const body=[];for(let i=0;i<30;i++){const a=i/30*Math.PI*2;body.push([Math.cos(a)*118,-84+Math.sin(a)*(Math.sin(a)>0?46:66)])}F_body(x,body,P2,o,11);
  const bel=[];for(let i=0;i<=12;i++){const u=i/12;bel.push([-80+u*170,-56+Math.sin(u*Math.PI)*14])}cStroke(x,bel,P2.line,6);
  cEye(x,64,-98,13,lk,P2.line);mouthP(x,'feliz',78,-70,34,P2.line,false);
  for(let i=-1;i<=1;i++)cStroke(x,[[30,-150],[30+i*10,-176],[30+i*34,-196+Math.sin(t*6+i)*6]],P2.acc==='#d6ecff'?'#6fb8ff':P2.line,6)},
 robo(x,o,P2){const t=o.t,lk=o.look||[0,0];const bb=Math.abs(Math.sin(t*4))*4;
  [-24,24].forEach(lx=>cStroke(x,[[lx,-40],[lx,-4],[lx+(lx>0?12:-12),-2]],P2.line,10));
  const bd=[[-52,-134-bb],[52,-134-bb],[54,-40],[-54,-40]];F_body(x,bd,P2,o);
  const hd=[[-40,-206-bb],[40,-206-bb],[40,-146-bb],[-40,-146-bb]];F_body(x,hd,P2,o);
  cStroke(x,[[0,-206-bb],[0,-236-bb]],P2.line,6);cDot(x,0,-240-bb,9,P2.acc);
  [[-18,-182],[18,-182]].forEach(([a,b])=>{x.fillStyle='#ffd23f';x.fillRect(a-9,b-9-bb,18,18);cStroke(x,[[a-9,b-9-bb],[a+9,b-9-bb],[a+9,b+9-bb],[a-9,b+9-bb]],P2.line,4,true);cDot(x,a+lk[0]*4,b-bb+lk[1]*4,4,'#16161d')});
  cStroke(x,[[-18,-160-bb],[18,-160-bb]],P2.line,5);cDot(x,-20,-100-bb,7,P2.acc);cDot(x,0,-100-bb,7,'#3ecf6e');cDot(x,20,-100-bb,7,'#ffd23f');
  arm(x,-54,-120-bb,-80,-96,-86,-64+Math.sin(t*5)*10,P2.line,8);arm(x,54,-120-bb,80,-130,96,-170+Math.sin(t*6)*12,P2.line,8)},
 dino(x,o,P2){const t=o.t,lk=o.look||[0,0];
  [-30,-6,24,44].forEach((lx,i)=>cStroke(x,[[lx,-44],[lx,0]],P2.line,11));
  const tail=[[-60,-80],[-150,-30+Math.sin(t*3)*8],[-56,-46]];F_body(x,tail,P2,o,9);
  const body=ellP(0,-76,72,46,26,.05);F_body(x,body,P2,o);
  for(let i=0;i<5;i++){const a=-2.7+i*.45;const bx=Math.cos(a)*68,by=-76+Math.sin(a)*44;const sp=[[bx-10,by+4],[bx+Math.cos(a)*24,by+Math.sin(a)*24],[bx+10,by+4]];if(o.mode!=='linha')cFill(x,sp,P2.acc,6,.5,.9);cStroke(x,sp,P2.line,5,true)}
  const nk=[[40,-100],[70,-150],[96,-140],[66,-84]];F_body(x,nk,P2,o,9);const hd=ellP(92,-160,36,26,20,.04);F_body(x,hd,P2,o,9);cEye(x,98,-172,11,lk,P2.line);mouthP(x,'feliz',104,-148,30,P2.line,false);
  cStroke(x,[[50,-80],[66,-66],[74,-72]],P2.line,6)},
 gato(x,o,P2){const t=o.t,lk=o.look||[0,0];
  cStroke(x,[[-40,-40],[-90,-60],[-96,-110+Math.sin(t*3)*12]],P2.line,10);
  const body=ellP(0,-58,50,48,24,.05);F_body(x,body,P2,o);const hd=ellP(0,-136,44,38,24,.04);
  [-1,1].forEach(s=>{const e=[[s*18,-166],[s*40,-196],[s*44,-148]];F_body(x,e,P2,o,7)});F_body(x,hd,P2,o);
  cEye(x,-17,-142,11,lk,P2.line);cEye(x,17,-142,11,lk,P2.line);cDot(x,0,-126,5,'#ff6f91');mouthP(x,o.expr||'feliz',0,-118,26,P2.line,false);
  [-1,1].forEach(s=>{cStroke(x,[[s*14,-126],[s*58,-134]],P2.line,3);cStroke(x,[[s*14,-122],[s*58,-118]],P2.line,3)})},
 coelho(x,o,P2){const t=o.t,lk=o.look||[0,0];
  [-1,1].forEach(s=>{const e=ellP(s*18,-210,13,44,16,.04);x.save();x.translate(s*18,-176);x.rotate(s*.15+Math.sin(t*2+s)*.08);x.translate(-s*18,176);F_body(x,e,P2,o,7);x.restore()});
  const body=ellP(0,-60,44,52,24,.05);F_body(x,body,P2,o);const hd=ellP(0,-140,36,32,22,.04);F_body(x,hd,P2,o);
  cEye(x,-13,-146,9,lk,P2.line);cEye(x,13,-146,9,lk,P2.line);mouthP(x,'feliz',0,-128,20,P2.line,true)},
 estrela(x,o,P2){const t=o.t,lk=o.look||[0,0];x.rotate(Math.sin(t*2)*.12);const pts=[];for(let i=0;i<10;i++){const a=i/10*Math.PI*2-Math.PI/2,r=i%2?40:92;pts.push([Math.cos(a)*r,-100+Math.sin(a)*r])}F_body(x,pts,P2,o);cEye(x,-16,-108,11,lk,P2.line);cEye(x,16,-108,11,lk,P2.line);mouthP(x,'feliz',0,-86,26,P2.line,false)}
};
/* desenha o amigo k em (cx,cy) = pé, sc = escala (1 = ~230 px de altura) */
function drawFriend(x,k,cx,cy,sc,o={}){if(sc<=0)return;const P2=o.pal||FPAL[k];JS=(o.seed||k.length*977)+Math.floor((o.t||0)*8)*131+1;
  x.save();x.translate(cx,cy);x.rotate(o.rot||0);x.scale(sc*(o.flip?-1:1),sc);if(o.sx)x.scale(o.sx,o.sy||1);
  GA=(o.alpha??1);
  if(o.glow){x.save();x.globalAlpha=.35*GA;const g=x.createRadialGradient(0,-110,10,0,-110,200);g.addColorStop(0,'rgba(255,246,200,1)');g.addColorStop(1,'rgba(255,246,200,0)');x.fillStyle=g;x.fillRect(-220,-330,440,440);x.restore()}
  if(o.erase>0){const yc=-250*o.erase+20;x.beginPath();x.moveTo(-320,-420);x.lineTo(320,-420);x.lineTo(320,yc);for(let i=0;i<=16;i++){x.lineTo(320-i*40,yc+(i%2?14:-10)+Math.sin(i*2.3+(o.t||0)*5)*6)}x.closePath();x.clip()}
  FRIEND[k](x,o,P2);GA=1;x.globalAlpha=1;x.restore();
  if(o.erase>0&&o.erase<1&&x===fx){const yc=-250*o.erase+20;let s2=Math.floor((o.t||0)*15)+3;const r=()=>{s2=(s2*16807)%2147483647;return s2/2147483647};
    for(let i=0;i<26;i++){const px=cx+(r()-.5)*200*sc,u=r(),py=cy+yc*sc+u*160*sc;fx.globalAlpha=(1-u)*.9;fx.fillStyle=i%2?'#ffb3c9':'#e6dcf5';fx.beginPath();fx.ellipse(px,py,(5+r()*7)*sc*2,(3+r()*4)*sc*2,r()*3,0,7);fx.fill();fx.strokeStyle='#16161d';fx.lineWidth=2;fx.stroke()}fx.globalAlpha=1;
    fx.save();fx.globalAlpha=.6;fx.strokeStyle='#ffffff';fx.lineWidth=18*sc;fx.lineCap='round';fx.beginPath();for(let i=0;i<=8;i++)fx.lineTo(cx+(-160+i*40)*sc,cy+(yc+(i%2?16:-8))*sc);fx.stroke();fx.restore()}}
/* amigo posicionado no mundo 3D (coordenadas locais do cenário): pé em p, altura h em unidades do mundo */
function friendAt(k,p,h,o={}){const [x0,y0,z0]=scrL(p[0],p[1],p[2]);if(z0>1||z0<-1)return null;const [x1,y1]=scrL(p[0],p[1]+h,p[2]);const sc=Math.hypot(x1-x0,y1-y0)/230;drawFriend(fx,k,x0,y0,sc,o);return [x0,y0,sc]}
/* folhas de papel com desenhos (texturas 3D) */
function paperTex(k,o={}){return canvasTex(320,400,(x,w,h)=>{x.fillStyle='#fbf6e9';x.fillRect(0,0,w,h);x.strokeStyle='rgba(120,160,220,.35)';x.lineWidth=2;for(let y=40;y<h;y+=28){x.beginPath();x.moveTo(0,y);x.lineTo(w,y);x.stroke()}x.strokeStyle='rgba(230,90,90,.4)';x.beginPath();x.moveTo(36,0);x.lineTo(36,h);x.stroke();
  drawFriend(x,k,w/2+(o.dx||0),h-36,o.sc||1.32,{t:o.seed||1,mode:'cor',seed:(o.seed||3)*17,pose:o.pose||'idle'});
  if(o.name){x.font='38px Bangers, sans-serif';x.fillStyle='#5a22c9';x.save();x.translate(w-90,48);x.rotate(-.1);x.fillText(o.name,-40,0);x.restore()}
  x.fillStyle='rgba(255,240,170,.75)';[[0,0],[w-60,0]].forEach(([a,b])=>{x.save();x.translate(a+30,b+12);x.rotate(a?.35:-.35);x.fillRect(-34,-12,68,24);x.restore()})})}
/* desenho que queima (textura redesenhada a cada quadro) */
const BURNERS=[];
const BN=[];{const hh=(a,b)=>{const v=Math.sin(a*127.1+b*311.7)*43758.5453;return v-Math.floor(v)};const vn=(x,y)=>{const i=Math.floor(x),j=Math.floor(y),f=x-i,g=y-j,u=f*f*(3-2*f),w=g*g*(3-2*g);return (hh(i,j)*(1-u)+hh(i+1,j)*u)*(1-w)+(hh(i,j+1)*(1-u)+hh(i+1,j+1)*u)*w};const gw=80,gh=100;for(let j=0;j<gh;j++)for(let i=0;i<gw;i++){const dx=(i-gw*.5)/gw,dy=(j-gh*1.05)/gh;BN.push(Math.hypot(dx*1.1,dy)*.9+vn(i*.12,j*.12)*.3+vn(i*.4,j*.4)*.08+hh(i,j)*.03)}}
function makeBurner(k,name,pose,seed=5){const C=document.createElement('canvas');C.width=320;C.height=400;const X=C.getContext('2d');const tex=new T.CanvasTexture(C);tex.encoding=T.sRGBEncoding;tex.anisotropy=4;
  const base=document.createElement('canvas');base.width=320;base.height=400;let last=-1;
  function drawBase(){const x=base.getContext('2d');x.clearRect(0,0,320,400);x.fillStyle='#fbf6e9';x.fillRect(0,0,320,400);x.strokeStyle='rgba(120,160,220,.35)';x.lineWidth=2;for(let y=40;y<400;y+=28){x.beginPath();x.moveTo(0,y);x.lineTo(320,y);x.stroke()}
    drawFriend(x,k,160,372,1.36,{t:seed,mode:'cor',seed,pose});if(name){x.font='40px Bangers, sans-serif';x.fillStyle=FPAL[k].line;x.save();x.translate(30,56);x.rotate(-.08);x.fillText(name,0,0);x.restore()}last=-1}
  function draw(u){u=Math.round(u*200)/200;if(u===last)return;last=u;X.clearRect(0,0,320,400);X.drawImage(base,0,0);if(u>0){const gw=80,gh=100,cw=4,ch=4;const th=u*1.35;
    for(let j=0;j<gh;j++)for(let i=0;i<gw;i++){const v=BN[j*gw+i];if(v<th-.05)X.clearRect(i*cw,j*ch,cw,ch);else if(v<th){X.fillStyle=v<th-.025?'#2a1a10':(v<th-.012?'#ff6a1a':'#ffd23f');X.fillRect(i*cw,j*ch,cw,ch)}else if(v<th+.06){X.fillStyle=`rgba(110,60,20,${.55*(1-(v-th)/.06)})`;X.fillRect(i*cw,j*ch,cw,ch)}}}
    tex.needsUpdate=true}
  const b={tex,drawBase,draw};BURNERS.push(b);return b}
