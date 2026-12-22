# new opening: MASSIVE "THAT'S MY BEST GAME YET" -> 3 triples back to back -> gunship triple -> "Somehow I got this..." -> SHIPMENT / DOMINATION intro
import json, subprocess, sys
sys.path.insert(0,'/home/claude/xbox-twitch-recorder/clipper/gamehype'); import housemix
G='/home/claude/w/g2v/G.mp4'; A='/home/claude/w/ann'; CL='/home/claude/xbox-twitch-recorder/clipper'; FONT=CL+'/fonts/Inter-ExtraBold.otf'
ENC=["-c:v","libx264","-preset","veryfast","-crf","17","-pix_fmt","yuv420p","-r","30","-c:a","aac","-ar","48000","-ac","2"]
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
dur=lambda f: float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
def piece(a,b,out,slow=None):
    parts=[(a,slow[0],1),(slow[0],slow[1],0.5),(slow[1],b,1)] if slow else [(a,b,1)]
    fs=[]
    for j,(x,y,sp) in enumerate(parts):
        f=f"{out}_{j}.mp4"
        if sp==1: fc="[0:v]setpts=PTS-STARTPTS,fps=30,scale=1920:1080[v];[0:a]asetpts=PTS-STARTPTS[a]"
        else: fc="[0:v]setpts=2*(PTS-STARTPTS),minterpolate=fps=30:mi_mode=blend,scale=1920:1080,eq=saturation=1.25:contrast=1.08[v];[0:a]asetpts=PTS-STARTPTS,atempo=0.5,lowpass=f=3500,volume=1.3[a]"
        run(["-ss",f"{x:.3f}","-t",f"{y-x:.3f}","-i",G,"-filter_complex",fc,"-map","[v]","-map","[a]","-frames:v",str(round((y-x)/sp*30)),*ENC,f]); fs.append(f)
    return fs
def W(s):
    o=[]
    for tok in s.split(): w,t=tok.rsplit('@',1); a,b=map(float,t.split('-')); o.append((a,b,w))
    return o
seq=[]
seq+=piece(673.9,677.0,"o1")                                  # hook line (big text added on the vertical)
seq+=piece(58.6,61.9,"o2",(60.55,61.2))                       # triple 1
seq+=piece(209.3,214.9,"o3",(213.45,214.1))                   # quickscope / kingslayer run
seq+=piece(357.6,364.2,"o4")                                  # triple 3
seq+=piece(639.0,643.4,"o5",(642.0,642.75))                   # gunship triple
# his line over the plane, 3D captions
f=piece(611.4,614.9,"o6")[0]
L=W("SOMEHOW@611.78-612.08 I@612.08-612.34 GOT@612.34-612.48 THIS.@612.48-612.7 THIS@612.86-612.9 IS@612.9-612.95 THE@612.95-612.98 FIRST@612.98-613.14 TIME@613.14-613.3 I'VE@613.3-613.44 EVER@613.44-613.58 GOT@613.58-613.76 THIS.@613.76-613.98 LET'S@614.08-614.2 GO!@614.2-614.5")
ch=[]
for q in range(0,len(L),3):
    g=L[q:q+3]; nx=L[q+3][0] if q+3<len(L) else g[-1][1]+0.4
    ch.append({"t0":g[0][0]-611.45,"t1":min(nx-611.4,3.45),"role":"me","words":[[s-611.4,e-611.4,w] for s,e,w in g]})
json.dump(ch,open("o6.json","w")); subprocess.run(["python3",CL+"/depthcap.py",f,"o6v.mp4","o6.json"],check=True,capture_output=True)
run(["-i","o6v.mp4","-i",f,"-map","0:v","-map","1:a",*ENC,"-shortest","o6c.mp4"]); seq.append("o6c.mp4")
# intro: SHIPMENT / DOMINATION loading screen + announcer
run(["-ss","9.8","-t","6.2","-i",G,"-i",f"{A}/v2_DOMINATION.wav","-i",f"{A}/v2_SEVENTY.wav","-filter_complex",
     "[0:v]fps=30,scale=1920:1080[v];[0:a]volume=0.6[g];[1:a]adelay=200|200[d];[2:a]adelay=2900|2900[s];[g][d][s]amix=inputs=3:normalize=0:duration=first[a]",
     "-map","[v]","-map","[a]","-t","6.2",*ENC,"o7.mp4"]); seq.append("o7.mp4")
ins=[x for s in seq for x in ("-i",s)]; n=len(seq)
fc="".join(f"[{i}:v]fps=30,scale=1920:1080,setsar=1,format=yuv420p[v{i}];[{i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}];" for i in range(n))+"".join(f"[v{i}][a{i}]" for i in range(n))+f"concat=n={n}:v=1:a=1[v][a]"
run([*ins,"-filter_complex",fc,"-map","[v]","-map","[a]",*ENC,"open16.mp4"])
ts=[0]; 
for s in seq: ts.append(ts[-1]+dur(s))
json.dump({"files":seq,"starts":ts},open("open_tl.json","w"))
o6=ts[seq.index("o6c.mp4")]; o7=ts[seq.index("o7.mp4")]
voice=[(0.73,2.5),(o6+0.38,o6+3.1)]; ann=[(o7+0.2,o7+6.2)]
housemix.mix("open16.mp4","open16m.mp4",voice=voice,announcer=ann,music=CL+"/music/N2_dubstep_140bpm.mp3")
# vertical + MASSIVE hook words in the middle of the phone screen
words=[("THAT'S",0.73,1.37),("MY",1.37,1.51),("BEST",1.51,1.81),("GAME",1.81,2.15),("YET!",2.15,3.1)]
def dt(text,t0,y,size,color):
    return f"drawtext=fontfile={FONT}:text='{text}':x=(w-tw)/2:y={y}:fontsize={size}:fontcolor={color}:borderw=14:bordercolor=black:shadowx=8:shadowy=8:shadowcolor=black@0.6:enable='between(t,{t0},3.1)'"
big=",".join([dt("THAT\\'S MY",0.73,560,190,"white"),dt("BEST GAME",1.51,780,230,"0xFFCD00"),dt("YET!",2.15,1040,260,"0x39FF14")])
vf=("[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:2,eq=brightness=-0.15[bg];[b]scale=1080:-2:flags=lanczos[fg];"
    f"[bg][fg]overlay=0:(H-h)/2,drawbox=x=0:y=0:w=iw:h=ih:color=black@0.45:t=fill:enable='between(t,0.7,3.1)',{big}[v]")
run(["-i","open16m.mp4","-filter_complex",vf,"-map","[v]","-map","0:a","-c:v","libx264","-preset","medium","-b:v","6M","-c:a","aac","-b:a","192k","-movflags","+faststart","opening_demo.mp4"])
print("DONE",ts[-1])
