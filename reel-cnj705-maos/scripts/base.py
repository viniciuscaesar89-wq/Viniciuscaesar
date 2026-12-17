import sys, cv2, numpy as np, subprocess
src, out = sys.argv[1:3]
T0, T1 = 1.45, 49.0
Z = [(1.45,5.40,1.00,1.06),(5.40,12.20,1.12,1.16),(12.20,19.90,1.0,1.0),(19.90,21.75,1.20,1.24),
     (21.75,29.40,1.0,1.0),(29.40,33.70,1.04,1.12),(33.70,37.90,1.0,1.0),(37.90,41.40,1.06,1.09),
     (41.40,44.45,1.16,1.20),(44.45,49.1,1.0,1.0)]
BW = (29.45,33.70)
def zoom(t):
    for a,b,s0,s1 in Z:
        if a<=t<b: u=(t-a)/(b-a); u=u*u*(3-2*u); return s0+(s1-s0)*u
    return 1.0
def sat(t):
    a,b=BW
    if a<=t<b: return max(0.0, 1-min(t-a,b-t)/0.12) if min(t-a,b-t)<0.12 else 0.0
    return 1.0
cap=cv2.VideoCapture(src); fps=30; W_,H_=1080,1920
ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W_}x{H_}","-r","30","-i","-",
  "-vf","eq=contrast=1.07:saturation=1.08:gamma=1.02,colorbalance=rs=.03:gs=.0:bs=-.03:rm=.03:bm=-.02:rh=.02:bh=-.03,unsharp=5:5:0.45,vignette=PI/5",
  "-c:v","libx264","-crf","14","-preset","medium","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
i=0; ax,ay=0.5,0.48
while True:
    ok,fr=cap.read()
    if not ok: break
    t=i/fps; i+=1
    if t<T0-1e-6 or t>=T1: continue
    h,w=fr.shape[:2]; s=zoom(t)*W_/w
    M=np.float32([[s,0,ax*W_-s*ax*w],[0,s,ay*H_-s*ay*h]])
    o=cv2.warpAffine(fr,M,(W_,H_),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT)
    k=sat(t)
    if k<1:
        g=cv2.cvtColor(o,cv2.COLOR_BGR2GRAY); g=cv2.cvtColor(g,cv2.COLOR_GRAY2BGR)
        g=cv2.convertScaleAbs(g,alpha=1.12,beta=-8)
        o=cv2.addWeighted(o,k,g,1-k,0)
    ff.stdin.write(o.tobytes())
ff.stdin.close(); ff.wait(); print(i)
