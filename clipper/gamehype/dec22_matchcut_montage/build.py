import json, subprocess, os
G='/home/claude/w/g2v/G.mp4'; CL='/home/claude/xbox-twitch-recorder/clipper'
d=json.load(open('cuts.json')); P=d['P']; C=d['cuts']
CALLS={358.2:[(358.35,'SNIPED'),(360.05,'DOUBLE!'),(363.15,'BLOODTHIRSTY!')],373.3:[(373.45,'SNIPED'),(374.75,'DOUBLE!')],409.6:[(409.75,'SNIPED'),(410.85,'DOUBLE!')],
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
    if sp==1: fc="[0:v]setpts=PTS-STARTPTS,fps=30,scale=1920:1080:flags=lanczos[v];[0:a]asetpts=PTS-STARTPTS[a]"
    else: fc="[0:v]setpts=2*(PTS-STARTPTS),minterpolate=fps=30:mi_mode=blend,scale=1920:1080:flags=lanczos,eq=saturation=1.25:contrast=1.08[v];[0:a]asetpts=PTS-STARTPTS,atempo=0.5,lowpass=f=3500,volume=1.3[a]"
    run(["-ss",f"{a:.3f}","-t",f"{D:.3f}","-i",G,"-filter_complex",fc,"-map","[v]","-map","[a]","-frames:v",str(round(D/sp*30)),*ENC,raw])
    T=lambda t:(t-a)/sp
    ch=[]
    cl=[c for c in CALLS[f] if a<=c[0]<b]
    for j,(t,w) in enumerate(cl):
        t0=T(t); t1=min(t0+1.0,D/sp-0.3)
        if j+1<len(cl): t1=min(t1,T(cl[j+1][0])-0.03)
        if t1-t0>0.25: ch.append({"t0":t0,"t1":t1,"role":"me","words":[[t0+q*0.1,t1,x] for q,x in enumerate(w.split())]})
    if f==58.9 and a<=63.88<b: ch.append({"t0":T(63.83),"t1":D/sp,"role":"me","words":[[T(x),T(y),w] for x,y,w in LINE]})
    vid=raw
    if ch:
        json.dump(ch,open(f"c{i:02d}.json","w")); subprocess.run(["python3",CL+"/depthcap.py",raw,f"v{i:02d}.mp4",f"c{i:02d}.json"],check=True,capture_output=True)
        vid=f"v{i:02d}.mp4"
    ks=[t for t,_ in CALLS[f]]
    m0=max(0.0,T(ks[0])+0.15); m1=min(T(ks[-1])+2.2,D/sp-0.35)
    if len(ks)>1 and m1-m0>0.3 and T(ks[0])<D/sp and T(ks[-1])+2.2>0.3:
        fx=(f"[0:v]split[b1][b2];[b2]crop=560:160:0:562,eq=contrast=1.4:saturation=1.4,unsharp=5:5:1.0,scale=896:256:flags=lanczos,"
            f"pad=908:268:6:6:color=0x29B6D8,format=yuva420p,fade=t=in:st={m0:.2f}:d=0.12:alpha=1,fade=t=out:st={m1-0.15:.2f}:d=0.15:alpha=1[mg];[b1][mg]overlay=24:H-h-24:enable='between(t,{m0:.2f},{m1:.2f})'[v]")
        print("  magnifier",round(m0,2),round(m1,2))
    else: fx="[0:v]null[v]"
    run(["-i",vid,"-i",raw,"-filter_complex",fx,"-map","[v]","-map","1:a",*ENC,"-shortest",out])
    dur=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",out],capture_output=True,text=True).stdout)
    TL.append((round(tl,3),a,b,sp,f)); tl+=dur; files.append(out); print(out,a,b,sp,round(dur,2),flush=True)
open("list.txt","w").write("".join(f"file '{x}'\n" for x in files))
run(["-f","concat","-safe","0","-i","list.txt","-c","copy","body.mp4"])
json.dump(TL,open("tl.json","w"))
