const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1600,height:900},deviceScaleFactor:2});
const [,,f,out,...ids]=process.argv;await p.goto('file://'+process.cwd()+'/'+f);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
for(const id of ids)await p.locator('#'+id).screenshot({path:`${out}/${id}.jpg`,type:'jpeg',quality:90});await b.close()})()
