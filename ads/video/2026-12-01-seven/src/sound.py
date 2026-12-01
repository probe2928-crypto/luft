"""「일곱 개의 한국」 사운드 — 전부 numpy 합성(외부 음원 0). python3 src/sound.py [목표 RMS dB]"""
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
# 비트 120BPM: 0–9.4 (2.45–4.4 낙관 구간은 킥 빼고 셰이커만)
b=60/120; t=0.0
while t<9.35:
    if not (2.45<=t<4.4): put(kick(.55),t)
    put(hat(.16),t+b/2,.25); put(hat(.07,.01),t+b/4,-.25); put(hat(.07,.01),t+3*b/4,-.25)
    t+=b
for ts,d in [(.40,.18),(.85,.18),(1.25,.18),(1.60,.18),(1.90,.18),(2.15,.18),(4.42,.22),(5.72,.22)]:
    put(scan(d,.5),ts,rng.uniform(-.2,.2))
put(bell(1318.5,.9,.18),2.33,.1)               # MOON 착지 '팅'
put(whoosh(.8,.22),2.45,-.1)                     # 낙관 푸시
put(tok(.95),3.3)                                # 도장
put(whoosh(.35,.2),4.06,.1)                      # 풀백
for i in range(7): put(scan(.2,.22,3600,1400),6.9+i*.055,-.5+i*.16)   # 그리드 타일 인쇄
put(scan(.25,.55,3200,700),9.4)                  # 엔드 와이프
put(kick(.7,46),9.62); put(bell(659.3,1.6,.22),9.64); put(bell(987.8,1.4,.12),9.67)
for ts in (10.55,11.35): put(scan(.22,.3),ts)
put(tok(.7),12.2)                                # 엔드 낙관
pad(2.1,6.95,[196.0,246.9,293.7,370.0],.13,.8,.4)
pad(6.85,9.5,[220.0,277.2,329.6,415.3],.13,.3,.3)
pad(9.4,15.0,[174.6,220.0,261.6,329.6,392.0],.15,.5,1.4)
mix=np.stack([L,R],1)
# 짧은 플레이트 리버브
ir_n=int(.9*SR); ir=rng.standard_normal(ir_n)*np.exp(-np.arange(ir_n)/SR/.25); ir=lp(ir,6000)*.02
from scipy.signal import fftconvolve
for c in range(2): mix[:,c]+=fftconvolve(mix[:,c],ir)[:N]
target=float(sys.argv[1]) if len(sys.argv)>1 else -17.0
rms=np.sqrt(np.mean(mix**2)); mix*=10**(target/20)/max(rms,1e-9)
pk=np.abs(mix).max(); lim=10**(-1.2/20)
if pk>lim: mix=np.tanh(mix/lim*1.0)*lim if pk>lim*1.6 else mix*lim/pk
wavfile.write('assets/audio/seven-mix.wav',SR,(mix*32767).astype(np.int16))
print('written rms',target,'peak',20*np.log10(np.abs(mix).max()))
