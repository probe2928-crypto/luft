"""STAMP 인쇄 파일(투명 바탕 스탬프)을 '프로스트 케이스 + 비치는 폰 색' 바탕에 곱하기로 얹는다 → work/print-<k>-<col>.png
프로스트 = 0.5 × 반투명 흰 막(#F3F4F4) + 0.5 × 폰 뒷면 색. 잉크는 UV 인쇄라 곱하기(multiply)."""
import cv2, numpy as np, sys
PH={'silver':(0xCF,0xD2,0xD4),'blue':(0x6F,0x86,0xA3),'sage':(0x9C,0xAD,0x98),'ink':(0x3A,0x3D,0x44)}
FR=np.array([0xF3,0xF4,0xF4],np.float32); MIX=.5
def surf(col):
    rgb=np.array(PH[col],np.float32); return (1-MIX)*FR+MIX*rgb
for k in sys.argv[1].split(','):
    im=cv2.imread(f'work/print-{k}.png').astype(np.float32)/255   # 흰 바탕 렌더
    for col in sys.argv[2].split(','):
        s=surf(col)[::-1]
        h,w=im.shape[:2]
        # 프로스트 표현: 가장자리로 갈수록 폰 색이 조금 더 진하게 비침(케이스 벽이 폰에 붙는 곳),
        # 왼쪽 위→오른쪽 아래 넓은 시엔 한 줄, 아주 고운 입자(무광 프로스트)
        yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
        d=np.minimum.reduce([xx,w-1-xx,yy,h-1-yy])
        edge=np.exp(-d/110.0)[...,None]
        ph=np.array(PH[col],np.float32)[::-1]
        base=np.ones((h,w,3),np.float32)*s
        base=base*(1-.6*edge)+ph*.6*edge
        u=(xx/w*0.8+yy/h*0.45)
        sheen=np.exp(-((u-.52)/.09)**2)[...,None]*10
        rng=np.random.default_rng(3); grain=cv2.GaussianBlur(rng.standard_normal((h,w)).astype(np.float32),(0,0),1.1)[...,None]*2.2
        base=base+sheen+grain
        # 잉크 질감: 낮은 주파수 농담(0.82–1.0) + 드문 잉크 빠짐(임계 0.8 이상만) — 벡터처럼 균일하지 않게
        ink=1-im
        lo=cv2.GaussianBlur(rng.standard_normal((h,w)).astype(np.float32),(0,0),18); lo=(lo-lo.min())/(lo.max()-lo.min())
        sp=cv2.GaussianBlur(rng.standard_normal((h,w)).astype(np.float32),(0,0),1.6); sp=(sp-sp.mean())/sp.std()
        void=np.clip((sp-1.6)/0.8,0,1)*.55
        ink=ink*(0.82+0.18*lo)[...,None]*(1-void)[...,None]
        out=(1-ink)*base
        cv2.imwrite(f'work/print-{k}-{col}.png',np.clip(out,0,255).astype(np.uint8))
        print(k,col,'surface BGR',s.astype(int))
