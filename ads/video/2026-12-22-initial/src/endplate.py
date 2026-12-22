"""엔드 판: front 합성(2000²)의 베이지 바탕을 LUFT 피치(#F1C7A6)로 바꾸되 접지 그림자 명암은 그대로 둔다.
LiDAR 점(합성 잔상)은 같은 자리에 깨끗한 원으로 다시 그린다."""
import cv2, numpy as np
im=cv2.imread('work/front-HY.jpg').astype(np.float32)
sil=cv2.imread('work/sil-front.png',0); sil=cv2.resize(sil,(2000,2000),interpolation=cv2.INTER_NEAREST).astype(np.float32)/255
sf=cv2.GaussianBlur(sil,(0,0),1.5)[...,None]
bgref=np.median(im[40:200,40:400].reshape(-1,3),0)       # BGR
peach=np.array([0xA6,0xC7,0xF1],np.float32)
rec=np.clip(im/bgref*peach,0,255)
out=im*sf+rec*(1-sf)
# LiDAR 점
cy,cx,r=523,951,27
cv2.circle(out,(cx,cy),r+3,(70,68,66),-1,cv2.LINE_AA); cv2.circle(out,(cx,cy),r,(22,20,19),-1,cv2.LINE_AA)
cv2.circle(out,(cx-7,cy-8),6,(60,58,56),-1,cv2.LINE_AA)
cv2.imwrite('assets/img/end-front.jpg',out.astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,93])
print(bgref)
