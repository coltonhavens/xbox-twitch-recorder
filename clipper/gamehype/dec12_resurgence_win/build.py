# VOD 2956703804 (Dec 11 night stream) Warzone Resurgence Quads on Zodiac, VICTORY, 22 kills, 7.67 K/D, 9,528 damage.
# G.mp4 = VOD 945..1745 s re-encoded once at 30 fps (720p). All times below are G seconds.
# Kills read from the kill feed (MrHype4202325 template, feed.py) + XP/medal frames; shots from game-audio onsets.
import json, subprocess, os, math, cv2, numpy as np
W="/home/claude/w"; os.chdir(W+"/b")
FPS=30; BL=60/140; FONT="/home/claude/xbox-twitch-recorder/clipper/fonts/Inter-ExtraBold.otf"; G=W+"/G.mp4"
ENC="-c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2".split()
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
def magfc(m0,m1):  # Warzone kill feed at 1080p: x0-520, y555-755
    return (f",split[base][src];[src]crop=520:200:0:555,eq=contrast=1.45:brightness=-0.10:saturation=1.5,unsharp=5:5:1.0,scale=884:340:flags=lanczos,pad=896:352:6:6:color=0x29B6D8,format=yuva420p,"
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
SHOT=786.95   # final fight: HEADSHOT ELIMINATION on AERIALZ1337 (120 XP pop at 787.2), squad wiped 792, VICTORY 793.8
# 1 TEASE: slow-mo walk into the final headshot, white flash before it lands. Hook line over it.
t0,nf=place(6); a=SHOT-0.04-nf/FPS*0.35
seg2("tz.mp4",a,nf,speed=0.35,extra=f",drawbox=x=0:y=0:w=iw:h=ih:color=white@0.9:t=fill:enable='gte(t,{nf/FPS-0.07:.3f})'")
add("tz.mp4",t0,nf,"TEASE",[(0,"IMPACT"),(0.3,"BITE:HOOK0")])
# 2 VICTORY banner (the game's own end screen, stats row under it)
t0,nf=place(6); seg2("o.mp4",793.85,nf); add("o.mp4",t0,nf,"VICTORY banner",[(0,"IMPACT")])
# 3 clips: name, [(shot G time, label)], end G time, magnifier?
C=[("e",[(605.18,"DOWN"),(607.88,"SQUAD"),(608.07,"WIPED!")],612.3,True),     # sniper: down, 3 eliminations, Squad Wiped, TRIPLE KILL medal 611.8
   ("c",[(469.47,"DOWN"),(472.5,"SQUAD"),(473.71,"WIPED!")],476.9,True),      # SMG: 3 of his lines + Squad Wiped, TRIPLE KILL 476
   ("p",[(228.74,"PISTOL"),(230.35,"3 SKULLS")],232.4,True),                  # rooftop pistol cleanup, 3 elimination lines
   ("d",[],0,False),                                                          # death (killed by [YsL]sackchaser ~524)
   ("b",[(397.17,"ONE"),(398.93,"TWO")],400.3,True),                          # two downs on the tracks
   ("b2",[(402.35,"DOUBLE"),(404.41,"KILL!")],406.6,False)]                   # finishes them: DOUBLE KILL medal 405
for nm,K,end,mg in C:
    if nm=="d":
        t0,nf=place(10); a=520.9; seg2("d.mp4",a,nf); add("d.mp4",t0,nf,"death",[(524.0-a,"DEATH")],src=a); continue
    a=K[0][0]-3*BL; nb=max(5,math.ceil((end-a)/BL)); t0,nf=place(nb); d=nf/FPS
    m0=K[-1][0]-a+0.35; m1=min(d-0.05,m0+2.4); mag=(m0,m1) if mg and m1-m0>0.6 else None
    seg2(nm+".mp4",a,nf,mag=mag)
    print(nm,"G",round(a,2),"->",round(a+d,2),"t",round(t0,2)); add(nm+".mp4",t0,nf,nm,[(k-a,"KILL:"+l) for k,l in K],src=a)
# 4 STAKES: freeze on the last fight's road, push in, FINAL SQUAD
if not os.path.exists("scf.png"): run(["-ss","781.9","-i",G,"-frames:v","1","-vf","scale=1920:1080:flags=lanczos","scf.png"])
t0,nf=place(5)
still("sc.mp4","scf.png",nf,1.6,960,500,extra=f",drawtext=fontfile={FONT}:text='FINAL SQUAD':x=(w-tw)/2:y=h-260:fontsize=130:fontcolor=0xE62028:borderw=10:bordercolor=black:enable='gte(t,0.4)'")
add("sc.mp4",t0,nf,"STAKES",[(0.4,"IMPACT")])
# 5 FINISH
sl0=SHOT-0.35*2*BL
t0,nf=place(11); a=sl0-nf/FPS; seg2("t1.mp4",a,nf); add("t1.mp4",t0,nf,"finish walk-in",src=a)
t0,nf=place(2); seg2("t2a.mp4",sl0,nf,speed=0.35); add("t2a.mp4",t0,nf,"slow-mo into lock")
run(["-ss",f"{SHOT-0.12:.3f}","-i",G,"-frames:v","1","-vf","scale=1920:1080:flags=lanczos","frz.png"])
im=cv2.imread("frz.png"); H,Wd=im.shape[:2]; cx,cy,rx,ry=960,548,120,140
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
t0,nf=place(4); still("fz.mp4","frz_lock.png",nf,1.25,cx,cy); add("fz.mp4",t0,nf,"FREEZE lock-on")
t0,nf=place(5); seg2("t2.mp4",SHOT-0.02,nf,speed=0.35,extra=FX(0.03)); add("t2.mp4",t0,nf,"slow-mo HEADSHOT",[(0.03,"BIG:HEADSHOT")])
a3=SHOT-0.02+nf/FPS*0.35; t0,nf=place(15); seg2("t3.mp4",a3,nf,mag=(4.0,6.2)); add("t3.mp4",t0,nf,"tail to Squad Wiped + VICTORY",src=a3)
# 6 close: VICTORY stats screen + MY GAME card (numbers from the game's own VICTORY screen)
from PIL import Image, ImageDraw, ImageFont
im=Image.new("RGBA",(1920,1080),(0,0,0,0)); dr=ImageDraw.Draw(im)
x0,y0,w,h=1140,140,700,640
dr.rounded_rectangle((x0,y0,x0+w,y0+h),28,fill=(8,10,14,225),outline=(41,182,216,255),width=5)
tf=ImageFont.truetype(FONT,58); f=ImageFont.truetype(FONT,50); sm=ImageFont.truetype(FONT,34)
dr.text((x0+40,y0+30),"MY GAME",font=tf,fill=(255,255,255,255))
rows=[("RESULT","VICTORY",(57,255,20)),("MODE","RESURGENCE",(255,255,255)),("KILLS","22",(255,205,0)),("K/D","7.67",(255,255,255)),("DAMAGE","9,528",(41,182,216))]
y=y0+125
for k,v,c in rows:
    dr.text((x0+40,y),k,font=sm,fill=(190,190,190,255)); vw=dr.textlength(v,font=f)
    dr.text((x0+w-40-vw,y-10),v,font=f,fill=c+(255,),stroke_width=3,stroke_fill=(0,0,0,255)); y+=96
im.save("stats.png")
t0,nf=place(12)
run(["-ss","795.2","-i",G,"-loop","1","-i","stats.png","-f","lavfi","-t","6","-i","anullsrc=r=48000:cl=stereo","-filter_complex",
     f"[0:v]trim=end_frame=1,scale=3840:2160,loop=loop={nf}:size=1:start=0,zoompan=z='1+0.05*on/{nf}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=30,trim=end_frame={nf}[b];[1:v]format=rgba,fade=t=in:st=0.6:d=0.4:alpha=1[o];[b][o]overlay=0:0:shortest=1,fade=t=out:st={nf/30-0.8:.2f}:d=0.8[v]",
     "-map","[v]","-map","2:a","-frames:v",str(nf),"-shortest",*ENC,"a.mp4"])
add("a.mp4",t0,nf,"MY GAME stats")
json.dump(T,open("timeline.json","w"),indent=1)
open("list.txt","w").write("".join(f"file '{x['f']}'\n" for x in T))
print("total",round(beat*BL,3))
