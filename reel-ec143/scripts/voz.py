import wave,json,numpy as np
w=wave.open('full.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)
o=[]
for x,y in json.load(open('cortes.json')):
    s=a[x*1600:y*1600].copy();n=480;r=np.linspace(0,1,n);s[:n]*=r;s[-n:]*=r[::-1];o.append(s)
o=np.concatenate(o);w=wave.open('v0.wav','w');w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000);w.writeframes(o.astype(np.int16).tobytes());w.close()
