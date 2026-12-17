import sys, cv2, numpy as np, subprocess, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
vid, model, out = sys.argv[1:4]
opt=vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=model),running_mode=vision.RunningMode.VIDEO,output_confidence_masks=True)
seg=vision.ImageSegmenter.create_from_options(opt)
cap=cv2.VideoCapture(vid); i=0; prev=None
ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","gray","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-crf","10","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
while True:
    ok,fr=cap.read()
    if not ok: break
    small=cv2.resize(fr,(540,960),interpolation=cv2.INTER_AREA)
    r=seg.segment_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(small,cv2.COLOR_BGR2RGB)),int(i*1000/30)); i+=1
    m=r.confidence_masks[0].numpy_view().astype(np.float32)
    m=cv2.resize(m,(1080,1920),interpolation=cv2.INTER_CUBIC)
    m=np.clip((m-0.35)/0.3,0,1)
    m=cv2.GaussianBlur(m,(0,0),2.2)
    prev=m if prev is None else 0.55*m+0.45*prev
    ff.stdin.write((np.clip(prev,0,1)*255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait(); print(i)
