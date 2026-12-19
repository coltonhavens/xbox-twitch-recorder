# FULL GAME HYPE EDIT, config-driven (Dec 16 2026; Dec 19: kill clip may carry a 5th item ["bite", G time] = his real line inside that clip). usage: python3 hype.py NAME   (hype_NAME.json next to it; works in ./h_NAME)
# same look as dec14_killblock_bestplay build/post/compose: tease -> banner -> kill clips on the 140 BPM grid -> slow-mo, lock-on freeze,
# drop on the finish shot -> tail -> MY GAME card. All game times are G seconds of one extracted G.mp4.
import json, subprocess, os, math, sys, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
W="/home/claude/w"; NAME=sys.argv[1]; C=json.load(open(f"{W}/hype_{NAME}.json")); G=f"{W}/{C['game']}/G.mp4"
O=f"{W}/h_{NAME}"; os.makedirs(O,exist_ok=True); os.chdir(O)
CL="/home/claude/xbox-twitch-recorder/clipper"; MUS=CL+"/music/N2_dubstep_140bpm.mp3"; FONT=CL+"/fonts/Inter-ExtraBold.otf"
FPS=30; BL=60/140; ENC="-c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2".split()
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
def magfc(m0,m1):
    return (f",split[base][src];[src]crop=560:170:0:560,eq=contrast=1.45:brightness=-0.08:saturation=1.5,unsharp=5:5:1.0,scale=952:289:flags=lanczos,pad=964:301:6:6:color=0x29B6D8,format=yuva420p,"
            f"fade=t=in:st={m0:.2f}:d=0.12:alpha=1,fade=t=out:st={m1-0.15:.2f}:d=0.15:alpha=1[mg];[base][mg]overlay=24:H-h-24:enable='between(t,{m0:.2f},{m1:.2f})'")
def seg2(out,a,nf,speed=1.0,mag=None,extra=""):
    s=nf/FPS*speed
    v=f"[0:v]trim=start=0:duration={s+0.1:.3f},setpts=(PTS-STARTPTS)/{speed},fps=30,scale=1920:1080:flags=lanczos"+(magfc(*mag) if mag else "")+extra+"[v]"
    au=f"[0:a]atrim=0:{s:.3f},asetpts=PTS-STARTPTS"+("" if speed==1 else f",asetrate=48000*{speed},aresample=48000,lowpass=f=2500,volume=1.4")+f",apad,atrim=0:{nf/FPS:.4f}[a]"
    run(["-ss",f"{a:.3f}","-t",f"{s+1:.3f}","-i",G,"-filter_complex",v+";"+au,"-map","[v]","-map","[a]","-frames:v",str(nf),*ENC,out])
T=[]; beat=0
def place(nb):
    global beat; t0=beat*BL; t1=(beat+nb)*BL; beat+=nb; return t0, round(t1*FPS)-round(t0*FPS)
def add(f,t0,nf,marks=(),src=None): T.append({"f":f,"t":t0,"d":nf/FPS,"src":src,"marks":[(t0+m,lab) for m,lab in marks]})
FX=lambda T0:(f",crop=w=1840:h=1035:x='40+28*sin(n*9)*between(t\\,{T0:.3f}\\,{T0+0.25:.3f})':y='22+18*cos(n*11)*between(t\\,{T0:.3f}\\,{T0+0.25:.3f})',scale=1920:1080"
    f",drawbox=x=0:y=0:w=iw:h=ih:color=white@0.85:t=fill:enable='between(t,{T0:.3f},{T0+0.07:.3f})'")
SHOT=C["shot"]
# 1 tease
t0,nf=place(C.get("tease_beats",6)); a=SHOT-0.05-nf/FPS*0.35
seg2("tz.mp4",a,nf,speed=0.35,extra=f",drawbox=x=0:y=0:w=iw:h=ih:color=white@0.9:t=fill:enable='gte(t,{nf/FPS-0.07:.3f})'")
add("tz.mp4",t0,nf,[(0,"IMPACT"),(0.25,"BITE:hook")])
if C.get("banner"):
    t0,nf=place(C["banner"][1]); seg2("bp.mp4",C["banner"][0],nf); add("bp.mp4",t0,nf,[(0,"IMPACT")])
# 2 kill clips: [[ [shot,label],... ], end, hard_end, mag]; three beats before the first shot, whole beats long
def kclip(i,K,end,hard,mg,bite=None,pre=3):
    a=K[0][0]-pre*BL; nb=max(pre+2,math.ceil((end-a)/BL-0.15))
    while a+nb*BL>hard: nb-=1
    t0,nf=place(nb); d=nf/FPS; m0=K[-1][0]-a+0.3; m1=min(d-0.05,m0+2.4)
    seg2(f"k{i}.mp4",a,nf,mag=(m0,m1) if mg and m1-m0>0.5 else None)
    add(f"k{i}.mp4",t0,nf,[(k-a,"KILL:"+l) for k,l in K]+([(bite[1]-a,"BITE:"+bite[0])] if bite else []),src=a); print(f"k{i} G {a:.2f}->{a+d:.2f} out {t0:.2f}")
for i,x in enumerate(C["clips"]):
    if x[0]=="death":
        t0,nf=place(x[2]); seg2(f"k{i}.mp4",x[1],nf); add(f"k{i}.mp4",t0,nf,[(0.3,"DEATH")],src=x[1])
    elif x[0]=="say":                                    # ["say", start, beats, bite name, seconds into the piece]: real line over its own footage
        t0,nf=place(x[2]); seg2(f"k{i}.mp4",x[1],nf); add(f"k{i}.mp4",t0,nf,[(x[4],"BITE:"+x[3])],src=x[1])
    else: kclip(i,*x)
for i,x in enumerate(C["finish_pre"]): kclip(f"f{i}",*x)
# 3 finish: run-up -> slow-mo 2 beats -> freeze 4 beats -> drop, slow-mo 5 beats -> tail
sl0=SHOT-0.06-0.35*2*BL; nb=max(2,math.ceil((sl0-C["runup"])/BL)); t0,nf=place(nb); a=sl0-nf/FPS
seg2("t1.mp4",a,nf); add("t1.mp4",t0,nf,[(k-a,"KILL:"+l) for k,l in C["runup_kills"]],src=a)
t0,nf=place(2); seg2("t2a.mp4",sl0,nf,speed=0.35); add("t2a.mp4",t0,nf); FA=t0
run(["-ss",f"{C['freeze'][0]:.3f}","-i",G,"-frames:v","1","-vf","scale=1920:1080:flags=lanczos","frz.png"])
im=cv2.imread("frz.png"); H,Wd=im.shape[:2]; cx,cy,rx,ry=C["freeze"][1:]
m=np.zeros((H,Wd),np.uint8); cv2.ellipse(m,(cx,cy),(rx,ry),0,0,360,255,-1); m=cv2.GaussianBlur(m,(61,61),0).astype(np.float32)/255
g=cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR)
o=((g*0.38)*(1-m[...,None])+cv2.convertScaleAbs(im,alpha=1.2,beta=5)*m[...,None]).astype(np.uint8)
gl=np.zeros_like(o); cv2.ellipse(gl,(cx,cy),(rx+10,ry+10),0,0,360,(40,40,255),14,cv2.LINE_AA); o=cv2.add(cv2.add(o,cv2.GaussianBlur(gl,(0,0),9)),cv2.GaussianBlur(gl,(0,0),9))
cv2.ellipse(o,(cx,cy),(rx+10,ry+10),0,0,360,(60,60,255),4,cv2.LINE_AA)
for sx in (-1,1):
    for sy in (-1,1):
        x0=cx+sx*(rx+40); y0=cy+sy*(ry+40); cv2.line(o,(x0,y0),(x0-sx*70,y0),(0,205,255),8,cv2.LINE_AA); cv2.line(o,(x0,y0),(x0,y0-sy*70),(0,205,255),8,cv2.LINE_AA)
cv2.imwrite("frz_lock.png",o)
t0,nf=place(4); FZ=t0; z1=1.2
run(["-loop","1","-t",f"{nf/FPS+1:.3f}","-i","frz_lock.png","-f","lavfi","-t",f"{nf/FPS:.3f}","-i","anullsrc=r=48000:cl=stereo","-filter_complex",
  f"[0:v]scale=3840:2160,zoompan=z='1+{z1-1}*on/{nf}':x='max(0,min(iw-iw/zoom,{cx*2}-iw/zoom/2))*min(1,on/{nf}*1.6)+(iw/2-iw/zoom/2)*max(0,1-on/{nf}*1.6)':y='max(0,min(ih-ih/zoom,{cy*2}-ih/zoom/2))*min(1,on/{nf}*1.6)+(ih/2-ih/zoom/2)*max(0,1-on/{nf}*1.6)':d={nf}:s=1920x1080:fps=30[v]",
  "-map","[v]","-map","1:a","-frames:v",str(nf),*ENC,"fz.mp4"])
add("fz.mp4",t0,nf,[(0.12,"BITE:freeze")])
t0,nf=place(5); seg2("t2.mp4",SHOT-0.03,nf,speed=0.35,extra=FX(0.06)); add("t2.mp4",t0,nf,[(0.06,"BIG")]+[((g_-(SHOT-0.03))/0.35,"KILL:"+w_) for g_,w_ in C.get("big2",[])])
a3=SHOT-0.03+nf/FPS*0.35; nb=math.floor((C["tail"]-a3)/BL); t0,nf=place(nb); d=nf/FPS
seg2("t3.mp4",a3,nf,mag=(0.1,min(d-0.05,C.get("tail_mag_end",2.4))) if C.get("tail_mag") else None); add("t3.mp4",t0,nf,[(0.1,"BITE:tail")],src=a3)
# 4 MY GAME card over the game's own scoreboard
card=Image.new("RGBA",(1920,1080),(0,0,0,0)); dr=ImageDraw.Draw(card); x0,y0,w,h=1100,150,740,125+96*len(C["card"])+35
dr.rounded_rectangle((x0,y0,x0+w,y0+h),28,fill=(8,10,14,228),outline=(41,182,216,255),width=5)
tf=ImageFont.truetype(FONT,58); f=ImageFont.truetype(FONT,48); sm=ImageFont.truetype(FONT,32); dr.text((x0+40,y0+30),"MY GAME",font=tf,fill=(255,255,255,255)); y=y0+125
for k,v,c in C["card"]:
    dr.text((x0+40,y+6),k,font=sm,fill=(190,190,190,255)); vw=dr.textlength(v,font=f); dr.text((x0+w-40-vw,y-6),v,font=f,fill=tuple(c)+(255,),stroke_width=3,stroke_fill=(0,0,0,255)); y+=96
card.save("stats.png"); t0,nf=place(11); CARD=t0
run(["-ss",str(C["board"]),"-i",G,"-loop","1","-t","6","-i","stats.png","-f","lavfi","-t","6","-i","anullsrc=r=48000:cl=stereo","-filter_complex",
  f"[0:v]trim=end_frame=1,scale=3840:2160,loop=loop={nf}:size=1:start=0,zoompan=z='1+0.05*on/{nf}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=30,trim=end_frame={nf}[b];[1:v]format=rgba,fade=t=in:st=0.6:d=0.4:alpha=1[o];[b][o]overlay=0:0:shortest=1,fade=t=out:st={nf/30-0.8:.2f}:d=0.8[v]",
  "-map","[v]","-map","2:a","-frames:v",str(nf),"-shortest",*ENC,"card.mp4"])
add("card.mp4",t0,nf,[(0.5,"BITE:card")]); TOT=beat*BL
json.dump(T,open("timeline.json","w"),indent=1); open("list.txt","w").write("".join(f"file '{x['f']}'\n" for x in T))
# ---- captions, cartoon, soundbites
mark=lambda lab:[m[0] for x in T for m in x["marks"] if m[1]==lab][0]; TH=mark("BIG"); ch=[]; ev=[]; imp=[]
for x in T:
    first=True
    for t,l in x["marks"]:
        if l.startswith("KILL:") or l=="BIG":
            ws=(l[5:] if l!="BIG" else C["big"]).split()
            ch.append({"t0":t+0.03,"t1":t+1.45,"role":"me","words":[[t+0.03+i*0.15,t+0.2+i*0.15,s] for i,s in enumerate(ws)]})
            if l=="BIG": ev+=[[FA,t,8,None],[t,t+1.4,3,None],[t+1.4,t+3.0,4,"GG"]]; imp.append(t)
            elif l=="KILL:LAST ALIVE": ev.append([t,t+0.85,8,None])
            elif first and not x["f"].startswith("kf"): ev.append([t,t+1.2,3,None]); first=False
            else: ev.append([t,t+1.5,6,"SMOKED"]); imp.append(t)
        elif l=="DEATH": ev.append([t,t+2.2,5,None])
        elif l=="IMPACT": imp.append(t); ev.append([t,t+1.3,3,None])
imp.append(CARD); B={}
for n,b in C["bites"].items():
    at=mark("BITE:"+n)+b.get("delay",0); ws=[[a-b["s"],e-b["s"],w] for w,a,e in b["words"]]; dd=b["d"]; B[n]=(b,at,dd)
    for i in range(0,len(ws),2):
        q=ws[i:i+2]; ch.append({"t0":at+q[0][0]-0.05,"t1":at+q[-1][1]+0.3,"role":"me","bite":1,"words":[[at+a,at+e,w] for a,e,w in q]})
    k=0
    for a,e,w in ws:
        t=at+a
        while t<at+e: ev.append([t,min(t+0.11,at+e),1 if k%2==0 else 0,None]); t+=0.11; k+=1
    ev.append([at+dd,at+dd+0.8,4,None])
    bl=b.get("bleep"); af=f"highpass=f=180,lowpass=f=5000,acompressor=threshold=-30dB:ratio=6:makeup=14dB,volume=4.5,afade=t=in:d=0.03,afade=t=out:st={dd-0.06:.2f}:d=0.06"
    run(["-ss",str(b["s"]),"-t",str(dd),"-i",f"{W}/{b['src']}","-vn","-ac","1","-ar","48000","-af",af,f"b_{n}.wav"])
    if bl:
        p,q=bl[0]-b["s"],bl[1]-b["s"]
        run(["-i",f"b_{n}.wav","-filter_complex",f"[0:a]volume='if(between(t,{p:.3f},{q:.3f}),0,1)':eval=frame[v];sine=f=1000:r=48000:d={dd},volume='if(between(t,{p:.3f},{q:.3f}),0.7,0)':eval=frame[s];[v][s]amix=inputs=2:normalize=0:duration=first","bb.wav"]); os.replace("bb.wav",f"b_{n}.wav")
ch.sort(key=lambda c:c["t0"])
for i in range(len(ch)-1): ch[i]["t1"]=min(ch[i]["t1"],ch[i+1]["t0"]-0.02)
ev.sort(key=lambda e:e[0]); json.dump(ch,open("chunks.json","w")); json.dump(ev,open("ev.json","w"))
run(["-f","concat","-safe","0","-i","list.txt","-c:v","libx264","-preset","veryfast","-crf","16","-pix_fmt","yuv420p","-r","30","-c:a","aac","-b:a","192k","-ar","48000","-ac","2","game.mp4"])
subprocess.run(["python3",CL+"/depthcap.py","game.mp4","cap.mp4","chunks.json"],check=True,stdout=subprocess.DEVNULL)
# cartoon
NF=int(TOT*FPS); BW,BH,S=420,470,360; faces={i:Image.open(f"{CL}/kit/k{i}.png").convert("RGBA").resize((S,S),Image.LANCZOS) for i in range(9)}
f30=ImageFont.truetype(FONT,30); f44=ImageFont.truetype(FONT,44); cache={}
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgba","-s",f"{BW}x{BH}","-r","30","-i","-","-c:v","qtrle","avatar.mov"],stdin=subprocess.PIPE)
for n in range(NF):
    t=n/FPS; st=(0,None,None)
    for a,e,fc_,lab in ev:
        if a<=t<e: st=(fc_,lab,a)
    fid,lab,ts=st; sc=1.0
    if ts is not None and (t-ts)/0.22<1: k=(t-ts)/0.22; sc=1.0+0.16*(1-k)*np.cos(k*np.pi*1.5)
    key=(fid,lab,round(sc,3))
    if key not in cache:
        im=Image.new("RGBA",(BW,BH),(0,0,0,0)); fc_=faces[fid]
        if sc!=1.0: fc_=fc_.resize((int(S*sc),int(S*sc)),Image.BILINEAR)
        im.alpha_composite(fc_,((BW-fc_.width)//2,max(0,BH-60-fc_.height+int((S*sc-S)*0.3)))); d=ImageDraw.Draw(im); tw=d.textlength("MrHype420",font=f30)
        d.text(((BW-tw)/2,BH-52),"MrHype420",font=f30,fill=(57,255,20,255),stroke_width=5,stroke_fill=(0,0,0,255))
        if lab: lw=d.textlength(lab,font=f44); d.text(((BW-lw)/2,8),lab,font=f44,fill=(255,205,0,255),stroke_width=6,stroke_fill=(0,0,0,255))
        cache[key]=im.tobytes()
    p.stdin.write(cache[key])
p.stdin.close(); p.wait()
# ---- mix: N2 13.73 s onward first (max 43 s of it), then the build so the 96.05 drop lands on the finish, then loop back to 13.73
WB=[(at-0.08,at+dd+0.1) for b,at,dd in B.values()]; duck="+".join(f"between(t,{a:.3f},{e:.3f})" for a,e in WB)
NB=max(8,round((TH-22)/BL/4)*4); ms=96.05-TH
mv=(f"if(between(t,{FA:.3f},{FZ:.3f}),0.42*(1-(t-{FA:.3f})/{FZ-FA:.3f}),if(between(t,{FZ:.3f},{TH-0.02:.3f}),0,if(gt({duck},0),0.03,if(lt(t,{TH:.3f}),0.42,if(lt(t,{TH+8*BL:.3f}),0.85,0.5)))))")
gv=f"if(gt({duck},0),0.04,if(between(t,{FZ:.3f},{TH:.3f}),0.3,0.8))"
fc=[f"[1:a]aresample=48000,asplit=2[m1][m2];[m1]atrim=start=13.73,asetpts=PTS-STARTPTS,atrim=0:{NB*BL:.4f}[mP];[m2]atrim=start={ms+NB*BL:.3f},asetpts=PTS-STARTPTS,atrim=0:{TH+16*BL-NB*BL:.4f}[mA]",
    "[2:a]aresample=48000,atrim=start=13.73,asetpts=PTS-STARTPTS[mB]",f"[mP][mA][mB]concat=n=3:v=0:a=1,volume='{mv}':eval=frame,afade=t=out:st={TOT-1.6:.2f}:d=1.6[mus]",f"[0:a]volume='{gv}':eval=frame[g]"]
ins=["[g]","[mus]"]; args=["-i","game.mp4","-i",MUS,"-i",MUS]; k=3
for n,(b,at,dd) in B.items():
    args+=["-i",f"b_{n}.wav"]; m_=int(at*1000); fc.append(f"[{k}:a]pan=stereo|c0=c0|c1=c0,volume={b.get('gain',1.8)},adelay={m_}|{m_}[v{k}]"); ins.append(f"[v{k}]"); k+=1
for t in imp:
    args+=["-ss","13.73","-t","0.45","-i",MUS]; m_=int(t*1000)
    fc.append(f"[{k}:a]aresample=48000,afade=t=out:st=0.3:d=0.15,apad=pad_dur=0.8,aecho=0.8:0.6:180|360:0.4|0.25,volume=0.9,adelay={m_}|{m_}[i{k}]"); ins.append(f"[i{k}]"); k+=1
args+=["-ss","13.73","-t","1.2","-i",MUS]; m_=int((TH-1.2)*1000); fc.append(f"[{k}:a]aresample=48000,areverse,afade=t=in:d=0.6,volume=0.8,adelay={m_}|{m_}[rv]"); ins.append("[rv]")
fc.append("".join(ins)+f"amix=inputs={len(ins)}:duration=first:normalize=0,alimiter=limit=0.97[a]")
run([*args,"-filter_complex",";".join(fc),"-map","[a]","-c:a","pcm_s16le","mix.wav"])
run(["-i","cap.mp4","-i","avatar.mov","-i","mix.wav","-filter_complex",f"[0:v][1:v]overlay=W-w-20:H-h-10:enable='lt(t,{CARD:.3f})',format=yuv420p[v]","-map","[v]","-map","2:a",
  "-c:v","libx264","-preset","medium","-b:v","8M","-maxrate","9M","-bufsize","16M","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","final_16x9.mp4"])
h1,h2=C["headline"]
run(["-i","final_16x9.mp4","-filter_complex","[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.15[bg];[b]scale=1080:-2[fg];[bg][fg]overlay=0:(H-h)/2,"
  f"drawtext=fontfile={FONT}:text='{h1}':x=(w-tw)/2:y=330:fontsize=86:fontcolor=white:borderw=8:bordercolor=black,drawtext=fontfile={FONT}:text='{h2}':x=(w-tw)/2:y=430:fontsize={C.get('h2size',124)}:fontcolor=0xFFCD00:borderw=9:bordercolor=black,"
  f"drawtext=fontfile={FONT}:text='MrHype420':x=(w-tw)/2:y=1480:fontsize=64:fontcolor=0x39FF14:borderw=7:bordercolor=black[v]","-map","[v]","-map","0:a","-c:v","libx264","-preset","medium","-b:v","7M","-maxrate","8M","-bufsize","14M","-pix_fmt","yuv420p","-c:a","copy","final_vertical.mp4"])
json.dump({"TH":TH,"TOT":TOT,"FZ":FZ,"CARD":CARD,"WB":WB},open("info.json","w")); print("DONE",NAME,"total",round(TOT,2),"finish shot",round(TH,2),"bites",[(n,round(b[1],2)) for n,b in B.items()])
