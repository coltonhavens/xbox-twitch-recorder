# v4 "journey": hook line -> game start -> every life in order (all kills, deaths, streak resets) -> medal/streak freezes with announcer -> gunship -> VICTORY + stats
import json, subprocess, os, sys
G='/home/claude/w/g2v/G.mp4'; CL='/home/claude/xbox-twitch-recorder/clipper'; FONT=CL+'/fonts/Inter-ExtraBold.otf'; ANN='/home/claude/w/ann'
C=json.load(open('/home/claude/w/cfg_g2.json')); TICKS=C['ticks']; DEATHS=json.load(open('/home/claude/w/deaths.json'))
def W(s):
    o=[]
    for tok in s.split():
        w,t=tok.rsplit('@',1); a,b=map(float,t.split('-')); o.append((a,b,w))
    return o
LINES=[W("THERE'S@63.88-64.54 THREE@64.54-64.74 IN@64.74-64.9 A@64.9-65.02 ROW!@65.02-65.24"),
 W("SOMEHOW@611.78-612.08 I@612.08-612.34 GOT@612.34-612.48 THIS.@612.48-612.7 THIS@612.86-612.9 IS@612.9-612.95 THE@612.95-612.98 FIRST@612.98-613.14 TIME@613.14-613.3 I'VE@613.3-613.44 EVER@613.44-613.58 GOT@613.58-613.76 THIS.@613.76-613.98 LET'S@614.08-614.2 GO!@614.2-614.5"),
 W("MAKE@617.37-617.67 THAT@617.67-617.87 A@617.87-617.99 VIDEO!@617.99-618.25"),
 W("LET'S@669.91-670.73 GO,@670.73-671.03 DUDE!@671.03-671.81"),
 W("THAT'S@674.63-675.27 MY@675.27-675.41 BEST@675.41-675.71 GAME@675.71-676.05 YET!@676.05-676.4")]
def lifekills(d):
    prev=max([x for x in DEATHS if x<d],default=0); return sum(1 for t in TICKS if prev<=t<d-0.8)
FREEZE={60.95:'TRIPLE',159.5:'COLLATERAL',212.1:'KINGSLAYER',219.45:'UAV',237.0:'BLOODTHIRSTY',414.9:'TRIPLE',479.8:'TRIPLE',
        563.0:'UAV',567.0:'BLOODTHIRSTY',589.5:'SENTRY',604.0:'MERCILESS',607.0:'GUNSHIP',642.75:'TRIPLE',665.55:'TRIPLE',670.2:'VICTORY'}
WORD={'TRIPLE':'TRIPLE KILL!','COLLATERAL':'COLLATERAL!','KINGSLAYER':'KINGSLAYER!','UAV':'UAV!','BLOODTHIRSTY':'BLOODTHIRSTY!','SENTRY':'SENTRY GUN!',
      'MERCILESS':'MERCILESS!','GUNSHIP':'GUNSHIP!','VICTORY':'VICTORY!'}
SLOW=[(60.55,60.95),(159.0,159.5),(213.45,214.1),(642.0,642.75),(664.6,665.4)]
# ---- timeline of G windows
win=[(673.9,676.7,'hook'),(28.0,31.5,'start')]
kw=[]
for t in TICKS:
    if 609<t<669: a,b=t-1.4,t+0.9        # gunship: impact = feed line
    else: a,b=t-1.8,t+1.0
    kw.append([a,b])
for e in FREEZE:
    if e<669: kw.append([e-0.6,e+0.05])
for l in LINES[:3]: kw.append([l[0][0]-0.3,l[-1][1]+0.4])
kw.append([663.2,671.95])
SHOWD=[d for d in DEATHS if lifekills(d)>=3]
for d in SHOWD: kw.append([d-1.2,d+0.25])
kw.sort(); m=[]
for a,b in kw:
    if m and a<=m[-1][1]+1.2: m[-1][1]=max(m[-1][1],b)
    else: m.append([a,b])
win+= [(a,b,'g') for a,b in m]
win.append((672.0,676.8,'stats'))
# ---- segments: split windows at slow ranges and freeze points
segs=[]
for a,b,kind in win:
    cuts=[]
    for s0,s1 in SLOW:
        if a<s0 and s1<=b: cuts.append((s0,s1,'slow'))
    cur=a; items=[]
    pts=sorted([(s0,s1,'slow') for s0,s1,_ in cuts]+[(e,e,'freeze') for e in FREEZE if a<e<=b and kind!='hook'])
    for s0,s1,k in pts:
        if s0>cur+0.03: items.append((cur,s0,'rt'))
        if k=='slow': items.append((s0,s1,'slow')); cur=s1
        else: items.append((s0,s0,'freeze')); cur=max(cur,s0)
    if b>cur+0.03: items.append((cur,b,'rt'))
    segs+= [(x,y,k,kind) for x,y,k in items]
print(len(segs),"segments", round(sum((y-x)*(2 if k=='slow' else 1)+(1.5 if k=='freeze' else 0) for x,y,k,_ in segs),1),"s",flush=True)
if len(sys.argv)>1: sys.exit()
ENC="-c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2".split()
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
def kills_at(t): return sum(1 for k in TICKS if k<=t)
def counter(a,sp,LEN,fixed=None):
    if fixed is not None: cuts=[(0,LEN,fixed)]
    else:
        ts=sorted({0.0,LEN}|{(k-a)/sp for k in TICKS if 0<(k-a)/sp<LEN}); cuts=[(x,y,kills_at(a+(x+y)/2*sp)) for x,y in zip(ts,ts[1:])]
    s=(f",drawbox=x=1600:y=150:w=290:h=160:color=black@0.55:t=fill,drawtext=fontfile={FONT}:text='ELIMS':x=1745-tw/2:y=160:fontsize=34:fontcolor=white")
    for x,y,n in cuts: s+=f",drawtext=fontfile={FONT}:text='{n}':x=1745-tw/2:y=196:fontsize=96:fontcolor=0xFFCD00:borderw=6:bordercolor=black:enable='between(t,{x:.3f},{y:.3f})'"
    return s
files=[]; TL=[]; tl=0.0
for i,(a,b,k,kind) in enumerate(segs):
    out=f"j{i:03d}.mp4"; raw=f"jr{i:03d}.mp4"
    if k=='freeze':
        LEN=1.5; key=FREEZE[a]; word=WORD[key]
        run(["-ss",f"{a:.3f}","-i",G,"-frames:v","1","-vf","scale=1920:1080:flags=lanczos","fz.png"])
        vf=("[0:v]fps=30,scale=w='trunc(1920*(1+0.045*t)/2)*2':h='trunc(1080*(1+0.045*t)/2)*2':eval=frame,crop=1920:1080,"
            "eq=saturation=1.35:contrast=1.12:brightness=-0.04,vignette=PI/4,drawbox=x=0:y=0:w=iw:h=ih:color=white@0.8:t=fill:enable='lt(t,0.07)'[v];"
            f"[1:a]aformat=channel_layouts=stereo,apad,atrim=0:{LEN}[a]")
        run(["-loop","1","-t",f"{LEN}","-i","fz.png","-i",f"{ANN}/{key}.wav","-filter_complex",vf,"-map","[v]","-map","[a]","-t",f"{LEN}",*ENC,raw])
        ch=[{"t0":0.02,"t1":LEN-0.05,"role":"me","words":[[0.02+q*0.12,LEN-0.05,w] for q,w in enumerate(word.split())]}]
        sp=1; cnt=counter(a,1,LEN,fixed=kills_at(a))
    else:
        sp=0.5 if k=='slow' else 1; D=b-a; LEN=D/sp
        if sp==1: fc="[0:v]setpts=PTS-STARTPTS,fps=30,scale=1920:1080:flags=lanczos[v];[0:a]asetpts=PTS-STARTPTS[a]"
        else: fc="[0:v]setpts=2*(PTS-STARTPTS),minterpolate=fps=30:mi_mode=blend,scale=1920:1080:flags=lanczos,eq=saturation=1.25:contrast=1.08[v];[0:a]asetpts=PTS-STARTPTS,atempo=0.5,lowpass=f=3500,volume=1.3[a]"
        run(["-ss",f"{a:.3f}","-t",f"{D:.3f}","-i",G,"-filter_complex",fc,"-map","[v]","-map","[a]","-frames:v",str(round(LEN*30)),*ENC,raw])
        T=lambda t:(t-a)/sp; ch=[]
        for L in LINES:
            for q in range(0,len(L),3):
                g=L[q:q+3]
                if a-0.05<=g[0][0] and g[-1][1]<=b+0.3:
                    nx=L[q+3][0] if q+3<len(L) else g[-1][1]+0.6
                    ch.append({"t0":max(0,T(g[0][0])-0.05),"t1":min(T(nx),LEN-0.05),"role":"me","words":[[T(x),T(y),w] for x,y,w in g]})
        for d in SHOWD:
            if a<=d-0.3<b:
                n=lifekills(d)
                if n>=2: ch.append({"t0":max(0,T(d-0.35)),"t1":LEN-0.02,"role":"enemy","words":[[max(0,T(d-0.35))+q*0.1,LEN-0.02,w] for q,w in enumerate(f"STREAK OVER: {n}".split())]})
        ch.sort(key=lambda c:c['t0'])
        for c1,c2 in zip(ch,ch[1:]): c1['t1']=min(c1['t1'],c2['t0']-0.02)
        cnt=counter(a,sp,LEN) if kind not in ('hook','stats','start') else ""
    vid=raw
    if ch:
        json.dump(ch,open(f"jc{i:03d}.json","w")); subprocess.run(["python3",CL+"/depthcap.py",raw,f"jv{i:03d}.mp4",f"jc{i:03d}.json"],check=True,capture_output=True); vid=f"jv{i:03d}.mp4"
    fx="[0:v]null"+cnt
    if kind=='hook':
        fx+=(f",drawtext=fontfile={FONT}:text='MY 70 KILL GAME':x=(w-tw)/2:y=70:fontsize=96:fontcolor=white:borderw=8:bordercolor=black"
             f",drawtext=fontfile={FONT}:text='EVERY LIFE. EVERY STREAK.':x=(w-tw)/2:y=180:fontsize=58:fontcolor=0x39FF14:borderw=6:bordercolor=black")
    if kind=='stats':
        fx+=(",drawbox=x=560:y=330:w=800:h=420:color=black@0.72:t=fill,"
             f"drawtext=fontfile={FONT}:text='VICTORY  200-166':x=(w-tw)/2:y=360:fontsize=64:fontcolor=0x39FF14:borderw=5:bordercolor=black,"
             f"drawtext=fontfile={FONT}:text='70 KILLS':x=(w-tw)/2:y=450:fontsize=110:fontcolor=0xFFCD00:borderw=7:bordercolor=black,"
             f"drawtext=fontfile={FONT}:text='34 DEATHS   K/D 2.06':x=(w-tw)/2:y=590:fontsize=60:fontcolor=white:borderw=5:bordercolor=black,"
             f"drawtext=fontfile={FONT}:text='FIRST GUNSHIP EVER':x=(w-tw)/2:y=675:fontsize=44:fontcolor=0x29B6D8:borderw=4:bordercolor=black")
    run(["-i",vid,"-i",raw,"-filter_complex",fx+"[v]","-map","[v]","-map","1:a",*ENC,"-shortest",out])
    d=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",out],capture_output=True,text=True).stdout)
    TL.append((round(tl,3),a,b,k,kind)); tl+=d; files.append(out); print(out,k,kind,round(a,2),round(b,2),round(d,2),flush=True)
open("list4.txt","w").write("".join(f"file '{x}'\n" for x in files))
run(["-f","concat","-safe","0","-i","list4.txt","-vf","fps=30,format=yuv420p","-af","aresample=48000:async=1","-c:v","libx264","-preset","veryfast","-crf","17","-c:a","aac","-b:a","192k","body4.mp4"]); json.dump(TL,open("tl4.json","w"))
print("BODY",round(tl,2))
