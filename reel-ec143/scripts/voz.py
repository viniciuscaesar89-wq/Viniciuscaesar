# voz original da camera (estereo, sem filtros): apenas cortes com emenda de 10 ms
import wave,json,numpy as np
w=wave.open('raw48.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32).reshape(-1,2)
o=[]
for x,y in json.load(open('cortes.json')):
    s=a[x*1600:y*1600].copy();n=480;r=np.linspace(0,1,n)[:,None];s[:n]*=r;s[-n:]*=r[::-1];o.append(s)
n=24000;o[-1][-n:]*=np.linspace(1,0,n)[:,None]**2
o=np.concatenate(o);w=wave.open('voice.wav','w');w.setnchannels(2);w.setsampwidth(2);w.setframerate(48000);w.writeframes(o.astype(np.int16).tobytes());w.close();print(len(o)/48000)
