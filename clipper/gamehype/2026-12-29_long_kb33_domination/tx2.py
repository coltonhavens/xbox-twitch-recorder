import sys,subprocess,numpy as np
from faster_whisper import WhisperModel
M=WhisperModel(sys.argv[2],device='cpu',compute_type='int8')
for r in sys.argv[3:]:
    a,b=map(float,r.split('-'))
    au=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-t",str(b-a),"-i",sys.argv[1],"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
    segs,_=M.transcribe(au,language='en',word_timestamps=True,vad_filter=False,beam_size=5)
    print(r,":"," ".join(f"{w.word.strip().upper()}@{a+w.start:.2f}-{a+w.end:.2f}" for s in segs for w in s.words),flush=True)
