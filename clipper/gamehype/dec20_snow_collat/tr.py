import sys,json,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel(sys.argv[1],device="cpu",compute_type="int8")
out=[]
for rng in sys.argv[3:]:
    a,b=map(float,rng.split("-"))
    pcm=subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-t",str(b-a),"-i","/home/claude/w/a.wav","-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
    x=np.frombuffer(pcm,np.int16).astype(np.float32)/32768
    segs,_=m.transcribe(x,language="en",vad_filter=True,word_timestamps=True)
    for s in segs:
        out.append({"s":round(a+s.start,2),"e":round(a+s.end,2),"t":s.text,"w":[[round(a+w.start,2),round(a+w.end,2),w.word] for w in s.words]})
        print(out[-1]["s"],out[-1]["e"],s.text,flush=True)
json.dump(out,open(sys.argv[2],"w"))
