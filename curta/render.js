const {chromium}=require('playwright');const fs=require('fs');
const FPS=30,N=+process.argv[2]||4;
(async()=>{const px=process.env.HTTPS_PROXY;const b=await chromium.launch({proxy:px?{server:px}:undefined,args:['--use-gl=angle','--use-angle=swiftshader','--ignore-certificate-errors']});
const total=72.757,nf=Math.ceil(total*FPS);const t0=Date.now();let done=0;
await Promise.all([...Array(N)].map(async(_,w)=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',w,e.message));
 await p.goto('file:///home/user/BaseGames/curta/film.html');await p.waitForFunction(()=>window.READY,null,{timeout:90000});await p.evaluate(()=>window.READY);
 const a=Math.floor(nf*w/N),z=Math.floor(nf*(w+1)/N);
 for(let i=a;i<z;i++){const f=`frames/${String(i).padStart(5,'0')}.jpg`;if(fs.existsSync(f)){done++;continue}
  const d=await p.evaluate(t=>frameJPEG(t,.93),i/FPS);fs.writeFileSync(f,Buffer.from(d.split(',')[1],'base64'));done++;
  if(done%100===0)console.log(done,'/',nf,((Date.now()-t0)/1000).toFixed(0)+'s')}
}));console.log('DONE',nf,((Date.now()-t0)/1000).toFixed(0)+'s');await b.close()})();
