import numpy as np, wave, sys
W=sys.argv[1]; SX="/tmp/claude-0/s/041820764073/scratchpad/sfx2"; SR=48000; DUR=98.0; N=int(SR*DUR)
def rd(p):
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
    return a.reshape(-1,w.getnchannels())
out=np.zeros((N,2),np.float32)
v=rd(f"{W}/voice.wav"); out[:min(N,len(v))]+=v[:N]*0.794  # -2 dB, ganho linear: timbre igual ao da gravacao
SFXG=0.10  # efeitos sonoros quase imperceptiveis
sfx=np.zeros((N,2),np.float32)
def put(sig,t,g):
    i=int(t*SR); j=min(N,i+len(sig))
    if i<N: sfx[i:j]+=sig[:j-i]*g
S={k:rd(f"{SX}/{k}.wav") for k in ["click","impact","thud","tick","whoosh"]}
tt=lambda d: np.arange(int(d*SR))/SR
def st(x): return np.stack([x,x],1).astype(np.float32)
def ding(f=1318):
    t=tt(1.2); return st((np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.01*t)+.25*np.sin(2*np.pi*f*3.02*t))*np.exp(-t*4.5)*.35)
def beep(f=1800,d=.06):
    t=tt(d); return st(np.sin(2*np.pi*f*t)*np.minimum(1,(d-t)/.01)*.25)
wh=[2.5,5.8,7.15,13.65,15.3,17.8,24.8,26.05,27.6,32.95,37.55,44.05,46.0,51.45,57.35,63.6,71.0,74.1,76.9,79.75,80.35]
for t in wh: put(S["whoosh"],t,.5)
for t in [1.4,25.1,72.75]: put(S["impact"],t,.5)
for t in [12.95,35.7,36.15]: put(S["thud"],t,.8)
for k in range(1,20): put(S["tick"],k*.09,.4)
for k in range(12): put(S["tick"],42.0+k*.16,.4)
for t in [4.6,10.7,12.0,20.4,21.95,28.4,45.0,45.22,45.44,47.4,52.3,53.85,61.3,63.85,65.4,69.0,70.4,72.62,75.0,85.15,87.2,95.85]: put(S["click"],t,.6)
put(ding(1760),95.9,.3)
# trilha original, somente no fechamento: piano suave e cordas, bem baixa
T0=87.6; mus=np.zeros((N+SR*6,2)); rng=np.random.default_rng(3)
hz=lambda m:440*2**((m-69)/12)
def nota(m,t0,g,pan=0.,d=4.5):
    t=tt(d);f=hz(m);x=sum(np.sin(2*np.pi*f*k*(1+.0004*k*k)*t)*np.exp(-t*(.75+.55*k))/k**1.7 for k in range(1,7))
    x*=np.minimum(1,t/.012)*np.minimum(1,(d-t)/.5)*g;i=int((T0+t0)*SR)
    mus[i:i+len(x),0]+=x*(1-pan*.5);mus[i:i+len(x),1]+=x*(1+pan*.5)
def corda(ms,t0,d,g):
    t=tt(d);e=np.sin(np.pi*np.clip(t/d,0,1))**.8;i=int((T0+t0)*SR)
    for m in ms:
        for c,dt in ((0,-.0016),(1,.0016)):
            f=hz(m)*(1+dt);x=sum(np.sin(2*np.pi*f*k*t+k)/k**2.2 for k in range(1,5));mus[i:i+len(x),c]+=x*e*g
# Re maior: D, Bm, G, A, D
for k,(bx,ac) in enumerate([(50,(62,66,69)),(47,(62,66,71)),(43,(62,67,71)),(45,(61,64,69)),(50,(62,66,69))]):
    t0=.3+k*2.1;corda((bx,)+ac,t0-.3,3.4,.045);nota(bx,t0,.22)
    if k<4:
        for j,m in enumerate((ac[0],ac[1],ac[2],ac[1]+12)): nota(m+12 if j<3 else m,t0+j*.525,.13,(-1)**j*.5)
    else:
        for j,m in enumerate(ac): nota(m+12,t0+j*.09,.12,(j-1)*.5)
# ambiencia curta
ir=rng.standard_normal((int(1.8*SR),2))*np.exp(-np.arange(int(1.8*SR))/SR*3.4)[:,None]
n2=len(mus)+len(ir);wet=np.fft.irfft(np.fft.rfft(mus,n2,0)*np.fft.rfft(ir,n2,0),n2,0)[:len(mus)]
wet*=np.abs(mus).max()/np.abs(wet).max();mus=(mus*.7+wet*.35)[:N]
t=np.arange(N)/SR;mus*=(np.clip((t-T0)/1.2,0,1)*np.clip((DUR-t)/1.6,0,1))[:,None]
i0=int(89*SR);mus*=10**(-30/20)/np.sqrt((mus[i0:]**2).mean())  # cerca de 17 dB abaixo da voz
out+=mus.astype(np.float32)
out+=sfx*SFXG
out=np.clip(out,-1,1)
w=wave.open(f"{W}/mix.wav","w"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
