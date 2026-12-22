const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1440,height:2500},deviceScaleFactor:1.5});
await p.goto('file://'+path.resolve('work/mock-HY.svg'));await p.waitForTimeout(200);await p.screenshot({path:'work/mock-HY.png'});await b.close();})();
