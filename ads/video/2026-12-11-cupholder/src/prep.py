"""자산 준비 기록 (2026-12-11, 연출아) — 다시 만들 때 참고.
1) 컵홀더 사진: img/v2/scent-cupholder-{pyeonbaek,celadon,moonjar}.jpg → assets/img/cup-{pine,yuzu,tea}.jpg
   뚜껑 원판의 'NO.0x' 줄(원본 x466–544, y328–362)을 좌우 열 보간 + 같은 세기 노이즈로 지움.
   이유: 원판 번호(편백 03·달항아리 01)가 11/18 용기 라벨(편백 01·달항아리 03)과 반대라 매크로 0프레임에서 모순이 읽힘.
2) 용기: img/scent/jar-{pine,yuzu,tea}.webp → crop(199,196,699,763) → assets/img/jar-*.png (500×567, 알파 유지)
3) 한자: Noto Serif CJK KR Bold를 '歲寒翡色白 편백청자달항아리'로 서브셋 → assets/fonts/noto-serif-kr-hanja-sub.otf
"""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from fontTools.ttLib import TTCollection
from fontTools import subset
R='/home/claude/luft/'
rng=np.random.default_rng(3)
for k,src in [('pine','pyeonbaek'),('yuzu','celadon'),('tea','moonjar')]:
    a=np.asarray(Image.open(R+'img/v2/scent-cupholder-%s.jpg'%src).convert('RGB')).astype(float)
    x0,x1,y0,y1=466,544,328,362
    L=gaussian_filter(np.median(a[y0:y1,x0-7:x0-2],1),(3,0)); Rr=gaussian_filter(np.median(a[y0:y1,x1+2:x1+7],1),(3,0))
    w=x1-x0; fill=np.stack([L*(1-c/(w-1))+Rr*(c/(w-1)) for c in range(w)],1)
    ref=a[y0-30:y0-4,x0:x1]; sd=(ref-gaussian_filter(ref,(2,2,0))).std()
    fill+=rng.normal(0,sd*.9,fill.shape[:2])[...,None]
    m=np.zeros((y1-y0,w)); m[1:-1,1:-1]=1; m=gaussian_filter(m,.8)[...,None]
    a[y0:y1,x0:x1]=a[y0:y1,x0:x1]*(1-m)+fill*m
    Image.fromarray(np.clip(a,0,255).astype('uint8')).save('assets/img/cup-%s.jpg'%k,quality=95)
for k in ('pine','yuzu','tea'):
    Image.open(R+'img/scent/jar-%s.webp'%k).crop((199,196,699,763)).save('assets/img/jar-%s.png'%k)
c=TTCollection('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc')
f=[x for x in c.fonts if 'KR' in x['name'].getDebugName(1)][0]
o=subset.Options(); s=subset.Subsetter(o); s.populate(text='歲寒翡色白 편백청자달항아리'); s.subset(f)
subset.save_font(f,'assets/fonts/noto-serif-kr-hanja-sub.otf',o)
