import sys,json,subprocess,numpy as np
from faster_whisper import WhisperModel
wav,off,out,spans=sys.argv[1],float(sys.argv[2]),sys.argv[3],sys.argv[4]
S=[tuple(map(float,s.split('-'))) for s in spans.split('|') if '-' in s]
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",wav,"-f","f32le","-ac","1","-ar","16000","-"],capture_output=True).stdout,np.float32)
m=WhisperModel("small.en",device="cpu",compute_type="int8")
res=[]
for s0,s1 in S:
    a0=max(0,s0-0.8-off);a1=s1+1.0-off
    seg,_=m.transcribe(a[int(a0*16000):int(a1*16000)],word_timestamps=True,vad_filter=False,beam_size=5,condition_on_previous_text=False)
    ws=[(round(w.start+a0+off,2),round(w.end+a0+off,2),w.word.strip()) for sg in seg for w in sg.words]
    res.append({"span":[s0,s1],"words":ws}); print(s0,s1," ".join(w[2] for w in ws),flush=True)
json.dump(res,open(out,"w"))
