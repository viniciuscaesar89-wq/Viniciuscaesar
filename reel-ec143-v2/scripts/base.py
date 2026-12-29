import sys,cv2,numpy as np,subprocess,json,mediapipe as mp
from multiprocessing import Pool
from mediapipe.tasks.python import vision,BaseOptions
SRC,MODEL=sys.argv[1:3]
F=json.load(open('cortes.json'));W,H=1080,1920;AX,AY=.5,.48
Z=[];PUSH=[]   # enquadramentos e transicoes agora ficam no HyperFrames
def zm(t):
    for a,b,p,q in Z:
        if a<=t<b: return p+(q-p)*(t-a)/(b-a)
    return 1.
def ramp(t,a,b,f=.2): return float(np.clip(min((t-a)/f,(b-t)/f),0,1))
def run(k):
    f0,f1=F[k];cv2.setNumThreads(1)
    seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=MODEL),running_mode=vision.RunningMode.VIDEO,output_confidence_masks=True))
    dec=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-ss',f'{max(0,f0/30-.001):.4f}','-i',SRC,'-frames:v',str(f1-f0),'-vf','scale=720:1280','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    enc=lambda n,pf,crf:subprocess.Popen(['ffmpeg','-v','error','-y','-threads','1','-f','rawvideo','-pix_fmt',pf,'-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf',crf,'-preset','veryfast','-pix_fmt','yuv420p',n],stdin=subprocess.PIPE)
    ev,em=enc(f'seg/v{k:02d}.mp4','bgr24','13'),enc(f'seg/m{k:02d}.mp4','gray','10')
    yy=np.linspace(0,1,H,dtype=np.float32)[:,None];xx=np.linspace(-1,1,W,dtype=np.float32)[None]
    vig=1-.08*np.clip(xx**2*.6+(yy*2-1)**2*.6,0,1)
    push=any(abs(p-f0/30)<.45 for p in PUSH);prev=None;top=None;n=0
    while True:
        b=dec.stdout.read(720*1280*3)
        if len(b)<720*1280*3: break
        t=(f0+n)/30;fr=np.frombuffer(b,np.uint8).reshape(1280,720,3)
        sm=cv2.resize(fr,(540,960),interpolation=cv2.INTER_AREA)
        m=seg.segment_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(sm,cv2.COLOR_BGR2RGB)),int(n*1000/30)).confidence_masks[0].numpy_view().astype(np.float32)
        m=m.reshape(m.shape[0],m.shape[1]);m=np.clip((cv2.resize(m,(720,1280))-.35)/.3,0,1);m=cv2.GaussianBlur(m,(0,0),1.5)
        prev=m if prev is None else .6*m+.4*prev
        def warp(im,s):
            s=s*1.5;return cv2.warpAffine(im,np.float32([[s,0,AX*W-s*AX*720],[0,s,AY*H-s*AY*1280]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
        z=zm(t);u=n/8
        if push and u<1:
            ex=.22*(1-u)**3;o=np.mean([warp(fr,z*(1+ex*g)).astype(np.float32) for g in (.4,.7,1,1.3,1.6)],0);M=warp(prev,z*(1+ex))
        else: o=warp(fr,z).astype(np.float32);M=warp(prev,z)
        M=np.clip(M,0,1);o/=255
        # fundo mais escuro e quente; pessoa preservada
        wide=cv2.GaussianBlur(cv2.erode(M,np.ones((9,9),np.uint8)),(0,0),2.2)
        # cabelo: transição larga e estável, por dentro do contorno, sem serrilhado
        q=cv2.resize(M,(270,480),interpolation=cv2.INTER_AREA);rw=(q>.4).sum(1)>8;tp=float(np.argmax(rw))*4 if rw.any() else 640.
        top=tp if top is None or n<2 else .8*top+.2*tp
        q=cv2.GaussianBlur(cv2.erode(q,np.ones((9,9),np.uint8)),(0,0),4.5);q=cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC)
        k_=np.clip((np.arange(H,dtype=np.float32)-(top+70))/90,0,1)[:,None];wide=q*(1-k_)+wide*k_
        bg=o*np.float32([.80,.83,.86])
        pe=np.clip(o,0,1)**.86
        o=(bg*(1-wide[...,None])+pe*wide[...,None])*vig[...,None]
        bw=cd=0
        if bw or cd:
            g=o@np.float32([.114,.587,.299]);g=g[...,None]
            if bw:o=o*(1-bw)+np.repeat(g*1.06,3,2)*bw
            if cd:o=o*(1-.8*cd)+g*np.float32([1.12,1.02,.92])*.8*cd
        o=(np.clip(o,0,1)*255).astype(np.uint8);o=cv2.addWeighted(o,1.35,cv2.GaussianBlur(o,(0,0),1.6),-.35,0)
        ev.stdin.write(o.tobytes());em.stdin.write((M*255).astype(np.uint8).tobytes());n+=1
    for e in(ev,em): e.stdin.close();e.wait()
    return k,n,f1-f0
if __name__=='__main__':
    ks=[int(x) for x in sys.argv[3:]] or sorted(range(len(F)),key=lambda k:F[k][0]-F[k][1])
    with Pool(4) as p:
        for r in p.imap_unordered(run,ks,1): print(r,flush=True)
