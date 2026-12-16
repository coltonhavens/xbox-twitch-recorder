# OLD STREAM SNIPER MONTAGE (Colton, Dec 15 2026: "go back to older streams and find cool moments"): 13 sniper downs, 4 fights, Nov 16-28.
# windows come from .github/workflows/fetch-windows.yml (clipper/fetchjobs/2026-12-16_old_best.json), re-encoded to v/<id>.mp4 at 30 fps.
import json, subprocess, os, cv2, numpy as np
BL=60/140; FPS=30; CL="/home/claude/xbox-twitch-recorder/clipper"; FONT=CL+"/fonts/Inter-ExtraBold.otf"; MUS=CL+"/music/N2_dubstep_140bpm.mp3"
ENC="-c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2".split()
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
T=[]; beat=0; kills=0
def place(nb):
    global beat; t0=beat*BL; t1=(beat+nb)*BL; beat+=nb; return t0, round(t1*FPS)-round(t0*FPS)
def cnt(a,speed,K,n0,d):
    ev=[0]+[(k-a)/speed for k in K]+[d+1]
    s=f",drawbox=x=1590:y=420:w=300:h=170:color=black@0.55:t=fill,drawtext=fontfile={FONT}:text='DOWNS':x=1740-tw/2:y=432:fontsize=36:fontcolor=white"
    for i in range(len(ev)-1): s+=f",drawtext=fontfile={FONT}:text='{n0+i}':x=1740-tw/2:y=470:fontsize=104:fontcolor=0xFFCD00:borderw=6:bordercolor=black:enable='between(t,{ev[i]:.3f},{ev[i+1]-0.001:.3f})'"
    return s
def seg(out,src,a,nf,speed=1.0,K=(),mag=None,extra="",count=True):
    global kills; D=nf/FPS
    v=f"[0:v]trim=0:{D*speed+.1:.3f},setpts=(PTS-STARTPTS)/{speed},fps=30,scale=1920:1080:flags=lanczos"
    if mag: v+=(f",split[b][s];[s]crop=560:160:0:562,eq=contrast=1.4:saturation=1.5,unsharp=5:5:1.0,scale=896:256:flags=lanczos,pad=908:268:6:6:color=0x29B6D8[mg];"
                f"[b][mg]overlay=24:H-h-24:enable='between(t,{mag-a:.2f},{min(D-.03,mag-a+2.3):.2f})'")
    v+=extra+(cnt(a,speed,K,kills,D) if count else "")+"[v]"; kills+=len(K)
    au=f"[0:a]atrim=0:{D*speed:.3f},asetpts=PTS-STARTPTS"+("" if speed==1 else f",asetrate=48000*{speed},aresample=48000,lowpass=f=2500,volume=1.4")+f",apad,atrim=0:{D:.4f}[a]"
    run(["-ss",f"{a:.3f}","-i",src+".mp4","-filter_complex",v+";"+au,"-map","[v]","-map","[a]","-frames:v",str(nf),*ENC,out])
def add(f,t0,nf,a=None,marks=()): T.append({"f":f,"t":t0,"d":nf/FPS,"src":a,"marks":[(t0+m,l) for m,l in marks]})
SHOT=21.15
t0,nf=place(6); a=SHOT-.08-nf/FPS*.35
seg("tz.mp4","o04",a,nf,.35,extra=f",drawbox=x=0:y=0:w=iw:h=ih:color=white@0.9:t=fill:enable='gte(t,{nf/FPS-.07:.3f})'",count=False); add("tz.mp4",t0,nf,None,[(0,"IMPACT"),(.35,"BITE:HOOK")])
C=[("c1","o21",[(13.85,"DOWN!"),(17.13,"DOUBLE!")],13,17.35),("c2","o18",[(13.78,"LONGSHOT!"),(17.2,"DOUBLE!")],13,17.6),
   ("c3","o01",[(13.85,"ONE!"),(15.75,"TWO!")],9,16.0),("c4","o01",[(25.13,"THREE!"),(27.0,"FOUR!")],8,27.3),("c5","o01",[(39.25,"FIVE!")],12,None)]
for nm,src,K,nb,mg in C:
    t0,nf=place(nb); a=K[0][0]-2*BL
    seg(nm+".mp4",src,a,nf,K=[k for k,_ in K],mag=mg); add(nm+".mp4",t0,nf,a,[(k-a,"KILL:"+l) for k,l in K]); print(nm,round(a,2),round(a+nf/FPS,2),"t",round(t0,2))
sl0=SHOT-.35*2*BL; K=[(13.53,"ONE!"),(15.97,"TWO!"),(17.42,"THREE!")]
t0,nf=place(19); a=sl0-nf/FPS; seg("t1.mp4","o04",a,nf,K=[k for k,_ in K],mag=17.75); add("t1.mp4",t0,nf,a,[(k-a,"KILL:"+l) for k,l in K]); print("t1",a)
t0,nf=place(2); seg("t2a.mp4","o04",sl0,nf,.35); add("t2a.mp4",t0,nf)
run(["-ss",f"{SHOT-.07:.3f}","-i","o04.mp4","-frames:v","1","-vf","scale=1920:1080:flags=lanczos","frz.png"])
im=cv2.imread("frz.png"); cx,cy,rx,ry=975,535,62,72
m=np.zeros(im.shape[:2],np.uint8); cv2.ellipse(m,(cx,cy),(rx,ry),0,0,360,255,-1); m=cv2.GaussianBlur(m,(41,41),0).astype(np.float32)/255
g=cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR); o=(g*.38*(1-m[...,None])+cv2.convertScaleAbs(im,alpha=1.25,beta=10)*m[...,None]).astype(np.uint8)
cv2.ellipse(o,(cx,cy),(rx+8,ry+8),0,0,360,(60,60,255),4,cv2.LINE_AA)
for sx in (-1,1):
    for sy in (-1,1):
        x0=cx+sx*(rx+28); y0=cy+sy*(ry+28); cv2.line(o,(x0,y0),(x0-sx*42,y0),(0,205,255),7,cv2.LINE_AA); cv2.line(o,(x0,y0),(x0,y0-sy*42),(0,205,255),7,cv2.LINE_AA)
cv2.imwrite("lock.png",o); t0,nf=place(4)
fc=f"[0:v]scale=3840:2160,zoompan=z='1+1.1*min(1,on/{nf}*1.5)':x='max(0,min(iw-iw/zoom,{2*cx}-iw/zoom/2))':y='max(0,min(ih-ih/zoom,{2*cy}-ih/zoom/2))':d={nf}:s=1920x1080:fps=30,drawtext=fontfile={FONT}:text='NO SCOPE?':x=(w-tw)/2:y=h-250:fontsize=120:fontcolor=0xE62028:borderw=10:bordercolor=black:enable='gte(t,0.5)'[v]"
run(["-i","lock.png","-f","lavfi","-t",f"{nf/FPS:.3f}","-i","anullsrc=r=48000:cl=stereo","-filter_complex",fc,"-map","[v]","-map","1:a","-frames:v",str(nf),*ENC,"fz.mp4"]); add("fz.mp4",t0,nf)
t0,nf=place(5); FX=f",crop=w=1840:h=1035:x='40+28*sin(n*9)*between(t\\,0\\,0.28)':y='22+18*cos(n*11)*between(t\\,0\\,0.28)',scale=1920:1080,drawbox=x=0:y=0:w=iw:h=ih:color=white@0.85:t=fill:enable='lt(t,0.07)'"
seg("t2.mp4","o04",SHOT-.02,nf,.35,K=[SHOT],extra=FX); add("t2.mp4",t0,nf,None,[(.03,"BIG")])
a=SHOT-.02+nf/FPS*.35; t0,nf=place(8); seg("t3.mp4","o04",a,nf,mag=a+.3); add("t3.mp4",t0,nf,a)
TOT=beat*BL; json.dump(T,open("timeline.json","w"),indent=1); open("list.txt","w").write("".join(f"file '{x['f']}'\n" for x in T)); print("total",TOT,"kills",kills)
# ---- captions, cartoon events, mix ----
mk=lambda l:[m[0] for x in T for m in x["marks"] if m[1]==l][0]; X={x["f"]:x for x in T}; TH=mk("BIG"); FA=X["t2a.mp4"]["t"]; FZ=X["fz.mp4"]["t"]; c5=X["c5.mp4"]
W=[(0,.14,"SO"),(.14,.30,"THE"),(.30,.56,"SHOTS"),(.56,.74,"ARE"),(.74,.96,"HITTING"),(.96,1.30,"THERE.")]
B={"hook":mk("BITE:HOOK"),"real":c5["t"]+41.68-c5["src"]}
ch=[];ev=[];imp=[]
for x in T:
    for t,l in x["marks"]:
        if l.startswith("KILL:"):
            ch.append({"t0":t+.04,"t1":t+1.25,"role":"me","words":[[t+.04,t+1.2,l[5:]]]}); big=l[5:] not in("DOWN!","ONE!","LONGSHOT!"); ev.append([t,t+1.3,6 if big else 3,"SMOKED" if big else None]); imp.append(t)
        elif l=="BIG": ch.append({"t0":t+.04,"t1":t+2,"role":"me","words":[[t+.04,t+.2,"NO"],[t+.2,t+1.9,"SCOPE!"]]}); ev+=[[FA,t,8,None],[t,t+1.6,3,None],[t+1.6,t+4.5,4,"4 DOWN"]]; imp.append(t)
        elif l=="IMPACT": imp.append(t)
for at in B.values():
    for i in (0,3): q=W[i:i+3]; ch.append({"t0":at+q[0][0]-.05,"t1":at+q[-1][1]+(.5 if i else 0),"role":"me","words":[[at+p,at+r,w] for p,r,w in q]})
    t=at;k=0
    while t<at+1.3: ev.append([t,t+.11,1-k%2,None]); t+=.11;k+=1
    ev.append([at+1.3,at+2.1,4,None])
ch.sort(key=lambda c:c["t0"])
for i in range(len(ch)-1): ch[i]["t1"]=min(ch[i]["t1"],ch[i+1]["t0"]-.02)
json.dump(ch,open("chunks.json","w")); json.dump(ev,open("ev.json","w"))
run(["-ss","41.6","-t","1.5","-i","o01.mp4","-vn","-ac","1","-af","highpass=f=180,lowpass=f=5000,acompressor=threshold=-30dB:ratio=6:makeup=14dB,volume=4.5,afade=t=in:d=0.03,afade=t=out:st=1.4:d=0.1,alimiter=limit=0.9","b.wav"])
dk="+".join(f"between(t,{a-.15:.3f},{a+1.5:.3f})" for a in B.values()); NB=int((TH-96.05+57-0.5)/BL) if TH>39 else 0
NB=max(0,min(49,int(TH/BL)-34)); ms=96.05-TH
mv=f"if(between(t,{FA:.3f},{FZ:.3f}),0.42*(1-(t-{FA:.3f})/{FZ-FA:.3f}),if(between(t,{FZ:.3f},{TH:.3f}),0,if(gt({dk},0),0.03,if(lt(t,{TH:.3f}),0.42,0.8))))"
gv=f"if(gt({dk},0),0.05,if(between(t,{FZ:.3f},{TH:.3f}),0.3,0.8))"
fc=[f"[1:a]aresample=48000,asplit=2[m1][m2];[m1]atrim=start=13.73,asetpts=PTS-STARTPTS,atrim=0:{NB*BL:.4f}[mP];[m2]atrim=start={ms+NB*BL:.3f}:end={96.05+TOT-TH:.3f},asetpts=PTS-STARTPTS[mA]",
    f"[mP][mA]concat=n=2:v=0:a=1,volume='{mv}':eval=frame,afade=t=out:st={TOT-1:.2f}:d=1[mus]",f"[0:a]volume='{gv}':eval=frame[g]"]
args=["-i","game.mp4","-i",MUS]; ins=["[g]","[mus]"]; k=2
for at in B.values(): args+=["-i","b.wav"]; d=int((at-.08)*1000); fc.append(f"[{k}:a]aresample=48000,pan=stereo|c0=c0|c1=c0,volume=1.2,adelay={d}|{d}[v{k}]"); ins.append(f"[v{k}]"); k+=1
for t in imp: args+=["-ss","13.73","-t","0.45","-i",MUS]; d=int(t*1000); fc.append(f"[{k}:a]aresample=48000,afade=t=out:st=0.3:d=0.15,apad=pad_dur=0.8,aecho=0.8:0.6:180|360:0.4|0.25,volume={.9 if t in(TH,0) else .45},adelay={d}|{d}[i{k}]"); ins.append(f"[i{k}]"); k+=1
args+=["-ss","13.73","-t","1.2","-i",MUS]; d=int((TH-1.2)*1000); fc.append(f"[{k}:a]aresample=48000,areverse,afade=t=in:d=0.6,volume=0.8,adelay={d}|{d}[rv]"); ins.append("[rv]")
fc.append("".join(ins)+f"amix=inputs={len(ins)}:duration=first:normalize=0,alimiter=limit=0.97[a]")
print("TH",TH,"NB",NB,"music from",ms+NB*BL)
run(["-f","concat","-safe","0","-i","list.txt","-c:v","libx264","-preset","veryfast","-crf","16","-pix_fmt","yuv420p","-r","30","-c:a","aac","-b:a","192k","game.mp4"])
run([*args,"-filter_complex",";".join(fc),"-map","[a]","-c:a","pcm_s16le","mix.wav"])
json.dump({"B":B,"TH":TH,"TOT":TOT},open("m.json","w"))
