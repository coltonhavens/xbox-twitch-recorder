import json, subprocess, sys
sys.path.insert(0,'/home/claude/xbox-twitch-recorder/clipper/gamehype'); import housemix
CL='/home/claude/xbox-twitch-recorder/clipper'
TL=json.load(open('tlF.json'))
LINES=[(674.63,676.4),(62.32,65.24),(611.78,614.5),(617.37,618.25),(669.91,671.81)]
voice=[];ann=[]
for i,(t,k,a,b) in enumerate(TL):
    nxt=TL[i+1][0] if i+1<len(TL) else None
    if k=="spot": ann.append((t,nxt if nxt else t+2.4))
    elif k in ("rt","hook"):
        for x,y in LINES:
            if x<b and y>a: voice.append((t+max(x,a)-a, t+min(y,b)-a))
housemix.mix("bodyF.mp4","jF16.mp4",voice=voice,announcer=ann,music=CL+"/music/N2_dubstep_140bpm.mp3")
vf=("[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:2,eq=brightness=-0.15[bg];[b]scale=1080:-2:flags=lanczos[fg];[bg][fg]overlay=0:(H-h)/2[v]")
subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-i","jF16.mp4","-filter_complex",vf,"-map","[v]","-map","0:a","-c:v","libx264","-preset","medium","-b:v","4M","-maxrate","5M","-bufsize","10M","-c:a","copy","-movflags","+faststart","jFv.mp4"],check=True)
subprocess.run(["python3",CL+"/gamehype/cta.py","jF16.mp4","jFv.mp4"],check=True)
print("FIN")
