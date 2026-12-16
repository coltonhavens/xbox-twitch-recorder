import sys,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel(sys.argv[1],compute_type="int8",cpu_threads=2)
for a in sys.argv[2:]:
    f,s,d=(a.split(":")+["0","999"])[:3] if ":" in a else (a,"0","999")
    r=subprocess.run(["ffmpeg","-v","error","-i",f,"-ss",s,"-t",d,"-vn","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout
    x=np.frombuffer(r,np.float32)
    print("##",a)
    for g in m.transcribe(x,language="en",word_timestamps=True,vad_filter=True,condition_on_previous_text=False)[0]:
        print(" ".join(f"{w.word.strip()}@{float(s)+w.start:.2f}-{float(s)+w.end:.2f}" for w in g.words),flush=True)
