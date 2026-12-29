import sherpa_onnx,wave,numpy as np,json,glob
d=glob.glob('ctc/sherpa*/')[0]
w=wave.open('a16.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
r=sherpa_onnx.OfflineRecognizer.from_omnilingual_asr_ctc(model=glob.glob(d+'*.onnx')[0],tokens=d+'tokens.txt',num_threads=4)
out=[]
for x,y in [(1.1,12.17),(12.17,21.3),(21.3,31.0),(30.9,38.2),(38.2,51.05),(51.05,59.3),(59.3,69.4),(69.4,76.5),(76.5,85),(87.7,94.7),(94.7,102.9)]:
    s=r.create_stream();s.accept_waveform(16000,a[int(x*16000):int(y*16000)]);r.decode_stream(s)
    print(x,s.result.text,flush=True)
    out+=[(t,round(x+u,3)) for t,u in zip(s.result.tokens,s.result.timestamps)]
json.dump(out,open('ctc.json','w'),ensure_ascii=False);print(out[:30])
