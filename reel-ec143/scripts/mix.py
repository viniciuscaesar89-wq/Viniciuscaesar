import numpy as np, wave, sys
W=sys.argv[1]; SX="/tmp/claude-0/s/041820764073/scratchpad/sfx2"; SR=48000; DUR=94.6; N=int(SR*DUR)
def rd(p):
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
    return a.reshape(-1,w.getnchannels())
out=np.zeros((N,2),np.float32)
v=rd(f"{W}/voice.wav"); out[:min(N,len(v))]+=v[:N]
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
wh=[0.55,7.2,17.9,22.6,33.0,44.15,63.7,74.2,80.4,87.8]
for t in wh: put(S["whoosh"],t,.55)
for t in [1.33,24.3,72.75]: put(S["impact"],t,.5)
put(S["thud"],35.95,.8)
for k in range(13): put(S["tick"],24.3+k*0.07,.6)
for t in [4.24,11.1,13.3,14.7,41.7,42.45,46.6,51.8,57.66,65.4,68.6,74.9,77.8,85.6,93.45]: put(S["click"],t,.6)
put(ding(1760),93.5,.4)
# trilha: pad suave com pulso, sobe no final
t=np.arange(N)/SR
ch=[(110,138.6,164.8),(98,123.5,146.8),(87.3,110,130.8),(98,123.5,146.8)]
pad=np.zeros(N)
for k in range(N//(SR*4)+1):
    a=k*SR*4; b=min(N,a+SR*4); seg=t[a:b]-t[a]
    env=np.minimum(1,seg/0.8)*np.minimum(1,(4-seg)/0.8)
    for f in ch[k%4]: pad[a:b]+=np.sin(2*np.pi*f*t[a:b])*env*0.1+np.sin(2*np.pi*f*2*t[a:b])*env*0.03
pulse=(np.sin(2*np.pi*t*100/60)>0.97).astype(float)
kick=np.zeros(N); kt=tt(.3); kk=np.sin(2*np.pi*np.cumsum(45+70*np.exp(-kt*30))/SR)*np.exp(-kt*9)
for k in np.arange(0,DUR,0.6):
    i=int(k*SR); j=min(N,i+len(kk)); kick[i:j]+=kk[:j-i]
bed=(pad+kick*0.35)
g=np.where(t<87.85,0.22,0.22+np.minimum(1,(t-87.85)/0.8)*0.5)
g=g*np.minimum(1,(DUR-t)/1.2)
g[(t>17.93)&(t<22.6)]*=0.6
out+=st(bed*g)
out+=sfx*SFXG
out=np.clip(out,-1,1)
w=wave.open(f"{W}/mix_raw.wav","w"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
