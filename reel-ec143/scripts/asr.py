import sherpa_onnx,wave,numpy as np,json,sys,glob
M=sys.argv[1]
w=wave.open('a16.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
c=sherpa_onnx.VadModelConfig();c.silero_vad.model=M+'/silero_vad.onnx';c.silero_vad.threshold=.4;c.silero_vad.min_silence_duration=.12;c.silero_vad.min_speech_duration=.15;c.silero_vad.max_speech_duration=12;c.sample_rate=16000
v=sherpa_onnx.VoiceActivityDetector(c,buffer_size_in_seconds=200)
for i in range(0,len(a)-512,512): v.accept_waveform(a[i:i+512])
v.flush();segs=[]
while not v.empty(): s=v.front;segs.append((s.start/16000,(s.start+len(s.samples))/16000));v.pop()
json.dump(segs,open('vad.json','w'))
# agrupar para dar contexto
g=[];
for s in segs:
    if g and s[1]-g[-1][0]<14: g[-1][1]=s[1]
    else: g.append(list(s))
d=f'{M}/sherpa-onnx-whisper-medium/';f=lambda p:sorted(glob.glob(d+p))[0]
r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f('*encoder*int8*'),decoder=f('*decoder*int8*'),tokens=f('*tokens*'),language='pt',num_threads=4)
for s in g:
    st=r.create_stream();st.accept_waveform(16000,a[int(max(0,s[0]-.1)*16000):int((s[1]+.15)*16000)]);r.decode_stream(st);print(f'{s[0]:.2f}-{s[1]:.2f}',st.result.text,flush=True)
print([(round(x,2),round(y,2)) for x,y in segs])
