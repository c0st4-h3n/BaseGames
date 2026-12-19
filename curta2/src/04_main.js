/* ---------- elenco ---------- */
const leo=makeChar('leo'),leoB=makeChar(Object.assign({},CHARS.leo,{feet:'botas'})),leoM=makeChar(Object.assign({},CHARS.leo,{feet:'meia'}));
const duda=makeChar('duda'),mae=makeChar('mae'),pai=makeChar('pai'),prumo=makeChar('prumo');
const bia=makeChar({skin:'#f7dcc4',hair:'#e2652a',hairStyle:'rabo',top:'#7fd6e0',topDark:'#3fa8b5',topStyle:'pijama',pants:'#7fd6e0',feet:'descalco',eye:'#2f7a3b',sardas:true,stars:'#ffffff'});
const MAIN=[leo,leoB,leoM,duda,mae,pai,prumo,bia];MAIN.forEach(c=>S.add(c.g));
const kidC=makeExtra(Object.assign(randCfg(1),{hairStyle:'cachos',topStyle:'camiseta',expr:'triste'}));S.add(kidC.g);
const adultCfg=(i,o={})=>Object.assign(randCfg(i+40),{adulto:true,feet:'botas',hairStyle:['curto','coque','calvo','curto','coque','bone'][i%6],noHat:true,expr:'neutro'},o);
/* Despedida: roda de crianças com desenhos + adultos */
const DK=['dino','gato','coelho','robo','estrela','baleia','girafa','gato'];
const dKids=DK.map((k,i)=>{const f=makeExtra(Object.assign(randCfg(i+3),{expr:'triste'}));S.add(f.g);const pt=paperTex(k,{seed:i+2});const pm=new T.Mesh(new T.PlaneGeometry(.6,.75),toon('#ffffff',{map:pt}));pm.material.side=T.DoubleSide;add(f.ch.torso,pm,0,.42,.5).rotation.x=-.2;f.paper=pm;return f});
const dAdults=[0,1,2,3,4,5,6,7,8,9].map(i=>{const f=makeExtra(adultCfg(i));S.add(f.g);return f});
const burnR=makeBurner('rabisco','RABISCO','tchau',5),burnD=makeBurner('dino','',null,9);
const paperR=new T.Mesh(new T.PlaneGeometry(.62,.78),toon('#ffffff',{map:burnR.tex}));paperR.material.side=T.DoubleSide;S.add(paperR);
const paperD=new T.Mesh(new T.PlaneGeometry(.62,.78),toon('#ffffff',{map:burnD.tex}));paperD.material.side=T.DoubleSide;S.add(paperD);
/* vizinhos na porta (robes) */
const nbrs=[0,1,2,3].map(i=>{const f=makeExtra(adultCfg(i+12,{topStyle:'roupao',top:['#8fb3ff','#ff9fb0','#a8d5c2','#ffd98a'][i],topDark:['#5a7fd9','#d96a84','#6fae95','#d9a02b'][i],expr:'medo'}));S.add(f.g);return f});
/* passante da sapataria */
const passer=makeExtra(adultCfg(22,{top:'#5a4a3a',topDark:'#3a2f25',topStyle:'jaqueta'}));S.add(passer.g);
/* crianças lá em cima: pijama, descalças */
const PJ=[['#ffb3c9','#d9466c'],['#a8d5c2','#3fa88a'],['#ffd98a','#d9a02b'],['#c7a6ff','#8a5cd9'],['#8fd3ff','#3d8bd9'],['#ff9a7a','#d9634a'],['#b9f0a0','#5fae4a'],['#fff1c9','#d9b46a'],['#ffc9e0','#d96aa0'],['#9fe3ff','#3fa8b5']];
const skyKids=PJ.map((p,i)=>{const f=makeExtra(Object.assign(randCfg(i+60),{topStyle:'pijama',top:p[0],topDark:p[1],pants:p[0],feet:'descalco',stars:i%2?'#ffffff':'#ffd23f',expr:'feliz'}));S.add(f.g);return f});
/* textura dos potes da clínica e desenhos escondidos embaixo da cama */
const JK=['gato','dino','robo','coelho','estrela','baleia','girafa','rabisco'];
const jarT=JK.map((k,i)=>canvasTex(128,160,(x)=>{drawFriend(x,k,64,150,.5,{t:i,mode:'cor',seed:i*5+1,alpha:.95})}));
JARS.forEach((j,i)=>{const m=new T.Mesh(new T.PlaneGeometry(.38,.44),toon('#ffffff',{map:jarT[(i*5)%8]}));add(j.g,m,0,.26,0)});
const DRAWS2=[0,1,2,3,4].map(i=>{const pm=new T.Mesh(new T.PlaneGeometry(.55,.69),toon('#ffffff',{map:paperTex('rabisco',{seed:i+11,pose:['idle','tchau','cima','danca','abre'][i],name:i%2?'':'RABISCO'})}));pm.material.side=T.DoubleSide;pm.rotation.set(-Math.PI/2,0,i*.7-1.4);
  return fl(pm,-1.25+(i-2)*.32,.015+i*.002,-1.4+((i*3)%5)*.32)});
/* corda do pé */
const rope=new T.Group();quarto.add(rope);const ropeA=add(rope,P(new T.CylinderGeometry(.055,.055,1,8),'#ff6f6f',.01));const ropeB=add(rope,P(new T.CylinderGeometry(.055,.055,1,8),'#ff6f6f',.01));
function seg(m,a,b){const d=new T.Vector3(b[0]-a[0],b[1]-a[1],b[2]-a[2]);const L2=d.length();m.position.set((a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2);m.scale.set(1,Math.max(.001,L2),1);m.quaternion.setFromUnitVectors(UP,d.normalize())}
const fallBoots=[0,1].map(i=>{const g=new T.Group();quarto.add(g);makeBoot(g);return g});

/* ---------- luzes + céu ---------- */
const hemi=new T.HemisphereLight(0xffffff,0xffffff,.5);S.add(hemi);
const sun=new T.DirectionalLight(0xffffff,1.1);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);
Object.assign(sun.shadow.camera,{left:-9,right:9,top:9,bottom:-9,near:.5,far:80});sun.shadow.bias=-.0006;sun.shadow.normalBias=.025;S.add(sun);S.add(sun.target);
const rimL=new T.DirectionalLight(0xffffff,.6);S.add(rimL);S.add(rimL.target);
const RIM={dia:['#bfe3ff',.55],noite:['#7f9cff',.7],fogueira:['#ffb36b',.9],clinica:['#c9fff4',.45],cozinha:['#ffe2b0',.4],aniver:['#ffb35a',.55],quarto:['#8fa8ff',.7],tempestade:['#c9d8ff',.6],ceu:['#ffe0a0',.95],ceuT:['#ff9a7a',.9],aereo:['#ffd59a',.7],titulo:['#c9a7ff',.6]};
const CL={
 dia:{sky:['#3fb0ff','#c2ecff'],dots:'rgba(255,255,255,.4)',sun:'#fff4e0',si:1.15,sp:[-5,9,6],hs:'#c4e6ff',hg:'#f3d9b0',hi:.55,lamp:0,win:0},
 noite:{sky:['#0b1030','#2a3f7a'],dots:'rgba(150,180,255,.22)',sun:'#a8bcff',si:.6,sp:[6,10,8],hs:'#5a6cb0',hg:'#1e2236',hi:.75,lamp:2.5,win:1.2},
 fogueira:{sky:['#2a2460','#ff8a5a'],dots:'rgba(255,190,150,.2)',sun:'#ff9a6a',si:.55,sp:[-8,5,6],hs:'#8a6ab8',hg:'#2a1a30',hi:.5,lamp:2,win:.8,fire:3.4},
 clinica:{sky:['#cfeee9','#f4f7f8'],dots:'rgba(255,255,255,0)',sun:'#e8fff8',si:.7,sp:[3,8,6],hs:'#e6fffa',hg:'#8fb3b0',hi:.8,lamp:0,win:0,clin:1.3},
 cozinha:{sky:['#1a1f45','#3a4a8a'],dots:'rgba(0,0,0,0)',sun:'#ffd9a0',si:.45,sp:[2,7,6],hs:'#ffe2b8',hg:'#6a4a3a',hi:.55,lamp:0,win:0,cz:2.2},
 aniver:{sky:['#0b1030','#2a3f7a'],dots:'rgba(0,0,0,0)',sun:'#5a6aa8',si:.18,sp:[2,7,6],hs:'#3a3a6a',hg:'#1a1420',hi:.3,lamp:0,win:0,cz:.25,candle:2.4},
 quarto:{sky:['#0b1030','#2a3f7a'],dots:'rgba(0,0,0,0)',sun:'#9fb4ff',si:.5,sp:[5,6,-6],hs:'#5a6aa8',hg:'#2a2440',hi:.5,lamp:0,win:0,q:1.2},
 tempestade:{sky:['#10131f','#343a58'],dots:'rgba(160,170,220,.12)',sun:'#a8b8e0',si:.35,sp:[4,8,6],hs:'#4a5478',hg:'#1a1c28',hi:.55,lamp:0,win:0},
 ceu:{sky:['#5aa8ff','#ffcf8a'],dots:'rgba(255,255,255,.32)',sun:'#ffd59a',si:1.1,sp:[-10,6,9],hs:'#bcd4ff',hg:'#ffb88a',hi:.55,lamp:0,win:0},
 ceuT:{sky:['#3a4a8a','#ff9a6a'],dots:'rgba(255,220,200,.22)',sun:'#ffc8a0',si:.95,sp:[-10,8,9],hs:'#b8a8ff',hg:'#7a5a6a',hi:.55,lamp:0,win:0},
 aereo:{sky:['#0b1030','#2a3f7a'],dots:'rgba(0,0,0,0)',sun:'#9fb0ff',si:.7,sp:[10,30,12],hs:'#7a8acc',hg:'#1a1c30',hi:.75,lamp:3,win:1.4},
 titulo:{sky:['#140f2a','#3a2a6b'],dots:'rgba(200,170,255,.15)',sun:'#c9a7ff',si:.4,sp:[-10,8,9],hs:'#6a5a9a',hg:'#1a1430',hi:.45,lamp:0,win:0}
};
const skyC=document.createElement('canvas');skyC.width=540;skyC.height=960;const skyT=new T.CanvasTexture(skyC);skyT.encoding=T.sRGBEncoding;S.background=skyT;
let curCl=null;
function clima(n,focus){const c=CL[n];if(curCl!==n){curCl=n;const x=skyC.getContext('2d'),g=x.createLinearGradient(0,0,0,960);g.addColorStop(0,c.sky[0]);g.addColorStop(1,c.sky[1]);x.fillStyle=g;x.fillRect(0,0,540,960);
    x.fillStyle=c.dots;for(let j=0;j<74;j++)for(let i=0;i<42;i++){const r=.6+(1-j/74)*3.4;x.beginPath();x.arc(i*13+(j%2)*6.5,j*13,r,0,7);x.fill()}
    if(n==='noite'||n==='quarto'||n==='aniver'||n==='titulo'){let sd=8;const r=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};x.fillStyle='#ffffff';for(let i=0;i<90;i++){x.globalAlpha=.3+r()*.7;x.beginPath();x.arc(r()*540,r()*600,.8+r()*1.8,0,7);x.fill()}x.globalAlpha=1}
    skyT.needsUpdate=true}
  sun.color.set(c.sun);sun.intensity=c.si;sun.target.position.set(...focus);sun.position.set(focus[0]+c.sp[0],focus[1]+c.sp[1],focus[2]+c.sp[2]);
  hemi.color.set(c.hs);hemi.groundColor.set(c.hg);hemi.intensity=c.hi;
  bulbs.forEach(b=>b.emissiveIntensity=c.lamp?2:0);glass.emissiveIntensity=c.win;U.sep.value=0;
  fireL.intensity=c.fire||0;czL.intensity=c.cz||0;qL.intensity=c.q||0;clinL.intensity=c.clin||0;candleL.intensity=0;moonL.intensity=0;searchL.intensity=0;
  czLampM.emissiveIntensity=c.cz?2:0;qLampM.emissiveIntensity=c.q?1.6:0;maqLights.forEach(m=>m.emissiveIntensity=c.clin?2:0)}

/* ---------- coreografia ---------- */
const L={};TL.lines.forEach(l=>L[l.id]=l);const at=(id,f=0)=>L[id].start+f*(L[id].end-L[id].start);
const SETS={town,rua,quarto,coz,clin,sap,sky};
function hideAll(){MAIN.forEach(c=>{c.g.visible=false;c.g.rotation.set(0,0,0);c.head.visible=true});[kidC,passer,...dKids,...dAdults,...nbrs,...skyKids].forEach(f=>f.g.visible=false);
  paperR.visible=paperD.visible=false;balloon.visible=false;rope.visible=false;fallBoots.forEach(b=>b.visible=false);helmet.visible=false;slipper.visible=false;sapBoot.visible=false;clipB.visible=false;
  floaters.forEach(m=>{const p=m.userData.p0,r=m.userData.r0;m.position.set(...p);m.rotation.set(...r)});bed.position.y=0;bed.rotation.set(0,0,0);
  qPanes.forEach((p,i)=>p.rotation.y=0);HOUSES.forEach(h=>{h.wins.forEach(w=>{w.im.emissiveIntensity=0;w.sh.forEach((s,i)=>s.rotation.y=0)});h.door.userData.dm.emissiveIntensity=0;h.door.userData.leaf.visible=true});
  hH.rotation.z=0;hM.rotation.z=0;candleFl.forEach(f=>f.visible=false);cake.visible=false;fire.g.visible=true}
function place(o,p,ry=0){o.g.visible=true;o.g.position.set(p[0]+OFF[0],p[1]+OFF[1],p[2]+OFF[2]);o.g.rotation.set(0,ry,0);return o}
function act(c,p,ry,ex,pose,t,o){place(c,p,ry);(c.update?c:c.ch).update(t,ex,pose,o||{});c.g.updateMatrixWorld(true);return c}
function winsNight(level=1){HOUSES.forEach((h,i)=>h.wins.forEach((w,k)=>{w.im.emissiveIntensity=((i*3+k)%4===0?0:1.3)*level}))}
const DPOS=[35,-35,72,-72,110,-110,146,-146].map(d=>{const a=d*Math.PI/180;return [Math.sin(a)*3.6,0,Math.cos(a)*3.6,a]});
function despedida(t,mode='idle',skip=-1){fireTick(fire,t);dKids.forEach((f,i)=>{if(i===skip)return;const [x,y,z,a]=DPOS[i];place(f,[x,y,z],a+Math.PI);f.ch.update(t+i,mode==='clap'?'feliz':'triste','segura')});
  dAdults.forEach((f,i)=>{const a=Math.PI+(i-4.5)/9*Math.PI*1.5;place(f,[Math.sin(a)*6.6,0,Math.cos(a)*6.6],a+Math.PI);f.ch.update(t+i*.7,mode==='clap'?'feliz':'neutro',mode==='clap'?'comemora':'bracos')})}
const LEOD=[0,0,-3.6];
const SKP=[[-5.5,6,.5,'sit','dino',[-1.7,0,-.2],1.5],[-2.6,3.6,.3,'wave','robo',[1.3,0,.2],1.25],[5.2,5.4,-.5,'cheer','coelho',[1.1,0,.1],1.1],[7.8,2.0,-.8,'idle','gato',[-1.0,0,.4],.95],[-9,-1,.7,'sit2','estrela',[0,1.3,.4],.9],[3.2,0,-.2,'float','baleia',[-3.5,2.2,-3],2.6],[-12.5,5.6,.6,'sit2',null],[10.5,-2,-.6,'wave',null],[-3,-4,.2,'float',null],[12,6,-1,'idle',null]];
function skyCrowd(t,mode,skip=[]){skyKids.forEach((f,i)=>{if(skip.includes(i))return;const s=SKP[i];let p=[s[0],.05,s[1]],md=s[3];
  if(md==='float'){p=[s[0],2.4+Math.sin(t*1.3+i)*.3,s[1]]}if(md==='sit'||md==='sit2')p=[s[0],-.15,s[1]];
  if(i===4){p=[-14.5,5.15,-12.6]}if(i===6){const sw=swings[0];const a=Math.sin(t*1.6)*.35;p=[-6+Math.sin(a)*5.2*0,7-5.6+.05,-6+Math.sin(a)*1.2];md='sit'}
  place(f,p,s[2]);f.ch.update(t+i,mode==='scared'?'susto':(mode==='look'?'cima':'feliz'),mode==='scared'?(i%2?'correndo':'recua'):({sit:'sentado',sit2:'senta2',wave:'tchau',cheer:'comemora',float:'flutua',idle:'parado'}[md]))})}
function skyFriends(t,mode='cor',al=1,skip=[]){skyKids.forEach((f,i)=>{const s=SKP[i];if(!s[4]||skip.includes(i)||!f.g.visible)return;const o=s[5];const p=f.g.position;
  const bob=Math.sin(t*1.7+i)*.12;friendAt(s[4],[p.x-OFF[0]+o[0],p.y-OFF[1]+o[1]+bob,p.z-OFF[2]+o[2]],s[6],{t:t+i,mode,alpha:al,seed:i*13+2,pose:i===1?'tchau':'idle',look:[0,0],flip:o[0]<0&&s[4]!=='baleia'})})}
const SKYO=[0,SKYY,0];
const LEOSKY=[-.5,.05,10.9],DUDASKY=[2.3,.05,10.5];
function biaP(t){return [-3.3+t*.08,2.3+t*1.55,-1.25+t*.12]}

const SH=[
 /* 1 · rua à noite, uma menina sobe da janela */
 {s:0,at:RUA,clima:'noite',focus:[-2,3,-1],cam:[[2.6,1.3,7.6],[-1.6,4.4,-2],[2.2,1.4,7.2],[-2.2,5.6,-2],46],hand:.01,
  setup(lt,u,t){winsNight();act(bia,biaP(t),.2,'feliz','flutua',t);HOUSES[2].wins[2].sh.forEach((s,i)=>s.rotation.y=(i?-1:1)*1.6);HOUSES[2].wins[2].im.emissiveIntensity=1.6},
  fx(lt,u,t){const [x,y]=scrL(...biaP(t));sparkles(x,y-140,t,'#fff6a0',8,90,120,14)}},
 /* 2 · close da menina flutuando */
 {s:2.6,at:RUA,clima:'noite',focus:[-3,7,-1],cam:[[0,0,0],[0,0,0],[0,0,0],[0,0,0],38],dof:.006,
  setup(lt,u,t){winsNight();const p=biaP(t);act(bia,p,.35,'feliz','flutuaCima',t);return {cp:[p[0]+3.0,p[1]+.3-lt*.1,p[2]+5.8],ct:[p[0],p[1]+1.6,p[2]],fov:38}},
  fx(lt,u,t){const p=biaP(t);const [x,y]=scrL(p[0],p[1]+2.2,p[2]);sparkles(x,y,t,'#fff6a0',12,160,260,18);vlines(t,.16,'255,255,255',14)}},
 /* 3 · ela some nas nuvens; só a pantufa volta */
 {s:at('L2'),at:RUA,clima:'noite',focus:[-2,2,1],cam:[[-.4,.9,8.6],[-3,13,-4],[-.4,.85,8.4],[-3,12.4,-3],52],
  setup(lt,u,t){winsNight();const p=biaP(t);if(p[1]<19.5)act(bia,[p[0],p[1]+lt*1.4,p[2]],.35,'feliz','flutuaCima',t);
   slipper.visible=true;const f=clamp((lt-1.0)/1.0,0,1);const sy=f<1?lerp(17,0,f*f):Math.abs(Math.sin(clamp(lt-2,0,.4)/.4*Math.PI))*.25;slipper.position.set(lerp(-3.2,-1.2,f),sy,lerp(-1,4.4,f));slipper.rotation.set(f*9,f*3,f*2)},
  fx(lt,u,t){const [x,y]=scrL(-1.2,.3,4.4);sfx('PLOF',x+120,y-160,110,-.12,'#ff9fb0','#5b3a80',lt-2.0)}},
 /* 4 · a Despedida (praça ao entardecer) */
 {s:at('L3'),clima:'fogueira',focus:[0,1,0],cam:[[0,3.9,12.2],[0,1.9,0],[0,3.4,10.2],[0,1.8,0],44],bloom:.45,
  setup(lt,u,t){despedida(t);place(leo,LEOD,0);leo.update(t,'triste','segura');paperR.visible=true;burnR.draw(0);leo.torso.add(paperR);paperR.position.set(0,.42,.5);paperR.rotation.set(-.2,0,0)},
  fx(lt,u,t){const [x,y]=scrL(0,2,0);embers(x,y,t,46,240,900);narrBox('A DESPEDIDA',60,120,sm(.1,.4,lt))}},
 /* 5 · um desenho vira cinza */
 {s:at('L3',.5),clima:'fogueira',focus:[0,1,0],cam:[[.3,1.75,2.7],[0,.75,.95],[.28,1.68,2.5],[0,.72,.95],40],dof:.012,bloom:.5,
  setup(lt,u,t){despedida(t);place(leo,LEOD,0);leo.update(t,'triste','segura');paperD.visible=true;const d=clamp(lt/.5,0,1);paperD.position.set(lerp(.2,0,d),lerp(2.4,.62,d*d),lerp(1.6,1.08,d));paperD.rotation.set(-1.05+Math.sin(lt*2)*.05,.15,Math.sin(lt*3)*.08);burnD.draw(clamp((lt-.4)/1.9,0,1))},
  fx(lt,u,t){const [x,y]=scrL(0,.9,.9);embers(x,y,t,60,380,1100)}},
 /* 6 · Clínica do Dr. Prumo */
 {s:at('L4'),at:CLN,clima:'clinica',focus:[0,1.4,-1],cam:[[1.1,2.5,6.3],[-1.1,1.7,-1.0],[.9,2.4,5.6],[-1.1,1.7,-1.0],46],
  setup(lt,u,t){clinSp.rotation.z=-t*2.2;place(kidC,[-.3,.35,-.85],0);kidC.ch.update(t,'triste','sentado');kidC.g.updateMatrixWorld(true);helmet.visible=true;kidC.head.getWorldPosition(v3);helmet.position.copy(v3).add(new T.Vector3(0,.18,0));
   act(prumo,[-1.9,0,-.2],.5,'convencido','parado',t);prumo.hand.add(clipB);clipB.visible=true;clipB.position.set(0,-.05,.1);gauges.forEach((g,i)=>g.children[1].rotation.z=Math.sin(t*(3+i))*.9);maqLights.forEach((m,i)=>m.emissiveIntensity=((Math.floor(t*4)+i)%2)*2)},
  fx(lt,u,t){const [nx,ny]=scrL(.6,2.3,-.6);const [kx,ky]=scrL(.45,1.6,-.3);const su=clamp(lt/2.6,0,1);
   for(let i=0;i<5;i++){const a=t*6+i*1.25;fx.strokeStyle='rgba(31,154,168,.55)';fx.lineWidth=6;fx.beginPath();fx.arc(lerp(kx,nx,.5),lerp(ky,ny,.5),40+i*24,a,a+1.4);fx.stroke()}
   const cx=lerp(kx+60,nx,su*.85),cy=lerp(ky+260,ny,su*.85);drawFriend(fx,'gato',cx,cy,1.9*(1-su*.55),{t,mode:'giz',alpha:1-su*.35,rot:-.6*su,sx:1-su*.4,sy:1+su*.5,expr:'medo',look:[.6,-.5]});
   narrBox('CLÍNICA DO DR. PRUMO',60,120,sm(.1,.4,lt),'#7fd6e0')}},
 /* 7 · sapataria: botas de chumbo */
 {s:at('L5'),at:SAP,clima:'dia',focus:[0,1.5,0],cam:[[.3,2.9,10.2],[0,2.8,-1.5],[.2,2.3,7.6],[0,1.9,-1.6],42],
  setup(lt,u,t){const px=lerp(-5,4,clamp(lt/3.6,0,1));act(passer,[px,0,2.2],Math.PI/2,'neutro','andando',t*.75)},
  fx(lt,u,t){narrBox('BOTAS DE CHUMBO',60,120,sm(.1,.4,lt),'#c4c8d6');const ph=(t*.75*7)%Math.PI;const st=Math.floor(t*.75*7/Math.PI);const px=lerp(-5,4,clamp(lt/3.6,0,1));const [x,y]=scrL(px,.1,2.2);if(ph<.35)sfx('TUM',x+(st%2?80:-80),y-60,90,st%2?.1:-.1,'#c4c8d6','#3a3d4a',ph,.35)}},
 /* 8 · Léo segura o desenho do Rabisco */
 {s:at('L6'),clima:'fogueira',focus:[0,1,-3],cam:[[.5,2.55,1.1],[0,2.0,-3.6],[.42,2.5,.7],[0,2.0,-3.6],38],dof:.008,bloom:.45,
  setup(lt,u,t){despedida(t,'idle');act(leo,LEOD,0,'triste','segura',t,{look:[0,-.6]});paperR.visible=true;burnR.draw(0);leo.torso.add(paperR);paperR.position.set(0,.42,.5);paperR.rotation.set(-.2,0,0)},
  fx(lt,u,t){const [x,y]=scrL(0,.4,-.5);embers(x,y+200,t,30,500,900)}},
 /* 9 · o desenho queima, a cidade aplaude */
 {s:at('L6',.52),clima:'fogueira',focus:[0,1,0],cam:[[-.3,1.75,2.7],[0,.75,.95],[-.28,1.68,2.5],[0,.72,.95],40],dof:.01,bloom:.5,
  setup(lt,u,t){despedida(t,'clap');act(leo,LEOD,0,'triste','parado',t);paperR.visible=true;S.add(paperR);const d=clamp(lt/.35,0,1);paperR.position.set(lerp(-.2,0,d),lerp(2.2,.62,d*d),lerp(1.6,1.08,d));paperR.rotation.set(-1.05+Math.sin(lt*2)*.05,-.1,Math.sin(lt*2)*.08);burnR.draw(clamp((lt-.25)/1.25,0,1))},
  fx(lt,u,t){const [x,y]=scrL(0,1.3,0);embers(x,y,t,60,380,1100);sfx('CLAP',220,520,90,-.15,'#ffffff','#ff8a1f',lt-.2,1.2);sfx('CLAP',860,640,80,.12,'#ffffff','#ff8a1f',lt-.6,1.0)}},
 /* 10 · "mas eu menti" */
 {s:at('L7'),clima:'fogueira',focus:[0,1,-3],cam:[[.65,2.4,-.1],[.45,2.15,-3.6],[.62,2.4,-.3],[.45,2.15,-3.6],38],dof:.01,bloom:.4,
  setup(lt,u,t){despedida(t,'idle');act(leo,LEOD,0,'convencido','parado',t,{look:[.8,0]})},
  fx(lt,u,t){const p=sm(.0,.25,lt);friendAt('rabisco',[1.0,1.5+(1-p)*-1.2,-3.95],1.1,{t,mode:'giz',alpha:p,pose:'tchau',look:[-.6,0]});vignette(.35)}},
 /* 11 · rua de dia: a mãe não vê o Rabisco */
 {s:at('L8'),at:RUA,clima:'dia',focus:[0,1,-.6],cam:[[0,0,0],[0,0,0],[0,0,0],[0,0,0],40],
  setup(lt,u,t){const x=-6+lt*1.35;act(mae,[x-1.0,.18,-.75],Math.PI/2,'neutro','andando',t*.85);act(leo,[x+.5,.18,-.55],Math.PI/2,'evita','andando',t*.95);return {cp:[x+.9,2.3,8.2],ct:[x+.3,1.8,-.6],fov:40}},
  fx(lt,u,t){const x=-6+lt*1.35;const hop=Math.abs(Math.sin(t*5))*.5;friendAt('rabisco',[x+1.5,.2+hop,.5],1.2,{t,mode:'giz',pose:'danca',rot:Math.sin(t*5)*.25,look:[-.8,0]});
   const ph=(t*.85*7)%Math.PI;const [mx,my]=scrL(x-1,.2,-.75);if(ph<.3)sfx('TUM',mx-60,my-40,70,-.1,'#c4c8d6','#3a3d4a',ph,.3)}},
 /* 12 · jantar: Rabisco dança no prato */
 {s:at('L8',.5),at:CZ,clima:'cozinha',focus:[0,1,0],cam:[[.2,2.35,4.9],[0,1.45,-.3],[.1,2.25,4.4],[0,1.42,-.3],46],
  setup(lt,u,t){act(pai,[-1.6,.2,.4],Math.PI/2,'neutro','come',t,{pose:{hipY:.55,l0x:-1.5,l1x:-1.5}});act(mae,[1.6,.2,.4],-Math.PI/2,'neutro','come',t+1,{pose:{hipY:.55,l0x:-1.5,l1x:-1.5}});
   act(leo,[0,.2,-.85],0,'evita','parado',t,{look:[0,-1],mouth:'aperta',pose:{hipY:.55,l0x:-1.5,l1x:-1.5,s0x:-.7,s1x:-.7,e0x:-.9,e1x:-.9}});pai.g.scale.setScalar(1.05);mae.g.scale.setScalar(1.05)},
  fx(lt,u,t){friendAt('rabisco',[.05,1.06,-.2],.62,{t,mode:'giz',pose:'danca',rot:Math.sin(t*6)*.3,look:[0,.5]});
   for(let i=0;i<3;i++){const a=t*5+i*2.1;const [x,y]=scrL(.05+Math.cos(a)*.18,1.9+Math.abs(Math.sin(a))*.35,-.2);fx.fillStyle='#3ecf6e';fx.beginPath();fx.arc(x,y,9,0,7);fx.fill();fx.strokeStyle='#16161d';fx.lineWidth=3;fx.stroke()}}},
 /* 13 · ano passado: a Duda sobe */
 {s:at('L9'),at:RUA,clima:'noite',focus:[3.4,3,-1.7],cam:[[6.4,1.9,8.6],[3.6,4.2,-1.6],[6.0,2.0,8.0],[3.6,5.0,-1.6],44],
  setup(lt,u,t){winsNight();const w=casaDuda.wins[1];w.sh.forEach((s,i)=>s.rotation.y=(i?-1:1)*1.7);w.im.emissiveIntensity=1.6;
   const r=clamp((lt-.4)/2.9,0,1);act(duda,[3.35,2.2+r*3.2,-1.5+r*1.6],0,'feliz','flutuaCima',t)},
  fx(lt,u,t){narrBox('ANO PASSADO',60,120,sm(.1,.4,lt),'#c7a6ff');const r=clamp((lt-.4)/2.9,0,1);const [x,y]=scrL(3.35,2.2+r*3.2+2.3,-1.5+r*1.6);sparkles(x,y,t,'#fff6a0',10,100,160,14)}},
 /* 14 · "disseram que ela gritou de medo" */
 {s:at('L10'),at:RUA,clima:'noite',focus:[3,1,-1],cam:[[3.8,1.2,7.8],[3.6,2.9,-1.2],[3.7,1.25,7.3],[3.6,3.1,-1.2],50],
  setup(lt,u,t){winsNight();[casaLeo,casaDuda,HOUSES[5],HOUSES[2]].forEach(h=>{h.door.userData.dm.emissiveIntensity=2;h.door.userData.leaf.visible=false});
   [[3.0,-1.0,'maos'],[4.1,-.6,'lanterna'],[6.3,-.9,'recua'],[1.6,-.6,'maos']].forEach(([x,z,p],i)=>{const f=nbrs[i];place(f,[x,.18,z],-.15+i*.08);f.ch.update(t+i,'medo',p,{look:[0,1]})})},
  fx(lt,u,t){const [x,y]=scrL(4.4,3.9,-.3);fx.save();fx.globalAlpha=.25;const g=fx.createLinearGradient(x,y,x+200,y-900);g.addColorStop(0,'rgba(255,246,190,1)');g.addColorStop(1,'rgba(255,246,190,0)');fx.fillStyle=g;fx.beginPath();fx.moveTo(x-10,y);fx.lineTo(x+60-260,y-1100);fx.lineTo(x+60+120,y-1100);fx.closePath();fx.fill();fx.restore();txt('?!',x+150,y-230,120,.1,'#ffffff','#3d5bb0')}},
 /* 15 · Léo na janela, o Rabisco no parapeito */
 {s:at('L11'),at:RUA,clima:'noite',focus:[.9,3,-1.7],cam:[[2.4,3.3,2.5],[.7,3.6,-1.7],[2.2,3.25,2.2],[.7,3.65,-1.7],38],dof:.006,
  setup(lt,u,t){winsNight();const w=casaLeo.wins[2];w.sh.forEach((s,i)=>s.rotation.y=(i?-1:1)*1.7);w.im.emissiveIntensity=.35;act(leo,[.9,1.55,-2.0],0,'cimaFeliz','parado',t,{pose:{s0x:-1.2,s1x:-1.2,e0x:-.6,e1x:-.6,hX:-.35}})},
  fx(lt,u,t){friendAt('rabisco',[1.55,2.65,-1.45],.85,{t,mode:'giz',pose:'tchau',look:[0,-1],flip:true})}},
 /* 16 · a Duda rindo lá no alto */
 {s:at('L11',.5),at:RUA,clima:'noite',focus:[3,9,-1],cam:[[0,0,0],[0,0,0],[0,0,0],[0,0,0],38],dof:.005,bloom:.5,
  setup(lt,u,t){const p=[3.6,10+lt*.6,-.2];act(duda,p,-.4,'rindo','flutuaCima',t);return {cp:[p[0]-1.6,p[1]+.6,p[2]+4.6],ct:[p[0],p[1]+1.9,p[2]],fov:38}},
  fx(lt,u,t){const p=[3.6,10+lt*.6,-.2];const [x,y]=scrL(p[0],p[1]+2.1,p[2]);sparkles(x,y,t,'#fff6a0',16,220,260,20);friendAt('girafa',[p[0]+1.5,p[1]-.3,p[2]-.4],2.2,{t,mode:'linha',alpha:.55,look:[-1,0],flip:true});sfx('HAHA',x-260,y-300,90,-.15,'#ffffff','#c7a6ff',lt-.3,1.4)}},
 /* 17 · "hoje eu fiz catorze" */
 {s:at('L12'),at:CZ,clima:'aniver',focus:[0,1.3,0],cam:[[.15,1.92,2.8],[0,1.5,-.4],[.12,1.9,2.5],[0,1.52,-.5],40],dof:.012,bloom:.55,
  setup(lt,u,t){cake.visible=true;candleFl.forEach((f,i)=>{f.visible=true;f.scale.set(1,1+Math.sin(t*17+i)*.15,1)});const cw=cake.getWorldPosition(v3);candleL.position.copy(v3).add(new T.Vector3(0,.9,.1));candleL.intensity=2.4+Math.sin(t*13)*.25;
   act(leo,[0,.2,-.85],0,'neutro','parado',t,{pose:{hipY:.55,l0x:-1.5,l1x:-1.5,s0x:-.5,s1x:-.5,e0x:-1.0,e1x:-1.0},look:[0,-.4]});act(mae,[.95,0,-1.75],-.1,'triste','bracos',t);act(pai,[-1.0,0,-1.8],.1,'neutro','bracos',t+2)},
  fx(lt,u,t){vignette(.5);friendAt('rabisco',[-.55,1.04,.05],.55,{t,mode:'giz',pose:'cima',look:[.6,-.3]})}},
 /* 18 · o pai aperta as botas */
 {s:at('L13'),at:QT,clima:'quarto',focus:[-1.2,1,-.5],cam:[[-2.55,2.15,2.0],[-.9,1.3,.1],[-2.5,2.1,1.8],[-.9,1.28,.1],46],dof:.008,
  setup(lt,u,t){act(leoB,[-1.25,1.2,.35],0,'medo','deitado',t,{look:[0,-.6]});leoB.g.rotation.x=-Math.PI/2;act(pai,[-.05,0,.2],-1.57,'triste','aperta',t)},
  fx(lt,u,t){const [x,y]=scrL(-1.25,1.1,.5);sfx('CLIC!',x+150,y-140,90,-.12,'#ffd23f','#3a3d4a',lt-1.1,.8)}},
 /* 19 · a mãe amarra o pé na cama */
 {s:at('L13',.5),at:QT,clima:'quarto',focus:[-1.2,1,-.8],cam:[[-2.55,2.7,2.6],[-.8,1.4,-.6],[-2.5,2.65,2.4],[-.8,1.4,-.7],48],
  setup(lt,u,t){act(leoB,[-1.25,1.2,.35],0,'medo','deitado',t,{look:[.3,-.3]});leoB.g.rotation.x=-Math.PI/2;act(mae,[-.05,0,.6],-1.57,'triste','aperta',t);
   rope.visible=lt>.4;const a=[-1.4,1.05,.5],b=[-1.25,.9,.42+.1];seg(ropeA,a,[-1.3,.78,.48]);seg(ropeB,[-1.3,.78,.48],[-1.25,.72,.42])},
  fx(lt,u,t){friendAt('rabisco',[-1.3,1.66,-2.82],.75,{t,mode:'giz',pose:'medo',expr:'medo',look:[0,1]})}},
 /* 20 · meia-noite */
 {s:at('L14'),at:QT,clima:'quarto',focus:[-1.2,2.7,-2.9],cam:[[-1.1,2.72,-1.35],[-1.25,2.75,-2.95],[-1.15,2.73,-1.6],[-1.25,2.75,-2.95],38],
  setup(lt,u,t){const m=lt<.35?-.12+lt/.35*.12:0;hM.rotation.z=-m*Math.PI*2-0;hH.rotation.z=-.01},
  fx(lt,u,t){sfx('DONG!',W/2+180,H*.26,140,.1,'#ffd23f','#5b3a80',lt-.35,.9);if(lt>.35)vignette(.4)}},
 /* 21 · a cama sobe */
 {s:at('L14',.42),at:QT,clima:'quarto',focus:[-1,1.2,-1],cam:[[2.5,2.2,3.6],[-1.1,1.5,-1.1],[2.3,2.3,3.3],[-1.1,1.9,-1.1],44],shakeAt:.0,
  setup(lt,u,t){const r=sm(0,1.6,lt);bed.position.y=r*1.3;bed.rotation.z=Math.sin(t*2)*.04*r;
   act(leoB,[-1.25,1.2+r*1.3,.35],0,'espanto','deitado',t,{look:[0,.8]});leoB.g.rotation.x=-Math.PI/2;rope.visible=true;seg(ropeA,[-1.4,1.05+r*1.3,.5],[-1.3,.78+r*1.3,.48]);seg(ropeB,[-1.3,.78+r*1.3,.48],[-1.25,.72+r*1.3,.42]);
   floaters.forEach((m,i)=>{const p=m.userData.p0;const k=sm(.1*i%0.6,1.4,lt);m.position.set(p[0],p[1]+k*(1.2+(i%3)*.4)+Math.sin(t*2+i)*.05*k,p[2]);m.rotation.set(m.userData.r0[0]+k*Math.sin(i)*.8,k*i*.3,m.userData.r0[2]+k*.4)})},
  fx(lt,u,t){friendAt('rabisco',[.4,.9+Math.sin(t*3)*.1,-1.6],.8,{t,mode:'giz',pose:'cima',expr:'uau',look:[-.5,-.5]});sfx('?!',W*.72,H*.24,130,.12,'#ffffff','#3d5bb0',lt-.3,1.3)}},
 /* 22 · a corda arrebenta */
 {s:at('L15'),at:QT,clima:'quarto',focus:[-1.2,2,-.5],cam:[[.9,2.35,2.7],[-1.2,2.0,0],[.85,2.33,2.55],[-1.2,2.0,0],40],dof:.012,shakeAt:.35,
  setup(lt,u,t){bed.position.y=1.3;act(leoB,[-1.25,2.5+Math.max(0,lt-.4)*.3,.35],0,'susto','deitado',t);leoB.g.rotation.x=-Math.PI/2+Math.max(0,lt-.4)*.25;rope.visible=true;const y=1.3;
   const sp=Math.max(0,lt-.35)*.6;seg(ropeA,[-1.4,1.05+y,.5],[-1.33,.86+y+sp*.2,.49]);seg(ropeB,[-1.27,.82+y+.3+sp,.44],[-1.25,.72+y+.4+sp,.42])},
  fx(lt,u,t){const [x,y]=scrL(-1.3,2.1,.48);if(lt>.35){speedLines(x,y,t,40,.5,180)}sfx('TÉC!',x+180,y-220,130,-.15,'#ffffff','#e8324a',lt-.35,.8)}},
 /* 23 · as botas caem */
 {s:at('L15',.58),at:QT,clima:'quarto',focus:[-.8,1,0],cam:[[.6,.45,2.6],[-1.0,1.25,-.4],[.62,.43,2.55],[-1.0,1.35,-.4],52],shakeAt:.45,
  setup(lt,u,t){bed.position.y=1.35;act(leoM,[-1.2,2.4+lt*.25,.3],0,'espanto','flutua',t,{look:[0,-1]});leoM.g.rotation.x=-1.0+lt*.3;
   fallBoots.forEach((b,i)=>{b.visible=true;const f=clamp((lt-.05*i)/.42,0,1);b.position.set(-1.0+(i?.3:-.2),lerp(2.3,.1,f*f),lerp(.6,1.0+i*.3,f));b.rotation.set(f*1.2,i*.5,(i?-1:1)*f*.7);if(f>=1){b.rotation.set(Math.PI/2*.0,i*.5,(i?-1:1)*Math.PI/2)}})},
  fx(lt,u,t){const [x,y]=scrL(-1.1,.2,.7);sfx('TUM!',x+40,y-200,150,-.08,'#c4c8d6','#3a3d4a',lt-.42,.6);sfx('TUM!',x+260,y-80,120,.12,'#c4c8d6','#3a3d4a',lt-.5,.55);
   if(lt>.42){const k=clamp((lt-.42)/.6,0,1);for(let i=0;i<10;i++){const a=i/10*Math.PI;fx.globalAlpha=(1-k)*.8;fx.fillStyle='#e6dcc8';fx.beginPath();fx.arc(x+Math.cos(a)*k*220,y-Math.sin(a)*k*80,30*(1-k)+10,0,7);fx.fill()}fx.globalAlpha=1}}},
 /* 24 · Léo sai pela janela */
 {s:at('L16'),at:RUA,clima:'noite',focus:[.9,4,-1.7],cam:[[2.8,1.3,6.6],[.9,5.0,-1.7],[2.7,1.2,6.4],[.9,7.0,-1.6],48],
  setup(lt,u,t){winsNight();const w=casaLeo.wins[2];w.sh.forEach((s,i)=>s.rotation.y=(i?-1:1)*1.7);w.im.emissiveIntensity=.4;const r=lt;act(leoM,[.9,2.1+r*2.6,-1.6+r*.8],0,'espanto','flutuaCima',t,{look:[0,1]})},
  fx(lt,u,t){const r=lt;const [x,y]=scrL(.9,2.1+r*2.6+2.6,-1.6+r*.8);friendAt('rabisco',[1.9,2.1+r*2.6+.6,-1.6+r*.8],1.0,{t,mode:'giz',pose:'cima',look:[-.4,-.5]});vlines(t,.22,'255,255,255',20)}},
 /* 25 · dentro da tempestade */
 {s:at('L16',.84),at:[-26,49,-22],clima:'tempestade',focus:[0,3,0],cam:[[1.8,-.4,3.6],[0,3.4,-.4],[1.5,-.2,3.2],[0,4.2,-.4],52],shake:.03,
  setup(lt,u,t){act(leoM,[0,1.5+lt*1.6,-.6],.3,'decidido','flutuaCima',t,{look:[0,1]});const fl2=(Math.floor(t*7)%5===0)?1:0;hemi.intensity=.55+fl2*1.4},
  fx(lt,u,t){rain(t,.45);const fl2=(Math.floor(t*7)%5===0)?1:0;bolt(Math.floor(t*7)*31+7,300+(Math.floor(t*7)%3)*240,0,H*.55,fl2);flash(fl2*.25,'200,210,255');
   friendAt('rabisco',[.9,1.4+lt*1.6,-.8],1.0,{t,mode:'giz',pose:'cima',expr:'medo',look:[-.3,-.6]});sfx('BRRUM',W*.7,H*.15,120,.1,'#c9d8ff','#3a4060',lt-.1,1.0);flash(sm(.75,1.2,lt),'255,255,255')}},
 /* 26 · acima das nuvens */
 {s:at('L17'),at:SKYO,clima:'ceu',focus:[0,1,8],cam:[[-.4,1.9,14.6],[-.6,2.3,10.6],[.2,3.4,19.4],[0,3.6,2],46],sky:1,bloom:.5,
  setup(lt,u,t){skyCrowd(t,'idle');const r=sm(0,.9,lt);act(leoM,[LEOSKY[0],lerp(-2.4,.35,r)+Math.sin(t*1.4)*.05,LEOSKY[2]],-.1,lt<.9?'espanto':'cimaFeliz','flutuaCima',t,{look:[0,.6]})},
  fx(lt,u,t){flash(1-sm(0,.5,lt));const k=sm(.6,1.3,lt);skyFriends(t,'cor',k);const r=sm(0,.9,lt);
   friendAt('rabisco',[LEOSKY[0]+1.3,lerp(-2.4,.35,r)+.4,LEOSKY[2]-.2],1.1,{t,mode:'giz',alpha:1-k,pose:'cima',look:[-.4,-.3],expr:'uau'});friendAt('rabisco',[LEOSKY[0]+1.3,lerp(-2.4,.35,r)+.4,LEOSKY[2]-.2],1.1,{t,mode:'cor',alpha:k,glow:1,pose:'cima',look:[-.4,-.3],expr:'uau'});
   if(lt<1.2){const [x,y]=scrL(LEOSKY[0],.4,LEOSKY[2]);for(let i=0;i<14;i++){const a=i/14*Math.PI*2,d=sm(0,1.2,lt)*300;fx.globalAlpha=1-sm(.4,1.2,lt);fx.fillStyle='#ffffff';fx.beginPath();fx.arc(x+Math.cos(a)*d,y+Math.sin(a)*d*.5,40,0,7);fx.fill();fx.strokeStyle='#16161d';fx.lineWidth=5;fx.stroke()}fx.globalAlpha=1}
   if(lt>1.0)sparkles(W/2,H*.4,t,'#fff6a0',18,200,500,18)}},
 /* 27 · a cidade das crianças */
 {s:at('L17',.47),at:SKYO,clima:'ceu',focus:[0,1,2],cam:[[-6.5,2.4,17.5],[-4.5,1.8,3],[6.5,2.6,17.5],[4.5,1.6,2],42],sky:1,bloom:.45,
  setup(lt,u,t){skyCrowd(t,'idle');act(leoM,LEOSKY,-.1,'cimaFeliz','parado',t);act(duda,[-30,0,-30],0,'feliz','parado',t);duda.g.visible=false},
  fx(lt,u,t){skyFriends(t,'cor',1);friendAt('rabisco',[LEOSKY[0]+1.2,.35+Math.sin(t*2)*.1,LEOSKY[2]-.1],1.05,{t,mode:'cor',pose:'tchau',look:[-.5,-.2]});
   [[-14,9,-14,'estrela'],[16,10,-20,'gato'],[-26,14,-34,'dino'],[4,15,-40,'coelho']].forEach(([x,y,z,k],i)=>friendAt(k,[x+2,y,z],2.6+i*.4,{t:t+i,mode:'cor',seed:i*7+3}))}},
 /* 28 · a Duda */
 {s:at('L18'),at:SKYO,clima:'ceu',focus:[2,1,10],cam:[[4.2,2.2,15.2],[2.3,2.3,10.5],[3.2,2.3,13.4],[2.3,2.35,10.5],38],sky:1,dof:.006,bloom:.45,
  setup(lt,u,t){skyCrowd(t,'idle',[0,1]);act(duda,DUDASKY,.25,lt<1.8?'feliz':'convencido','parado',t,{look:[-.6,0]})},
  fx(lt,u,t){friendAt('girafa',[DUDASKY[0]+1.4,.2,DUDASKY[2]-.6],2.5,{t,mode:'cor',look:[-1,0],flip:true,glow:1});if(lt>2.3)narrBox('NEM UM DIA A MAIS',60,120,sm(2.3,2.6,lt),'#ffd23f')}},
 /* 29 · "demorou, hein? olha lá embaixo." */
 {s:at('L19'),at:SKYO,clima:'ceu',focus:[1,1,10],cam:[[1.0,2.5,17.2],[.95,1.8,10.7],[.95,2.45,16.6],[.95,1.8,10.7],40],sky:1,bloom:.4,
  setup(lt,u,t){skyCrowd(t,'idle',[0,1]);const pt=lt>1.0;act(duda,[1.75,.05,10.5],pt?-1.2:-.5,pt?'decidido':'convencido',pt?'aponta':'parado',t,{look:pt?[-.4,-.6]:[-.8,0]});act(leoM,[.15,.05,10.9],.4,'espanto','parado',t,{look:[.8,0]})},
  fx(lt,u,t){friendAt('rabisco',[-.75,.3,10.7],.95,{t,mode:'cor',pose:'idle',look:[.6,0]});friendAt('girafa',[2.75,.2,9.9],2.4,{t,mode:'cor',look:[-1,0],flip:true});
   const [x,y]=scrL(1.75,2.9,10.5);if(lt>.05)bubble(lt<1.0?'DEMOROU, HEIN?':'OLHA LÁ EMBAIXO.',x,y,{pop:Math.min(1,(lt-.05)/.15),size:92,y:H*.2})}},
 /* 30 · por cima do ombro: o buraco nas nuvens */
 {s:at('L20'),at:SKYO,clima:'ceu',focus:[0,1,10.3],cam:[[.15,-3.6,5.0],[.15,1.1,10.6],[.15,-3.3,5.4],[.15,1.15,10.6],52],sky:1,
  setup(lt,u,t){act(duda,[1.0,.05,10.2],Math.PI-.15,'neutro','olhaBaixo',t);act(leoM,[-.75,.05,10.3],Math.PI+.15,'medo','olhaBaixo',t)},
  fx(lt,u,t){friendAt('rabisco',[.15,2.55,10.5],.75,{t,mode:'cor',pose:'medo',expr:'medo',look:[0,1]})}},
 /* 31 · a cidade presa por correntes */
 {s:at('L20',.37),at:SKYO,clima:'aereo',focus:[0,-60,0],cam:[[.3,30,1.2],[0,-60,0],[.2,26,.8],[0,-60,0],46],sky:1,town:1,hand:.03,bloom:.5,
  setup(lt,u,t){winsNight(1.2);fireTick(fire,t,.5);fireL.intensity=2},
  fx(lt,u,t){cloudFrame(t);vignette(.45);if(lt>1.3){ANCH.forEach((a,i)=>{if(i>2)return;a.getWorldPosition(v3);v3.project(cam);const x=(v3.x*.5+.5)*W,y=(-v3.y*.5+.5)*H;const k=sm(1.3+i*.25,1.6+i*.25,lt);fx.save();fx.globalAlpha=k;fx.strokeStyle='#ffd23f';fx.lineWidth=10;fx.setLineDash([22,16]);fx.beginPath();fx.arc(x,y,70+Math.sin(t*6)*6,0,7);fx.stroke();fx.restore()})}}},
 /* 32 · "a gente não flutua, Léo." */
 {s:at('L21'),at:SKYO,clima:'ceu',focus:[2,1,10],cam:[[3.4,2.45,13.6],[2.3,2.35,10.5],[3.3,2.45,13.3],[2.3,2.35,10.5],34],sky:1,dof:.008,bloom:.4,
  setup(lt,u,t){act(duda,DUDASKY,.35,'decidido','parado',t,{look:[.5,0]})},
  fx(lt,u,t){const [x,y]=scrL(DUDASKY[0],2.9,DUDASKY[2]);if(lt>.05)bubble('A GENTE NÃO FLUTUA, LÉO.',x,y,{pop:Math.min(1,(lt-.05)/.15),size:92,y:H*.2,maxw:760})}},
 /* 33 · "eles é que estão presos." */
 {s:at('L21',.55),at:SKYO,clima:'ceu',focus:[-.5,1,10],cam:[[-1.4,2.4,13.6],[-.5,2.3,10.9],[-1.35,2.4,13.3],[-.5,2.3,10.9],34],sky:1,dof:.008,bloom:.4,
  setup(lt,u,t){act(leoM,LEOSKY,-.3,'espanto','parado',t,{look:[.7,-.1]})},
  fx(lt,u,t){friendAt('rabisco',[LEOSKY[0]-1.0,.3,LEOSKY[2]+.2],1.0,{t,mode:'cor',pose:'medo',expr:'medo',look:[.6,0]});bubble('ELES É QUE ESTÃO PRESOS.',W*.95,H*.08,{pop:Math.min(1,lt/.15),size:92,y:H*.2,x:W*.5,maxw:760})}},
 /* 34 · um motor */
 {s:at('L22'),at:SKYO,clima:'ceuT',focus:[0,1,6],cam:[[0,3.4,19],[0,1.2,3],[0,3.2,17.8],[0,.9,3],44],sky:1,shake:.015,
  setup(lt,u,t){skyCrowd(t,'look');act(duda,DUDASKY,Math.PI*.9,'medo','recua',t);act(leoM,LEOSKY,Math.PI*1.05,'medo','parado',t);balloon.visible=true;balloon.position.set(0,SKYY-11.5+lt*1.2,0);balloon.userData.prop.rotation.z=t*40;balloon.userData.beam.visible=false;act(prumo,[0,-11.5+lt*1.2-.45,0],0,'convencido','parado',t)},
  fx(lt,u,t){skyFriends(t,'cor',1,[1,5]);sfx('VRRRM',W/2,H*.42,170,-.06,'#e8324a','#16161d',lt-.2,1.6)}},
 /* 35 · o balão da clínica */
 {s:at('L22',.38),at:SKYO,clima:'ceuT',focus:[0,3,4],cam:[[6.5,1.0,13.5],[0,3.6,0],[6.2,1.1,13.0],[0,5.4,0],50],sky:1,shake:.012,bloom:.55,
  setup(lt,u,t){skyCrowd(t,'scared');balloon.visible=true;const by=-3.2+lt*2.0;balloon.position.set(0,SKYY+by,0);balloon.rotation.y=-.5;balloon.userData.prop.rotation.z=t*40;balloon.userData.bfl.scale.y=1+Math.sin(t*20)*.2;
   act(prumo,[0,by-.45,0],-.5+Math.PI*.0,'convencido','lanterna',t,{look:[.4,-.4]});const sl=balloon.userData.sl;sl.getWorldPosition(v3);searchL.position.copy(v3);const tg=new T.Vector3(LEOSKY[0]+Math.sin(t*1.5)*3,SKYY+.5,LEOSKY[2]-2);searchL.target.position.copy(tg);searchL.intensity=6;sl.lookAt(tg);balloon.userData.beam.visible=true;return {cp:[7.0,1.4+lt*.3,16.5],ct:[0,by+3.2,0],fov:50}},
  fx(lt,u,t){skyFriends(t,'cor',1,[5]);sfx('VRRRM',W*.3,H*.2,120,-.1,'#e8324a','#16161d',lt,2.7)}},
 /* 36 · o Rabisco começa a sumir */
 {s:at('L23'),at:SKYO,clima:'ceuT',focus:[0,1,10],cam:[[.9,2.35,16.0],[-.35,1.6,10.8],[.85,2.3,15.6],[-.35,1.6,10.8],40],sky:1,dof:.006,bloom:.5,
  setup(lt,u,t){act(leoM,[LEOSKY[0]-.6,.25,LEOSKY[2]],.7,'medo','alcancaFrente',t,{look:[1,0]})},
  fx(lt,u,t){const e=clamp(lt/1.5,0,.62);const fl3=Math.sin(t*40)>.6?.75:1;friendAt('rabisco',[LEOSKY[0]+.9,.3,LEOSKY[2]-.1],1.15,{t,mode:'cor',pose:'alcanca',expr:'medo',look:[-1,0],erase:e,alpha:fl3,flip:true});
   const g=fx.createLinearGradient(W*.9,0,W*.4,H);g.addColorStop(0,'rgba(255,246,190,.35)');g.addColorStop(1,'rgba(255,246,190,0)');fx.fillStyle=g;fx.beginPath();fx.moveTo(W*.75,0);fx.lineTo(W*1.1,0);fx.lineTo(W*.9,H);fx.lineTo(W*.1,H);fx.closePath();fx.fill()}},
 /* 37 · título */
 {s:at('L23')+1.6,at:SKYO,clima:'ceuT',focus:[0,1,10],cam:[[.85,2.3,15.6],[-.35,1.6,10.8],[.83,2.28,15.45],[-.35,1.6,10.8],40],sky:1,dof:.007,bloom:.5,
  setup(lt,u,t){act(leoM,[LEOSKY[0]-.6,.25,LEOSKY[2]],.7,'medo','alcancaFrente',t,{look:[1,0]})},
  fx(lt,u,t){const fl3=Math.sin(t*40)>.6?.7:1;friendAt('rabisco',[LEOSKY[0]+.9,.3,LEOSKY[2]-.1],1.15,{t,mode:'cor',pose:'alcanca',expr:'medo',look:[-1,0],erase:.62+lt*.04,alpha:fl3,flip:true});titleCard(clamp(lt/3.3,0,1))}}
];
SH.push({s:900,at:[200,0,200],nofade:1,clima:'dia',focus:[0,1,0],cam:[[0,1.6,7],[0,1.5,0],[0,1.6,7],[0,1.5,0],34],
  setup(lt,u,t){const D=window.DBG||{};const L2=D.list||['leo'];const M={leo,leoB,leoM,duda,mae,pai,prumo,bia};L2.forEach((k,i)=>{const c=M[k];act(c,[(i-(L2.length-1)/2)*1.6,0,0],D.ry||0,D.ex||'neutro',D.pose||'parado',1)});if(D.cam)return D.cam}});
SH.forEach((s,i)=>s.e=SH[i+1]?SH[i+1].s:TL.total);
function cloudFrame(t){let s2=41;const r=()=>{s2=(s2*16807)%2147483647;return s2/2147483647};for(let i=0;i<46;i++){const a=i/46*Math.PI*2+r()*.1;const rx=W*.62,ry=H*.56;const x=W/2+Math.cos(a)*rx*(1+r()*.12),y=H/2+Math.sin(a)*ry*(1+r()*.1);const rad=120+r()*110+Math.sin(t+i)*6;fx.fillStyle=i%3?'#f6eefc':'#ffe6cc';fx.beginPath();fx.arc(x,y,rad,0,7);fx.fill();fx.strokeStyle='#16161d';fx.lineWidth=8;fx.stroke()}for(let i=0;i<46;i++){const a=i/46*Math.PI*2;fx.fillStyle=i%3?'#f6eefc':'#ffe6cc';fx.beginPath();fx.arc(W/2+Math.cos(a)*W*.75,H/2+Math.sin(a)*H*.66,200,0,7);fx.fill()}}
function titleCard(u){const a=sm(0,.22,u);fx.fillStyle=`rgba(12,10,30,${.62*a})`;fx.fillRect(0,0,W,H);const sc=.82+.18*ease(Math.min(1,u*3));fx.save();fx.translate(W/2,H*.38);fx.scale(sc,sc);fx.globalAlpha=a;
  txt('ACIMA',0,-150,200,-.04,'#ffffff','#5aa8ff');txt('DAS NUVENS',0,60,170,-.04,'#ffd23f','#e8324a');fx.restore();
  if(u>.4){fx.globalAlpha=sm(.4,.55,u);txt('PARTE 2?',W/2,H*.6,120,.03,'#e8324a','#16161d')}fx.globalAlpha=1}

/* ---------- render ---------- */
function renderAt(t){
  let sh=SH[0];for(const s of SH)if(t>=s.s)sh=s;
  const lt=t-sh.s,u=clamp(lt/(sh.e-sh.s),0,1);OFF=sh.at||[0,0,0];
  for(const k in SETS)SETS[k].visible=false;
  sun.castShadow=!(sh.sky&&sh.town);if(sh.sky){sky.visible=true;if(sh.town)town.visible=true}else{const m={'-60,0,-60':'rua','60,0,60':'quarto','-60,0,60':'coz','60,0,-60':'clin','100,0,0':'sap'}[OFF.join(',')];if(m)SETS[m].visible=true;else if(!sh.at)town.visible=true;else sky.visible=true}
  hideAll();
  const fo=[sh.focus[0]+OFF[0],sh.focus[1]+OFF[1],sh.focus[2]+OFF[2]];clima(sh.clima,fo);
  const ov=sh.setup(lt,u,t);
  let [p0,t0,p1,t1,f]=sh.cam,e=ease(u);if(ov){p0=p1=ov.cp;t0=t1=ov.ct;f=ov.fov}
  cam.position.set(lerp(p0[0],p1[0],e)+OFF[0],lerp(p0[1],p1[1],e)+OFF[1],lerp(p0[2],p1[2],e)+OFF[2]);
  let shk=sh.shake||0;if(sh.shakeAt!==undefined&&lt>sh.shakeAt)shk=.06*(1-sm(sh.shakeAt,sh.shakeAt+.5,lt));
  if(shk){cam.position.x+=Math.sin(t*71)*shk;cam.position.y+=Math.cos(t*63)*shk}
  const hh=sh.hand??.014;cam.position.x+=Math.sin(t*1.3)*hh+Math.sin(t*3.1+2)*hh*.4;cam.position.y+=Math.sin(t*1.7+1)*hh*.7;
  const tg=new T.Vector3(lerp(t0[0],t1[0],e)+OFF[0],lerp(t0[1],t1[1],e)+OFF[1],lerp(t0[2],t1[2],e)+OFF[2]);
  cam.fov=f;cam.near=(sh.sky&&sh.town)?2.5:.1;cam.updateProjectionMatrix();cam.lookAt(tg.x+Math.sin(t*1.1+4)*hh*.5,tg.y+Math.sin(t*1.5)*hh*.4,tg.z);
  if(Math.abs(tg.x-cam.position.x)<1e-3&&Math.abs(tg.z-cam.position.z)<1e-3)cam.lookAt(tg.x,tg.y,tg.z+.001);
  const g2=GR[sh.clima]||GR.dia;finP.uniforms.uGain.value.set(...g2[0]);finP.uniforms.uLift.value.set(...g2[1]);finP.uniforms.uSat.value=g2[2];finP.uniforms.uT.value=t;
  bokeh.enabled=!!sh.dof;if(sh.dof){bokeh.uniforms.focus.value=cam.position.distanceTo(tg);bokeh.uniforms.aperture.value=sh.dof}
  bloom.strength=sh.bloom??.3;
  {const rc=RIM[sh.clima]||RIM.dia;rimL.color.set(rc[0]);rimL.intensity=rc[1];const d=tg.clone().sub(cam.position).setY(0).normalize();rimL.target.position.copy(tg);rimL.position.copy(tg).addScaledVector(d,8).add(new T.Vector3(0,4,0))}
  comp.render();
  fx.clearRect(0,0,W,H);if(sh.fx)sh.fx(lt,u,t);
  const fin=TL.total-t;if(fin<.35&&!sh.nofade)flash(Math.min(1,1-fin/.35),'0,0,0');if(t<.12)flash(1-t/.12,'0,0,0');
}
/* ---------- pós: bloom, profundidade de campo, cor e papel ---------- */
const comp=new T.EffectComposer(R);comp.setPixelRatio(1);comp.setSize(W,H);
const rp=new T.RenderPass(S,cam);comp.addPass(rp);
const bokeh=new T.BokehPass(S,cam,{focus:4,aperture:.0025,maxblur:.008,width:W,height:H});bokeh.enabled=false;comp.addPass(bokeh);
const bloom=new T.UnrealBloomPass(new T.Vector2(W/2,H/2),.35,.5,.97);comp.addPass(bloom);
const FinalShader={uniforms:{tDiffuse:{value:null},uGain:{value:new T.Vector3(1,1,1)},uLift:{value:new T.Vector3(0,0,0)},uSat:{value:1},uT:{value:0},uVig:{value:.18}},
 vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`uniform sampler2D tDiffuse;uniform vec3 uGain,uLift;uniform float uSat,uT,uVig;varying vec2 vUv;
 float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
 float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
 void main(){vec3 c=texture2D(tDiffuse,vUv).rgb;c=c*uGain+uLift*(1.-c);float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,uSat);
  vec4 o=LinearTosRGB(vec4(max(c,0.),1.));vec2 px=vUv*vec2(${W}.,${H}.);
  float paper=.965+.035*vn(px*.035)+.02*(vn(px*.4)-.5);float grain=(h(px+fract(uT*7.3)*91.)-.5)*.035;
  vec2 d=vUv-.5;d.y*=1.25;float vg=1.-uVig*smoothstep(.25,.85,length(d));
  gl_FragColor=vec4(o.rgb*paper*vg+grain,1.);}`};
const finP=new T.ShaderPass(FinalShader);comp.addPass(finP);
const GR={dia:[[1.03,1.0,.95],[0,0,.008],1.12],noite:[[.88,.94,1.12],[0,.004,.015],.95],fogueira:[[1.1,.98,.9],[.01,.0,.012],1.1],clinica:[[.94,1.0,1.0],[0,.004,.004],1.0],cozinha:[[1.06,1.0,.9],[.006,.003,0],1.05],aniver:[[1.12,.96,.85],[.004,0,.012],1.05],
 quarto:[[.9,.95,1.12],[0,.004,.016],.95],tempestade:[[.9,.94,1.08],[.006,.008,.02],.7],ceu:[[.98,.96,.9],[.004,.002,0],1.15],ceuT:[[1.06,.96,.94],[.008,0,.014],1.0],aereo:[[.9,.95,1.1],[0,.004,.016],1.0],titulo:[[.95,.92,1.08],[.006,0,.02],1.0]};
const out=document.createElement('canvas');out.width=W;out.height=H;const oc=out.getContext('2d');
function frameJPEG(t,q=.92){renderAt(t);oc.drawImage(R.domElement,0,0);oc.drawImage(FXC,0,0);return out.toDataURL('image/jpeg',q)}
window.renderAt=renderAt;window.frameJPEG=frameJPEG;window.TOTAL=TL.total;
window.READY=(document.fonts?Promise.all([document.fonts.load('100px Bangers'),document.fonts.load('900 40px Nunito')]):Promise.resolve()).then(()=>{ALLTEX.forEach(t=>t.userData.redraw());BURNERS.forEach(b=>b.drawBase());renderAt(0);return true});
</script>
</body>
</html>
