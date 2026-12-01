# 낙관 이미지: 저장소 케이스 생성기(gen.py의 seal())와 같은 기하·같은 글꼴(Noto Sans CJK KR Black)로 그린다.
# 색만 손 사진 속 낙관 색(215,82,74 / 크림)에 맞춤.
from PIL import Image, ImageDraw, ImageFont
import sys
RED=(215,82,74); CREAM=(250,238,226)
def seal(text, s=660, red=RED):
    im=Image.new('RGBA',(s,s),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,s-1,s-1),radius=s*.08,fill=red+(255,))
    i=s*.06; d.rounded_rectangle((i,i,s-i,s-i),radius=s*.05,outline=CREAM,width=round(s*.025))
    t=list(text); n=len(t); step=s*.78/n; fs=step*.92
    f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc',round(fs),index=1)
    for k,c in enumerate(t):
        cy=s*.11+step*(k+.5); d.text((s/2,cy),c,font=f,fill=CREAM,anchor='mm')
    return im
for name,txt in [('seoul','서울'),('jiwoo','지우')]:
    seal(txt).save(f'assets/img/seal-{name}.png')
print('ok')
