"""「여권 말고, 폰에」(STAMP) 사운드 — 전부 numpy 합성(외부 음원 0). python3 src/sound.py [목표 RMS dB]"""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR=48000; DUR=15.0; N=int(SR*DUR); L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(7); F=1/30
def put(sig,t,pan=0.0,g=1.0):
    i=int((t+F)*SR)
    if i<0: sig=sig[-i:]; i=0
    if i>=N: return
    s=sig[:N-i]*g
    L[i:i+len(s)]+=s*np.sqrt(.5*(1-pan))*1.414; R[i:i+len(s)]+=s*np.sqrt(.5*(1+pan))*1.414
bp=lambda x,lo,hi,o=2: sosfilt(butter(o,[lo,hi],btype='band',fs=SR,output='sos'),x)
lp=lambda x,f,o=2: sosfilt(butter(o,f,btype='low',fs=SR,output='sos'),x)
hp=lambda x,f,o=2: sosfilt(butter(o,f,btype='high',fs=SR,output='sos'),x)
def env(n,a,d):
    t=np.arange(n)/SR; return np.minimum(1,t/max(a,1e-4))*np.exp(-t/d)
def kick(g=1.0,f0=52):
    n=int(.45*SR); t=np.arange(n)/SR; f=f0+90*np.exp(-t/.025)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,.001,.12)*g
def hat(g=1.0,d=.018):
    n=int(.08*SR); return hp(rng.standard_normal(n),7000)*env(n,.0005,d)*g
def scan(d,g=1.0,f0=2400,f1=900):
    # 인쇄 스캔: 필터 노이즈가 위→아래로 내려가는 '스윽' + 미세한 모터 톤
    n=int((d+.08)*SR); t=np.arange(n)/SR
    x=rng.standard_normal(n); out=np.zeros(n); seg=int(.01*SR)
    for i in range(0,n,seg):
        p=min(1,t[i]/d); fc=f0*(f1/f0)**p
        out[i:i+seg]=bp(x[max(0,i-400):i+seg],fc*.6,min(fc*1.8,20000))[-len(out[i:i+seg]):]
    shape=np.sin(np.pi*np.clip(t/(d+.06),0,1))**1.5
    tone=np.sin(2*np.pi*np.cumsum(np.linspace(520,380,n))/SR)*.12
    return (out*.9+tone)*shape*g
def bell(f,d=1.2,g=1.0):
    n=int(d*2.5*SR); t=np.arange(n)/SR
    s=sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t/(d/(1+m*.6))) for m,a in [(1,1),(2.0,.3),(3.01,.1)])
    return s*np.minimum(1,t/.004)*g
def tok(g=1.0):
    n=int(.25*SR); t=np.arange(n)/SR
    body=np.sin(2*np.pi*(820+300*np.exp(-t/.004))*t)*env(n,.0003,.03)
    click=bp(rng.standard_normal(n),1500,6000)*env(n,.0002,.006)
    sub=np.sin(2*np.pi*60*t)*env(n,.002,.09)*.6
    return (body+click*.6+sub)*g
def whoosh(d,g=1.0):
    n=int(d*SR); t=np.arange(n)/SR
    return lp(bp(rng.standard_normal(n),300,4500)*np.sin(np.pi*np.clip(t/d,0,1))**2,5000)*g
def pad(t0,t1,freqs,g=1.0,fi=.6,fo=.6):
    n=int((t1-t0)*SR); t=np.arange(n)/SR; s=np.zeros(n)
    for f in freqs:
        for det in (-.15,.15):
            s+=np.sin(2*np.pi*f*(1+det/100)*t+rng.uniform(0,6))+.2*np.sin(4*np.pi*f*(1+det/100)*t)
    s=lp(s,1600)/len(freqs); e=np.minimum(1,t/fi)*np.minimum(1,(t1-t0-t)/fo)
    put(s*e*g,t0-F)
def click(g=1.0):
    # 뚜껑 '딸깍': 짧은 플라스틱 클릭 두 겹
    n=int(.12*SR); t=np.arange(n)/SR
    a=bp(rng.standard_normal(n),2500,9000)*env(n,.0002,.004)
    b=np.zeros(n); j=int(.018*SR); b[j:]=bp(rng.standard_normal(n-j),1800,7000)*env(n-j,.0002,.006)*.7
    body=np.sin(2*np.pi*1150*t)*env(n,.0003,.012)*.4
    return (a+b+body)*g
def tick(g=1.0,f=2600):
    # 인쇄 교체: 짧은 종이 스침 + 같은 음색 계열의 맑은 틱(벨과 같은 배음)
    n=int(.09*SR); t=np.arange(n)/SR
    paper=bp(rng.standard_normal(n),3000,9000)*env(n,.002,.02)*.5
    tone=np.sin(2*np.pi*f*t)*env(n,.0005,.03)*.5
    return (paper+tone)*g
def key(g=1.0):
    n=int(.06*SR); t=np.arange(n)/SR
    return (bp(rng.standard_normal(n),1800,6000)*env(n,.0003,.008)+np.sin(2*np.pi*900*t)*env(n,.0003,.01)*.3)*g
def stamp(g=1.0,f=118,sub=.7):
    # 고무 도장 '탁': 낮은 몸통 + 종이 찰싹(노이즈) + 잉크패드 떨어지는 짧은 흡착음 — 붐 금지(짧게)
    n=int(.35*SR); t=np.arange(n)/SR
    body=np.sin(2*np.pi*(f+160*np.exp(-t/.006))*t)*env(n,.0006,.045)
    slap=bp(rng.standard_normal(n),700,5200)*env(n,.0003,.012)*.9
    tack=np.zeros(n); j=int(.028*SR); tack[j:]=bp(rng.standard_normal(n-j),2200,7000)*env(n-j,.0004,.01)*.35
    lo=np.sin(2*np.pi*52*t)*env(n,.002,.11)*sub
    return (body+slap+tack+lo)*g
def air(d,g=1.0):
    # 도장이 내려오는 짧은 공기음(그림자 수축과 같은 길이)
    n=int(d*SR); t=np.arange(n)/SR
    return bp(rng.standard_normal(n),900,5000)*(t/d)**2*g
# 펄스 100BPM: 0–10.6 (부드러운 킥 + 셰이커), 이후 패드만
b=60/100; t=0.0
while t<11.4:
    put(kick(.34,50),t); put(hat(.09),t+b/2,.25); put(hat(.035,.01),t+b/4,-.25)
    t+=b
put(air(.16,.10),.04,-.1); put(stamp(.85,118,.6),.2,-.1)          # LISBON
put(air(.14,.10),.52,.1);  put(stamp(.8,132,.5),.66,.12)            # KYOTO (한 음 높게)
put(whoosh(.4,.24),1.3,-.05)                     # 푸시스루
put(whoosh(.3,.12),1.55,.1)                      # 앱 착지
put(click(.45),1.85,.2)                          # 탭 도시1
for ts in (2.05,2.3): put(key(.6),ts,.15)
put(click(.35),2.55,.2)
for ts in (2.7,2.95): put(key(.6),ts,.15)
put(click(.35),3.15,.2)
for ts in (3.3,3.45): put(key(.6),ts,.15)
put(bell(1568.0,.6,.05),3.62,.1)                  # 미리보기 밑줄
put(whoosh(.35,.16),4.42)                         # 펀치인
put(air(.2,.14),4.72); put(stamp(1.15,104,1.0),4.92)   # PARIS — 가장 큰 도장
put(bell(1046.5,1.2,.06),4.95,.1)
put(hat(.07,.02),6.35,.2)                          # 캡션
put(whoosh(.25,.1),7.15); put(bell(1318.5,1.0,.07),7.22,-.1)   # 같은 손 컷
put(hat(.07,.02),7.4,-.2)
for i,t in enumerate((8.4,9.05,9.65,10.25)): put(stamp(.6+.05*i,140-8*i,.45),t,(-.3+.2*i))   # 릴레이 도장
put(hat(.07,.02),8.8,.2)
put(stamp(.6,96,.7),11.4); put(bell(659.3,1.6,.16),11.42); put(bell(987.8,1.4,.08),11.45)   # 엔드 하드컷
put(bell(1318.5,1.0,.08),11.77,.1)               # CTA 착지
put(tok(.5),12.7)
put(hat(.08,.015),13.45,.3); put(hat(.08,.015),14.25,-.3)
pad(0.0,1.6,[146.8,220.0,277.2,329.6],.13,.05,.3)
pad(1.5,4.6,[164.8,207.7,246.9,329.6],.12,.2,.3)
pad(4.5,11.5,[130.8,196.0,261.6,329.6,392.0],.13,.4,.3)
pad(11.35,15.0,[174.6,220.0,261.6,329.6,392.0],.15,.3,1.4)
mix=np.stack([L,R],1)
ir_n=int(.9*SR); ir=rng.standard_normal(ir_n)*np.exp(-np.arange(ir_n)/SR/.25); ir=lp(ir,6000)*.02
from scipy.signal import fftconvolve
for c in range(2): mix[:,c]+=fftconvolve(mix[:,c],ir)[:N]
target=float(sys.argv[1]) if len(sys.argv)>1 else -17.0
rms=np.sqrt(np.mean(mix**2)); mix*=10**(target/20)/max(rms,1e-9)
pk=np.abs(mix).max(); lim=10**(-1.2/20)
if pk>lim: mix=np.tanh(mix/lim*1.0)*lim if pk>lim*1.6 else mix*lim/pk
wavfile.write('assets/audio/stamp-mix.wav',SR,(mix*32767).astype(np.int16))
print('written rms',target,'peak',20*np.log10(np.abs(mix).max()))
