"""스토어 실사풍 목업 템플릿(img/v2/<design>-<shot>.jpg: 같은 손·같은 테이블, 케이스 인쇄면만 다름)에
STAMP 인쇄면(프로스트 바탕에 잉크 곱하기)을 넣는다. 7개 디자인의 (인쇄 파일 → 목업) 호모그래피를 SIFT로 구하고,
음영 = 목업 / 와핑된 인쇄면(밝은 픽셀 가중 평균)을 STAMP 인쇄면(프로스트 바탕에 잉크 곱하기)에 곱한다."""
import cv2, numpy as np, sys, os
R='../../../'
DES=['ilwol','moonjar','celadon','najeon','peony','bojagi','dancheong']
shot=sys.argv[1]; inis=sys.argv[2:]
sift=cv2.SIFT_create(6000)
def H_for(d):
    pr=cv2.imread(f'{R}print/case-{d}.png'); mk=cv2.imread(f'{R}img/v2/{d}-{shot}.jpg')
    s=mk.shape[0]/pr.shape[0]*1.0
    g1=cv2.cvtColor(pr,cv2.COLOR_BGR2GRAY); g2=cv2.cvtColor(mk,cv2.COLOR_BGR2GRAY)
    k1,d1=sift.detectAndCompute(cv2.resize(g1,None,fx=.5,fy=.5),None); k2,d2=sift.detectAndCompute(g2,None)
    m=cv2.BFMatcher().knnMatch(d1,d2,k=2); good=[a for a,b in m if a.distance<.72*b.distance]
    if len(good)<12: return None,pr,mk,0
    p1=np.float32([k1[a.queryIdx].pt for a in good])*2; p2=np.float32([k2[a.trainIdx].pt for a in good])
    H,inl=cv2.findHomography(p1,p2,cv2.RANSAC,3.0)
    return H,pr,mk,int(inl.sum())
res={d:H_for(d) for d in DES}
for d,(H,_,_,n) in res.items(): print(d,n)
best=max(res,key=lambda d:res[d][3]); Hb=res[best][0]
mk0=res['ilwol'][2]; h,w=mk0.shape[:2]
# 음영: 각 디자인 mock/warp(print) (같은 H 사용 — 템플릿이 같으므로)
num=np.zeros((h,w,3)); den=np.zeros((h,w,1))
for d,(H,pr,mk,n) in res.items():
    wp=cv2.warpPerspective(pr,Hb,(w,h)).astype(np.float32)+1
    lum=wp.mean(2,keepdims=True)/255
    wt=lum**3
    num+=mk.astype(np.float32)/wp*wt; den+=wt
# 정규화 컨볼루션으로 저주파 음영만 남김(디자인 잔상 제거)
sg=18
shade=cv2.GaussianBlur(num,(0,0),sg)/np.maximum(cv2.GaussianBlur(den,(0,0),sg)[...,None] if den.ndim==2 else cv2.GaussianBlur(den[...,0],(0,0),sg)[...,None],1e-6)
# 케이스 영역 마스크: 디자인 간 목업 픽셀 분산이 큰 곳(인쇄면이 다른 곳)
stack=np.stack([r[2].astype(np.float32) for r in res.values()]); var=stack.std(0).mean(2)
prmask=cv2.warpPerspective(np.full(res[best][1].shape[:2],255,np.uint8),Hb,(w,h))
np.save(f'work/H-{shot}.npy',Hb)
# 케이스 실루엣: 디자인마다 다른 픽셀(분산 큰 곳)을 닫고 구멍을 채운 가장 큰 덩어리
vm=(var>14).astype(np.uint8)
vm=cv2.morphologyEx(vm,cv2.MORPH_CLOSE,np.ones((31,31),np.uint8))
cs,_=cv2.findContours(vm,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
sil=np.zeros_like(vm); cv2.drawContours(sil,[max(cs,key=cv2.contourArea)],-1,1,-1)
sil=cv2.erode(sil,np.ones((3,3),np.uint8))
# flat 등 분산 실루엣이 깨지는 샷: 인쇄면 좌표의 둥근 사각형(바깥으로 E px)을 호모그래피로 옮겨 실루엣으로
import os
E=int(os.environ.get('SIL_E','0'))
if E:
    PH,PW=res[best][1].shape[:2]; rr=np.zeros((PH+2*E,PW+2*E),np.uint8); Rr=int(os.environ.get('SIL_R','240'))
    cv2.rectangle(rr,(Rr,0),(PW+2*E-Rr,PH+2*E),1,-1); cv2.rectangle(rr,(0,Rr),(PW+2*E,PH+2*E-Rr),1,-1)
    for cx,cy in [(Rr,Rr),(PW+2*E-Rr,Rr),(Rr,PH+2*E-Rr),(PW+2*E-Rr,PH+2*E-Rr)]: cv2.circle(rr,(cx,cy),Rr,1,-1)
    T=np.array([[1,0,-E],[0,1,-E],[0,0,1]],float)
    sil=cv2.warpPerspective(rr*255,Hb@T,(w,h))>127; sil=sil.astype(np.uint8)
cv2.imwrite(f'work/sil-{shot}.png',sil*255)
if os.environ.get('SHADE_POLY'):
    # 인쇄면 안 음영을 2차 다항식으로 맞춤(조명은 매끈하다 → 디자인 잔상·이음선 제거)
    pm=cv2.erode(cv2.warpPerspective(np.full(res[best][1].shape[:2],255,np.uint8),Hb,(w,h)),np.ones((31,31)))>0
    yy,xx=np.mgrid[0:h,0:w]; X=(xx/w-.5); Y=(yy/h-.5)
    A=np.stack([np.ones_like(X),X,Y,X*X,Y*Y,X*Y,X**3,Y**3,X*X*Y,X*Y*Y],-1)
    pm=pm&(shade.mean(2)>.8)&(shade.mean(2)<1.15)
    Am=A[pm][::7]; fit=np.zeros_like(shade)
    for c in range(3):
        coef,*_=np.linalg.lstsq(Am,shade[...,c][pm][::7],rcond=None); fit[...,c]=A@coef
    shade=fit
rims=[]
for d,(H,pr,mk,n) in res.items():
    fr=np.concatenate([pr[:30].reshape(-1,3),pr[-30:].reshape(-1,3),pr[:,:30].reshape(-1,3),pr[:,-30:].reshape(-1,3)])
    rims.append(mk.astype(np.float32)/(np.median(fr,0).astype(np.float32)+1))
rimshade=np.minimum(np.median(np.stack(rims),0),1.0)  # 옆면 흰 발광 억제
rimshade=np.repeat(rimshade.mean(2,keepdims=True),3,2)  # 명암만 쓰고 색은 버림(디자인 잔상 무지개 띠 제거)
# 2배 해상도로 합성: 음영·마스크·배경은 업샘플, 인쇄면은 고해상도 원본을 2배 호모그래피로 바로 와핑(글자 선명)
SC=int(os.environ.get('SC','2'))
S=np.diag([SC,SC,1.0]); H2=S@Hb
up=lambda a,interp=cv2.INTER_CUBIC: cv2.resize(a,(w*SC,h*SC),interpolation=interp)
shade=up(shade.astype(np.float32)); rimshade=up(rimshade.astype(np.float32)); var=up(var.astype(np.float32)); sil=up(sil,cv2.INTER_NEAREST)
mk0=up(mk0,cv2.INTER_LANCZOS4)
prmask=cv2.warpPerspective(np.full(res[best][1].shape[:2],255,np.uint8),H2,(w*SC,h*SC))
Hb=H2; w,h=w*SC,h*SC
for ini in inis:
    p=cv2.imread(f'work/print-{ini}.png')
    wp=cv2.warpPerspective(p,Hb,(w,h),flags=(cv2.INTER_AREA if SC<=2 else cv2.INTER_CUBIC)).astype(np.float32)+1
    out=np.clip(wp*shade,0,255)
    # 인쇄면 밖(손·배경·케이스 테두리)은 원본 목업
    m=((prmask>0)&(sil>0)).astype(np.float32); m=cv2.erode(m,np.ones((11,11)))
    keep=((var<10)&(prmask>0)).astype(np.uint8)
    keep=cv2.morphologyEx(keep,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); keep=cv2.morphologyEx(keep,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(keep)
    isl=np.zeros_like(keep)
    for i in range(1,n):
        if st[i,4]>800: isl[lab==i]=1
    import os
    PS=res[best][1].shape[:2]
    if shot=='hand':
        cv2.imwrite('work/isl-print.png',cv2.warpPerspective(isl*255,np.linalg.inv(Hb),(PS[1],PS[0])))
    elif os.path.exists('work/isl-print.png'):
        ip=cv2.imread('work/isl-print.png',0)
        isl=(cv2.warpPerspective(ip,Hb,(w,h))>127).astype(np.uint8)
        # 섬 위치가 템플릿마다 약간 다르면 base 목업의 어두운 섬 픽셀로 보정
        dark=(mk0.mean(2)<110).astype(np.uint8)&(cv2.dilate(isl,np.ones((25,25)))>0)
        isl=cv2.morphologyEx(np.maximum(isl,dark),cv2.MORPH_CLOSE,np.ones((15,15),np.uint8))
    cv2.imwrite(f'work/isl-{shot}.png',isl*255)
    m=m*(1-cv2.GaussianBlur(isl.astype(np.float32),(0,0),1.0))
    m=cv2.GaussianBlur(m,(0,0),1.5)[...,None]
    base=mk0.astype(np.float32)
    # 테두리(인쇄면 바깥 ring 중 디자인마다 색이 다른 곳 = 케이스 옆면) → ILWOL 바탕색 대비 INITIAL 바탕색 비율로 물들임
    ring=(sil>0)&(cv2.erode(prmask,np.ones((25,25)))==0)
    rf=cv2.GaussianBlur(ring.astype(np.float32),(0,0),2)[...,None]
    rc=np.array([int(v) for v in os.environ.get('RIM','203,207,239').split(',')],np.float32)  # BGR: 케이스 옆면 색
    rimcol=np.clip(rimshade*rc,0,255)
    rimcol=cv2.medianBlur(rimcol.astype(np.uint8),21).astype(np.float32)  # 옆면 이음선·점 노이즈 제거
    base=base*(1-rf)+rimcol*rf
    comp=out*m+base*(1-m)
    if os.environ.get('CONTACT'):
        # 접지 그림자: 실루엣을 오른쪽 아래로 밀어 흐린 것(케이스 밖만), 창빛 방향과 같게
        sh=cv2.GaussianBlur(np.roll(np.roll(sil.astype(np.float32),14,0),10,1),(0,0),16)*(1-cv2.GaussianBlur(sil.astype(np.float32),(0,0),1.5))
        comp=comp*(1-.32*sh[...,None])
    cv2.imwrite(f'work/{shot}-{ini}.jpg',comp.astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,95])
print('best',best)
