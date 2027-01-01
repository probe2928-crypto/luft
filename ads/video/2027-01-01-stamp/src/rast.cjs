const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1500,height:3090}});
for(const f of process.argv.slice(2)){await p.goto('file://'+path.resolve(f));await p.evaluate(()=>{const s=document.querySelector('svg');s.setAttribute('width',1500);s.setAttribute('height',3090)});await p.waitForTimeout(150);await p.screenshot({path:f.replace('.svg','.png'),clip:{x:0,y:0,width:1500,height:3090}});}
await b.close();})();
