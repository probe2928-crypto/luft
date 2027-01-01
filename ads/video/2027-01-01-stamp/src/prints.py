"""STAMP 인쇄면을 스토어 생성기(src/luftgen.py = ops/handoff 생성기 사본)의 art_stamp 그대로 도시만 바꿔 만든다.
도장이 찍히는 애니메이션용으로 '일부 도장만 찍힌 상태'도 만든다(도장 그룹 순서: 도시1 원 · 도시2 사각 · 도시3 원 · LUFT 사각).
  DEF  = 기본(SEOUL·LISBON·KYOTO) 전부,  DEF_A = 도시1+LUFT(0프레임),  DEF_B = +도시2
  BPT  = BUSAN·PARIS·TAIPEI 전부,        BPT_A = 도시2(PARIS) 빼고"""
import sys, re
sys.path.insert(0,'src'); import luftgen as g
def parts(svg):
    gs=re.findall(r'<g transform="rotate\(.*?</g>', svg, re.S); assert len(gs)>=4, len(gs); return gs[:4]
def drop(svg, idx):
    gs=parts(svg)
    for i in idx: svg=svg.replace(gs[i],'',1)
    return svg
D=g.svg_print('stamp',{}); B=g.svg_print('stamp',{'cities':['BUSAN','PARIS','TAIPEI']})
R={'R1':['JEJU','TOKYO','HANOI'],'R2':['SEOUL','ROMA','BALI'],'R3':['DAEGU','MADRID','SYDNEY'],'R4':['SOKCHO','LONDON','OSAKA']}  # 원(ARRIVED·2026)=국내 다녀온 곳, 짧은 이름(장평 찌그러짐 방지)
out={'DEF':D,'DEF_A':drop(D,[1,2]),'DEF_B':drop(D,[2]),'BPT':B,'BPT_A':drop(B,[1])}
for k,c in R.items(): out[k]=g.svg_print('stamp',{'cities':c})   # 릴레이: 다른 도시 조합
for k,v in out.items(): open(f'work/print-{k}.svg','w').write(v)
print(' '.join(out))
