import re, subprocess, sys
sys.path.insert(0,'/home/claude/xbox-twitch-recorder/clipper/gamehype'); import housemix
CL='/home/claude/xbox-twitch-recorder/clipper'
rows=[l.split() for l in open('s7.log') if re.match(r"x\d{3}\.mp4 ",l)]
LINES=[(674.63,676.4),(611.78,614.5),(669.91,671.81)]
tl=0; voice=[]; ann=[]
for f,k,a,b,d in rows:
    a,b,d=float(a),float(b),float(d)
    if d<0.1: continue
    if k=="spot": ann.append((tl,tl+d))
    elif k in("rt","hook"):
        for x,y in LINES:
            if x<b and y>a: voice.append((tl+max(x,a)-a, tl+min(y,b)-a))
    tl+=d
print(voice,ann)
housemix.mix("body7.mp4","s7_16.mp4",voice=voice,announcer=ann,music=CL+"/music/N2_dubstep_140bpm.mp3")
vf=("[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:2,eq=brightness=-0.15[bg];[b]scale=1080:-2:flags=lanczos[fg];[bg][fg]overlay=0:(H-h)/2[v]")
subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-i","s7_16.mp4","-filter_complex",vf,"-map","[v]","-map","0:a","-c:v","libx264","-preset","medium","-b:v","6M","-c:a","copy","-movflags","+faststart","test_run_v3_flow_mixfix.mp4"],check=True)
# loudness check: voice windows vs the 2 s around them, and music-only level
import numpy as np
raw=subprocess.run(["ffmpeg","-v","error","-i","s7_16.mp4","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout
x=np.frombuffer(raw,np.float32); db=lambda s,e: 20*np.log10(np.sqrt((x[int(s*16000):int(e*16000)]**2).mean())+1e-9)
for a,b in voice: print("voice %.1f-%.1f: %.1f dB, before: %.1f dB"%(a,b,db(a,b),db(max(0,a-2),a)))
print("first 2 s: %.1f dB, whole: %.1f dB"%(db(0,2),db(0,len(x)/16000)))
