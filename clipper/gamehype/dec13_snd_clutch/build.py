# VOD 2957740272 (Dec 13 stream), Search and Destroy theme edit "clutch night":
#  q = Game 2 Shoothouse quick scope (VOD ~1243), d = Game 2 three kills in ~5 s at critical health + DOUBLE KILL (VOD ~1475-1483),
#  o = Game 3 1v5 one-shot then dies (VOD ~2748), n = Game 3 NINJA DEFUSE (VOD ~2247-2258, 1000 XP, BOMB DEFUSED, ROUND WIN 2-0),
#  f = Game 4 final round: MATCH POINT, kill, then the game-winning one-shot on TexasSniper (on a 5 kill streak) -> VICTORY 6-4.
# Each region was extracted ONCE from full.ts at 30 fps into R/<name>.mkv; all times below are region seconds.
import json, subprocess, os, math, cv2, numpy as np
R="/home/claude/work/v/R/"; W="/home/claude/w2"; os.chdir(W+"/b")
FPS=30; BL=60/140; FONT="/home/claude/xbox-twitch-recorder/clipper/fonts/Inter-ExtraBold.otf"
ENC="-c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2".split()
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
def magfc(m0,m1):  # MW multiplayer kill feed at 1080p: x0-560, y520-720
    return (f",split[base][src];[src]crop=560:200:0:520,eq=contrast=1.45:brightness=-0.08:saturation=1.5,unsharp=5:5:1.0,scale=952:340:flags=lanczos,pad=964:352:6:6:color=0x29B6D8,format=yuva420p,"
            f"fade=t=in:st={m0:.2f}:d=0.12:alpha=1,fade=t=out:st={m1-0.15:.2f}:d=0.15:alpha=1[mg];[base][mg]overlay=24:H-h-24:enable='between(t,{m0:.2f},{m1:.2f})'")
def seg2(out,src,a,nf,speed=1.0,mag=None,extra=""):
    s=nf/FPS*speed
    v=f"[0:v]trim=start=0:duration={s+0.1:.3f},setpts=(PTS-STARTPTS)/{speed},fps=30,scale=1920:1080:flags=lanczos"+(magfc(*mag) if mag else "")+extra+"[v]"
    if speed==1: au=f"[0:a]atrim=0:{s:.3f},asetpts=PTS-STARTPTS"
    else: au=f"[0:a]atrim=0:{s:.3f},asetpts=PTS-STARTPTS,asetrate=48000*{speed},aresample=48000,lowpass=f=2500,volume=1.4"
    au+=f",apad,atrim=0:{nf/FPS:.4f}[a]"
    run(["-ss",f"{a:.3f}","-i",R+src,"-filter_complex",v+";"+au,"-map","[v]","-map","[a]","-frames:v",str(nf),*ENC,out])
T=[]; beat=0
def place(nb):
    global beat; t0=beat*BL; t1=(beat+nb)*BL; beat+=nb
    return t0, round(t1*FPS)-round(t0*FPS)
def add(f,t0,nf,tag,marks=(),src=None,reg=None):
    T.append({"f":f,"t":round(t0,3),"d":round(nf/FPS,3),"tag":tag,"src":src,"reg":reg,"marks":[(round(t0+m,3),lab) for m,lab in marks]})
FX=lambda T0:(f",crop=w=1840:h=1035:x='40+28*sin(n*9)*between(t\\,{T0:.3f}\\,{T0+0.25:.3f})':y='22+18*cos(n*11)*between(t\\,{T0:.3f}\\,{T0+0.25:.3f})',scale=1920:1080"
    f",drawbox=x=0:y=0:w=iw:h=ih:color=white@0.85:t=fill:enable='between(t,{T0:.3f},{T0+0.07:.3f})'")
def still(out,img,nf,z1,cx,cy,extra=""):
    fc=(f"[0:v]scale=3840:2160,zoompan=z='1+{z1-1}*on/{nf}':x='max(0,min(iw-iw/zoom,{cx*2}-iw/zoom/2))*min(1,on/{nf}*1.6)+(iw/2-iw/zoom/2)*max(0,1-on/{nf}*1.6)':"
        f"y='max(0,min(ih-ih/zoom,{cy*2}-ih/zoom/2))*min(1,on/{nf}*1.6)+(ih/2-ih/zoom/2)*max(0,1-on/{nf}*1.6)':d={nf}:s=1920x1080:fps=30{extra}[v]")
    run(["-loop","1","-t",f"{nf/FPS+1:.3f}","-i",img,"-f","lavfi","-t",f"{nf/FPS:.3f}","-i","anullsrc=r=48000:cl=stereo","-filter_complex",fc,"-map","[v]","-map","1:a","-frames:v",str(nf),*ENC,out])
SHOT=59.44   # f: game-winning one-shot on TexasSniper (ammo 7->6 between 59.40 and 59.47, 320 XP 59.6, VICTORY 60.3)
# 1 TEASE: slow-mo into the game winner, white flash before it lands; Colton's line over it
t0,nf=place(6); a=SHOT-0.04-nf/FPS*0.35
seg2("tz.mp4","f.mkv",a,nf,speed=0.35,extra=f",drawbox=x=0:y=0:w=iw:h=ih:color=white@0.9:t=fill:enable='gte(t,{nf/FPS-0.07:.3f})'")
add("tz.mp4",t0,nf,"TEASE",[(0,"IMPACT"),(0.3,"BITE:HOOK0")])
# 2 VICTORY banner (game 4) + teammate "Let's go."
t0,nf=place(6); seg2("vb.mp4","f.mkv",60.35,nf); add("vb.mp4",t0,nf,"VICTORY banner",[(0,"IMPACT"),(0.35,"BITE:LETSGO")])
# 3 kill clips: (name, region, [(shot, label)], end, magnifier)
C=[("q","q.mkv",[(7.30,"QUICK SCOPE")],8.9,False),                       # game 2 quick scope, 310 XP
   ("d","d.mkv",[(9.62,"ONE"),(13.10,"TWO"),(14.80,"THREE!")],17.5,True)]        # 3 kills at critical health, DOUBLE KILL medal ~16.6
# (o = 1v5 one-shot dropped: the kill is not clearly visible on screen)
for nm,src,K,end,mg in C:
    a=K[0][0]-3*BL; nb=max(5,math.ceil((end-a)/BL)); t0,nf=place(nb); d=nf/FPS
    m0=K[-1][0]-a+0.35; m1=min(d-0.05,m0+2.4); mag=(m0,m1) if mg and m1-m0>0.6 else None
    seg2(nm+".mp4",src,a,nf,mag=mag)
    print(nm,"reg",round(a,2),"->",round(a+d,2),"t",round(t0,2)); add(nm+".mp4",t0,nf,nm,[(k-a,"KILL:"+l) for k,l in K],src=a,reg=src)
# 4 NINJA DEFUSE: end of the hide, run, slide, defuse with 2 left; pop on a beat; ROUND WIN + 2-0 after
POP=55.80; a=POP-21*BL; t0,nf=place(34); seg2("nd.mp4","n.mkv",a,nf)
add("nd.mp4",t0,nf,"NINJA DEFUSE",[(POP-a,"NINJA"),(POP-a+0.02,"BITE:BUDDY"),(58.0-a,"IMPACT"),(58.6-a,"BITE:CLIP")],src=a,reg="n.mkv")
# 5 STAKES: the game's own MATCH POINT banner (game 4, 5-4)
t0,nf=place(5); seg2("mp.mkv.mp4","f.mkv",7.55,nf); add("mp.mkv.mp4",t0,nf,"MATCH POINT",[(0,"IMPACT")])
# 6 FINISH: real time from the kill before (50.75) into the game winner
sl0=SHOT-0.35*2*BL; nb=math.ceil((sl0-49.45)/BL)
t0,nf=place(nb); a=sl0-nf/FPS; seg2("t1.mp4","f.mkv",a,nf); add("t1.mp4",t0,nf,"finish walk-in",[(50.75-a,"KILL:ONE")],src=a,reg="f.mkv")
t0,nf=place(2); seg2("t2a.mp4","f.mkv",sl0,nf,speed=0.35); add("t2a.mp4",t0,nf,"slow-mo into lock")
run(["-ss","59.40","-i",R+"f.mkv","-frames:v","1","-vf","scale=1920:1080:flags=lanczos","frz.png"])
im=cv2.imread("frz.png"); H,Wd=im.shape[:2]; cx,cy,rx,ry=956,500,215,250
m=np.zeros((H,Wd),np.uint8); cv2.ellipse(m,(cx,cy),(rx,ry),0,0,360,255,-1); m=cv2.GaussianBlur(m,(61,61),0).astype(np.float32)/255
g=cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR)
o=((g*0.38)*(1-m[...,None])+cv2.convertScaleAbs(im,alpha=1.2,beta=5)*m[...,None]).astype(np.uint8)
gl=np.zeros_like(o); cv2.ellipse(gl,(cx,cy),(rx+10,ry+10),0,0,360,(40,40,255),14,cv2.LINE_AA); gl=cv2.GaussianBlur(gl,(0,0),9); o=cv2.add(cv2.add(o,gl),gl)
cv2.ellipse(o,(cx,cy),(rx+10,ry+10),0,0,360,(60,60,255),4,cv2.LINE_AA)
for sx in (-1,1):
    for sy in (-1,1):
        x0=cx+sx*(rx+40); y0=cy+sy*(ry+40)
        cv2.line(o,(x0,y0),(x0-sx*70,y0),(0,205,255),8,cv2.LINE_AA); cv2.line(o,(x0,y0),(x0,y0-sy*70),(0,205,255),8,cv2.LINE_AA)
cv2.imwrite("frz_lock.png",o)
t0,nf=place(4); still("fz.mp4","frz_lock.png",nf,1.2,cx,cy); add("fz.mp4",t0,nf,"FREEZE lock-on",[(0.3,"BITE:OMG")])
t0,nf=place(5); seg2("t2.mp4","f.mkv",SHOT-0.02,nf,speed=0.35,extra=FX(0.03)); add("t2.mp4",t0,nf,"slow-mo GAME WINNER",[(0.03,"BIG:GAME WINNER")])
a3=SHOT-0.02+nf/FPS*0.35; nb=math.ceil((62.7-a3)/BL); t0,nf=place(nb); seg2("t3.mp4","f.mkv",a3,nf); add("t3.mp4",t0,nf,"tail to VICTORY",src=a3,reg="f.mkv")
# 7 close: VICTORY 6-4 scoreboard + card (numbers from the game's own screens)
from PIL import Image, ImageDraw, ImageFont
im=Image.new("RGBA",(1920,1080),(0,0,0,0)); dr=ImageDraw.Draw(im)
x0,y0,w,h=1100,150,740,640
dr.rounded_rectangle((x0,y0,x0+w,y0+h),28,fill=(8,10,14,228),outline=(41,182,216,255),width=5)
tf=ImageFont.truetype(FONT,58); f=ImageFont.truetype(FONT,48); sm=ImageFont.truetype(FONT,32)
dr.text((x0+40,y0+30),"MY NIGHT",font=tf,fill=(255,255,255,255))
rows=[("MODE","SEARCH & DESTROY",(255,255,255)),("FINAL GAME","WON 6-4",(57,255,20)),("WINS TONIGHT","3",(255,205,0)),
      ("BEST GAME","11 KILLS, WON 6-5",(41,182,216)),("NINJA DEFUSE","+1000 XP",(255,205,0))]
y=y0+125
for k,v,c in rows:
    dr.text((x0+40,y+6),k,font=sm,fill=(190,190,190,255)); vw=dr.textlength(v,font=f)
    dr.text((x0+w-40-vw,y-6),v,font=f,fill=c+(255,),stroke_width=3,stroke_fill=(0,0,0,255)); y+=96
im.save("stats.png")
t0,nf=place(12)
run(["-ss","63.5","-i",R+"f.mkv","-loop","1","-i","stats.png","-f","lavfi","-t","6","-i","anullsrc=r=48000:cl=stereo","-filter_complex",
     f"[0:v]trim=end_frame=1,scale=3840:2160,loop=loop={nf}:size=1:start=0,zoompan=z='1+0.05*on/{nf}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=30,trim=end_frame={nf}[b];[1:v]format=rgba,fade=t=in:st=0.6:d=0.4:alpha=1[o];[b][o]overlay=0:0:shortest=1,fade=t=out:st={nf/30-0.8:.2f}:d=0.8[v]",
     "-map","[v]","-map","2:a","-frames:v",str(nf),"-shortest",*ENC,"card.mp4"])
add("card.mp4",t0,nf,"MY NIGHT stats",[(0.4,"BITE:SICK")])
json.dump(T,open("timeline.json","w"),indent=1)
open("list.txt","w").write("".join(f"file '{x['f']}'\n" for x in T))
print("total",round(beat*BL,3))
