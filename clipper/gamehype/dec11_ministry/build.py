# VOD 2955678543 (Dec 11 stream) Game 1: Domination on Ministry, VICTORY 200-187. Finish = collateral double (shot G 381.03).
# Times are G = VOD seconds (G.mp4 = first 592 s of the VOD, re-encoded once at 30 fps). Shot times from audio onsets + frame check.
import json, subprocess, os, cv2, numpy as np
W="/home/claude/w/2955678543"; os.chdir(W+"/b")
FPS=30; BL=60/140; FONT="/home/claude/xbox-twitch-recorder/clipper/fonts/Inter-ExtraBold.otf"; G=W+"/G.mp4"
ENC="-c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2".split()
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
def magfc(m0,m1):  # kill feed of this stream sits at 1080p y~555-775
    return (f",split[base][src];[src]crop=560:220:0:555,eq=contrast=1.45:brightness=-0.12:saturation=1.5,unsharp=5:5:1.0,scale=952:374:flags=lanczos,pad=964:386:6:6:color=0x29B6D8,format=yuva420p,"
            f"fade=t=in:st={m0:.2f}:d=0.12:alpha=1,fade=t=out:st={m1-0.15:.2f}:d=0.15:alpha=1[mg];[base][mg]overlay=24:H-h-24:enable='between(t,{m0:.2f},{m1:.2f})'")
def seg2(out,a,nf,speed=1.0,mag=None,extra=""):
    src=nf/FPS*speed
    v=f"[0:v]trim=start=0:duration={src+0.1:.3f},setpts=(PTS-STARTPTS)/{speed},fps=30,scale=1920:1080:flags=lanczos"+(magfc(*mag) if mag else "")+extra+"[v]"
    if speed==1: au=f"[0:a]atrim=0:{src:.3f},asetpts=PTS-STARTPTS"
    else: au=f"[0:a]atrim=0:{src:.3f},asetpts=PTS-STARTPTS,asetrate=48000*{speed},aresample=48000,lowpass=f=2500,volume=1.4"
    au+=f",apad,atrim=0:{nf/FPS:.4f}[a]"
    run(["-ss",f"{a:.3f}","-i",G,"-filter_complex",v+";"+au,"-map","[v]","-map","[a]","-frames:v",str(nf),*ENC,out])
T=[]; beat=0
def place(nb):
    global beat; t0=beat*BL; t1=(beat+nb)*BL; beat+=nb
    return t0, round(t1*FPS)-round(t0*FPS)
def add(f,t0,nf,tag,marks=(),src=None):
    T.append({"f":f,"t":round(t0,3),"d":round(nf/FPS,3),"tag":tag,"src":src,"marks":[(round(t0+m,3),lab) for m,lab in marks]})
FX=lambda T0:(f",crop=w=1840:h=1035:x='40+28*sin(n*9)*between(t\\,{T0:.3f}\\,{T0+0.25:.3f})':y='22+18*cos(n*11)*between(t\\,{T0:.3f}\\,{T0+0.25:.3f})',scale=1920:1080"
    f",drawbox=x=0:y=0:w=iw:h=ih:color=white@0.85:t=fill:enable='between(t,{T0:.3f},{T0+0.07:.3f})'")
def still(out,img,nf,z1,cx,cy,extra=""):
    fc=(f"[0:v]scale=3840:2160,zoompan=z='1+{z1-1}*on/{nf}':x='max(0,min(iw-iw/zoom,{cx*2}-iw/zoom/2))*min(1,on/{nf}*1.6)+(iw/2-iw/zoom/2)*max(0,1-on/{nf}*1.6)':"
        f"y='max(0,min(ih-ih/zoom,{cy*2}-ih/zoom/2))*min(1,on/{nf}*1.6)+(ih/2-ih/zoom/2)*max(0,1-on/{nf}*1.6)':d={nf}:s=1920x1080:fps=30{extra}[v]")
    run(["-loop","1","-t",f"{nf/FPS+1:.3f}","-i",img,"-f","lavfi","-t",f"{nf/FPS:.3f}","-i","anullsrc=r=48000:cl=stereo","-filter_complex",fc,"-map","[v]","-map","1:a","-frames:v",str(nf),*ENC,out])
SHOT=381.03
# 1 TEASE: slow-mo walk into the collateral, white flash before it lands. Hook line over it.
t0,nf=place(6); a=SHOT-0.04-nf/FPS*0.35
seg2("tz.mp4",a,nf,speed=0.35,extra=f",drawbox=x=0:y=0:w=iw:h=ih:color=white@0.9:t=fill:enable='gte(t,{nf/FPS-0.07:.3f})'")
add("tz.mp4",t0,nf,"TEASE",[(0,"IMPACT"),(0.35,"BITE:HOOK0")])
# 2 VICTORY banner (the game's own end screen)
t0,nf=place(6); seg2("o.mp4",581.7,nf); add("o.mp4",t0,nf,"VICTORY banner",[(0,"IMPACT")])
# 3 clips: name, shot times, labels, n beats, extra marks (G time), streak no.
C=[("d1",[448.53,450.99],["ONE","HEADSHOT!"],11,[],0),
   ("d2",[545.82,547.15],["ONE","QUICK SCOPE!"],9,[],0),
   ("s1",[72.22],["ONE SHOT"],5,[],0),
   ("k2",[141.54,143.16],["ONE","KINGSLAYER!"],12,[(145.0,"DEATH")],0),
   ("s2",[245.08],["GOT HIM"],5,[],0),
   ("s3",[319.63],["HEADSHOT"],5,[],0)]
for nm,K,labs,nb,ex,sk in C:
    t0,nf=place(nb); d=nf/FPS; a=K[0]-3*BL
    m0=K[-1]-a+0.45; m1=min(d-0.05,K[-1]-a+2.7); mag=(m0,m1) if m1-m0>0.5 else None
    seg2(nm+".mp4",a,nf,mag=mag)
    mk=[(k-a,"KILL:"+l) for k,l in zip(K,labs)]+[(t-a,l) for t,l in ex]
    print(nm,"G",round(a,2),"->",round(a+d,2),"t",round(t0,2)); add(nm+".mp4",t0,nf,nm,mk,src=a)
# 4 STAKES: score panel push-in, 129-139 losing
if not os.path.exists("scf.png"): run(["-ss","380.3","-i",G,"-frames:v","1","-vf","scale=1920:1080:flags=lanczos","scf.png"])
t0,nf=place(5)
still("sc.mp4","scf.png",nf,3.0,150,330,extra=f",drawtext=fontfile={FONT}:text='DOWN 10':x=(w-tw)/2:y=h-230:fontsize=120:fontcolor=0xE62028:borderw=10:bordercolor=black:enable='gte(t,0.5)'")
add("sc.mp4",t0,nf,"STAKES score",[(0.5,"IMPACT")])
# 5 FINISH
sl0=SHOT-0.35*2*BL
t0,nf=place(11); a=sl0-nf/FPS; seg2("t1.mp4",a,nf); add("t1.mp4",t0,nf,"finish walk-in",src=a)
t0,nf=place(2); seg2("t2a.mp4",sl0,nf,speed=0.35); add("t2a.mp4",t0,nf,"slow-mo into lock")
# freeze lock-on on the real enemy in the scope (Surface Hoar), no invented outlines
im=cv2.imread(W+"/frz.png"); H,Wd=im.shape[:2]; cx,cy,rx,ry=945,445,175,215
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
t0,nf=place(4); still("fz.mp4","frz_lock.png",nf,1.10,cx,cy); add("fz.mp4",t0,nf,"FREEZE lock-on")
t0,nf=place(5); seg2("t2.mp4",SHOT-0.02,nf,speed=0.35,mag=(0.9,2.1),extra=FX(0.03)); add("t2.mp4",t0,nf,"slow-mo COLLAT",[(0.03,"BIG:COLLAT")])
a3=SHOT-0.02+nf/FPS*0.35; t0,nf=place(9); seg2("t3.mp4",a3,nf); add("t3.mp4",t0,nf,"tail with real reaction",src=a3)
# 6 close: VICTORY screen + MY GAME (numbers from the game's own scoreboard / after action report)
from PIL import Image, ImageDraw, ImageFont
im=Image.new("RGBA",(1920,1080),(0,0,0,0)); dr=ImageDraw.Draw(im)
x0,y0,w,h=1140,140,700,700
dr.rounded_rectangle((x0,y0,x0+w,y0+h),28,fill=(8,10,14,225),outline=(41,182,216,255),width=5)
tf=ImageFont.truetype(FONT,58); f=ImageFont.truetype(FONT,50); sm=ImageFont.truetype(FONT,34)
dr.text((x0+40,y0+30),"MY GAME",font=tf,fill=(255,255,255,255))
rows=[("RESULT","WON 200-187",(57,255,20)),("MODE","DOMINATION",(255,255,255)),("KILLS","27",(255,255,255)),("COLLATERAL","YES",(255,205,0)),("SCORE","3,505",(41,182,216)),("TEAM RANK","#3",(255,205,0))]
y=y0+125
for k,v,c in rows:
    dr.text((x0+40,y),k,font=sm,fill=(190,190,190,255)); vw=dr.textlength(v,font=f)
    dr.text((x0+w-40-vw,y-10),v,font=f,fill=c+(255,),stroke_width=3,stroke_fill=(0,0,0,255)); y+=88
im.save("stats.png")
t0,nf=place(12)
run(["-ss","583.0","-i",G,"-loop","1","-i","stats.png","-f","lavfi","-t","6","-i","anullsrc=r=48000:cl=stereo","-filter_complex",
     f"[0:v]trim=end_frame=1,scale=3840:2160,loop=loop={nf}:size=1:start=0,zoompan=z='1+0.05*on/{nf}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=30,trim=end_frame={nf}[b];[1:v]format=rgba,fade=t=in:st=0.6:d=0.4:alpha=1[o];[b][o]overlay=0:0:shortest=1,fade=t=out:st={nf/30-0.8:.2f}:d=0.8[v]",
     "-map","[v]","-map","2:a","-frames:v",str(nf),"-shortest",*ENC,"a.mp4"])
add("a.mp4",t0,nf,"MY GAME stats")
json.dump(T,open("timeline.json","w"),indent=1)
open("list.txt","w").write("".join(f"file '{x['f']}'\n" for x in T))
print("total",round(beat*BL,3))
