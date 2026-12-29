import sys,subprocess,numpy as np,json,re
from faster_whisper import WhisperModel
src,vt,out=sys.argv[1],sys.argv[2],sys.argv[3]; mn=float(sys.argv[4]) if len(sys.argv)>4 else 0; mx=float(sys.argv[5]) if len(sys.argv)>5 else 1e9
sp=[tuple(map(float,x.strip().split('-'))) for x in open(vt).read().split('|') if '-' in x]
sp=[(max(0,a-0.6),b+0.8) for a,b in sp if b>=mn and a<=mx]
m=[]
for a,b in sp:
    if m and a<=m[-1][1]+0.5: m[-1][1]=max(m[-1][1],b)
    else: m.append([a,b])
M=WhisperModel('small.en',device='cpu',compute_type='int8'); res=[]
for a,b in m:
    pcm=subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-t",str(b-a),"-i",src,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout
    au=np.frombuffer(pcm,np.float32)
    segs,_=M.transcribe(au,language='en',word_timestamps=True,vad_filter=False,beam_size=5)
    W=[[round(a+w.start,2),round(a+w.end,2),w.word.strip()] for s in segs for w in s.words]
    if W: res.append({"span":[round(a,2),round(b,2)],"words":W}); print(f"{a:.1f}-{b:.1f}:", " ".join(w[2] for w in W),flush=True)
json.dump(res,open(out,"w"))
