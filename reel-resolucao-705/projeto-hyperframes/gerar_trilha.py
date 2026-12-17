import sys, numpy as np, wave
out = sys.argv[1]; SR = 48000; DUR = 42.0; N = int(SR*DUR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(3)
def put(sig, t, gl=1.0, gr=None):
    i = int(t*SR); gr = gl if gr is None else gr
    j = min(N, i+len(sig)); 
    if i >= N: return
    L[i:j] += sig[:j-i]*gl; R[i:j] += sig[:j-i]*gr
def tt(d): return np.arange(int(d*SR))/SR
def lp(x, fc):
    a = np.exp(-2*np.pi*fc/SR); y = np.zeros_like(x); s = 0.0
    for k in range(len(x)): s = (1-a)*x[k] + a*s; y[k] = s
    return y
def lpv(x, fc):  # vetorizado aproximado por media movel exponencial em blocos
    from scipy.signal import lfilter
    a = np.exp(-2*np.pi*fc/SR); return lfilter([1-a],[1,-a],x)
try:
    import scipy; LP = lpv
except Exception:
    LP = lp
def hp(x, fc): return x - LP(x, fc)
def env(n, a, d): 
    e = np.ones(n); na=int(a*SR); 
    if na: e[:na] = np.linspace(0,1,na)
    e *= np.exp(-np.arange(n)/SR/d) if d else 1
    return e
def kick(): 
    t=tt(.45); f=48+90*np.exp(-t*28); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-t*7)*1.0
def hat():
    t=tt(.06); return hp(rng.normal(0,1,len(t)),7000)*np.exp(-t*70)*0.25
def impact():
    t=tt(2.2); f=30+70*np.exp(-t*6); s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*1.6)
    n=LP(rng.normal(0,1,len(t)),900)*np.exp(-t*5)*0.9
    return (s*1.1+n)
def braam(root=55.0, d=2.4):
    t=tt(d); s=np.zeros(len(t))
    for m,g in [(1,1),(2,.6),(1.498,.5),(3,.25)]:
        f=root*m; s+=g*(2*((t*f)%1)-1)
    s=LP(s,500)*np.minimum(1,t/0.03)*np.exp(-t*1.1); return s*0.5
def riser(d):
    t=tt(d); n=rng.normal(0,1,len(t)); x=np.zeros(len(t)); 
    seg=int(SR*0.05)
    for k in range(0,len(t),seg):
        fc=300+6000*(k/len(t))**2; x[k:k+seg]=hp(n[k:k+seg],fc*0.5) if False else n[k:k+seg]
    x=hp(LP(x,600+7000*0.5),200); sweep=np.sin(2*np.pi*np.cumsum(200+1800*(t/d)**2)/SR)*0.25
    return (x*0.35+sweep)*(t/d)**2.2
def whoosh(d=.45):
    t=tt(d); n=rng.normal(0,1,len(t)); x=hp(LP(n,4000),400)
    return x*np.sin(np.pi*t/d)**2*0.6
def tick(f=2400):
    t=tt(.05); return np.sin(2*np.pi*f*t)*np.exp(-t*90)*0.5
def pad(freqs, d, g=0.06):
    t=tt(d); s=np.zeros(len(t))
    for f in freqs:
        for det in (-0.6,0.6):
            s+=np.sin(2*np.pi*(f+det)*t)+0.3*np.sin(2*np.pi*2*(f+det)*t)
    e=np.minimum(1,t/0.6)*np.minimum(1,(d-t)/0.6); return s*e*g
def pluck(f, d=.6):
    t=tt(d); return (np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t))*np.exp(-t*6)*0.18
def note(n): return 440*2**((n-69)/12)
# ---------- gancho 0-3 ----------
put(pad([note(33),note(45)],3.2,0.08),0)          # drone grave em La
for t in np.arange(0.0,0.95,0.24): put(tick(1800),t,0.6)   # tique tenso
put(impact(),0.95,0.9); put(braam(55),0.95,0.8)
put(impact()*0.6,2.0,0.6); put(kick(),2.0,0.8)
put(riser(0.9),2.1,0.55); put(whoosh(.4),2.65,0.7)
# ---------- corpo 3-26: 120 BPM ----------
put(impact(),3.0,1.0)
prog=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]   # Am F C G
for bar,t0 in enumerate(np.arange(3.0,25.99,2.0)):
    ch=prog[bar%4]; put(pad([note(n) for n in ch]+[note(ch[0]-12)],2.05,0.045),t0)
for t in np.arange(3.0,26.0,0.5): put(kick(),t,0.85)
for t in np.arange(8.25,19.0,0.5): put(hat(),t,0.7,0.9)
for t in np.arange(19.25,25.9,0.25): put(hat(),t,0.5,0.4)
put(whoosh(.35),7.74,0.9,0.5)
for i in range(6):
    put(tick(1500),8.6+i*1.55,0.5); put(tick(2600)+tick(3400)*0.5,8.6+i*1.55+0.9,0.7)
put(riser(1.4),17.6,0.6); put(whoosh(.45),18.55,0.8)
put(impact(),19.0,0.9)
for k in range(3): put(tick(2200),19+1.25+k*0.8+0.45,0.6)
put(impact()*0.7,23.38,0.8)
put(riser(1.0),25.0,0.6); put(whoosh(.35),25.66,0.8,0.6); put(whoosh(.35),26.0,0.6,0.8)
# ---------- virada 26-33 ----------
put(impact(),26.0,0.9); put(pad([note(33),note(40)],3.6,0.09),26.0)
for t in np.arange(26.0,29.5,1.0): put(kick()*0.7,t,0.7)
put(braam(49),27.5,0.9); put(impact()*0.8,27.5,0.8)
for t in (27.55,27.6,27.66,28.4,28.45):
    g=hp(rng.normal(0,1,int(SR*.04)),2000)*0.35; put(g,t,0.8)
put(riser(0.5),29.05,0.5)
put(impact(),29.95,1.0); put(braam(55),29.95,0.7)
for t in np.arange(29.95,32.9,0.25): put(kick()*0.8 if int(round((t-29.95)/0.25))%2==0 else hat(),t,0.8)
put(riser(1.0),31.9,0.6); put(whoosh(.4),32.62,0.8)
# ---------- fechamento 33-42 ----------
put(impact()*0.8,33.0,0.8)
for bar,t0 in enumerate(np.arange(33.0,41.9,2.0)):
    ch=[[57,61,64],[54,57,61],[50,54,57],[52,56,59],[57,61,64]][bar]   # La maior resolvendo
    put(pad([note(n) for n in ch]+[note(ch[0]-12)],2.1,0.05),t0)
    for k,n in enumerate([ch[0]+12,ch[1]+12,ch[2]+12,ch[1]+12]):
        put(pluck(note(n)),t0+k*0.5,0.7 if k%2 else 0.5, 0.5 if k%2 else 0.7)
for t in np.arange(33.0,40.0,1.0): put(kick()*0.6,t,0.6)
put(tick(1200)*1.4,36.2,0.9); put(pluck(note(88),.3)*2,36.3,0.8)
# master
mix=np.stack([L,R],1)
fade=np.ones(N); fs=int(1.5*SR); fade[-fs:]=np.linspace(1,0,fs); mix*=fade[:,None]
mix/=np.max(np.abs(mix))*1.05
w=wave.open(out,"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix*32767).astype(np.int16).tobytes()); w.close(); print("ok")
