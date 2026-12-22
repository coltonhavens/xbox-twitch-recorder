import json, subprocess, os
G='/home/claude/w/g2v/G.mp4'; CL='/home/claude/xbox-twitch-recorder/clipper'
d=json.load(open('cuts.json')); P=d['P']; C=d['cuts']
CALLS={358.2:[(358.35,'SNIPED'),(360.05,'DOUBLE!')],373.3:[(373.45,'SNIPED'),(374.75,'DOUBLE!')],409.6:[(409.75,'SNIPED'),(410.85,'DOUBLE!')],
 477.4:[(477.55,'SNIPED'),(479.35,'DOUBLE!')],159.0:[(159.15,'ONE BULLET'),(159.4,'COLLATERAL!')],
 206.8:[(206.95,'ONE'),(209.75,'QUICKSCOPE'),(211.75,'KINGSLAYER'),(213.8,'TRIPLE!')],58.9:[(59.05,'ONE'),(59.95,'TWO'),(60.85,'TRIPLE!')]}
SLOW={159.0:(158.95,159.55),206.8:(213.45,214.1),58.9:(60.55,61.2)}
LINE=[(63.88,64.54,"THERE'S"),(64.54,64.74,'THREE'),(64.74,64.9,'IN'),(64.9,65.02,'A'),(65.02,65.24,'ROW!')]
ENC="-c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2".split()
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
win=[]
for k,(f,l,_) in enumerate(P):
    a=C[k-1][1] if k else f-1.0
    b=C[k][0] if k<len(C) else 65.7
    win.append((a,b,f))
segs=[]   # (a,b,speed,piece)
for a,b,f in win:
    s=SLOW.get(f)
    if s: segs+= [(a,s[0],1,f),(s[0],s[1],0.5,f),(s[1],b,1,f)]
    else: segs.append((a,b,1,f))
files=[]; tl=0.0; TL=[]
for i,(a,b,sp,f) in enumerate(segs):
    D=b-a; out=f"s{i:02d}.mp4"; raw=f"r{i:02d}.mp4"
    if sp==1: fc="[0:v]setpts=PTS-STARTPTS,fps=30[v];[0:a]asetpts=PTS-STARTPTS[a]"
    else: fc="[0:v]setpts=2*(PTS-STARTPTS),minterpolate=fps=30:mi_mode=blend,eq=saturation=1.25:contrast=1.08[v];[0:a]asetpts=PTS-STARTPTS,atempo=0.5,lowpass=f=3500,volume=1.3[a]"
    run(["-ss",f"{a:.3f}","-t",f"{D:.3f}","-i",G,"-filter_complex",fc,"-map","[v]","-map","[a]","-frames:v",str(round(D/sp*30)),*ENC,raw])
    T=lambda t:(t-a)/sp
    ch=[]
    cl=[c for c in CALLS[f] if a<=c[0]<b]
    for j,(t,w) in enumerate(cl):
        t0=T(t); t1=min(t0+1.0,D/sp-0.03)
        if j+1<len(cl): t1=min(t1,T(cl[j+1][0])-0.03)
        if t1-t0>0.25: ch.append({"t0":t0,"t1":t1,"role":"me","words":[[t0+q*0.1,t1,x] for q,x in enumerate(w.split())]})
    if f==58.9 and a<=63.88<b: ch.append({"t0":T(63.83),"t1":D/sp,"role":"me","words":[[T(x),T(y),w] for x,y,w in LINE]})
    if ch:
        json.dump(ch,open(f"c{i:02d}.json","w")); subprocess.run(["python3",CL+"/depthcap.py",raw,f"v{i:02d}.mp4",f"c{i:02d}.json"],check=True,capture_output=True)
        run(["-i",f"v{i:02d}.mp4","-i",raw,"-map","0:v","-map","1:a",*ENC,"-shortest",out])
    else: os.replace(raw,out)
    dur=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",out],capture_output=True,text=True).stdout)
    TL.append((round(tl,3),a,b,sp,f)); tl+=dur; files.append(out); print(out,a,b,sp,round(dur,2),flush=True)
open("list.txt","w").write("".join(f"file '{x}'\n" for x in files))
run(["-f","concat","-safe","0","-i","list.txt","-c","copy","body.mp4"])
json.dump(TL,open("tl.json","w"))
# drop on the final triple's last shot; music ducked under the line
drop=[t+(60.85-a)/sp for t,a,b,sp,f in TL if a<=60.85<b][0]
ln=[t+(63.8-a) for t,a,b,sp,f in TL if a<=63.8<b and sp==1][0]
END=tl; off=13.73-drop
pre=f"atrim=start={off:.3f},asetpts=PTS-STARTPTS" if off>=0 else f"adelay={int(-off*1000)}:all=1"
mus=(f"[1:a]{pre},atrim=0:{END:.2f},asetpts=PTS-STARTPTS,volume='if(between(t,{ln:.2f},{ln+1.6:.2f}),0.05,if(lt(t,{drop-0.4:.2f}),0.22,0.4))':eval=frame,afade=t=out:st={END-1.0:.2f}:d=1.0[m];"
     f"[0:a]volume='if(between(t,{ln:.2f},{ln+1.6:.2f}),2.6,0.8)':eval=frame[g];[g][m]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.97[a]")
run(["-i","body.mp4","-stream_loop","4","-i",CL+"/music/N2_dubstep_140bpm.mp3","-filter_complex",mus,"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","mont16.mp4"])
print("DONE",round(END,2),"drop",round(drop,2))
