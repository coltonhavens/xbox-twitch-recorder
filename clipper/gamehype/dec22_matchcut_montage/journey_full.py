# test run v6: the last life of the 70-kill game, EVERY kill in order, life counter + game counter, streak spotlights as short stops
import json, subprocess, sys, cv2, numpy as np
G='/home/claude/w/g2v/G.mp4'; A='/home/claude/w/ann'; CL='/home/claude/xbox-twitch-recorder/clipper'; FONT=CL+'/fonts/Inter-ExtraBold.otf'
ENC=["-c:v","libx264","-preset","veryfast","-crf","17","-pix_fmt","yuv420p","-r","30","-c:a","aac","-ar","48000","-ac","2"]
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
dur=lambda f: float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
J=json.load(open('/home/claude/w/journey_counts.json')); ALL=J['kills']; DD=J['deaths']; TK=ALL
def lifekills(d):
    p=max([x for x in DD if x<d],default=0); return sum(1 for k in ALL if p<k<=d)
SHOWD=[d for d in DD if lifekills(d)>=3]
def W(s):
    o=[]
    for tok in s.split(): w,t=tok.rsplit('@',1); a,b=map(float,t.split('-')); o.append((a,b,w))
    return o
LINES=[W("THERE@62.32-62.82 WE@62.82-62.96 GO,@62.96-63.88 THERE'S@63.88-64.54 THREE@64.54-64.74 IN@64.74-64.9 A@64.9-65.02 ROW!@65.02-65.24"),W("MAKE@617.37-617.67 THAT@617.67-617.87 A@617.87-617.99 VIDEO!@617.99-618.25"),W("SOMEHOW@611.78-612.08 I@612.08-612.34 GOT@612.34-612.48 THIS.@612.48-612.7 THIS@612.86-612.9 IS@612.9-612.95 THE@612.95-612.98 FIRST@612.98-613.14 TIME@613.14-613.3 I'VE@613.3-613.44 EVER@613.44-613.58 GOT@613.58-613.76 THIS.@613.76-613.98 LET'S@614.08-614.2 GO!@614.2-614.5"),
       W("LET'S@669.91-670.73 GO,@670.73-671.03 DUDE!@671.03-671.81")]
HOOK=W("THAT'S@674.63-675.27 MY@675.27-675.41 BEST@675.41-675.71 GAME@675.71-676.05 YET!@676.05-676.4")
SPOTS={219.6:("streak","v2_UAV_ACQ",2.4),563.45:("streak","v2_UAV_ACQ",2.4),567.4:("medal","v2_BLOODTHIRSTY",1.6),589.45:("streak","v2_SENTRY_ACQ",2.4),605.1:("medal","v2_MERCILESS",1.6),607.45:("streak","v2_GUNSHIP_ACQ",2.4)}
SLOW=[(60.55,61.2),(213.45,214.1),(642.0,642.75),(664.6,665.4)]
# windows: every kill (gunship: impact = feed line), spots, his lines, the VICTORY
kw=[]
for t in TK: kw.append([t-1.5,t+0.8] if t>609 else [t-1.9,t+0.9])
for e in SPOTS: kw.append([e-0.8,e+0.05])
for l in LINES: kw.append([l[0][0]-0.3,l[-1][1]+0.3])
kw.append([669.0,671.95])
for u in ([26.6,29.6],[220.2,223.0],[575.9,578.0],[589.9,592.8],[608.0,616.2]): kw.append(u)
for d in SHOWD: kw.append([d-1.3,d+0.3])
kw.sort(); m=[]
for a,b in kw:
    if m and a<=m[-1][1]+0.9: m[-1][1]=max(m[-1][1],b)
    else: m.append([a,b])
segs=[("hook",673.9,676.7,1),("intro",9.8,12.6,1)]
for a,b in m:
    pts=sorted([(s0,s1,"slow") for s0,s1 in SLOW if a<s0<b]+[(e,e,"spot") for e in SPOTS if a<e<=b])
    cur=a
    for s0,s1,k in pts:
        if s0>cur+0.03: segs.append(("rt",cur,s0,1))
        if k=="slow": segs.append(("slow",s0,min(s1,b),0.5)); cur=min(s1,b)
        else: segs.append(("spot",s0,s0,1)); cur=s0
    if b>cur+0.03: segs.append(("rt",cur,b,1))
print(len(segs),"segments",flush=True)
def counters(a,sp,LEN,fixed=None):
    life=lambda t: sum(1 for k in ALL if max([x for x in DD if x<t],default=0)<k<=t); game=lambda t: sum(1 for k in ALL if k<=t)
    if fixed is not None: cuts=[(0,LEN,fixed)]
    else:
        ts=sorted({0.0,LEN}|{(k-a)/sp for k in ALL+DD if 0<(k-a)/sp<LEN}); cuts=[(x,y,a+(x+y)/2*sp) for x,y in zip(ts,ts[1:])]
    s=(f",drawbox=x=1560:y=130:w=330:h=230:color=black@0.55:t=fill,drawtext=fontfile={FONT}:text='KILL STREAK':x=1725-tw/2:y=140:fontsize=34:fontcolor=white")
    for x,y,t in cuts:
        en=f"enable='between(t,{x:.3f},{y:.3f})'"
        s+=(f",drawtext=fontfile={FONT}:text='{life(t)}':x=1725-tw/2:y=180:fontsize=110:fontcolor=0xFFCD00:borderw=6:bordercolor=black:{en}"
            f",drawtext=fontfile={FONT}:text='ELIMS  {game(t)}':x=1725-tw/2:y=305:fontsize=40:fontcolor=0x39FF14:borderw=4:bordercolor=black:{en}")
    return s
def caps(a,b,sp,LEN,lines):
    ch=[]
    for l in lines:
        for q in range(0,len(l),3):
            g=l[q:q+3]
            if a-0.05<=g[0][0]<b:
                nx=l[q+3][0] if q+3<len(l) else g[-1][1]+0.6
                ch.append({"t0":max(0,(g[0][0]-a)/sp-0.05),"t1":min((nx-a)/sp,LEN-0.05),"role":"me","words":[[(s-a)/sp,(e-a)/sp,w] for s,e,w in g]})
    return ch
def freeze(t,kind,wav,hold,out):
    cx,cy=(960,270) if kind=="streak" else (960,248); bw,bh=(600,250) if kind=="streak" else (560,140)
    X0,Y0,X1,Y1=cx-bw/2,cy-bh/2,cx+bw/2,cy+bh/2; Z=0.55*1920/bw if kind=="streak" else 0.5*1920/bw
    run(["-ss",f"{t:.3f}","-i",G,"-frames:v","1","-vf","scale=1920:1080","f.png"])
    im=cv2.imread("f.png").astype(np.float32)
    g=cv2.cvtColor(cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR).astype(np.float32)
    dim=cv2.GaussianBlur(g,(0,0),5)*0.40; x0,y0,x1,y1=int(X0),int(Y0),int(X1),int(Y1)
    dim[y0:y1,x0:x1]=np.clip((im[y0:y1,x0:x1]-128)*1.35+105,0,255)
    Mg=1200; canvas=cv2.copyMakeBorder(dim.astype(np.uint8),Mg,Mg,Mg,Mg,cv2.BORDER_CONSTANT,value=(12,12,12))
    p=subprocess.Popen(["ffmpeg","-nostdin","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1920x1080","-r","30","-i","-","-i",wav,
        "-filter_complex",f"[1:a]aformat=channel_layouts=stereo,aresample=48000,apad,atrim=0:{hold}[aa]","-map","0:v","-map","[aa]","-t",f"{hold}",*ENC,out],stdin=subprocess.PIPE)
    for n in range(int(hold*30)):
        e=min(1.0,n/6.0); e=1-(1-e)**3; z=1+(Z-1)*e; ccx=960+(cx-960)*e; ccy=540+(cy-540)*e
        cw,chh=1920/z,1080/z; ox,oy=ccx-cw/2+Mg,ccy-chh/2+Mg
        fr=cv2.resize(canvas[int(oy):int(oy+chh),int(ox):int(ox+cw)],(1920,1080),interpolation=cv2.INTER_CUBIC)
        cv2.rectangle(fr,(int((X0+Mg-ox)*1920/cw),int((Y0+Mg-oy)*1080/chh)),(int((X1+Mg-ox)*1920/cw),int((Y1+Mg-oy)*1080/chh)),(0,205,255),6,cv2.LINE_AA)
        if n<2: fr=cv2.addWeighted(fr,0.3,np.full_like(fr,255),0.7,0)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
files=[]; TL=[]; tl=0
for i,(k,a,b,sp) in enumerate(segs):
    out=f"x{i:03d}.mp4"; raw=f"xr{i:03d}.mp4"
    if k=="spot":
        kind,w,hold=SPOTS[a]; freeze(a,kind,f"{A}/{w}.wav",hold,raw); LEN=hold; ch=[]; cnt=counters(a,1,LEN,fixed=a)
    else:
        D=b-a; LEN=D/sp
        if sp==1: fc="[0:v]setpts=PTS-STARTPTS,fps=30,scale=1920:1080[v];[0:a]asetpts=PTS-STARTPTS[a]"
        else: fc="[0:v]setpts=2*(PTS-STARTPTS),minterpolate=fps=30:mi_mode=blend,scale=1920:1080,eq=saturation=1.25:contrast=1.08[v];[0:a]asetpts=PTS-STARTPTS,atempo=0.5,lowpass=f=3500,volume=1.3[a]"
        run(["-ss",f"{a:.3f}","-t",f"{D:.3f}","-i",G,"-filter_complex",fc,"-map","[v]","-map","[a]","-frames:v",str(round(LEN*30)),*ENC,raw])
        ch=[] if k=="intro" else caps(a,b,sp,LEN,[HOOK] if k=="hook" else LINES); cnt="" if k in ("hook","intro") else counters(a,sp,LEN)
    vid=raw
    if ch:
        json.dump(ch,open(f"xc{i:03d}.json","w")); subprocess.run(["python3",CL+"/depthcap.py",raw,f"xv{i:03d}.mp4",f"xc{i:03d}.json"],check=True,capture_output=True); vid=f"xv{i:03d}.mp4"
    fx="[0:v]null"+cnt
    if k=="hook": fx+=f",drawtext=fontfile={FONT}:text='MY 70 KILL GAME':x=(w-tw)/2:y=70:fontsize=96:fontcolor=white:borderw=8:bordercolor=black"
    # kill feed magnifier when 2+ kills land within 2.5 s inside this piece
    ks=[t for t in TK if a<=t<b]
    for t1,t2 in zip(ks,ks[1:]):
        if t2-t1<2.5 and k!="spot":
            m0=max(0,(t1-a)/sp+0.1); m1=min((t2-a)/sp+1.6,LEN-0.1)
            if m1-m0>0.4:
                fx+=(f"[b];[b]split[b1][b2];[b2]crop=560:160:0:562,eq=contrast=1.4:saturation=1.4,unsharp=5:5:1.0,scale=896:256:flags=lanczos,pad=908:268:6:6:color=0x29B6D8[mg];"
                     f"[b1][mg]overlay=24:H-h-24:enable='between(t,{m0:.2f},{m1:.2f})'")
            break
    if LEN<0.1: continue
    run(["-i",vid,"-i",raw,"-filter_complex",fx+"[v]","-map","[v]","-map","1:a",*ENC,"-shortest",out])
    d=dur(out); TL.append((round(tl,3),k,a,b)); tl+=d; files.append(out); print(out,k,round(a,2),round(b,2),round(d,2),flush=True)
ins=[x for f in files for x in ("-i",f)]; n=len(files)
fc="".join(f"[{i}:v]fps=30,scale=1920:1080,setsar=1,format=yuv420p[v{i}];[{i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}];" for i in range(n))
fc+="".join(f"[v{i}][a{i}]" for i in range(n))+f"concat=n={n}:v=1:a=1[v][a]"
run([*ins,"-filter_complex",fc,"-map","[v]","-map","[a]",*ENC,"bodyF.mp4"])
json.dump(TL,open('tlF.json','w'))
print('BODY',tl)
