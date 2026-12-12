# Shotgun night highlight (Dec 11 streams): VOD 2955990978 (A) + 2956101972 (B). Times = VOD seconds.
# Each region was extracted once to /tmp/sgb/<R>.mkv (30fps 1080p) with OFF = VOD time of its first frame.
import json, subprocess, os, cv2, numpy as np
os.chdir("/tmp/sgb/b"); O=json.load(open("/tmp/sgb/off.json"))["OFF"]
FPS=30; BL=60/140; FONT="/home/claude/xbox-twitch-recorder/clipper/fonts/Inter-ExtraBold.otf"
ENC="-c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2".split()
BLEEP={"B1":[(1179.04,1179.34),(1182.5,1182.86)],"B4":[(2796.12,2796.26)]}
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
def magfc(m0,m1):
    return (f",split[base][src];[src]crop=560:220:0:575,eq=contrast=1.45:brightness=-0.12:saturation=1.5,unsharp=5:5:1.0,scale=952:374:flags=lanczos,pad=964:386:6:6:color=0x29B6D8,format=yuva420p,"
            f"fade=t=in:st={m0:.2f}:d=0.12:alpha=1,fade=t=out:st={m1-0.15:.2f}:d=0.15:alpha=1[mg];[base][mg]overlay=24:H-h-24:enable='between(t,{m0:.2f},{m1:.2f})'")
def seg2(out,R,a,nf,speed=1.0,mag=None,extra=""):
    src=nf/FPS*speed
    v=f"[0:v]trim=start=0:duration={src+0.1:.3f},setpts=(PTS-STARTPTS)/{speed},fps=30"+(magfc(*mag) if mag else "")+extra+"[v]"
    au=f"[0:a]atrim=0:{src:.3f},asetpts=PTS-STARTPTS"
    bl=[(x,y) for x,y in BLEEP.get(R,[]) if a<y and x<a+src]
    for x,y in bl: au+=f",volume=enable='between(t,{max(x,a)-a:.3f},{min(y,a+src)-a:.3f})':volume=0"
    if speed!=1: au+=f",asetrate=48000*{speed},aresample=48000,lowpass=f=2500,volume=1.4"
    au+=f",apad,atrim=0:{nf/FPS:.4f}[a0]"
    fc=v+";"+au
    if bl:
        en="+".join(f"between(t,{(max(x,a)-a)/speed:.3f},{(min(y,a+src)-a)/speed:.3f})" for x,y in bl)
        fc+=f";sine=f=1000:d={nf/FPS:.3f}:sample_rate=48000,volume=0.22,volume='if({en},1,0)':eval=frame,aformat=channel_layouts=stereo[bp];[a0][bp]amix=inputs=2:normalize=0[a]"
    else: fc+=";[a0]anull[a]"
    run(["-ss",f"{a-O[R]:.3f}","-i",f"/tmp/sgb/{R}.mkv","-filter_complex",fc,"-map","[v]","-map","[a]","-frames:v",str(nf),*ENC,out])
T=[]; beat=0
def place(nb):
    global beat; t0=beat*BL; t1=(beat+nb)*BL; beat+=nb
    return t0, round(t1*FPS)-round(t0*FPS)
def add(f,t0,nf,tag,marks=(),src=None,R=None):
    T.append({"f":f,"t":round(t0,3),"d":round(nf/FPS,3),"tag":tag,"src":src,"R":R,"marks":[(round(t0+m,3),lab) for m,lab in marks]})
FX=lambda T0:(f",crop=w=1840:h=1035:x='40+28*sin(n*9)*between(t\\,{T0:.3f}\\,{T0+0.25:.3f})':y='22+18*cos(n*11)*between(t\\,{T0:.3f}\\,{T0+0.25:.3f})',scale=1920:1080"
    f",drawbox=x=0:y=0:w=iw:h=ih:color=white@0.85:t=fill:enable='between(t,{T0:.3f},{T0+0.07:.3f})'")
def still(out,img,nf,z1,cx,cy,extra=""):
    fc=(f"[0:v]scale=3840:2160,zoompan=z='1+{z1-1}*on/{nf}':x='max(0,min(iw-iw/zoom,{cx*2}-iw/zoom/2))*min(1,on/{nf}*1.6)+(iw/2-iw/zoom/2)*max(0,1-on/{nf}*1.6)':"
        f"y='max(0,min(ih-ih/zoom,{cy*2}-ih/zoom/2))*min(1,on/{nf}*1.6)+(ih/2-ih/zoom/2)*max(0,1-on/{nf}*1.6)':d={nf}:s=1920x1080:fps=30{extra}[v]")
    run(["-loop","1","-t",f"{nf/FPS+1:.3f}","-i",img,"-f","lavfi","-t",f"{nf/FPS:.3f}","-i","anullsrc=r=48000:cl=stereo","-filter_complex",fc,"-map","[v]","-map","1:a","-frames:v",str(nf),*ENC,out])
K1,K2,K3=4167.45,4168.35,4170.93   # Ship triple: shotgun, shotgun, quickscope (kill feed checked)
# 1 TEASE
t0,nf=place(6); a=K2-0.04-nf/FPS*0.35
seg2("tz.mp4","A2",a,nf,speed=0.35,extra=f",drawbox=x=0:y=0:w=iw:h=ih:color=white@0.9:t=fill:enable='gte(t,{nf/FPS-0.07:.3f})'")
add("tz.mp4",t0,nf,"TEASE",[(0,"IMPACT"),(0.3,"BITE:HOOK")])
# 2 clips: name, region, shot times, labels, beats, extra marks
C=[("c1","A1",[3992.53],["BLASTED!"],6,[]),
   ("c2","A6",[4244.26],["POINT BLANK"],5,[]),
   ("c3","B1",[1180.74],["GET OUTTA HERE"],10,[]),
   ("c4","A3",[4787.35],["CLAPPED"],5,[]),
   ("c5","A7",[5852.45],["ONE PUMP"],5,[]),
   ("c6","A5",[5379.05],["SMOKED"],5,[])]
def clip(nm,R,K,labs,nb,ex,pre=3):
    t0,nf=place(nb); d=nf/FPS; a=K[0]-pre*BL
    m0=K[-1]-a+0.3; m1=min(d-0.05,K[-1]-a+2.4); mag=(m0,m1) if m1-m0>0.5 else None
    seg2(nm+".mp4",R,a,nf,mag=mag)
    mk=[(k-a,"KILL:"+l) for k,l in zip(K,labs)]+[(t-a,l) for t,l in ex]
    print(nm,R,round(a,2),"->",round(a+d,2),"t",round(t0,2)); add(nm+".mp4",t0,nf,nm,mk,src=a,R=R)
for c in C[:3]: clip(*c)
# 3 the 1v1 story (stream B, Search and Destroy): teammate hype, his shotgun kill, then he loses the duel
t0,nf=place(9); seg2("b4a.mp4","B4",2794.45,nf); add("b4a.mp4",t0,nf,"hype talk",src=2794.45,R="B4")
clip("b4b","B4",[2802.85],["SHOTTY!"],15,[],pre=2.6)
clip("b4c","B4",[2824.45],[],5,[(2824.5,"DEATH")])
for c in C[3:]: clip(*c)
# 4 FINISH: walk-in with kill 1, slow-mo, freeze lock-on on Gods_angel135, drop on kill 2, real time to the quickscope
sl0=K2-0.35*2*BL
t0,nf=place(8); a=sl0-nf/FPS; seg2("t1.mp4","A2",a,nf); add("t1.mp4",t0,nf,"walk-in",[(K1-a,"KILL:ONE")],src=a,R="A2")
t0,nf=place(2); seg2("t2a.mp4","A2",sl0,nf,speed=0.35); add("t2a.mp4",t0,nf,"slow-mo into lock")
run(["-ss",f"{K2-0.06-O['A2']:.3f}","-i","/tmp/sgb/A2.mkv","-frames:v","1","frz.png"])
im=cv2.imread("frz.png"); H,Wd=im.shape[:2]; cx,cy,rx,ry=960,520,125,160
m=np.zeros((H,Wd),np.uint8); cv2.ellipse(m,(cx,cy),(rx,ry),0,0,360,255,-1); m=cv2.GaussianBlur(m,(61,61),0).astype(np.float32)/255
g=cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR)
o=((g*0.38)*(1-m[...,None])+cv2.convertScaleAbs(im,alpha=1.25,beta=10)*m[...,None]).astype(np.uint8)
gl=np.zeros_like(o); cv2.ellipse(gl,(cx,cy),(rx+10,ry+10),0,0,360,(40,40,255),14,cv2.LINE_AA); gl=cv2.GaussianBlur(gl,(0,0),9); o=cv2.add(cv2.add(o,gl),gl)
cv2.ellipse(o,(cx,cy),(rx+10,ry+10),0,0,360,(60,60,255),4,cv2.LINE_AA)
for sx in (-1,1):
    for sy in (-1,1):
        x0=cx+sx*(rx+40); y0=cy+sy*(ry+40)
        cv2.line(o,(x0,y0),(x0-sx*70,y0),(0,205,255),8,cv2.LINE_AA); cv2.line(o,(x0,y0),(x0,y0-sy*70),(0,205,255),8,cv2.LINE_AA)
cv2.imwrite("frz_lock.png",o)
t0,nf=place(4); still("fz.mp4","frz_lock.png",nf,1.12,cx,cy); add("fz.mp4",t0,nf,"FREEZE lock-on")
t0,nf=place(5); seg2("t2.mp4","A2",K2-0.02,nf,speed=0.35,mag=(0.9,2.1),extra=FX(0.03)); add("t2.mp4",t0,nf,"slow-mo kill 2",[(0.03,"BIG:DOUBLE")])
a3=K2-0.02+nf/FPS*0.35; t0,nf=place(12); seg2("t3.mp4","A2",a3,nf,mag=(K3-a3+0.25,K3-a3+2.4),extra=FX(K3-a3))
add("t3.mp4",t0,nf,"real time to quickscope",[(K3-a3,"BIG:TRIPLE")],src=a3,R="A2")
# 5 end card
t0,nf=place(8)
run(["-ss",f"{a3+nf/FPS-O['A2']:.3f}","-i","/tmp/sgb/A2.mkv","-f","lavfi","-t","5","-i","anullsrc=r=48000:cl=stereo","-filter_complex",
     f"[0:v]trim=end_frame=1,loop=loop={nf}:size=1:start=0,fps=30,eq=brightness=-0.25:saturation=0.4,gblur=sigma=6,"
     f"drawtext=fontfile={FONT}:text='SHOTGUN':x=(w-tw)/2:y=330:fontsize=190:fontcolor=0xFFCD00:borderw=12:bordercolor=black:enable='gte(t,0.2)',"
     f"drawtext=fontfile={FONT}:text='NIGHT':x=(w-tw)/2:y=540:fontsize=190:fontcolor=white:borderw=12:bordercolor=black:enable='gte(t,0.45)',"
     f"drawtext=fontfile={FONT}:text='MrHype420':x=(w-tw)/2:y=800:fontsize=80:fontcolor=0x39FF14:borderw=8:bordercolor=black:enable='gte(t,0.8)',"
     f"trim=end_frame={nf},fade=t=out:st={nf/30-0.7:.2f}:d=0.7[v]","-map","[v]","-map","1:a","-frames:v",str(nf),*ENC,"a.mp4"])
add("a.mp4",t0,nf,"end card")
json.dump(T,open("timeline.json","w"),indent=1)
open("list.txt","w").write("".join(f"file '{x['f']}'\n" for x in T))
print("total",round(beat*BL,3))
