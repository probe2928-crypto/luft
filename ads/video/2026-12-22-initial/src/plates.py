"""훅 판(1080×1920): 손 합성(2000²)을 0.85배로 놓고 케이스 밖 배경을 16% 눌러 실루엣 분리, 위쪽은 사진 윗줄 색으로 연장."""
import cv2, numpy as np, sys
sil=cv2.imread('work/sil-hand.png',0).astype(np.float32)/255
sil=cv2.resize(sil,(2000,2000)); silf=cv2.GaussianBlur(sil,(0,0),3)[...,None]
SC=.85; TOP=520; OFFX=-int(1010*SC-540)
for ini in ['SJ','MK','JW','DA','HY']:
    im=cv2.imread(f'work/hand-{ini}.jpg').astype(np.float32)
    im=im*(silf+(1-silf)*np.array([.80,.87,.95],np.float32))  # BGR: 케이스 밖을 피치 쪽으로 눌러 실루엣 분리
    sm=cv2.resize(im,(int(2000*SC),int(2000*SC)),interpolation=cv2.INTER_AREA)
    W=sm.shape[1]
    cv=np.zeros((1920,1080,3),np.float32)
    x0=OFFX; src=sm[:, max(0,-x0):max(0,-x0)+1080]
    hh=min(1920-TOP,src.shape[0]); cv[TOP:TOP+hh]=src[:hh]
    row=cv2.GaussianBlur(src[:12].mean(0,keepdims=True),(0,0),8)
    g=np.linspace(.9,1,TOP)[:,None,None]
    cv[:TOP]=row*g
    cv2.imwrite(f'assets/img/hook-{ini}.jpg',np.clip(cv,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,93])
print('ok')
