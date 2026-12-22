# v3: the whole game in order: multi-kills (match cuts), each killstreak as it pops, the gunship, VICTORY + stats
import json, subprocess, os, sys
sys.path.insert(0,'.'); import mc2 as M
G='/home/claude/w/g2v/G.mp4'; CL='/home/claude/xbox-twitch-recorder/clipper'; FONT=CL+'/fonts/Inter-ExtraBold.otf'
def W(s):
    out=[]
    for tok in s.split():
        w,t=tok.rsplit('@',1); a,b=map(float,t.split('-')); out.append((a,b,w))
    return out
L_ROW=W("THERE'S@63.88-64.54 THREE@64.54-64.74 IN@64.74-64.9 A@64.9-65.02 ROW!@65.02-65.24")
L_FIRST=W("SOMEHOW@611.78-612.08 I@612.08-612.34 GOT@612.34-612.48 THIS.@612.48-612.7 THIS@612.86-612.9 IS@612.9-612.95 THE@612.95-612.98 FIRST@612.98-613.14 TIME@613.14-613.3 I'VE@613.3-613.44 EVER@613.44-613.58 GOT@613.58-613.76 THIS.@613.76-613.98 LET'S@614.08-614.2 GO!@614.2-614.5")
L_GO=W("LET'S@669.91-670.73 GO,@670.73-671.03 DUDE!@671.03-671.81")
L_BEST=W("THAT'S@674.63-675.27 MY@675.27-675.41 BEST@675.41-675.71 GAME@675.71-676.05 YET!@676.05-676.4")
# a,b = default bounds; fa/fb = flexible start/end (match cut); calls; slow; lines; mag
P=[dict(a=57.7,b=65.7,fa=0,fb=0,first=58.9,last=60.85,calls=[(59.05,'ONE'),(59.95,'TWO'),(60.85,'TRIPLE!')],slow=(60.55,61.2),lines=[L_ROW]),
   dict(a=157.8,b=160.5,fa=1,fb=1,first=159.0,last=159.25,calls=[(159.15,'ONE BULLET'),(159.4,'COLLATERAL!')],slow=(158.95,159.55)),
   dict(a=205.8,b=215.1,fa=1,fb=0,first=206.8,last=213.8,calls=[(206.95,'ONE'),(209.75,'QUICKSCOPE'),(211.75,'KINGSLAYER'),(213.8,'FOUR!')],slow=(213.45,214.1)),
   dict(a=218.9,b=221.2,fa=0,fb=0,calls=[(219.35,'UAV EARNED!')],streak=True),
   dict(a=357.2,b=364.0,fa=1,fb=1,first=358.2,last=363.15,calls=[(358.35,'ONE'),(360.05,'TWO'),(363.15,'THREE!')]),
   dict(a=372.3,b=375.8,fa=1,fb=1,first=373.3,last=374.75,calls=[(373.45,'SNIPED'),(374.75,'DOUBLE!')]),
   dict(a=408.4,b=412.4,fa=1,fb=1,first=409.6,last=410.85,calls=[(409.75,'SNIPED'),(410.85,'DOUBLE!')]),
   dict(a=476.2,b=480.2,fa=1,fb=1,first=477.4,last=479.35,calls=[(477.55,'SNIPED'),(479.35,'DOUBLE!')]),
   dict(a=559.4,b=563.6,fa=1,fb=0,first=560.6,last=560.75,calls=[(560.75,'SNIPED'),(562.3,'UAV EARNED!')],streak=True),
   dict(a=601.6,b=608.0,fa=1,fb=0,first=602.8,last=602.95,calls=[(602.95,'MERCILESS!'),(606.7,'GUNSHIP EARNED!')],streak=True),
   dict(a=611.4,b=614.9,fa=0,fb=0,calls=[],lines=[L_FIRST]),
   dict(a=638.6,b=644.0,fa=0,fb=0,calls=[(639.95,'ONE'),(641.15,'TWO'),(642.35,'TRIPLE!')],slow=(641.95,642.75),ks=[639.95,641.15,642.35]),
   dict(a=647.6,b=653.0,fa=0,fb=0,calls=[(648.65,'ONE'),(651.95,'TWO'),(652.05,'THREE!')],ks=[648.65,651.95,652.05]),
   dict(a=663.2,b=676.8,fa=0,fb=0,calls=[(664.95,'TRIPLE!'),(667.85,'FOUR!')],slow=(664.6,665.4),lines=[L_GO,L_BEST],ks=[664.85,664.95,665.15,667.85],stats=(672.0,676.8))]
# match cuts where at least one side is flexible
if os.path.exists('cuts3.json'): CUTS=json.load(open('cuts3.json'))
else:
    CUTS={}
    for k in range(len(P)-1):
        x,y=P[k],P[k+1]
        if not (x['fb'] or y['fa']): continue
        ew=(-0.45,1.6) if x['fb'] else (0,0.04); sw=(-2.3,0.75) if y['fa'] else (0,0.04)
        ex=x['last']+1.25 if x['fb'] else x['b']; sy=y['first']-1.0 if y['fa'] else y['a']
        o,i,s=M.best_cut(G,ex,G,sy,end_win=ew,start_win=sw); CUTS[str(k)]=(o,i,s); print("cut",k,o,i,s,flush=True)
    json.dump(CUTS,open('cuts3.json','w'))
for k,(o,i,s) in CUTS.items(): P[int(k)]['b']=o; P[int(k)+1]['a']=i
ENC="-c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2".split()
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
segs=[]
for n,p in enumerate(P):
    s=p.get('slow')
    if s: segs+=[(p['a'],s[0],1,n),(s[0],s[1],0.5,n),(s[1],p['b'],1,n)]
    else: segs.append((p['a'],p['b'],1,n))
files=[]; TL=[]; tl=0.0
for i,(a,b,sp,n) in enumerate(segs):
    p=P[n]; D=b-a; out=f"t{i:02d}.mp4"; raw=f"q{i:02d}.mp4"; T=lambda t:(t-a)/sp; LEN=D/sp
    if sp==1: fc="[0:v]setpts=PTS-STARTPTS,fps=30,scale=1920:1080:flags=lanczos[v];[0:a]asetpts=PTS-STARTPTS[a]"
    else: fc="[0:v]setpts=2*(PTS-STARTPTS),minterpolate=fps=30:mi_mode=blend,scale=1920:1080:flags=lanczos,eq=saturation=1.25:contrast=1.08[v];[0:a]asetpts=PTS-STARTPTS,atempo=0.5,lowpass=f=3500,volume=1.3[a]"
    run(["-ss",f"{a:.3f}","-t",f"{D:.3f}","-i",G,"-filter_complex",fc,"-map","[v]","-map","[a]","-frames:v",str(round(LEN*30)),*ENC,raw])
    ch=[]
    cl=[c for c in p['calls'] if a<=c[0]<b]
    for j,(t,w) in enumerate(cl):
        t0=T(t); t1=min(t0+(1.6 if 'EARNED' in w else 1.0),LEN-0.3)
        if j+1<len(cl): t1=min(t1,T(cl[j+1][0])-0.03)
        if t1-t0>0.25: ch.append({"t0":t0,"t1":t1,"role":"me","words":[[t0+q*0.1,t1,x] for q,x in enumerate(w.split())]})
    for L in p.get('lines',[]):
        for q in range(0,len(L),3):
            g=L[q:q+3]
            if a<=g[0][0] and g[-1][1]<=b+0.3:
                nx=L[q+3][0] if q+3<len(L) else g[-1][1]+0.6
                ch.append({"t0":T(g[0][0])-0.05,"t1":min(T(nx),LEN-0.05),"role":"me","words":[[T(x),T(y),w] for x,y,w in g]})
    ch.sort(key=lambda c:c['t0'])
    for c1,c2 in zip(ch,ch[1:]): c1['t1']=min(c1['t1'],c2['t0']-0.02)
    vid=raw
    if ch:
        json.dump(ch,open(f"k{i:02d}.json","w")); subprocess.run(["python3",CL+"/depthcap.py",raw,f"w{i:02d}.mp4",f"k{i:02d}.json"],check=True,capture_output=True); vid=f"w{i:02d}.mp4"
    ks=p.get('ks') or [t for t,w in p['calls'] if 'EARNED' not in w and 'MERCILESS' not in w]
    fx="[0:v]null[b0]"
    if len(ks)>1:
        m0=max(0.0,T(ks[0])+0.15); m1=min(T(ks[-1])+2.2,LEN-0.35)
        if p.get('stats'): m1=min(m1,T(p['stats'][0])-0.1)
        if m1-m0>0.3 and T(ks[0])<LEN:
            fx=(f"[0:v]split[b1][b2];[b2]crop=560:160:0:562,eq=contrast=1.4:saturation=1.4,unsharp=5:5:1.0,scale=896:256:flags=lanczos,"
                f"pad=908:268:6:6:color=0x29B6D8,format=yuva420p,fade=t=in:st={m0:.2f}:d=0.12:alpha=1,fade=t=out:st={m1-0.15:.2f}:d=0.15:alpha=1[mg];[b1][mg]overlay=24:H-h-24:enable='between(t,{m0:.2f},{m1:.2f})'[b0]")
    if p.get('stats') and sp==1 and b>p['stats'][0]:
        s0=max(0,T(p['stats'][0]))
        en=f"enable='gte(t,{s0:.2f})'"
        fx+=(f";[b0]drawbox=x=560:y=330:w=800:h=420:color=black@0.72:t=fill:{en},"
             f"drawtext=fontfile={FONT}:text='VICTORY  200-166':x=(w-tw)/2:y=360:fontsize=64:fontcolor=0x39FF14:borderw=5:bordercolor=black:{en},"
             f"drawtext=fontfile={FONT}:text='70 KILLS':x=(w-tw)/2:y=450:fontsize=110:fontcolor=0xFFCD00:borderw=7:bordercolor=black:{en},"
             f"drawtext=fontfile={FONT}:text='34 DEATHS   K/D 2.06':x=(w-tw)/2:y=590:fontsize=60:fontcolor=white:borderw=5:bordercolor=black:{en},"
             f"drawtext=fontfile={FONT}:text='FIRST GUNSHIP EVER':x=(w-tw)/2:y=675:fontsize=44:fontcolor=0x29B6D8:borderw=4:bordercolor=black:{en}[v]")
    else: fx=fx.replace("[b0]","[v]")
    run(["-i",vid,"-i",raw,"-filter_complex",fx,"-map","[v]","-map","1:a",*ENC,"-shortest",out])
    d=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",out],capture_output=True,text=True).stdout)
    TL.append((round(tl,3),a,b,sp,n)); tl+=d; files.append(out); print(out,round(a,2),round(b,2),sp,round(d,2),flush=True)
open("list3.txt","w").write("".join(f"file '{x}'\n" for x in files))
run(["-f","concat","-safe","0","-i","list3.txt","-c","copy","body3.mp4"]); json.dump(TL,open("tl3.json","w"))
pos=lambda g:[t+(g-a)/sp for t,a,b,sp,n in TL if a<=g<b][0]
END=tl; drop=pos(664.95); fs=pos(59.05)
VOX=[(pos(63.85),pos(65.3)),(pos(611.7),pos(614.6)),(pos(669.85),pos(671.9)),(pos(674.55),pos(676.5))]
vx="+".join(f"between(t,{x:.2f},{y:.2f})" for x,y in VOX)
# music: first drop on the first kill, second drop (96.05) on the final gunship triple; jump between at a cut
X=drop-(96.05-67.0); A0=13.73-fs; B0=96.05-drop
mus=(f"[1:a]atrim=start={A0:.3f}:end={A0+X+0.3:.3f},asetpts=PTS-STARTPTS[ma];[1:a]atrim=start={B0+X-0.3:.3f},asetpts=PTS-STARTPTS[mb];"
     f"[ma][mb]acrossfade=d=0.3[mm];[mm]atrim=0:{END:.2f},volume='if({vx},0.05,if(lt(t,{drop-0.4:.2f}),0.24,0.42))':eval=frame,afade=t=out:st={END-1.0:.2f}:d=1.0[m];"
     f"[0:a]volume='if({vx},2.6,0.8)':eval=frame[g];[g][m]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.97[a]")
if A0+X+0.3 > 57 or A0<0: print("WARN music split",A0,X)
run(["-i","body3.mp4","-stream_loop","3","-i",CL+"/music/N2_dubstep_140bpm.mp3","-filter_complex",mus,"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","mont3_16.mp4"])
vf=(f"[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:2,eq=brightness=-0.15[bg];[b]scale=1080:-2:flags=lanczos[fg];"
    f"[bg][fg]overlay=0:(H-h)/2,drawtext=fontfile={FONT}:text='MY 70 KILL GAME':x=(w-tw)/2:y=420:fontsize=92:fontcolor=white:borderw=8:bordercolor=black,"
    f"drawtext=fontfile={FONT}:text='EVERY STREAK IN ORDER':x=(w-tw)/2:y=530:fontsize=60:fontcolor=0x39FF14:borderw=6:bordercolor=black[v]")
run(["-i","mont3_16.mp4","-filter_complex",vf,"-map","[v]","-map","0:a","-c:v","libx264","-preset","medium","-b:v","6M","-maxrate","7M","-bufsize","12M","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart","journey_v3.mp4"])
print("FIN",round(END,2),"drop",round(drop,2),"A0",A0,"X",X)
