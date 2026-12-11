"""「컵홀더에 두는 한국의 향」 사운드 — 전부 numpy 합성(외부 음원 0). python3 src/sound.py [목표 RMS dB]"""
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
# 펄스 100BPM: 0–6.2 (부드러운 킥 + 셰이커), 6.2 이후는 패드만
b=60/100; t=0.0
while t<6.7:
    put(kick(.38,50),t); put(hat(.12),t+b/2,.25); put(hat(.05,.01),t+b/4,-.25)
    t+=b
for ts,f in [(.85,1568.0),(1.4,1318.5)]:
    put(click(.8),ts); put(bell(f,.8,.13),ts+.01,.15)
put(whoosh(.7,.24),2.88,-.05)                    # 푸시스루
put(whoosh(.5,.12),3.45,.1)                      # 이어받기 꼬리
for ts in (4.6,5.7): put(click(.75),ts,(.2 if ts<5 else -.2))
put(whoosh(.3,.1),6.73)                          # 피치 디졸브
put(kick(.6,46),6.82); put(bell(659.3,1.6,.2),6.84); put(bell(987.8,1.4,.1),6.87)
put(whoosh(.4,.12),8.9)
put(bell(1318.5,1.0,.1),9.47,.1)               # CTA 착지
put(tok(.55),10.4)
put(hat(.08,.015),13.8,.3); put(bell(1568.0,.6,.05),12.92)                               # CTA 눌림
for i in range(3): put(hat(.10,.02),11.5+i*.35,-.3+i*.3); put(bell(1760.0,.5,.04),11.52+i*.35)
pad(0.0,3.0,[146.8,220.0,277.2,329.6],.14,.05,.3)      # 0초부터
pad(2.9,6.9,[164.8,207.7,246.9,329.6],.13,.3,.3)
pad(6.75,15.0,[174.6,220.0,261.6,329.6,392.0],.15,.4,1.4)
mix=np.stack([L,R],1)
# 짧은 플레이트 리버브
ir_n=int(.9*SR); ir=rng.standard_normal(ir_n)*np.exp(-np.arange(ir_n)/SR/.25); ir=lp(ir,6000)*.02
from scipy.signal import fftconvolve
for c in range(2): mix[:,c]+=fftconvolve(mix[:,c],ir)[:N]
target=float(sys.argv[1]) if len(sys.argv)>1 else -17.0
rms=np.sqrt(np.mean(mix**2)); mix*=10**(target/20)/max(rms,1e-9)
pk=np.abs(mix).max(); lim=10**(-1.2/20)
if pk>lim: mix=np.tanh(mix/lim*1.0)*lim if pk>lim*1.6 else mix*lim/pk
wavfile.write('assets/audio/cupholder-mix.wav',SR,(mix*32767).astype(np.int16))
print('written rms',target,'peak',20*np.log10(np.abs(mix).max()))
