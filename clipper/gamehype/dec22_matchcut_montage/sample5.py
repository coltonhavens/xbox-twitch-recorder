import json, subprocess, sys
sys.path.insert(0,'.'); from spot3 import spot, run
G='/home/claude/w/g2v/G.mp4'; A='/home/claude/w/ann'; CL='/home/claude/xbox-twitch-recorder/clipper'; FONT=CL+'/fonts/Inter-ExtraBold.otf'
ENC=["-c:v","libx264","-preset","veryfast","-crf","17","-pix_fmt","yuv420p","-r","30","-c:a","aac","-ar","48000","-ac","2"]
def W(s):
    o=[]
    for tok in s.split(): w,t=tok.rsplit('@',1); a,b=map(float,t.split('-')); o.append((a,b,w))
    return o
L={'best':W("THAT'S@674.63-675.27 MY@675.27-675.41 BEST@675.41-675.71 GAME@675.71-676.05 YET!@676.05-676.4"),
   'first':W("SOMEHOW@611.78-612.08 I@612.08-612.34 GOT@612.34-612.48 THIS.@612.48-612.7 THIS@612.86-612.9 IS@612.9-612.95 THE@612.95-612.98 FIRST@612.98-613.14 TIME@613.14-613.3 I'VE@613.3-613.44 EVER@613.44-613.58 GOT@613.58-613.76 THIS.@613.76-613.98 LET'S@614.08-614.2 GO!@614.2-614.5"),
   'go':W("LET'S@669.91-670.73 GO,@670.73-671.03 DUDE!@671.03-671.81")}
def rt(a,b,out,lines=(),slow=None,title=False,boost=False):
    parts=[(a,slow[0],1),(slow[0],slow[1],0.5),(slow[1],b,1)] if slow else [(a,b,1)]
    fs=[]
    for j,(x,y,sp) in enumerate(parts):
        f=f"{out}_{j}.mp4"
        if sp==1: fc="[0:v]setpts=PTS-STARTPTS,fps=30,scale=1920:1080[v];[0:a]asetpts=PTS-STARTPTS"+(",volume=1.8" if boost else "")+"[a]"
        else: fc="[0:v]setpts=2*(PTS-STARTPTS),minterpolate=fps=30:mi_mode=blend,scale=1920:1080,eq=saturation=1.25:contrast=1.08[v];[0:a]asetpts=PTS-STARTPTS,atempo=0.5,lowpass=f=3500,volume=1.3[a]"
        run(["-ss",f"{x:.3f}","-t",f"{y-x:.3f}","-i",G,"-filter_complex",fc,"-map","[v]","-map","[a]","-frames:v",str(round((y-x)/sp*30)),*ENC,f])
        ch=[]
        for k in lines:
            l=L[k]
            for q in range(0,len(l),3):
                g=l[q:q+3]
                if x-0.05<=g[0][0]<y:
                    nx=l[q+3][0] if q+3<len(l) else g[-1][1]+0.6
                    ch.append({"t0":max(0,g[0][0]-x-0.05),"t1":min(nx-x,y-x-0.05),"role":"me","words":[[s-x,e-x,w] for s,e,w in g]})
        if ch:
            json.dump(ch,open(f+".json","w")); subprocess.run(["python3",CL+"/depthcap.py",f,f+"v.mp4",f+".json"],check=True,capture_output=True)
            vf="[0:v]null"+((f",drawtext=fontfile={FONT}:text='MY 70 KILL GAME':x=(w-tw)/2:y=70:fontsize=96:fontcolor=white:borderw=8:bordercolor=black") if title else "")+"[v]"
            run(["-i",f+"v.mp4","-i",f,"-filter_complex",vf,"-map","[v]","-map","1:a",*ENC,"-shortest",f+"c.mp4"]); f=f+"c.mp4"
        fs.append(f)
    return fs
S=(960,295,0,0); M=(960,248,320,30)
seq=[]
seq+=rt(673.9,676.7,"h",lines=['best'],title=True,boost=True)            # hook
seq+=rt(537.9,548.3,"b")                                                 # last life: fast kills
spot(563.45,S,"streak",f"{A}/v2_UAV_ACQ.wav","sp1.mp4",pre=3.0,hold=2.6,post=0.5); seq.append("sp1.mp4")
spot(567.4,M,"medal",f"{A}/v2_BLOODTHIRSTY.wav","sp2.mp4",pre=3.45,hold=1.9,post=0.5); seq.append("sp2.mp4")
seq+=rt(582.0,588.2,"e")
spot(589.45,S,"streak",f"{A}/v2_SENTRY_ACQ.wav","sp3.mp4",pre=1.25,hold=2.6,post=0.6); seq.append("sp3.mp4")
seq+=rt(594.3,597.2,"g")
spot(605.1,M,"medal",f"{A}/v2_MERCILESS.wav","sp4.mp4",pre=3.0,hold=1.9,post=0.35); seq.append("sp4.mp4")
spot(607.45,S,"streak",f"{A}/v2_GUNSHIP_ACQ.wav","sp5.mp4",pre=2.0,hold=2.6,post=0.6); seq.append("sp5.mp4")
seq+=rt(611.4,614.9,"j",lines=['first'],boost=True)
seq+=rt(638.6,644.0,"k",slow=(642.0,642.75))
seq+=rt(663.2,671.95,"l",lines=['go'],slow=(664.6,665.4),boost=True)
ins=[x for f in seq for x in ("-i",f)]; n=len(seq)
fc="".join(f"[{i}:v]fps=30,scale=1920:1080,setsar=1,format=yuv420p[v{i}];[{i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}];" for i in range(n))
fc+="".join(f"[v{i}][a{i}]" for i in range(n))+f"concat=n={n}:v=1:a=1[v][a]"
run([*ins,"-filter_complex",fc,"-map","[v]","-map","[a]",*ENC,"body5.mp4"])
dur=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0","body5.mp4"],capture_output=True,text=True).stdout)
mus=(f"[1:a]atrim=start=13.73,asetpts=PTS-STARTPTS,atrim=0:{dur:.2f},volume=0.16,afade=t=out:st={dur-1:.2f}:d=1[m];[0:a][m]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.97[a]")
run(["-i","body5.mp4","-stream_loop","2","-i",CL+"/music/N2_dubstep_140bpm.mp3","-filter_complex",mus,"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","s5_16.mp4"])
vf=("[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:2,eq=brightness=-0.15[bg];[b]scale=1080:-2:flags=lanczos[fg];[bg][fg]overlay=0:(H-h)/2[v]")
run(["-i","s5_16.mp4","-filter_complex",vf,"-map","[v]","-map","0:a","-c:v","libx264","-preset","medium","-b:v","6M","-c:a","aac","-b:a","192k","-movflags","+faststart","test_run_last_life.mp4"])
print("DONE",dur)
