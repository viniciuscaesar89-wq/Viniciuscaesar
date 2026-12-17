import sys, json, cv2, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
vid, model, out = sys.argv[1:4]
opt = vision.HandLandmarkerOptions(base_options=BaseOptions(model_asset_path=model), running_mode=vision.RunningMode.VIDEO, num_hands=2, min_hand_detection_confidence=0.4, min_tracking_confidence=0.4)
lm = vision.HandLandmarker.create_from_options(opt)
cap = cv2.VideoCapture(vid); fps = cap.get(cv2.CAP_PROP_FPS); i=0; res=[]
while True:
    ok, fr = cap.read()
    if not ok: break
    img = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
    r = lm.detect_for_video(img, int(i*1000/fps))
    hs=[]
    for k, h in enumerate(r.hand_landmarks):
        side = r.handedness[k][0].category_name
        pts=[(round(p.x,4),round(p.y,4)) for p in h]
        hs.append({"side":side,"pts":pts})
    res.append(hs); i+=1
json.dump({"fps":fps,"w":fr.shape[1] if False else int(cap.get(3)),"h":int(cap.get(4)),"frames":res}, open(out,"w"))
print(i, sum(1 for x in res if x))
