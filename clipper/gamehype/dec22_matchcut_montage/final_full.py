import json, subprocess, sys, re
sys.path.insert(0,'/home/claude/xbox-twitch-recorder/clipper/gamehype'); import housemix
CL='/home/claude/xbox-twitch-recorder/clipper'; FONT=CL+'/fonts/Inter-ExtraBold.otf'
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
dur=lambda f: float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
O=json.load(open('open_tl.json')); OD=O['starts'][-1]
rows=[l.split() for l in open('jf.log') if re.match(r"x\d{3}\.mp4 ",l)]
body=[r for r in rows if r[1] not in ("hook","intro") and float(r[4])>=0.1]
files=O['files']+[r[0] for r in body]
ins=[x for f in files for x in ("-i",f)]; n=len(files)
fc="".join(f"[{i}:v]fps=30,scale=1920:1080,setsar=1,format=yuv420p[v{i}];[{i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}];" for i in range(n))+"".join(f"[v{i}][a{i}]" for i in range(n))+f"concat=n={n}:v=1:a=1[v][a]"
run([*ins,"-filter_complex",fc,"-map","[v]","-map","[a]","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-ar","48000","bodyFinal.mp4"])
o6=O['starts'][O['files'].index('o6c.mp4')]; o7=O['starts'][O['files'].index('o7.mp4')]
voice=[(0.73,2.5),(o6+0.38,o6+3.1)]; ann=[(o7+0.2,o7+6.2)]
LINES=[(62.32,65.24),(611.78,614.5),(617.37,618.25),(669.91,671.81)]
t=OD
for f,k,a,b,d in body:
    a,b,d=float(a),float(b),float(d)
    if k=="spot": ann.append((t,t+d))
    elif k=="rt":
        for x,y in LINES:
            if x<b and y>a: voice.append((t+max(x,a)-a,t+min(y,b)-a))
    t+=d
housemix.mix("bodyFinal.mp4","final16.mp4",voice=voice,announcer=ann,music=CL+"/music/N2_dubstep_140bpm.mp3")
def dt(f,t0,y,size,color):
    return f"drawtext=fontfile={FONT}:textfile={f}:x=(w-tw)/2:y={y}:fontsize={size}:fontcolor={color}:borderw=14:bordercolor=black:shadowx=8:shadowy=8:shadowcolor=black@0.6:enable='between(t,{t0},3.1)'"
big=",".join([dt("t1.txt",0.73,600,170,"white"),dt("t2.txt",1.51,800,172,"0xFFCD00"),dt("t3.txt",2.15,1010,260,"0x39FF14")])
vf=("[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:2,eq=brightness=-0.15[bg];[b]scale=1080:-2:flags=lanczos[fg];"
    f"[bg][fg]overlay=0:(H-h)/2,drawbox=x=0:y=0:w=iw:h=ih:color=black@0.45:t=fill:enable='between(t,0.7,3.1)',{big}[v]")
run(["-i","final16.mp4","-filter_complex",vf,"-map","[v]","-map","0:a","-c:v","libx264","-preset","medium","-b:v","3.5M","-maxrate","4.5M","-bufsize","9M","-c:a","copy","-movflags","+faststart","finalV.mp4"])
subprocess.run(["python3",CL+"/gamehype/cta.py","final16.mp4","finalV.mp4"],check=True)
print("FIN",dur("finalV_cta.mp4"))
