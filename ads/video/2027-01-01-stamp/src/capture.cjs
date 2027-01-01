// 실제 스토어 상품 페이지(#p-case-stamp)를 모바일 뷰포트로 찍는다. 외부 요청 차단, Google Fonts는 로컬 woff2로 대체.
// 사용: (luft 루트에서 python3 -m http.server 8765) node src/capture.cjs work
const {chromium}=require('playwright');
const F='http://localhost:8765/ads/video/2027-01-01-stamp/assets/fonts/';
const CSS=`@font-face{font-family:'Archivo';src:url(${F}archivo-latin-wdth-normal.woff2);font-weight:100 900;font-stretch:62% 125%}
${[400,500,700].map(w=>`@font-face{font-family:'IBM Plex Sans KR';font-weight:${w};src:url(${F}ibm-plex-sans-kr-korean-${w==400?500:w}-normal.woff2)}@font-face{font-family:'IBM Plex Sans KR';font-weight:${w};src:url(${F}ibm-plex-sans-kr-latin-${w==400?500:w}-normal.woff2);unicode-range:U+0000-00FF,U+2000-206F}`).join('')}
@font-face{font-family:'IBM Plex Mono';font-weight:400;src:url(${F}ibm-plex-mono-latin-400-normal.woff2)}@font-face{font-family:'IBM Plex Mono';font-weight:500;src:url(${F}ibm-plex-mono-latin-500-normal.woff2)}`;
(async()=>{
 const out=process.argv[2];
 const b=await chromium.launch(); const c=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:3});
 const p=await c.newPage();
 await p.route('**/*',r=>{const u=r.request().url(); if(u.includes('fonts.googleapis.com/css2')) return r.fulfill({contentType:'text/css',body:CSS}); if(!u.startsWith('http://localhost')) return r.abort(); return r.continue();});
 await p.goto('http://localhost:8765/index.html#p-case-stamp',{waitUntil:'load'}); await p.waitForTimeout(1800);
 await p.evaluate(()=>document.fonts.ready); await p.addStyleTag({content:'.sticky-buy,.marq{display:none!important}header.top{background:var(--stage)!important}'}); // 가격이 적힌 하단 구매 바·공지 띠는 광고에서 숨김
 await p.evaluate(()=>{for(const e of document.querySelectorAll('div,li,tr,dl')){if(e.children.length<6&&/10% 할인/.test(e.textContent)&&/pay/i.test(e.textContent)&&e.textContent.length<120){e.style.display='none';}}}); // 할인 문구 줄(PAY)은 숨김
  await p.evaluate(()=>{ // 광고용 정리: 기종 칩·수량·장바구니·바로구매·미리보기 둘째 줄(약관)은 숨김 — 입력칸 3개 + 미리보기 한 줄만
   const i=document.getElementById('cu-c1'); const form=i.closest('.field').parentElement;
   for(const el of form.children){ if(!el.querySelector('input[data-cu]') && el.id!=='cuPrev') el.style.visibility='hidden'; }
   const pv=document.getElementById('cuPrev'); const br=pv.querySelector('br'); if(br){br.nextElementSibling&&(br.nextElementSibling.style.display='none'); br.style.display='none';}
 });
 const y=await p.evaluate(()=>{const i=document.getElementById('cu-c1');return Math.round(i.getBoundingClientRect().top+scrollY)});
 await p.evaluate(v=>window.scrollTo(0,v),y-300); await p.waitForTimeout(400); // 헤더 밑 공지 줄이 헤더 뒤로 들어가게
 await p.evaluate(()=>{const e=document.getElementById('cuPrev'); e.style.minHeight=e.offsetHeight+'px'; e.style.boxSizing='border-box';}); // 미리보기 박스 높이 고정(버튼 튐 방지)
 let n=0; const shot=async()=>{await p.waitForTimeout(90); await p.screenshot({path:`${out}/app-${n++}.png`});};
 await shot();                                   // 0 빈 칸
 for(const [k,w] of [['c1','BUSAN'],['c2','PARIS'],['c3','TAIPEI']]){
   await p.click('#cu-'+k); await shot();       // 포커스
   for(let i=1;i<=w.length;i++){ await p.keyboard.type(w[i-1]); if(i==w.length||i==2) await shot(); }
 }
 await p.evaluate(()=>document.activeElement.blur()); await p.waitForTimeout(150); await shot();
 console.log(JSON.stringify(await p.evaluate(()=>['cu-c1','cu-c2','cu-c3','cuPrev'].map(id=>{const r=document.getElementById(id).getBoundingClientRect();return [id,Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)]}))));
 console.log('field y',y); await b.close();
})();
