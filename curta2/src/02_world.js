/* ---------- utilidades de cenário ---------- */
function mergeGeos(list){let nv=0,ni=0;list.forEach(g=>{nv+=g.attributes.position.count;ni+=g.index?g.index.count:g.attributes.position.count});
  const pos=new Float32Array(nv*3),nor=new Float32Array(nv*3),idx=new Uint32Array(ni);let ov=0,oi=0;
  list.forEach(g=>{const p=g.attributes.position,n=g.attributes.normal;pos.set(p.array,ov*3);nor.set(n.array,ov*3);
    if(g.index){for(let k=0;k<g.index.count;k++)idx[oi+k]=g.index.array[k]+ov;oi+=g.index.count}else{for(let k=0;k<p.count;k++)idx[oi+k]=ov+k;oi+=p.count}ov+=p.count});
  const G=new T.BufferGeometry();G.setAttribute('position',new T.BufferAttribute(pos,3));G.setAttribute('normal',new T.BufferAttribute(nor,3));G.setIndex(new T.BufferAttribute(idx,1));G.computeBoundingSphere();return G}
function puffGeo(x,y,z,r,sy=.62,seg=14){const g=new T.SphereGeometry(r,seg,Math.max(6,Math.round(seg*.65)));g.scale(1,sy,1);g.translate(x,y,z);return g}
const glass=toon('#9fe3ff',{emissive:'#ffcf6b'});
const warmWin=toon('#3a2a40',{emissive:'#ffb85a',ei:0,fresh:true});
const stripeTex=[['#ff3b3b','#ffffff'],['#2e6bff','#ffffff'],['#3ecf6e','#fff7e6'],['#ffd23f','#ff8a1f'],['#ff6f91','#ffffff'],['#1f9aa8','#ffffff']].map(([a,b])=>{const t=canvasTex(256,64,(x)=>{for(let i=0;i<8;i++){x.fillStyle=i%2?b:a;x.fillRect(i*32,0,32,64)}});t.wrapS=T.RepeatWrapping;t.repeat.set(2,1);return t});
const signTexs=[];
function signTex(txt2,bg,fg,w=512,fs=92){const t=canvasTex(w,128,(x)=>{x.fillStyle=bg;rrect(x,4,4,w-8,120,24);x.fill();x.lineWidth=8;x.strokeStyle='#16161d';x.stroke();x.font=fs+'px Bangers, Nunito, sans-serif';x.textAlign='center';x.textBaseline='middle';x.fillStyle='#16161d';x.fillText(txt2,w/2+4,72);x.fillStyle=fg;x.fillText(txt2,w/2,66)});signTexs.push(t);return t}
function plane(par,w,h,tex,x,y,z,o={}){const m=toon('#ffffff',{map:tex});if(o.solid){m.transparent=false;m.depthWrite=true;m.polygonOffset=false}if(o.em){m.emissive=new T.Color('#ffffff');m.emissiveMap=tex;m.emissiveIntensity=o.em}const pm=new T.Mesh(new T.PlaneGeometry(w,h),m);pm.receiveShadow=true;return add(par,pm,x,y,z)}
function bulbMat(c='#ffcf6b'){return toon('#fff3d0',{emissive:c,ei:0,fresh:true})}
const bulbs=[];
function lamp(par,x,z,ry=0){const lp=new T.Group();lp.position.set(x,0,z);lp.rotation.y=ry;par.add(lp);add(lp,P(rbox(.34,.18,.34,.05,2),'#2d3047',.012),0,.09,0);add(lp,P(new T.CylinderGeometry(.05,.065,3.1,10),'#2d3047',.014),0,1.6,0);add(lp,P(new T.TorusGeometry(.32,.045,6,14,Math.PI/2),'#2d3047',.012),-.32,3.15,0);add(lp,P(new T.ConeGeometry(.2,.2,12),'#2d3047',.012),-.64,3.38,0).rotation.z=Math.PI;const bm=bulbMat();bulbs.push(bm);add(lp,new T.Mesh(new T.SphereGeometry(.11,12,10),bm),-.64,3.22,0);return lp}
function tree(par,x,z,s=1,col='#3ecf6e'){const t=new T.Group();t.position.set(x,0,z);t.scale.setScalar(s);par.add(t);add(t,P(new T.CylinderGeometry(.09,.12,.9,8),'#8a4b2a',.012),0,.45,0);[[0,1.25,0,.5],[.34,1.02,.15,.36],[-.3,1.08,-.1,.38],[.05,1.6,-.05,.32]].forEach(([a,b,c,r])=>add(t,P(new T.SphereGeometry(r,18,14),col,.016),a,b,c));return t}
function cloud(par,x,y,z,s,col='#ffffff'){const g=new T.Group();g.position.set(x,y,z);g.scale.setScalar(s);par.add(g);[[0,0,0,1.6],[1.6,-.3,.2,1.2],[-1.6,-.35,0,1.15],[.7,.7,-.2,1.1],[-.8,.55,.1,1.0]].forEach(([a,b,c,r])=>{const m=new T.Mesh(new T.SphereGeometry(r,18,12),toon(col));ink(m,.05);add(g,m,a,b,c)});return g}
function woodTex(base,dark,n=8,w=512){return canvasTex(w,w,(x)=>{x.fillStyle=base;x.fillRect(0,0,w,w);let sd=5;const r=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};for(let i=0;i<n;i++){x.fillStyle=i%2?dark:base;x.globalAlpha=.25;x.fillRect(0,i*w/n,w,w/n);x.globalAlpha=1;x.strokeStyle='rgba(60,30,10,.55)';x.lineWidth=4;x.beginPath();x.moveTo(0,i*w/n);x.lineTo(w,i*w/n);x.stroke();const off=r()*w;x.beginPath();x.moveTo(off,i*w/n);x.lineTo(off,(i+1)*w/n);x.stroke();for(let k=0;k<5;k++){x.strokeStyle='rgba(90,50,20,.18)';x.lineWidth=2;x.beginPath();const yy=i*w/n+r()*w/n;x.moveTo(0,yy);x.bezierCurveTo(w*.3,yy+6,w*.6,yy-6,w,yy);x.stroke()}}})}
function tileTex(a,b,n=8,w=512,line='rgba(20,30,40,.35)'){return canvasTex(w,w,(x)=>{const s=w/n;for(let i=0;i<n;i++)for(let j=0;j<n;j++){x.fillStyle=(i+j)%2?a:b;x.fillRect(i*s,j*s,s,s)}x.strokeStyle=line;x.lineWidth=3;for(let i=0;i<=n;i++){x.beginPath();x.moveTo(i*s,0);x.lineTo(i*s,w);x.stroke();x.beginPath();x.moveTo(0,i*s);x.lineTo(w,i*s);x.stroke()}})}
function floorMesh(par,w,d,tex,rep=[2,2],y=0){tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.repeat.set(...rep);const m=toon('#ffffff',{map:tex});m.transparent=false;m.depthWrite=true;m.polygonOffset=false;const f=new T.Mesh(new T.PlaneGeometry(w,d),m);f.rotation.x=-Math.PI/2;f.receiveShadow=true;return add(par,f,0,y,0)}
function wallMesh(par,w,h,tex,rep,x,y,z,ry=0){tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.repeat.set(...rep);const m=toon('#ffffff',{map:tex});m.transparent=false;m.depthWrite=true;m.polygonOffset=false;const f=new T.Mesh(new T.PlaneGeometry(w,h),m);f.rotation.y=ry;f.receiveShadow=true;return add(par,f,x,y,z)}

/* ================= CIDADE (praça, origem) ================= */
const town=new T.Group();S.add(town);
add(town,P(new T.CylinderGeometry(16,16,.4,72),'#e8e0cc',.016),0,-.2,0);
const groundT=canvasTex(2048,2048,(x,w,h)=>{const c=w/2,k=w/30;x.fillStyle='#e6d6b4';x.fillRect(0,0,w,h);let sd=3;const r=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};
  const pal=['#ecdcba','#e2cfa8','#f0e3c6','#dcc79d','#e8d5b0'];
  for(let rr=3.4;rr<15;rr+=.46){const n=Math.floor(2*Math.PI*rr/.52);for(let j=0;j<n;j++){const a0=(j+(Math.round(rr/.46)%2)*.5)/n*Math.PI*2,a1=a0+Math.PI*2/n*.9;x.beginPath();x.arc(c,c,rr*k,a0,a1);x.arc(c,c,(rr+.4)*k,a1,a0,true);x.closePath();x.fillStyle=pal[Math.floor(r()*5)];x.fill();x.strokeStyle='rgba(120,90,50,.45)';x.lineWidth=3;x.stroke()}}
  x.fillStyle='#5a4a40';x.beginPath();x.arc(c,c,3.3*k,0,7);x.fill();x.fillStyle='#3a2f2a';x.beginPath();x.arc(c,c,2.2*k,0,7);x.fill();
  for(let j=0;j<900;j++){x.fillStyle=`rgba(90,60,30,${r()*.08})`;x.beginPath();x.arc(r()*w,r()*h,2+r()*6,0,7);x.fill()}
  x.fillStyle='rgba(20,15,10,.5)';for(let j=0;j<60;j++){x.beginPath();x.arc(c+(r()-.5)*4*k,c+(r()-.5)*4*k,4+r()*10,0,7);x.fill()}});
groundT.anisotropy=8;
{const gm=toon('#ffffff',{map:groundT});gm.transparent=false;gm.depthWrite=true;gm.polygonOffset=false;const gr=add(town,new T.Mesh(new T.CircleGeometry(15.6,96),gm),0,.003,0);gr.rotation.x=-Math.PI/2;gr.receiveShadow=true}
add(town,P(new T.CylinderGeometry(23,23,.3,60),'#9a958a',.012),0,-.24,0);
/* o torrão de terra embaixo da cidade + correntes (só aparece visto de cima) */
{const ch=P(new T.ConeGeometry(23.2,13,44,3,true),'#8a5a3a',.03);ch.rotation.x=Math.PI;ch.position.y=-6.9;town.add(ch);
 const lay=P(new T.CylinderGeometry(23.3,22.2,1.4,44,1,true),'#5e8f4a',.02);lay.position.y=-.9;town.add(lay);
 for(let i=0;i<26;i++){const a=i/26*Math.PI*2+.1,rr=14+((i*7)%5)*1.4,y=-2-((i*3)%6)*1.3;add(town,P(new T.DodecahedronGeometry(1.2+(i%3)*.5,0),['#7a4c30','#9a6a44','#6b4430'][i%3],.02),Math.sin(a)*rr*(1+y/13),y,Math.cos(a)*rr*(1+y/13))}
 for(let i=0;i<18;i++){const a=i/18*Math.PI*2;const pts=[];const r0=8+((i*5)%9);for(let k=0;k<6;k++)pts.push(new T.Vector3(Math.sin(a+k*.06)*r0*(1-k*.08),-12.8-k*1.1,Math.cos(a+k*.06)*r0*(1-k*.08)));add(town,new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts),12,.12,5),toon('#4a2f1f')))}}
const farG=new T.Group();farG.position.y=-24;town.add(farG);
{const ft=canvasTex(1024,1024,(x,w)=>{let sd=9;const r=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};x.fillStyle='#5f9a52';x.fillRect(0,0,w,w);const cols=['#6fae5a','#8cc46a','#4f8a46','#a8c96a','#7fb85e','#c9b46a'];for(let i=0;i<70;i++){x.save();x.translate(r()*w,r()*w);x.rotate(r()*3);x.fillStyle=cols[i%6];x.fillRect(-60,-40,90+r()*120,60+r()*90);x.strokeStyle='rgba(40,60,30,.4)';x.lineWidth=4;x.strokeRect(-60,-40,90+r()*60,60+r()*50);x.restore()}
   x.strokeStyle='#d9c79a';x.lineWidth=10;for(let i=0;i<5;i++){x.beginPath();x.moveTo(r()*w,0);x.bezierCurveTo(r()*w,w*.3,r()*w,w*.7,r()*w,w);x.stroke()}});
 const fg=floorMesh(farG,320,320,ft,[1,1]);
 [[-60,-40,9],[50,-70,12],[80,30,8],[-70,60,10],[20,90,9],[-90,-80,11]].forEach(([x,z,s])=>{add(farG,P(new T.SphereGeometry(s,20,12),'#4f8a46',.03),x,-s*.55,z)})}
const ANCH=[],CHAINS=[];
{const chM=toon('#6d7183');
 for(let i=0;i<6;i++){const a=i/6*Math.PI*2+.5;const top=new T.Vector3(Math.sin(a)*21.6,-1.6,Math.cos(a)*21.6),bot=new T.Vector3(Math.sin(a)*44,-22.5,Math.cos(a)*44);
  const st=new T.Group();st.position.copy(bot);town.add(st);add(st,P(new T.CylinderGeometry(1.3,1.8,3,14),'#3a3d4a',.03),0,.5,0);add(st,P(new T.TorusGeometry(1.0,.32,8,18),'#4a4d5a',.02),0,2.2,0);ANCH.push(st);
  const ring=P(new T.TorusGeometry(1.2,.36,8,18),'#4a4d5a',.02);ring.position.copy(top);ring.lookAt(bot);town.add(ring);
  const d=bot.clone().sub(top),len=d.length(),n=Math.floor(len/1.75);const q=new T.Quaternion().setFromUnitVectors(new T.Vector3(0,0,1),d.clone().normalize());
  for(let k=0;k<=n;k++){const L2=new T.Mesh(new T.TorusGeometry(.95,.27,8,18),chM);ink(L2,.03);L2.scale.set(1,.62,1);const pp=top.clone().addScaledVector(d,k/n);L2.position.copy(pp);L2.quaternion.copy(q);L2.rotateY(Math.PI/2);if(k%2)L2.rotateX(Math.PI/2);town.add(L2);CHAINS.push(L2)}}}
/* prédios em volta da praça */
function bld(par,ang,rad,w,h,d,col,trim){const b=new T.Group();b.position.set(Math.sin(ang)*rad,0,Math.cos(ang)*rad);b.rotation.y=ang+Math.PI;par.add(b);
  add(b,P(rbox(w,h,d,.08,3),col,.016),0,h/2,0);add(b,P(rbox(w+.14,.2,d+.14,.06,2),trim,.014),0,h,0);
  const cols=Math.max(2,Math.round(w/.8));for(let y=2.0;y<h-.6;y+=1.05)for(let i=0;i<cols;i++){const wx=(i-(cols-1)/2)*(w/cols);add(b,P(rbox(.56,.7,.08,.04,2),'#fff7e6',.01),wx,y,d/2);add(b,new T.Mesh(rbox(.42,.54,.06,.03,2),glass),wx,y,d/2+.03);
    if(rnd()<.35){add(b,P(rbox(.6,.16,.2,.04,2),'#8a5233',.008),wx,y-.42,d/2+.1);[-.18,0,.18].forEach((fx2,j)=>add(b,P(new T.SphereGeometry(.09,8,6),['#ff6f91','#ffd23f','#ffffff','#ff3b3b'][(j+Math.floor(y))%4],.006),wx+fx2,y-.3,d/2+.12))}}
  add(b,P(rbox(.8,1.4,.1,.05,2),trim,.012),-w/2+.75,.7,d/2+.02);add(b,P(rbox(.62,1.25,.06,.04,2),'#5a3825',.008),-w/2+.75,.66,d/2+.06);
  const aw=new T.Mesh(rbox(w*.55,.08,.7,.03,2),toon('#ffffff',{map:stripeTex[Math.floor(rnd()*stripeTex.length)]}));aw.material.transparent=false;aw.material.depthWrite=true;ink(aw,.008);aw.position.set(w*.12,1.55,d/2+.32);aw.rotation.x=.32;aw.castShadow=true;b.add(aw);
  add(b,P(rbox(w*.5,.9,.06,.03,2),'#fff7e6',.008),w*.12,.75,d/2+.02);add(b,new T.Mesh(rbox(w*.44,.75,.05,.02,2),glass),w*.12,.75,d/2+.05);
  if(rnd()<.5){add(b,P(new T.CylinderGeometry(.35,.35,.6,14),'#8f93a6',.012),w*.25,h+.4,0);add(b,P(new T.ConeGeometry(.4,.25,14),'#6a6f8c',.01),w*.25,h+.82,0)}
  return b}
const BC=[['#ff7a59','#c8433f'],['#ffd23f','#d9822b'],['#3fb0ff','#2a6fc7'],['#1f9aa8','#13707c'],['#ff9fb0','#d96a84'],['#f7f4ee','#b9bccb']];
for(let i=0;i<14;i++){const a=i/14*Math.PI*2+.1;if(Math.abs(Math.atan2(Math.sin(a-Math.PI),Math.cos(a-Math.PI)))<.32)continue;const c=BC[i%6];bld(town,a,17+(i%3),3+(i%2)*1.2,4+((i*5)%4)*1.6,2.4,c[0],c[1])}
/* Clínica do Dr. Prumo (atrás da fogueira) */
const spiralTex=canvasTex(512,512,(x,w)=>{x.fillStyle='#ffffff';x.fillRect(0,0,w,w);x.save();x.translate(w/2,w/2);x.fillStyle='#16161d';x.beginPath();for(let a=0;a<Math.PI*10;a+=.05){const r=a*7.6;x.lineTo(Math.cos(a)*r,Math.sin(a)*r)}for(let a=Math.PI*10;a>0;a-=.05){const r=a*7.6+19;x.lineTo(Math.cos(a)*r,Math.sin(a)*r)}x.fill();x.restore();x.globalCompositeOperation='destination-in';x.beginPath();x.arc(w/2,w/2,w/2-4,0,7);x.fill()});
const spiralTexR=canvasTex(512,512,(x,w)=>{x.fillStyle='#ffffff';x.fillRect(0,0,w,w);x.save();x.translate(w/2,w/2);x.fillStyle='#e8324a';x.beginPath();for(let a=0;a<Math.PI*8;a+=.05){const r=a*9.5;x.lineTo(Math.cos(a)*r,Math.sin(a)*r)}for(let a=Math.PI*8;a>0;a-=.05){const r=a*9.5+24;x.lineTo(Math.cos(a)*r,Math.sin(a)*r)}x.fill();x.restore()});
const clinExt=new T.Group();clinExt.position.set(0,0,-18.2);town.add(clinExt);
add(clinExt,P(rbox(7,7.2,3.4,.1,3),'#f4f7f8',.02),0,3.6,0);add(clinExt,P(rbox(7.2,.3,3.6,.06,2),'#1f9aa8',.014),0,7.25,0);add(clinExt,P(rbox(7.1,.5,3.5,.06,2),'#1f9aa8',.014),0,.25,0);
for(let r2=0;r2<3;r2++)for(let i=0;i<4;i++){const wx=-2.4+i*1.6,y=2.2+r2*1.7;if(r2===0&&Math.abs(wx)<1)continue;add(clinExt,P(rbox(.8,1.0,.08,.04,2),'#1f9aa8',.01),wx,y,1.72);add(clinExt,new T.Mesh(rbox(.64,.84,.06,.03,2),glass),wx,y,1.75)}
add(clinExt,P(rbox(1.5,2.0,.1,.05,2),'#1f9aa8',.012),0,1.0,1.72);add(clinExt,new T.Mesh(rbox(1.3,1.85,.06,.03,2),glass),0,.98,1.76);
{const sp=new T.Mesh(new T.CylinderGeometry(1.6,1.6,.2,40),[toon('#16161d'),toon('#ffffff',{map:spiralTex}),toon('#16161d')]);sp.material[1].transparent=false;sp.material[1].depthWrite=true;sp.material[1].polygonOffset=false;sp.rotation.x=Math.PI/2;ink(sp,.02);add(clinExt,sp,0,8.9,0);clinExt.userData.sp=sp;
 add(clinExt,P(rbox(.3,1.2,.3,.05,2),'#16161d',.01),0,7.8,0)}
add(clinExt,P(rbox(4.8,.9,.16,.06,2),'#16161d',.016),0,6.5,1.75);plane(clinExt,4.6,.8,signTex('CLÍNICA DR. PRUMO','#f4f7f8','#1f9aa8',1024,96),0,6.5,1.84,{solid:true});
/* fogueira */
function bonfire(par){const g=new T.Group();par.add(g);
  for(let i=0;i<14;i++){const a=i/14*Math.PI*2;add(g,P(new T.DodecahedronGeometry(.32,0),i%2?'#8f93a6':'#6d7183',.014),Math.sin(a)*1.25,.18,Math.cos(a)*1.25).rotation.set(i,i*2,0)}
  for(let i=0;i<6;i++){const lg=add(g,P(new T.CylinderGeometry(.12,.14,1.9,8),'#6b4430',.014),0,.45,0);lg.rotation.set(Math.PI/2-.5,i/6*Math.PI*2,0);lg.translateY(-.15)}
  const flames=[];const prof=[[0,0],[.42,.12],[.55,.4],[.46,.72],[.26,1.05],[.08,1.32],[0,1.42]].map(([a,b])=>new T.Vector2(a,b));const fg=new T.LatheGeometry(prof,14);
  const FC=[['#ff5a1a',.78,0,3,.95],['#ff8a1a',.6,.12,3,.8],['#ffc93c',.45,.24,2,.7],['#fff1b0',.28,.36,1,.5]];
  FC.forEach(([c,s0,y0,n,sp],i)=>{for(let k=0;k<n;k++){const m=new T.Mesh(fg,toon(c,{emissive:c,ei:1.25,fresh:true}));if(i<2)ink(m,.018);const a=k/n*Math.PI*2+i;const off=n>1?.32*sp:0;m.position.set(Math.sin(a)*off,.38+y0*.4,Math.cos(a)*off);m.scale.setScalar(s0);m.rotation.set(Math.cos(a)*.18*(n>1),0,-Math.sin(a)*.18*(n>1));m.userData.ph=i*1.7+k*2.3;m.userData.s0=s0;m.userData.r0=[m.rotation.x,m.rotation.z];g.add(m);flames.push(m)}});
  return {g,flames}}
const fire=bonfire(town);
const fireL=new T.PointLight(0xff8a3a,0,22,1.3);fireL.position.set(0,2.2,0);S.add(fireL);
function fireTick(f,t,amp=1){f.flames.forEach(m=>{const p=m.userData.ph,s0=m.userData.s0;const s=1+Math.sin(t*11+p)*.14*amp+Math.sin(t*23+p*2)*.07*amp;m.scale.set(s0/Math.sqrt(s),s0*s,s0/Math.sqrt(s));m.rotation.x=m.userData.r0[0]+Math.sin(t*6+p)*.07;m.rotation.z=m.userData.r0[1]+Math.sin(t*7+p)*.09})}
/* praça: lampiões, árvores, varal de bandeirinhas */
[[-6,-3,0],[6,-3,Math.PI],[-7,6,0],[7,6,Math.PI]].forEach(([x,z,r])=>lamp(town,x,z,r));
[[-9,-6],[9,-6],[-11.5,2],[11.5,2],[-6,10],[6,10]].forEach(([x,z])=>tree(town,x,z,1.3));
const flags=new T.Group();town.add(flags);
[[.35,.35+Math.PI-.5],[-.35,-.35+Math.PI+.5],[1.4,1.4+Math.PI-.9],[-1.4,-1.4+Math.PI+.9]].forEach(([a0,a1],li)=>{
  const p0=new T.Vector3(Math.sin(a0)*15.5,7.4,Math.cos(a0)*15.5),p1=new T.Vector3(Math.sin(a1)*15.5,7.4,Math.cos(a1)*15.5);const n=46;const pts=[];
  for(let i=0;i<=n;i++){const u=i/n;const q=p0.clone().lerp(p1,u);q.y-=Math.sin(u*Math.PI)*1.5;pts.push(q)}
  add(flags,new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts),60,.018,4),basic('#16161d')));
  for(let i=1;i<n;i+=2){const q=pts[i];const lm=bulbMat(['#ffb347','#ff6f91','#ffd23f','#7fd6e0'][(i+li)%4]);bulbs.push(lm);const f=add(flags,new T.Mesh(new T.SphereGeometry(.16,10,8),lm),q.x,q.y-.2,q.z);f.scale.y=1.25;ink(f,.006)}});

/* ================= RUA (casas do Léo e da Duda) ================= */
const RUA=[-60,0,-60];const rua=new T.Group();rua.position.set(...RUA);S.add(rua);
{const at2=canvasTex(512,512,(x,w)=>{x.fillStyle='#5a5f78';x.fillRect(0,0,w,w);let sd=4;const r=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};for(let i=0;i<500;i++){x.fillStyle=`rgba(${r()<.5?20:140},${r()<.5?20:140},${r()<.5?40:160},.12)`;x.fillRect(r()*w,r()*w,3,3)}});floorMesh(rua,140,140,at2,[18,18],-.01)}
add(rua,P(rbox(60,.18,1.8,.04,2),'#d9d2c0',.012),0,.09,-.7);add(rua,P(rbox(60,.2,.2,.04,2),'#b9b4a6',.01),0,.1,.25);
for(let i=-12;i<=12;i++)add(rua,P(rbox(1.0,.02,.16,.01,1),'#ffd23f',0),i*2.2,.012,3.2);
add(rua,P(rbox(60,.18,1.8,.04,2),'#d9d2c0',.012),0,.09,7.1);
const HOUSES=[];
function house(x,col,trim,roof,o={}){const h=new T.Group();h.position.set(x,0,-3.3);rua.add(h);const W2=3.7,H2=4.6,D2=3.2;
  add(h,P(rbox(W2,H2,D2,.08,3),col,.02),0,H2/2,0);add(h,P(rbox(W2+.12,.22,D2+.12,.05,2),trim,.014),0,.11,0);add(h,P(rbox(W2+.1,.12,D2+.1,.04,2),trim,.012),0,2.35,0);
  {const sh=new T.Shape();sh.moveTo(-W2/2-.35,0);sh.lineTo(W2/2+.35,0);sh.lineTo(0,1.9);sh.closePath();const rg=new T.ExtrudeGeometry(sh,{depth:D2+.5,bevelEnabled:false});rg.translate(0,0,-(D2+.5)/2);rg.computeVertexNormals();add(h,P(rg,roof,.022),0,H2,0)}
  {const sh=new T.Shape();sh.moveTo(-W2/2+.05,0);sh.lineTo(W2/2-.05,0);sh.lineTo(0,1.6);sh.closePath();const rg=new T.ShapeGeometry(sh);add(h,new T.Mesh(rg,toon(col)),0,H2,D2/2+.001)}
  add(h,P(rbox(.5,1.2,.5,.04,2),trim,.014),W2*.28,H2+1.2,-.3);
  const door=new T.Group();door.position.set(-.9,0,D2/2);h.add(door);add(door,P(rbox(1.0,1.95,.12,.04,2),trim,.012),0,.98,0);const dm=toon('#3a2a40',{emissive:'#ffb85a',ei:0,fresh:true});const dpl=add(door,new T.Mesh(rbox(.8,1.8,.06,.03,2),dm),0,.92,.04);add(door,P(rbox(.78,1.78,.07,.03,2),o.door||'#c8433f',.01),0,.92,.06);door.userData={dm,leaf:door.children[door.children.length-1]};
  add(h,P(rbox(1.3,.12,.5,.04,2),'#b9b4a6',.01),-.9,.06,D2/2+.25);
  const wins=[];[[.95,1.35,0],[-.85,3.3,1],[.9,3.3,2]].forEach(([wx,wy,k])=>{const wg=new T.Group();wg.position.set(wx,wy,D2/2);h.add(wg);
    add(wg,P(rbox(1.05,1.15,.12,.04,2),'#f7f4ee',.012),0,0,0);const im=toon('#2a2f45',{emissive:'#ffb85a',ei:0,fresh:true});const pane=add(wg,new T.Mesh(rbox(.86,.96,.06,.02,2),im),0,0,.04);
    const mul=[add(wg,P(rbox(.05,.96,.05,.01,1),'#f7f4ee',0),0,0,.07),add(wg,P(rbox(.86,.05,.05,.01,1),'#f7f4ee',0),0,0,.07)];
    add(wg,P(rbox(1.2,.1,.24,.03,2),'#f7f4ee',.01),0,-.62,.1);
    const sh2=[-1,1].map(s=>{const p2=new T.Group();p2.position.set(s*.53,0,.08);wg.add(p2);add(p2,P(rbox(.48,1.1,.06,.03,2),o.shut||trim,.01),s*.24,0,0);for(let k2=0;k2<5;k2++)add(p2,P(rbox(.4,.04,.03,.01,1),'#16161d',0),s*.24,-.4+k2*.2,.04);return p2});
    if(wy<2){add(wg,P(rbox(1.1,.2,.26,.04,2),'#8a5233',.008),0,-.72,.18);[-.3,-.1,.1,.3].forEach((fx2,j)=>add(wg,P(new T.SphereGeometry(.09,8,6),['#ff6f91','#ffd23f','#ffffff','#ff3b3b'][j],.006),fx2,-.58,.2))}
    wins.push({g:wg,im,mul,sh:sh2})});
  const fence=new T.Group();fence.position.z=D2/2+1.2;h.add(fence);for(let i=0;i<8;i++){const fx2=-1.75+i*.5;if(Math.abs(fx2+.9)<.45)continue;add(fence,P(rbox(.12,.7,.07,.04,2),'#f7f4ee',.008),fx2,.35,0)}add(fence,P(rbox(3.6,.07,.05,.02,1),'#f7f4ee',.006),0,.5,0);
  const H3={g:h,wins,door,x};HOUSES.push(H3);return H3}
const HC=[['#ffd98a','#d9a02b','#7a4c30'],['#a8d5c2','#3fa88a','#5a3825'],['#8fb3ff','#3d5bb0','#c8433f'],['#ff9fb0','#d96a84','#5b3a80'],['#f7f4ee','#b9bccb','#3a5a7a'],['#ffb347','#d97a1c','#4a3a5a'],['#c7a6ff','#8a5cd9','#3a2f4a']];
for(let i=-3;i<=3;i++){const c=HC[i+3];house(i*4.2,c[0],c[1],c[2])}
const casaLeo=HOUSES[3],casaDuda=HOUSES[4];
[-10.5,-2.1,6.3,14.7].forEach(x=>lamp(rua,x,.0,0));
[-6.3,2.1,10.5].forEach(x=>tree(rua,x,-1.0,.95,'#3ecf6e'));
const biaCloud=cloud(rua,-2.6,20.2,-.6,2.2,'#e8ecff');const ruaClouds=[cloud(rua,-14,21,-26,3),cloud(rua,4,24,-30,3.6),cloud(rua,20,20,-24,2.8),cloud(rua,-4,28,-36,4),cloud(rua,10,30,-20,3)];
const moon=new T.Mesh(new T.SphereGeometry(2.2,24,16),toon('#fff6d8',{emissive:'#fff6d8',ei:.9,fresh:true}));ink(moon,.05);add(rua,moon,-12,26,-48);
const slipper=new T.Group();rua.add(slipper);add(slipper,P(rbox(.28,.14,.46,.07,3),'#ff9fb0',.012),0,.07,0);[-1,1].forEach(s=>{const e=add(slipper,P(new T.CapsuleGeometry(.05,.2,4,8),'#ff9fb0',.008),s*.07,.22,.12);e.rotation.x=-.4});add(slipper,P(new T.SphereGeometry(.045,8,6),'#ff6f91',.004),0,.13,.22);

/* ================= QUARTO DO LÉO ================= */
const QT=[60,0,60];const quarto=new T.Group();quarto.position.set(...QT);S.add(quarto);
const wallp=canvasTex(512,512,(x,w)=>{x.fillStyle='#bcd6f2';x.fillRect(0,0,w,w);x.fillStyle='#a6c4e6';for(let i=0;i<8;i++)x.fillRect(i*64,0,26,w);x.fillStyle='#fff3c4';for(let i=0;i<14;i++){const cx=(i*137)%w,cy=(i*251)%w;x.beginPath();for(let k=0;k<10;k++){const a=k/10*Math.PI*2-Math.PI/2,r=k%2?6:14;x.lineTo(cx+Math.cos(a)*r,cy+Math.sin(a)*r)}x.closePath();x.fill()}});
floorMesh(quarto,7,7,woodTex('#c9935e','#a8723f',10),[2,2]);
wallMesh(quarto,7,3.6,wallp,[3,1.5],0,1.8,-3.0);wallMesh(quarto,7,3.6,wallp.clone(),[3,1.5],-3.0,1.8,.5,Math.PI/2);wallMesh(quarto,7,3.6,wallp.clone(),[3,1.5],3.0,1.8,.5,-Math.PI/2);
{const cm=toon('#e8eef7');const c2=new T.Mesh(new T.PlaneGeometry(7,7),cm);c2.rotation.x=Math.PI/2;add(quarto,c2,0,3.6,.5)}
add(quarto,P(rbox(7,.16,.06,.02,2),'#f7f4ee',0),0,.08,-2.96);
/* janela no fundo */
const qWin=new T.Group();qWin.position.set(1.45,1.85,-2.97);quarto.add(qWin);
add(qWin,P(rbox(1.5,1.6,.12,.04,2),'#f7f4ee',.012),0,0,0);
const nightTex=canvasTex(512,512,(x,w)=>{const g=x.createLinearGradient(0,0,0,w);g.addColorStop(0,'#0c1233');g.addColorStop(1,'#2a3f7a');x.fillStyle=g;x.fillRect(0,0,w,w);let sd=2;const r=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};x.fillStyle='#fff';for(let i=0;i<60;i++){x.globalAlpha=.4+r()*.6;x.beginPath();x.arc(r()*w,r()*w*.7,1+r()*2.5,0,7);x.fill()}x.globalAlpha=1;
  x.fillStyle='#fff6d8';x.beginPath();x.arc(380,120,46,0,7);x.fill();x.fillStyle='#16182c';x.fillRect(0,400,w,112);x.beginPath();x.moveTo(0,400);x.lineTo(80,330);x.lineTo(160,400);x.lineTo(200,400);x.lineTo(290,320);x.lineTo(380,400);x.lineTo(420,400);x.lineTo(470,350);x.lineTo(512,390);x.lineTo(512,420);x.lineTo(0,420);x.fill();x.fillStyle='#ffb85a';[[100,430],[300,440],[330,440],[460,430]].forEach(([a,b])=>x.fillRect(a,b,16,20))});
plane(qWin,1.3,1.4,nightTex,0,0,-.4,{solid:true,em:.9});
const qPanes=[-1,1].map(s=>{const p2=new T.Group();p2.position.set(s*.65,0,.06);qWin.add(p2);const fr=add(p2,P(rbox(.66,1.4,.05,.02,2),'#f7f4ee',.008),-s*.33,0,0);const gl=new T.Mesh(rbox(.54,1.28,.02,.01,1),toon('#cfe9ff',{opacity:.18}));add(p2,gl,-s*.33,0,.01);add(p2,P(rbox(.03,1.28,.04,.01,1),'#f7f4ee',0),-s*.33,0,.02);return p2});
[-1,1].forEach(s=>{const c3=add(qWin,P(rbox(.42,1.95,.08,.08,3),'#ffd23f',.012),s*.92,-.05,.16);c3.userData.cur=1});
add(qWin,P(rbox(1.7,.1,.3,.03,2),'#f7f4ee',.01),0,-.84,.08);
/* cama */
const bed=new T.Group();bed.position.set(-1.25,0,-1.2);quarto.add(bed);
add(bed,P(rbox(1.7,.34,3.2,.06,3),'#c97a3a',.018),0,.42,0);
[[-.75,-1.5],[.75,-1.5],[-.75,1.5],[.75,1.5]].forEach(([x,z])=>add(bed,P(rbox(.14,.3,.14,.03,2),'#9a5a2a',.01),x,.15,z));
add(bed,P(rbox(1.56,.26,3.06,.1,3),'#f7f4ee',.016),0,.72,0);
const blanketT=canvasTex(256,256,(x,w)=>{const cs=['#ff8a1f','#ffd23f','#ff6f91','#2fb3a0'];for(let i=0;i<4;i++)for(let j=0;j<4;j++){x.fillStyle=cs[(i+j*2)%4];x.fillRect(i*64,j*64,64,64);x.strokeStyle='#ffffff';x.setLineDash([6,6]);x.lineWidth=3;x.strokeRect(i*64+4,j*64+4,56,56)}});
{const bm=toon('#ffffff',{map:blanketT});bm.transparent=false;bm.depthWrite=true;bm.polygonOffset=false;const bl=new T.Mesh(rbox(1.66,.12,1.9,.05,3),bm);ink(bl,.014);bl.castShadow=bl.receiveShadow=true;add(bed,bl,0,.88,.55)}
add(bed,P(rbox(1.0,.24,.55,.12,4),'#ffffff',.014),0,.95,-1.2);
const headB=add(bed,P(rbox(1.8,1.3,.14,.08,3),'#c97a3a',.018),0,1.0,-1.62);
add(bed,P(new T.CylinderGeometry(.2,.2,.06,5),'#ffd23f',.008),0,1.25,-1.53).rotation.x=Math.PI/2;
const footB=add(bed,P(rbox(1.8,.7,.14,.06,3),'#c97a3a',.018),0,.62,1.62);
/* criado-mudo, abajur, relógio, brinquedos, desenhos escondidos */
const nst=new T.Group();nst.position.set(.15,0,-2.4);quarto.add(nst);add(nst,P(rbox(.7,.7,.6,.05,2),'#8fb3ff',.014),0,.35,0);add(nst,P(rbox(.5,.08,.04,.02,2),'#3d5bb0',0),0,.45,.31);
add(nst,P(new T.CylinderGeometry(.08,.12,.3,12),'#ffd23f',.01),-.12,.85,0);const qLampM=bulbMat('#ffd9a0');add(nst,new T.Mesh(new T.ConeGeometry(.22,.26,16,1,true),qLampM),-.12,1.1,0);
const crayons=new T.Group();crayons.position.set(.18,.72,.05);nst.add(crayons);add(crayons,P(rbox(.26,.12,.14,.02,2),'#ffd23f',.008),0,.06,0);['#ff3b3b','#2e6bff','#3ecf6e','#9b4dff','#ff8a1f'].forEach((c,i)=>add(crayons,P(new T.CylinderGeometry(.018,.018,.16,6),c,.004),-.08+i*.04,.18,0));
const clock=new T.Group();clock.position.set(-1.25,2.75,-2.95);quarto.add(clock);
const clockT=canvasTex(256,256,(x,w)=>{x.fillStyle='#fff7e6';x.beginPath();x.arc(128,128,124,0,7);x.fill();x.fillStyle='#16161d';x.font='40px Bangers, sans-serif';x.textAlign='center';x.textBaseline='middle';for(let i=1;i<=12;i++){const a=i/12*Math.PI*2;x.fillText(String(i),128+Math.sin(a)*96,128-Math.cos(a)*96)}});
add(clock,P(new T.CylinderGeometry(.42,.42,.1,30),'#ff3b3b',.014),0,0,.0).rotation.x=Math.PI/2;plane(clock,.74,.74,clockT,0,0,.056,{solid:true});
const hH=new T.Group(),hM=new T.Group();[hH,hM].forEach(g=>{g.position.z=.07;clock.add(g)});add(hH,P(rbox(.05,.2,.02,.01,1),'#16161d',0),0,.09,0);add(hM,P(rbox(.035,.3,.02,.01,1),'#16161d',0),0,.14,0);add(clock,new T.Mesh(new T.SphereGeometry(.03,8,6),basic('#16161d')),0,0,.08);
[-1,1].forEach(s=>add(clock,P(new T.SphereGeometry(.12,12,8),'#ffd23f',.008),s*.3,.42,0));
const floaters=[];
function fl(m,x,y,z){m.position.set(x,y,z);m.userData.p0=[x,y,z];m.userData.r0=[m.rotation.x,m.rotation.y,m.rotation.z];floaters.push(m);quarto.add(m);return m}
{const ball=P(new T.SphereGeometry(.22,18,12),'#ff3b3b',.012);fl(ball,1.2,.22,.3);
 const bk=new T.Group();[['#2e6bff',0],['#ffd23f',.09],['#3ecf6e',.18]].forEach(([c,y])=>add(bk,P(rbox(.5,.08,.36,.02,2),c,.008),0,y+.04,0));fl(bk,-2.3,0,.8);
 const rk=new T.Group();add(rk,P(new T.CapsuleGeometry(.12,.3,6,12),'#f7f4ee',.01),0,.3,0);add(rk,P(new T.ConeGeometry(.12,.2,12),'#ff3b3b',.008),0,.6,0);[0,1,2].forEach(i=>{const f2=add(rk,P(rbox(.02,.16,.14,.01,1),'#ff3b3b',.004),Math.sin(i*2.1)*.12,.12,Math.cos(i*2.1)*.12);f2.rotation.y=i*2.1});fl(rk,2.3,0,-1.0);
 const bear=new T.Group();add(bear,P(new T.SphereGeometry(.2,14,10),'#c98b5e',.01),0,.2,0);add(bear,P(new T.SphereGeometry(.15,14,10),'#c98b5e',.01),0,.48,0);[-1,1].forEach(s=>add(bear,P(new T.SphereGeometry(.06,8,6),'#c98b5e',.006),s*.11,.6,0));fl(bear,.9,.72,-2.4)}
const DRAWS=[];
/* ================= COZINHA ================= */
const CZ=[-60,0,60];const coz=new T.Group();coz.position.set(...CZ);S.add(coz);
floorMesh(coz,8,8,tileTex('#f7f4ee','#ff9a7a',10),[1,1]);
const czWall=canvasTex(256,256,(x,w)=>{x.fillStyle='#fff1c9';x.fillRect(0,0,w,w);x.fillStyle='#ffe29a';for(let i=0;i<w;i+=32)x.fillRect(i,0,12,w)});
wallMesh(coz,8,3.6,czWall,[4,1.5],0,1.8,-3);wallMesh(coz,8,3.6,czWall.clone(),[4,1.5],-3.6,1.8,.5,Math.PI/2);wallMesh(coz,8,3.6,czWall.clone(),[4,1.5],3.6,1.8,.5,-Math.PI/2);
add(coz,P(rbox(8,1.0,.04,.01,1),'#7fd6e0',0),0,.5,-2.97);
const cab=new T.Group();cab.position.set(-1.8,0,-2.6);coz.add(cab);add(cab,P(rbox(3.0,.95,.7,.05,2),'#3fa88a',.016),0,.48,0);add(cab,P(rbox(3.1,.08,.78,.03,2),'#f7f4ee',.01),0,.99,0);for(let i=0;i<3;i++)add(cab,P(rbox(.9,.7,.04,.03,2),'#5fc9a8',.008),-1+i,.5,.36);add(cab,P(rbox(3.0,.8,.45,.05,2),'#3fa88a',.016),0,2.55,-.1);
add(coz,P(rbox(1.0,2.2,.8,.12,3),'#f7f4ee',.018),2.6,1.1,-2.5);add(coz,P(rbox(.06,.5,.06,.02,1),'#8f93a6',0),2.2,1.5,-2.06);
const czWin=new T.Group();czWin.position.set(.5,2.0,-2.97);coz.add(czWin);add(czWin,P(rbox(1.4,1.1,.1,.04,2),'#f7f4ee',.012),0,0,0);plane(czWin,1.22,.92,nightTex,0,0,.06,{solid:true,em:.9});add(czWin,P(rbox(.05,.92,.05,.01,1),'#f7f4ee',0),0,0,.1);
const calT=canvasTex(256,320,(x,w,h)=>{x.fillStyle='#fff';x.fillRect(0,0,w,h);x.fillStyle='#ff3b3b';x.fillRect(0,0,w,60);x.fillStyle='#fff';x.font='44px Bangers, sans-serif';x.textAlign='center';x.fillText('MARÇO',128,46);x.fillStyle='#16161d';x.font='26px Nunito, sans-serif';for(let i=0;i<28;i++){x.fillText(String(i+1),24+(i%7)*35,100+Math.floor(i/7)*48)}x.strokeStyle='#ff3b3b';x.lineWidth=5;x.beginPath();x.ellipse(24+6*35,100+1*48-8,20,18,0,0,7);x.stroke()});
plane(coz,.5,.62,calT,2.0,2.1,-2.96,{solid:true});
const table=new T.Group();table.position.set(0,0,.2);coz.add(table);
const clothT=tileTex('#ffffff','#ff3b3b',8,256,'rgba(0,0,0,0)');
{const tm=toon('#ffffff',{map:clothT});tm.transparent=false;tm.depthWrite=true;tm.polygonOffset=false;const top=new T.Mesh(rbox(2.6,.1,1.5,.04,2),tm);ink(top,.012);top.castShadow=top.receiveShadow=true;add(table,top,0,.98,0);
 const sk3=new T.Mesh(rbox(2.62,.3,1.52,.03,2),tm);sk3.castShadow=true;add(table,sk3,0,.82,0)}
[[-1.15,-.6],[1.15,-.6],[-1.15,.6],[1.15,.6]].forEach(([x,z])=>add(table,P(rbox(.1,.92,.1,.03,2),'#8a5233',.01),x,.46,z));
const plates=[[-.85,.05],[0,-.42],[.85,.05]].map(([x,z],i)=>{const pg=new T.Group();pg.position.set(x,1.04,z);table.add(pg);add(pg,P(new T.CylinderGeometry(.26,.2,.04,24),'#ffffff',.008));add(pg,P(new T.SphereGeometry(.12,12,8),'#f7e08a',.006),-.05,.05,0).scale.y=.5;for(let k=0;k<5;k++)add(pg,P(new T.SphereGeometry(.035,8,6),'#3ecf6e',0),.08+(k%3)*.04,.04,-.04+(k>2?.06:0));add(pg,P(rbox(.03,.02,.32,.01,1),'#c4c8d6',0),.32,0,0);return pg});
[[-.45,-.1],[.35,-.05],[.95,-.3]].forEach(([x,z],i)=>{add(table,P(new T.CylinderGeometry(.07,.06,.2,14),['#ff9a3c','#ffffff','#ff9a3c'][i],.006),x,1.13,z)});
const cake=new T.Group();cake.position.set(0,1.03,.25);table.add(cake);
add(cake,P(new T.CylinderGeometry(.42,.44,.28,30),'#ff9fb0',.014),0,.14,0);add(cake,P(new T.CylinderGeometry(.3,.32,.2,26),'#fff1c9',.012),0,.38,0);
for(let i=0;i<16;i++){const a=i/16*Math.PI*2;add(cake,P(new T.SphereGeometry(.06,8,6),'#ffffff',.004),Math.sin(a)*.42,.28,Math.cos(a)*.42)}
for(let i=0;i<10;i++){const a=i/10*Math.PI*2;add(cake,P(new T.SphereGeometry(.035,6,4),['#ff3b3b','#2e6bff','#3ecf6e','#ffd23f'][i%4],0),Math.sin(a)*.2,.49,Math.cos(a)*.2)}
const candleFl=[];[-.08,.08].forEach((x,i)=>{add(cake,P(new T.CylinderGeometry(.025,.025,.22,8),i?'#2e6bff':'#ff3b3b',.004),x,.59,0);const f=new T.Mesh(new T.ConeGeometry(.035,.1,8),toon('#ffd23f',{emissive:'#ffb000',ei:2,fresh:true}));add(cake,f,x,.75,0);candleFl.push(f)});
plane(cake,.36,.2,signTex('14','#ffd23f','#ff3b3b',256,110),0,.14,.452,{solid:true});
const czLampM=bulbMat('#ffd9a0');{const hl=new T.Group();hl.position.set(0,3.6,.2);coz.add(hl);add(hl,new T.Mesh(new T.CylinderGeometry(.008,.008,.6,4),basic('#16161d')),0,-.3,0);add(hl,P(new T.ConeGeometry(.45,.35,20,1,true),'#ff3b3b',.012),0,-.7,0);add(hl,new T.Mesh(new T.SphereGeometry(.12,10,8),czLampM),0,-.82,0)}
const chairs=[[-1.6,.2,Math.PI/2],[1.6,.2,-Math.PI/2],[0,-1.0,0]].map(([x,z,r])=>{const c4=new T.Group();c4.position.set(x,0,z);c4.rotation.y=r;table.add(c4);add(c4,P(rbox(.6,.08,.6,.03,2),'#8a5233',.01),0,.55,0);add(c4,P(rbox(.6,.7,.06,.03,2),'#8a5233',.01),0,.95,-.28);[[-.25,-.25],[.25,-.25],[-.25,.25],[.25,.25]].forEach(([a,b])=>add(c4,P(rbox(.06,.55,.06,.02,1),'#6b4430',.006),a,.27,b));return c4});
const czL=new T.PointLight(0xffc98a,0,9,1.3);czL.position.set(CZ[0],CZ[1]+2.1,CZ[2]+.2);S.add(czL);
const qL=new T.PointLight(0xffc98a,0,8,1.4);qL.position.set(QT[0]+.0,QT[1]+1.3,QT[2]-2.1);S.add(qL);
const moonL=new T.PointLight(0x8fa8ff,0,9,1.2);S.add(moonL);
const candleL=new T.PointLight(0xffb35a,0,4,1.5);S.add(candleL);

/* ================= CLÍNICA (interior) ================= */
const CLN=[60,0,-60];const clin=new T.Group();clin.position.set(...CLN);S.add(clin);
floorMesh(clin,9,9,tileTex('#f4f7f8','#8fd3c7',12),[1,1]);
const tileW=tileTex('#f4f7f8','#e6f2f1',16,512,'rgba(60,140,140,.35)');
wallMesh(clin,9,4.2,tileW,[3,1.4],0,2.1,-3.5);wallMesh(clin,9,4.2,tileW.clone(),[3,1.4],-4,2.1,.8,Math.PI/2);wallMesh(clin,9,4.2,tileW.clone(),[3,1.4],4,2.1,.8,-Math.PI/2);
add(clin,P(rbox(9,.9,.05,.01,1),'#1f9aa8',0),0,.45,-3.47);
const clinSp=new T.Group();clinSp.position.set(0,2.6,-3.42);clin.add(clinSp);add(clinSp,P(new T.CylinderGeometry(1.25,1.25,.12,40),'#16161d',.012),0,0,0).rotation.x=Math.PI/2;
{const sd=new T.Mesh(new T.CircleGeometry(1.15,48),toon('#ffffff',{map:spiralTex}));sd.material.transparent=false;sd.material.depthWrite=true;sd.material.polygonOffset=false;sd.material.emissive=new T.Color('#ffffff');sd.material.emissiveMap=spiralTex;sd.material.emissiveIntensity=.25;add(clinSp,sd,0,0,.07);clinSp.userData.d=sd}
plane(clin,3.6,.62,signTex('ESQUEÇA EM PAZ','#1f9aa8','#ffffff',768,88),0,3.85,-3.45,{solid:true});
/* prateleira de potes com amigos guardados */
const JARS=[];
{const sh=new T.Group();sh.position.set(-3.9,0,-.5);sh.rotation.y=Math.PI/2;clin.add(sh);
 [1.2,2.0,2.8].forEach(y=>add(sh,P(rbox(4.4,.08,.5,.02,2),'#c97a3a',.01),0,y,.1));
 for(let r2=0;r2<3;r2++)for(let i=0;i<6;i++){const jx=-1.9+i*.76,jy=1.24+r2*.8;const jg=new T.Group();jg.position.set(jx,jy,.12);sh.add(jg);JARS.push({g:jg,k:(i+r2*6)%8});
   const gm2=new T.Mesh(new T.CylinderGeometry(.23,.23,.5,18),toon('#cfe9ff',{opacity:.25}));ink(gm2,.008);add(jg,gm2,0,.25,0);add(jg,P(new T.CylinderGeometry(.24,.24,.08,18),'#ff3b3b',.006),0,.52,0);
   add(jg,P(rbox(.3,.14,.01,.01,1),'#fff7e6',0),0,.16,.235)}}
/* máquina do esquecimento */
const maq=new T.Group();maq.position.set(1.9,0,-2.2);clin.add(maq);
add(maq,P(new T.CylinderGeometry(.85,.95,2.4,26),'#d98a4a',.022),0,1.3,0);add(maq,P(new T.SphereGeometry(.85,26,14,0,Math.PI*2,0,Math.PI/2),'#b86a32',.02),0,2.5,0);
[.6,1.3,2.0].forEach(y=>add(maq,P(new T.TorusGeometry(.9,.05,6,30),'#8a4a22',.008),0,y,0).rotation.x=Math.PI/2);
const gauges=[[-.35,1.6],[.3,1.75],[0,1.05]].map(([x,y])=>{const g2=new T.Group();g2.position.set(x,y,.86);maq.add(g2);add(g2,P(new T.CylinderGeometry(.18,.18,.06,20),'#f7f4ee',.008)).rotation.x=Math.PI/2;const nd=add(g2,P(rbox(.02,.14,.02,.01,1),'#ff3b3b',0),0,.05,.04);return g2});
const maqLights=[0,1,2,3].map(i=>{const m=bulbMat(['#ff3b3b','#3ecf6e','#ffd23f','#2e6bff'][i]);add(maq,new T.Mesh(new T.SphereGeometry(.06,10,8),m),-.45+i*.3,2.25,.72);return m});
const nozzle=new T.Group();nozzle.position.set(.6,2.4,-.6);clin.add(nozzle);
{const pts=[new T.Vector3(1.3,.2,-1.6),new T.Vector3(1.0,.9,-1.0),new T.Vector3(.3,.6,-.2),new T.Vector3(0,0,0)].map(p=>p.clone());const hose=new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts),40,.09,10),toon('#2d3047'));ink(hose,.012);nozzle.add(hose);
 const fn=add(nozzle,P(new T.CylinderGeometry(.34,.1,.5,20,1,true),'#c4c8d6',.014),0,-.1,.0);fn.rotation.x=0;fn.rotation.z=.0;fn.material.side=T.DoubleSide;nozzle.rotation.set(0,0,-.9)}
const chair=new T.Group();chair.position.set(-.3,0,-.9);clin.add(chair);
add(chair,P(new T.CylinderGeometry(.2,.4,.5,18),'#8f93a6',.014),0,.25,0);add(chair,P(rbox(1.0,.22,1.0,.1,3),'#1f9aa8',.018),0,.6,0);const cb=add(chair,P(rbox(1.0,1.4,.24,.1,3),'#1f9aa8',.018),0,1.2,-.48);cb.rotation.x=-.18;[-1,1].forEach(s=>add(chair,P(rbox(.14,.12,.8,.05,2),'#16161d',.01),s*.55,.86,-.05));
const helmet=new T.Group();S.add(helmet);add(helmet,P(new T.SphereGeometry(.58,26,14,0,Math.PI*2,0,Math.PI/2),'#c4c8d6',.02));add(helmet,P(new T.TorusGeometry(.58,.05,6,28),'#8f93a6',.008)).rotation.x=Math.PI/2;
[-1,1].forEach(s=>{add(helmet,P(new T.CylinderGeometry(.02,.02,.4,6),'#16161d',0),s*.25,.6,0).rotation.z=-s*.3;add(helmet,new T.Mesh(new T.SphereGeometry(.06,8,6),bulbMat('#ff3b3b')),s*.31,.8,0)});
const clinL=new T.PointLight(0xd8fff6,0,12,1.2);clinL.position.set(CLN[0],CLN[1]+3.5,CLN[2]+.5);S.add(clinL);
const clipB=new T.Group();add(clipB,P(rbox(.3,.4,.03,.02,2),'#c97a3a',.008));add(clipB,P(rbox(.26,.32,.01,.01,1),'#ffffff',0),0,-.02,.02);

/* ================= SAPATARIA ================= */
const SAP=[100,0,0];const sap=new T.Group();sap.position.set(...SAP);S.add(sap);
const brickT=canvasTex(512,512,(x,w)=>{x.fillStyle='#b9553f';x.fillRect(0,0,w,w);for(let j=0;j<16;j++)for(let i=0;i<8;i++){x.fillStyle=['#c8634a','#a94a36','#bf5a43'][(i*3+j)%3];x.fillRect(i*64+(j%2)*32+3,j*32+3,58,26)}});
floorMesh(sap,30,20,tileTex('#d9d2c0','#cfc6b0',12),[2,2]);
{const fw=new T.Group();fw.position.z=-1.2;sap.add(fw);brickT.wrapS=brickT.wrapT=T.RepeatWrapping;brickT.repeat.set(3,2);const bm=toon('#ffffff',{map:brickT});bm.transparent=false;bm.depthWrite=true;bm.polygonOffset=false;
 [[-3.4,2.6,3.2,5.2],[3.4,2.6,3.2,5.2],[0,4.35,3.6,1.7],[0,.3,3.6,.6]].forEach(([x,y,w,h])=>{const m=new T.Mesh(rbox(w,h,.4,.02,1),bm);m.receiveShadow=m.castShadow=true;ink(m,.012);add(fw,m,x,y,0)});
 add(fw,P(rbox(3.7,.16,.6,.04,2),'#16161d',.012),0,.66,.1);
 add(fw,P(rbox(10.4,.3,.6,.05,2),'#16161d',.016),0,5.3,.05);
 const aw=new T.Mesh(rbox(4.4,.1,1.3,.04,2),toon('#ffffff',{map:stripeTex[5]}));aw.material.transparent=false;aw.material.depthWrite=true;ink(aw,.01);aw.position.set(0,3.55,.75);aw.rotation.x=.35;aw.castShadow=true;fw.add(aw);
 add(fw,P(rbox(6.6,1.1,.18,.06,2),'#16161d',.016),0,4.55,.35);plane(fw,6.4,.98,signTex('BOTAS DE CHUMBO','#3a3d4a','#ffd23f',1024,104),0,4.55,.46,{solid:true});
 const box=new T.Group();box.position.z=-.9;fw.add(box);add(box,P(rbox(3.6,3.0,.1,.02,1),'#e6d6f5',0),0,2.1,-1.0);add(box,P(rbox(3.6,.1,1.8,.02,1),'#5b3a80',0),0,.68,-.1);[-1,1].forEach(s=>add(box,P(rbox(.1,3.0,1.8,.02,1),'#cdb8ea',0),s*1.8,2.1,-.1));
 const glassF=new T.Mesh(new T.PlaneGeometry(3.6,2.9),toon('#cfe9ff',{opacity:.12}));add(fw,glassF,0,2.1,.16);
 const posterT=canvasTex(256,360,(x,w,h)=>{x.fillStyle='#fff7e6';x.fillRect(0,0,w,h);x.fillStyle='#1f9aa8';x.fillRect(0,0,w,80);x.fillStyle='#fff';x.font='52px Bangers, sans-serif';x.textAlign='center';x.fillText('DURMA',128,60);x.fillStyle='#16161d';x.font='50px Bangers, sans-serif';x.fillText('TRANQUILO',128,330);x.fillStyle='#7b8093';rrect(x,70,120,110,150,20);x.fill();x.fillRect(70,220,150,50);x.strokeStyle='#16161d';x.lineWidth=6;rrect(x,70,120,110,150,20);x.stroke()});
 plane(fw,.9,1.27,posterT,-3.3,2.4,.22,{solid:true});
 const tagT=canvasTex(256,128,(x,w,h)=>{x.fillStyle='#fff';rrect(x,4,4,w-8,h-8,16);x.fill();x.strokeStyle='#ff3b3b';x.lineWidth=8;x.stroke();x.fillStyle='#ff3b3b';x.font='64px Bangers, sans-serif';x.textAlign='center';x.fillText('5 KG',128,88)});
 [[-1.1,.9],[0,1.1],[1.1,.9]].forEach(([x,y],i)=>{const pd=add(box,P(new T.CylinderGeometry(.36,.4,y-.6,20),'#ffd23f',.012),x,(y+.6)/2,-.2);const bg=new T.Group();bg.position.set(x,y+.08,-.2);bg.rotation.y=.4-i*.4;box.add(bg);const b1=makeBoot(bg);b1.position.x=-.2;const b2=makeBoot(bg);b2.position.x=.2;b2.rotation.y=-.15;plane(box,.4,.2,tagT,x+.25,y+.05,.2,{solid:true})})}
add(sap,P(rbox(.12,1.6,.12,.03,2),'#8f93a6',.01),-5.8,.8,1.2);
const sapBoot=new T.Group();sap.add(sapBoot);makeBoot(sapBoot).position.x=-.2;makeBoot(sapBoot).position.x=.2;
lamp(sap,5.6,.3,Math.PI);

/* ================= ACIMA DAS NUVENS (sobre a cidade, y=60) ================= */
const SKYY=60;const sky=new T.Group();sky.position.y=SKYY;S.add(sky);
const cloudM=toon('#f3ecfa');const cloudWarm=toon('#ffe2c4');
{const gs=[],gs2=[];let sd=21;const r=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};
 for(let i=0;i<460;i++){const a=r()*Math.PI*2,rr=13.5+Math.pow(r(),.8)*60;const R3=2.4+r()*2.6;(i%3?gs:gs2).push(puffGeo(Math.sin(a)*rr,-2.0-r()*.7,Math.cos(a)*rr,R3,.48,12))}
 for(let i=0;i<34;i++){const a=i/34*Math.PI*2;const R3=2.2+((i*7)%4)*.5;gs.push(puffGeo(Math.sin(a)*(9.4+R3*.6),-1.75+((i*5)%3)*.2,Math.cos(a)*(9.4+R3*.6),R3,.52,14))}
 for(let i=0;i<120;i++){const a=r()*Math.PI*2,rr=11+r()*40;gs2.push(puffGeo(Math.sin(a)*rr,-3.4-r()*1.2,Math.cos(a)*rr,3+r()*2,.45,10))}
 const m1=new T.Mesh(mergeGeos(gs),cloudM);ink(m1,.045);m1.receiveShadow=true;sky.add(m1);const m2=new T.Mesh(mergeGeos(gs2),cloudWarm);ink(m2,.045);m2.receiveShadow=true;sky.add(m2);sky.userData.sea=[m1,m2]}
/* nuvens altas e sol */
const sunM=new T.Mesh(new T.SphereGeometry(9,24,16),new T.MeshBasicMaterial({color:'#fff6cf'}));add(sky,sunM,-40,14,-160);
{const hc=document.createElement('canvas');hc.width=hc.height=256;const x=hc.getContext('2d');const g=x.createRadialGradient(128,128,10,128,128,128);g.addColorStop(0,'rgba(255,240,190,1)');g.addColorStop(.3,'rgba(255,200,120,.45)');g.addColorStop(1,'rgba(255,170,90,0)');x.fillStyle=g;x.fillRect(0,0,256,256);const sp=new T.Sprite(new T.SpriteMaterial({map:new T.CanvasTexture(hc),transparent:true,depthWrite:false}));sp.scale.set(90,90,1);add(sky,sp,-40,14,-158)}
const hiClouds=[[-30,12,-60,3.5],[25,15,-70,4],[50,8,-30,3],[-55,9,-20,3.2],[10,20,-100,5],[-70,18,-90,5]].map(([x,y,z,s])=>cloud(sky,x,y,z,s,'#fff4e6'));
/* ilhas flutuantes */
const ISL=[];
function island(x,y,z,s,col,hcol,roof){const g=new T.Group();g.position.set(x,y,z);g.scale.setScalar(s);sky.add(g);
  const cn=P(new T.ConeGeometry(2.2,3.2,9),'#9a6a44',.03);cn.rotation.x=Math.PI;cn.position.y=-1.7;g.add(cn);
  add(g,P(new T.CylinderGeometry(2.3,2.25,.45,22),'#5fcf6e',.024),0,-.05,0);
  for(let i=0;i<7;i++){const a=i/7*Math.PI*2;add(g,P(new T.ConeGeometry(.18,.5,6),'#5fcf6e',.008),Math.sin(a)*2.2,-.4,Math.cos(a)*2.2).rotation.x=Math.PI}
  if(col){const hg=new T.Group();hg.position.set(-.5,.15,-.3);g.add(hg);add(hg,P(rbox(1.3,1.2,1.1,.06,2),col,.016),0,.6,0);{const sh=new T.Shape();sh.moveTo(-.85,0);sh.lineTo(.85,0);sh.lineTo(0,.8);sh.closePath();const rg=new T.ExtrudeGeometry(sh,{depth:1.3,bevelEnabled:false});rg.translate(0,0,-.65);rg.computeVertexNormals();add(hg,P(rg,roof,.016),0,1.2,0)}
    add(hg,P(rbox(.34,.6,.06,.02,2),hcol,.006),0,.3,.56);add(hg,new T.Mesh(rbox(.32,.32,.06,.02,2),glass),.38,.75,.56)}
  tree(g,1.1,.4,.6,['#ff9fb0','#5fcf6e','#ffd23f'][ISL.length%3]);
  for(let i=0;i<3;i++){const st=add(g,P(new T.SphereGeometry(.08,8,6),'#ffd23f',.004),-1.2+i*.6,.25,1.4)}
  ISL.push(g);return g}
island(-14,5,-14,1.4,'#ff9fb0','#d96a84','#5b3a80');island(16,7,-20,1.7,'#8fb3ff','#3d5bb0','#ff6f91');island(-26,10,-34,2.0,'#ffd98a','#d9a02b','#2fb3a0');island(30,3,-6,1.1,null);island(4,12,-40,2.2,'#a8d5c2','#3fa88a','#ff8a1f');island(-34,3,4,1.3,'#c7a6ff','#8a5cd9','#ffd23f');
/* balanços pendurados em nuvem, escorregador de nuvem */
const swings=[];[[-6,0,-6],[8,0,-9]].forEach(([x,y,z],i)=>{const g=new T.Group();g.position.set(x,y+7,z);sky.add(g);cloud(g,0,0,0,.8,'#fff4e6');[-1,1].forEach(s=>add(g,new T.Mesh(new T.CylinderGeometry(.015,.015,5.4,4),basic('#16161d')),s*.45,-2.9,0));add(g,P(rbox(1.1,.08,.4,.03,2),'#ff6f91',.008),0,-5.6,0);swings.push(g)});
/* o balão da clínica */
const balloon=new T.Group();S.add(balloon);
{const env=new T.Group();env.position.y=7.2;balloon.add(env);
 const et=canvasTex(1024,512,(x,w,h)=>{x.fillStyle='#f4f7f8';x.fillRect(0,0,w,h);for(let i=0;i<12;i++){x.fillStyle=i%2?'#f4f7f8':'#e3eef0';x.fillRect(i*w/12,0,w/12,h)}x.strokeStyle='rgba(22,22,29,.55)';x.lineWidth=5;for(let i=0;i<12;i++){x.beginPath();x.moveTo(i*w/12,0);x.lineTo(i*w/12,h);x.stroke()}
   [256,768].forEach(cx=>{x.save();x.translate(cx,230);x.fillStyle='#e8324a';x.beginPath();for(let a=0;a<Math.PI*6;a+=.08){const r=a*7;x.lineTo(Math.cos(a)*r,Math.sin(a)*r*1.6)}for(let a=Math.PI*6;a>0;a-=.08){const r=a*7+14;x.lineTo(Math.cos(a)*r,Math.sin(a)*r*1.6)}x.fill();x.restore()});
   x.fillStyle='#1f9aa8';x.fillRect(0,h-80,w,40)});
 const em=toon('#ffffff',{map:et});em.transparent=false;em.depthWrite=true;em.polygonOffset=false;const ball=new T.Mesh(new T.SphereGeometry(3.2,40,28),em);ball.scale.set(1,1.18,1);ink(ball,.03);ball.castShadow=true;env.add(ball);
 add(env,P(new T.CylinderGeometry(1.1,.75,1.2,24,1,true),'#1f9aa8',.016),0,-3.9,0).material.side=T.DoubleSide;
 [[-1,-1],[1,-1],[-1,1],[1,1]].forEach(([a,b])=>{const ln=add(balloon,new T.Mesh(new T.CylinderGeometry(.015,.015,3.4,4),basic('#16161d')),a*.75,2.3,b*.75);ln.rotation.set(b*.07,0,-a*.07)});
 const bk=new T.Group();balloon.add(bk);const wick=canvasTex(256,128,(x,w,h)=>{x.fillStyle='#b8823f';x.fillRect(0,0,w,h);x.strokeStyle='#7a4c20';x.lineWidth=4;for(let i=0;i<w;i+=16){x.beginPath();x.moveTo(i,0);x.lineTo(i,h);x.stroke()}for(let j=0;j<h;j+=14){x.beginPath();for(let i=0;i<w;i+=8)x.lineTo(i,j+((i/8)%2)*4);x.stroke()}});
 const wm=toon('#ffffff',{map:wick});wm.transparent=false;wm.depthWrite=true;wm.polygonOffset=false;const bx2=new T.Mesh(rbox(1.7,1.0,1.7,.08,3),wm);ink(bx2,.016);bx2.castShadow=true;add(bk,bx2,0,0,0);add(bk,P(rbox(1.8,.12,1.8,.05,2),'#7a4c20',.012),0,.5,0);
 const burn=add(balloon,P(new T.CylinderGeometry(.18,.22,.35,12),'#3a3d4a',.01),0,3.6,0);const bfl=new T.Mesh(new T.ConeGeometry(.2,.7,10),toon('#ffb000',{emissive:'#ff8a1f',ei:2,fresh:true}));add(balloon,bfl,0,4.1,0);balloon.userData.bfl=bfl;
 const mot=new T.Group();mot.position.set(0,.1,-1.05);bk.add(mot);add(mot,P(rbox(.5,.4,.4,.08,2),'#e8324a',.012),0,0,0);add(mot,P(new T.CylinderGeometry(.06,.06,.3,8),'#3a3d4a',.006),0,0,-.3).rotation.x=Math.PI/2;
 const prop=new T.Group();prop.position.set(0,0,-.46);mot.add(prop);[0,1].forEach(i=>{const bl=add(prop,P(rbox(.12,1.1,.03,.03,2),'#8f93a6',.008),0,0,0);bl.rotation.z=i*Math.PI/2});balloon.userData.prop=prop;
 const sl=new T.Group();sl.position.set(.7,.45,.8);bk.add(sl);add(sl,P(new T.CylinderGeometry(.18,.24,.4,16),'#3a3d4a',.012),0,0,0).rotation.x=Math.PI/2;add(sl,new T.Mesh(new T.CircleGeometry(.17,16),basic('#fff6c4')),0,0,.21);
 const beam=new T.Mesh(new T.ConeGeometry(2.6,14,28,1,true),new T.MeshBasicMaterial({color:'#fff3b0',transparent:true,opacity:.22,depthWrite:false,blending:T.AdditiveBlending,side:T.DoubleSide}));beam.geometry.translate(0,-7,0);beam.rotation.x=-Math.PI/2;sl.add(beam);balloon.userData.sl=sl;balloon.userData.beam=beam;
 const net=new T.Group();net.position.set(-.75,1.0,.75);bk.add(net);add(net,P(new T.CylinderGeometry(.03,.03,2.2,6),'#8a5233',.006),0,.6,0).rotation.z=.5;const ring=add(net,P(new T.TorusGeometry(.42,.035,6,20),'#3a3d4a',.006),-.6,1.6,0);ring.rotation.y=Math.PI/2;
 const nm=new T.Mesh(new T.ConeGeometry(.42,.8,12,3,true),new T.MeshBasicMaterial({color:'#16161d',wireframe:true}));nm.rotation.z=Math.PI/2;add(ring,nm,0,0,-.4).rotation.set(Math.PI/2,0,0);balloon.userData.net=net}
const searchL=new T.SpotLight(0xfff0b0,0,40,.35,.5,1);S.add(searchL);S.add(searchL.target);
