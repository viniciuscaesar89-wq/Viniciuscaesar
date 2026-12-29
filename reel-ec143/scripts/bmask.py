import cv2, numpy as np, subprocess, sys
src, out = sys.argv[1:3]
WIN=[(0.0,2.64),(22.62,26.42),(41.62,44.19),(71.14,74.22)]
y=np.arange(1920,dtype=np.float32)
band=np.clip((y-250)/30,0,1)*np.clip((1010-y)/30,0,1)
band=band[:,None]
c=cv2.VideoCapture(src); i=0
ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","gray","-s","1080x1920","-r","30","-i","-","-vf","tpad=stop_mode=add:stop_duration=8:color=black","-c:v","libx264","-crf","8","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
while True:
    ok,f=c.read()
    if not ok: break
    t=i/30; i+=1
    k=0.0
    for a,b in WIN:
        if a<=t<=b: k=min(1,(t-a)/0.08+0.001,(b-t)/0.08+0.001)
    m=f[:,:,0].astype(np.float32)/255*band*k
    ff.stdin.write((m*255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait(); print(i)
