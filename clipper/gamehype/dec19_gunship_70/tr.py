import sys,json,subprocess,numpy as np
from faster_whisper import WhisperModel
a,b,model,out=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3],sys.argv[4]
raw=subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",str(a),"-t",str(b-a),"-i","a.wav","-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
x=np.frombuffer(raw,np.int16).astype(np.float32)/32768
m=WhisperModel(model,device="cpu",compute_type="int8",cpu_threads=2)
segs,_=m.transcribe(x,vad_filter=True,word_timestamps=True,language="en")
R=[]
for s in segs:
    R.append({"s":round(a+s.start,2),"e":round(a+s.end,2),"t":s.text.strip(),"w":[[w.word.strip(),round(a+w.start,2),round(a+w.end,2)] for w in s.words]})
    print(R[-1]["s"],R[-1]["t"],flush=True)
json.dump(R,open(out,"w"))
