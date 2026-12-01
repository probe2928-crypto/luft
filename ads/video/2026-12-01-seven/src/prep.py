# 실제 상품 사진 → 9:16 프레임/카드로 정리 (확대는 Lanczos + 약한 언샤프)
from PIL import Image, ImageFilter
import numpy as np, sys
R='/home/claude/luft/img/v2/'; O='assets/img/'
KS=['ilwol','najeon','celadon','peony','dancheong','bojagi','moonjar']
S=1.5; W,H=1080,1920; TOP=420
def hand(k):
    im=Image.open(R+f'{k}-hand.jpg').convert('RGB')
    big=im.resize((1500,1500),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2,40,2))
    big=big.crop((210,0,1290,1500))
    a=np.asarray(big).astype(float)
    top=a[:6].mean(0)  # 1080x3
    # 가로로 부드럽게
    k_=np.ones(61)/61
    top=np.stack([np.convolve(np.pad(top[:,c],30,mode='edge'),k_,'valid') for c in range(3)],1)
    ext=np.repeat(top[None],TOP,0)
    # 위로 갈수록 아주 약간 밝게
    g=np.linspace(1.03,1.0,TOP)[:,None,None]
    ext=np.clip(ext*g,0,255)
    out=np.concatenate([ext,a],0)
    # 이음새 블렌드
    for i in range(24):
        t=i/24; out[TOP+i]=out[TOP+i]*t+top*(1-t)
    Image.fromarray(out.astype(np.uint8)).save(O+f'h-{k}.jpg',quality=93)
for k in KS: hand(k)
import os
# 낙관 색
m=np.asarray(Image.open(R+'moonjar-hand.jpg').convert('RGB')).astype(int)
p=m[709:747,592:629].reshape(-1,3); red=p[(p[:,0]>170)&(p[:,1]<110)]
print('seal red',red.mean(0).round())
# 바탕 피치 톤 맞춤: 모서리에서 flood 로 배경 마스크
def tint(src,dst,target,size=None):
    im=Image.open(src).convert('RGB')
    if size: im=im.resize(size,Image.LANCZOS)
    a=np.asarray(im).astype(float)
    ref=np.median(np.concatenate([a[:8,:8].reshape(-1,3),a[:8,-8:].reshape(-1,3)]),0)
    # 배경: 채도 낮고 ref와 색상비가 비슷한 픽셀
    ratio=a/np.maximum(ref,1)
    dev=np.abs(ratio-ratio.mean(2,keepdims=True)).max(2)
    from scipy import ndimage
    cand=(dev<0.03)&(ratio.mean(2)<=1.012)
    lab,_=ndimage.label(cand)
    ids=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    mask=np.isin(lab,list(ids)).astype(float)
    mask=ndimage.gaussian_filter(mask,1.2)[...,None]
    t=np.array(target)/ref
    out=a*(1-mask)+a*t*mask
    Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save(dst,quality=93)
    print(dst,'ref',ref.round(),'bgfrac',mask.mean().round(3))
PE=(240,204,182)
# (라인업 장면은 r3에서 7종 그리드로 교체)

# 낙관 매크로용: 실제 인쇄 파일(print/case-moonjar.png)의 아래쪽 잉크(글자·로고·낙관)만 RGBA로 뽑아
# 손 사진 위 같은 자리(낙관 기준 정렬)에 얹는다 → 확대해도 글자가 선명
pr=np.asarray(Image.open('/home/claude/luft/print/case-moonjar.png').convert('RGB')).astype(float)
Y0p,Y1p=2600,3000
crop=pr[Y0p:Y1p]
bg=np.array([217,220,218.]); lum=crop.mean(2); bl=bg.mean()
alpha=np.clip((bl-lum)/(bl-70),0,1)
rgba=np.zeros(crop.shape[:2]+(4,))
rgba[...,:3]=np.where(alpha[...,None]>0.02, np.clip((crop-bg*(1-alpha[...,None]))/np.maximum(alpha[...,None],.02),0,255), 0)
rgba[...,3]=alpha*255
# 낙관 자리는 비움(src/seal.py가 만든 같은 기하의 낙관 이미지를 DOM으로 얹음)
sx0,sx1,sy0,sy1=1170,1350,2730,2910
rgba[sy0-Y0p:sy1-Y0p+1, sx0:sx1+1, 3]=0
Image.fromarray(rgba.astype(np.uint8),'RGBA').save(O+'ink-moonjar.png')
print('ink saved', rgba.shape)

# 클린 플레이트: 손 사진 속 흐린 글줄·낙관을 지운 케이스 바탕(최대값 필터 + 블러) → 그 위에 선명한 잉크를 얹어 이중 글자 방지
from scipy import ndimage as _nd
hm=np.asarray(Image.open(O+'h-moonjar.jpg').convert('RGB')).astype(float)   # 레이어 y = 이미지 y + 50
X0,X1,LY0,LY1=312,786,1478,1628
reg=hm[LY0-50:LY1-50, X0:X1].copy()
# 사진 속 낙관 자리(레이어 x676–734, y1530–1588)를 주변 케이스 색으로 먼저 메움
sy0,sy1,sx0,sx1=1526-LY0,1592-LY0,672-X0,738-X0
ring=np.concatenate([reg[sy0-6:sy0,sx0:sx1].reshape(-1,3),reg[sy1:sy1+6,sx0:sx1].reshape(-1,3)])
reg[sy0:sy1,sx0:sx1]=np.median(ring,0)
clean=np.stack([_nd.gaussian_filter(_nd.maximum_filter(reg[...,c],size=17),6) for c in range(3)],2)
h,w=clean.shape[:2]
yy,xx=np.mgrid[:h,:w]; f=14
a=np.minimum.reduce([np.clip(xx/f,0,1),np.clip((w-1-xx)/f,0,1),np.clip(yy/f,0,1),np.clip((h-1-yy)/f,0,1)])
# 케이스 밖(손·바탕)은 건드리지 않게: 원본이 케이스 흰색에 가까운 곳만
# (영역은 케이스 안쪽으로만 잡음)
out=np.dstack([clean,a*255]).astype(np.uint8)
Image.fromarray(out,'RGBA').save(O+'plate-moonjar.png'); print('plate',out.shape)

# 7종 그리드 타일: img/v2/*-front.jpg 정면 사진에서 케이스만 잘라 둥근 모서리 알파
from PIL import ImageDraw as _D
for k in KS:
    im=Image.open(R+f'{k}-front.jpg').convert('RGB').crop((295,66,704,914)).resize((416,862),Image.LANCZOS)
    m=Image.new('L',im.size,0); _D.Draw(m).rounded_rectangle((0,0,im.size[0]-1,im.size[1]-1),radius=54,fill=255)
    im.putalpha(m); im.save(O+f'tile-{k}.png')
# 낙관 매크로용 고밀도 MOON 레이어(2배 픽셀): 확대해도 무르지 않게
im=Image.open(R+'moonjar-hand.jpg').convert('RGB')
big=im.resize((3000,3000),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2,70,2)).crop((420,0,2580,3000))
a=np.asarray(big).astype(float)
top=a[:8].mean(0); k_=np.ones(121)/121
top=np.stack([np.convolve(np.pad(top[:,c],60,mode='edge'),k_,'valid') for c in range(3)],1)
ext=np.repeat(top[None],840,0)*np.linspace(1.03,1.0,840)[:,None,None]
out=np.concatenate([ext,a],0)
for i in range(48):
    t=i/48; out[840+i]=out[840+i]*t+top*(1-t)
rng=np.random.default_rng(3); out+=rng.normal(0,2.2,out.shape[:2])[...,None]
Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save(O+'h2-moonjar.jpg',quality=92)
print('tiles+h2 ok', out.shape)
# 플레이트를 2배 밀도 + 같은 그레인으로 다시(고밀도 MOON 레이어와 질감 맞춤)
pl=Image.open(O+'plate-moonjar.png'); pl=pl.resize((pl.size[0]*2,pl.size[1]*2),Image.LANCZOS)
p=np.asarray(pl).astype(float); p[...,:3]+=np.random.default_rng(5).normal(0,2.2,p.shape[:2])[...,None]
Image.fromarray(np.clip(p,0,255).astype(np.uint8),'RGBA').save(O+'plate-moonjar.png'); print('plate2x')
