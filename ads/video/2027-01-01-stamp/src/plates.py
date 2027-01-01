"""합성 사진(work/*.jpg) → 영상용 판(1.5배/2배 해상도)과 도장 스프라이트.
hook-*.jpg  1620×2880 (화면 1.5배): 손 컷, 케이스 y≈600–1620(화면 기준), 사진 아래 끝을 화면 아래에 맞춤
flat-*.jpg  2160×3840 (화면 2배): 테이블 컷, '풀백 끝' 구도(케이스 폭 ≈ 700px)
end-case.jpg 1620×2880: 피치 바탕 + 정면 합성 케이스(y 478–1378)
stamp-*.png  찍히는 도장만 잘라 낸 RGBA 스프라이트 + stamps.json(판 좌표, 화면 기준 px)
"""
import cv2, numpy as np, json
J = {}
def sil(s, n):
    m = cv2.imread(f'work/sil-{s}.png', 0); return cv2.resize(m, (n, n), interpolation=cv2.INTER_NEAREST)

def place(im, sc, ox, oy, W, H):
    """im을 sc배로 줄여 (ox,oy)에 놓고, 빈 곳은 가장자리 색을 흐리게 늘여 채운다."""
    sm = cv2.resize(im, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA).astype(np.float32)
    h, w = sm.shape[:2]
    cv = np.zeros((H, W, 3), np.float32)
    x0, y0 = max(0, ox), max(0, oy); x1, y1 = min(W, ox + w), min(H, oy + h)
    cv[y0:y1, x0:x1] = sm[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
    if y0 > 0:   # 위쪽: 사진 윗줄 색을 흐려 늘이고 위로 갈수록 아주 조금 밝게
        row = cv2.GaussianBlur(cv[y0:y0 + 16].mean(0, keepdims=True), (0, 0), 20)
        cv[:y0] = row * np.linspace(1.03, 1.0, y0)[:, None, None]
    if y1 < H:
        row = cv2.GaussianBlur(cv[y1 - 16:y1].mean(0, keepdims=True), (0, 0), 20)
        cv[y1:] = row
    return cv

# ── 손 컷 (3000² 합성) ──
X0, X1, Y0, Y1 = 975, 2015, 282, 2384
S = 1.5; caseH = 1020 * S; sc = caseH / (Y1 - Y0)
ox = int(810 - (X0 + X1) / 2 * sc); oy = 2880 - int(3000 * sc)   # 사진 아래 끝 = 화면 아래 끝(아래 늘임 띠 없음) → 케이스 y≈600–1620
hook = {}
for k in ['DEF_A', 'DEF_B', 'DEF', 'BPT', 'R1', 'R2', 'R3', 'R4']:
    im = cv2.imread(f'work/hand-{k}-blue.jpg')
    hook[k] = place(im, sc, ox, oy, 1620, 2880)
    cv2.imwrite(f'assets/img/hook-{k}.jpg', np.clip(hook[k], 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])

# ── 테이블 컷 (4000² 합성) ──
fx0, fx1 = 1452, 2967; cx = (fx0 + fx1) / 2
crop_w = 4000 * 1080 / 1920
c0 = int(cx - crop_w / 2)
flat = {}
for k in ['BPT_A', 'BPT']:
    im = cv2.imread(f'work/flat-{k}-blue.jpg')[:, c0:c0 + int(crop_w)]
    flat[k] = cv2.resize(im, (2160, 3840), interpolation=cv2.INTER_AREA).astype(np.float32)
    cv2.imwrite(f'assets/img/flat-{k}.jpg', flat[k].astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])

# ── 스프라이트: 두 상태의 차이 = 새로 찍힌 도장 ──
def sprite(a, b, name, scale):
    d = np.abs(b - a).max(2)
    m = (d > 10).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i, 4] > 12: keep[lab == i] = 1   # 가운뎃점·작은 글자도 포함
    ys, xs = np.where(keep > 0); pad = 40
    x0, x1, y0, y1 = xs.min() - pad, xs.max() + pad, ys.min() - pad, ys.max() + pad
    al = cv2.GaussianBlur(cv2.dilate(keep, np.ones((7, 7), np.uint8)).astype(np.float32), (0, 0), 2)
    rgba = np.dstack([b[y0:y1, x0:x1], al[y0:y1, x0:x1, None] * 255])
    cv2.imwrite(f'assets/img/stamp-{name}.png', np.clip(rgba, 0, 255).astype(np.uint8))
    # 바탕 판(a)의 같은 자리도 잘라 둔다(번짐 효과는 스프라이트만 흐리게)
    J[name] = dict(x=x0 / scale, y=y0 / scale, w=(x1 - x0) / scale, h=(y1 - y0) / scale)
sprite(hook['DEF_A'], hook['DEF_B'], 'lisbon', 1.5)
sprite(hook['DEF_B'], hook['DEF'], 'kyoto', 1.5)
sprite(flat['BPT_A'], flat['BPT'], 'paris', 2.0)

# ── 엔드: 정면 합성 → 피치 바탕 ──
im = cv2.imread('work/front-BPT-blue.jpg').astype(np.float32)
s2 = sil('front', 2000).astype(np.float32) / 255
sf = cv2.GaussianBlur(s2, (0, 0), 1.5)[..., None]
bgref = np.median(im[40:200, 40:400].reshape(-1, 3), 0)
peach = np.array([0xA6, 0xC7, 0xF1], np.float32)          # BGR #F1C7A6
# 바탕은 순수 피치 + 접지 그림자(실루엣을 아래로 밀어 흐림) — 템플릿의 '떠 있는 막대 그림자'는 버림
cshadow = cv2.GaussianBlur(np.roll(s2, 26, 0), (0, 0), 22) * (1 - cv2.GaussianBlur(s2, (0, 0), 2))
cshadow += cv2.GaussianBlur(np.roll(s2, 70, 0), (0, 0), 60) * .5
rec = peach * (1 - .30 * np.clip(cshadow, 0, 1))[..., None]
out = im * sf + rec * (1 - sf)
# 카메라 섬 가장자리 계단(1000px 템플릿 업샘플)만 살짝 흐림
ism = cv2.resize(cv2.imread('work/isl-front.png', 0), (2000, 2000), interpolation=cv2.INTER_NEAREST).astype(np.float32) / 255
ring = cv2.GaussianBlur(cv2.dilate(ism, np.ones((9, 9))) - cv2.erode(ism, np.ones((9, 9))), (0, 0), 2)[..., None]
out = out * (1 - ring) + cv2.GaussianBlur(out, (0, 0), 1.6) * ring
# LiDAR 점 자리(합성 잔상)는 섬 색으로 덮고 깨끗한 원을 다시 그린다 — 좌표는 front 합성 기준 실측
LID = json.load(open('src/lidar.json')) if __import__('os').path.exists('src/lidar.json') else None
if LID:
    cx_, cy_, r_ = LID['cx'], LID['cy'], LID['r']
    cv2.circle(out, (cx_, cy_), r_ + 6, LID['island'], -1, cv2.LINE_AA)
    cv2.circle(out, (cx_, cy_), r_, (22, 20, 19), -1, cv2.LINE_AA)
    cv2.circle(out, (cx_ - r_ // 4, cy_ - r_ // 4), max(2, r_ // 5), (60, 58, 56), -1, cv2.LINE_AA)
FX0, FX1, FY0, FY1 = 594, 1403, 136, 1821
eh = 900 * 1.5; esc = eh / (FY1 - FY0)
canvas = np.zeros((2880, 1620, 3), np.float32) + peach
sm = cv2.resize(out, None, fx=esc, fy=esc, interpolation=cv2.INTER_AREA)
ex = int(810 - (FX0 + FX1) / 2 * esc); ey = int(478 * 1.5 - FY0 * esc)
h, w = sm.shape[:2]
# 가장자리 페더(사진 바탕이 피치와 살짝 달라도 이음 없이)
fe = np.ones((h, w), np.float32); b = 60
fe[:b] *= np.linspace(0, 1, b)[:, None]; fe[-b:] *= np.linspace(1, 0, b)[:, None]
fe[:, :b] *= np.linspace(0, 1, b)[None]; fe[:, -b:] *= np.linspace(1, 0, b)[None]
fe = fe[..., None]
y0, y1 = max(0, ey), min(2880, ey + h); x0, x1 = max(0, ex), min(1620, ex + w)
reg = canvas[y0:y1, x0:x1]; src = sm[y0 - ey:y1 - ey, x0 - ex:x1 - ex]; f = fe[y0 - ey:y1 - ey, x0 - ex:x1 - ex]
canvas[y0:y1, x0:x1] = src * f + reg * (1 - f)
cv2.imwrite('assets/img/end-case.jpg', np.clip(canvas, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
J['end'] = dict(caseTop=478, caseBottom=1378, caseL=(ex + FX0 * esc) / 1.5, caseR=(ex + FX1 * esc) / 1.5)
J['hook'] = dict(sc=sc, ox=ox, oy=oy)
json.dump(J, open('work/stamps.json', 'w'), indent=1)
print(json.dumps(J))
