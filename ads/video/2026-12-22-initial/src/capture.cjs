// 실제 스토어 상품 페이지(#p-case-initial)를 모바일 뷰포트로 찍는다. 외부 요청 차단, Google Fonts는 로컬 woff2로 대체.
// 사용: (luft 루트에서 python3 -m http.server 8765) node src/capture.cjs work
const {chromium}=require('playwright');
const F='http://localhost:8765/ads/video/2026-12-22-initial/assets/fonts/';
const CSS=`@font-face{font-family:'Archivo';src:url(${F}archivo-latin-wdth-normal.woff2);font-weight:100 900;font-stretch:62% 125%}
${[400,500,700].map(w=>`@font-face{font-family:'IBM Plex Sans KR';font-weight:${w};src:url(${F}ibm-plex-sans-kr-korean-${w==400?500:w}-normal.woff2)}@font-face{font-family:'IBM Plex Sans KR';font-weight:${w};src:url(${F}ibm-plex-sans-kr-latin-${w==400?500:w}-normal.woff2);unicode-range:U+0000-00FF,U+2000-206F}`).join('')}
@font-face{font-family:'IBM Plex Mono';font-weight:400;src:url(${F}ibm-plex-mono-latin-400-normal.woff2)}@font-face{font-family:'IBM Plex Mono';font-weight:500;src:url(${F}ibm-plex-mono-latin-500-normal.woff2)}`;
(async()=>{
 const out=process.argv[2];
 const b=await chromium.launch(); const c=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:3});
 const p=await c.newPage();
 await p.route('**/*',r=>{const u=r.request().url(); if(u.includes('fonts.googleapis.com/css2')) return r.fulfill({contentType:'text/css',body:CSS}); if(!u.startsWith('http://localhost')) return r.abort(); return r.continue();});
 await p.goto('http://localhost:8765/index.html#p-case-initial',{waitUntil:'load'}); await p.waitForTimeout(1800);
 await p.evaluate(()=>document.fonts.ready); await p.addStyleTag({content:'.sticky-buy,.marq{display:none!important}header.top{background:var(--stage)!important}'}); // 가격이 적힌 하단 구매 바·공지 띠는 광고에서 숨김
 await p.evaluate(()=>{for(const e of document.querySelectorAll('div,li,tr,dl')){if(e.children.length<6&&/10% 할인/.test(e.textContent)&&/pay/i.test(e.textContent)&&e.textContent.length<120){e.style.display='none';}}}); // 할인 문구 줄(PAY)은 숨김
 const y=await p.evaluate(()=>{const l=[...document.querySelectorAll('.mono,label,div')].find(e=>/^MODEL/.test(e.textContent.trim())&&e.children.length<3);const i=document.getElementById('cu-initials');return Math.round(i.getBoundingClientRect().top+scrollY)});
 await p.evaluate(v=>window.scrollTo(0,v),y-282); await p.waitForTimeout(400);
 await p.screenshot({path:`${out}/app-0.png`});
 await p.click('#cu-initials'); await p.screenshot({path:`${out}/app-1.png`});
 await p.keyboard.type('H'); await p.waitForTimeout(100); await p.screenshot({path:`${out}/app-2.png`});
 await p.keyboard.type('Y'); await p.waitForTimeout(100); await p.screenshot({path:`${out}/app-3.png`});
 await p.evaluate(()=>document.activeElement.blur()); await p.waitForTimeout(150); await p.screenshot({path:`${out}/app-4.png`});
 const btn=p.getByText('장바구니 담기',{exact:true}).first(); await btn.click(); await p.waitForTimeout(350); await p.screenshot({path:`${out}/app-5.png`});
 // 페이지 상단(상품 히어로)도
 await p.evaluate(()=>window.scrollTo(0,0)); await p.waitForTimeout(300); await p.screenshot({path:`${out}/app-top.png`});
 console.log('field y',y); await b.close();
})();
