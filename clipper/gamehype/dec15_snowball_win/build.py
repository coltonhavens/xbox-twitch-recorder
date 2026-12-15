# VOD 2959458530 (Dec 15) snowball theme edit: game 1 (2ND PLACE) snowball kills -> game 2 won with a snowball. G1=VOD+160, G2=VOD+1320.
import json, subprocess, os, math, cv2, numpy as np
W="/home/claude/w"; os.chdir(W+"/b")
FPS=30; BL=60/140; FONT="/home/claude/xbox-twitch-recorder/clipper/fonts/Inter-ExtraBold.otf"; G1=W+"/g1/G.mp4"; G2=W+"/g2/G.mp4"; G=G2
ENC="-c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2".split()
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
def magfc(m0,m1):  # Warzone kill feed at 1080p: x0-520, y555-755
    return (f",split[base][src];[src]crop=560:160:0:562,eq=contrast=1.45:brightness=-0.10:saturation=1.5,unsharp=5:5:1.0,scale=896:256:flags=lanczos,pad=908:268:6:6:color=0x29B6D8,format=yuva420p,"
            f"fade=t=in:st={m0:.2f}:d=0.12:alpha=1,fade=t=out:st={m1-0.15:.2f}:d=0.15:alpha=1[mg];[base][mg]overlay=24:H-h-24:enable='between(t,{m0:.2f},{m1:.2f})'")
def seg2(out,a,nf,speed=1.0,mag=None,extra="",G=G2):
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
SHOT=780.95   # G2: snowball downs + eliminates the last enemy alive, SQUAD WIPED, VICTORY 783
t0,nf=place(6); a=SHOT-0.04-nf/FPS*0.35
seg2("tz.mp4",a,nf,speed=0.35,extra=f",drawbox=x=0:y=0:w=iw:h=ih:color=white@0.9:t=fill:enable='gte(t,{nf/FPS-0.07:.3f})'")
add("tz.mp4",t0,nf,"TEASE",[(0,"IMPACT"),(0.45,"BITE:HOOK0")])
t0,nf=place(5); seg2("o.mp4",784.0,nf); add("o.mp4",t0,nf,"VICTORY banner",[(0,"IMPACT")])
# game 1 snowballs (2ND PLACE, 17 kills): name, start, beats, [(time,label)], magnifier time
C=[("e",613.4,30,[(614.5,"KILL:SNOWBALL!"),(618.65,"KILL:SNOWBALL KILL!")],618.75),
   ("c",445.1,7,[(446.6,"KILL:MID AIR!")],None),
   ("b",380.45,15,[(381.65,"KILL:SNOWBALL!"),(384.85,"KILL:SNOWBALL KILL!")],385.0),
   ("d",457.75,12,[(459.0,"KILL:SNOWBALL!"),(461.25,"KILL:SNOWBALL KILL!")],461.4),
   ("a1",192.5,7,[(193.8,"KILL:FINISHED!")],None),
   ("l",926.55,9,[(927.45,"LOST")],None)]
for nm,a,nb,K,mg in C:
    t0,nf=place(nb); d=nf/FPS; mag=(mg-a,min(d-0.05,mg-a+2.3)) if mg else None
    seg2(nm+".mp4",a,nf,mag=mag,G=G1); print(nm,round(a,2),round(a+d,2),"t",round(t0,2)); add(nm+".mp4",t0,nf,nm,[(k-a,l) for k,l in K],src=a)
run(["-ss","778.9","-i",G2,"-frames:v","1","-vf","scale=1920:1080:flags=lanczos","scf.png"])
t0,nf=place(5)
still("sc.mp4","scf.png",nf,1.5,1030,520,extra=f",drawtext=fontfile={FONT}:text='NEXT GAME':x=(w-tw)/2:y=90:fontsize=80:fontcolor=white:borderw=8:bordercolor=black,drawtext=fontfile={FONT}:text='LAST ENEMY ALIVE':x=(w-tw)/2:y=h-260:fontsize=120:fontcolor=0xE62028:borderw=10:bordercolor=black:enable='gte(t,0.4)'")
add("sc.mp4",t0,nf,"STAKES",[(0.4,"IMPACT")])
sl0=SHOT-0.03-0.35*2*BL
t0,nf=place(13); a=sl0-nf/FPS; seg2("t1.mp4",a,nf); add("t1.mp4",t0,nf,"finish walk-in",[(776.05-a,"KILL:ARMOR BREAK!")],src=a)
t0,nf=place(2); seg2("t2a.mp4",sl0,nf,speed=0.35); add("t2a.mp4",t0,nf,"slow-mo into lock")
run(["-ss",f"{SHOT-0.03:.3f}","-i",G2,"-frames:v","1","-vf","scale=1920:1080:flags=lanczos","frz.png"])
im=cv2.imread("frz.png"); H,Wd=im.shape[:2]; cx,cy,rx,ry=960,490,125,130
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
t0,nf=place(5); seg2("t2.mp4",SHOT-0.02,nf,speed=0.35,extra=FX(0.03)); add("t2.mp4",t0,nf,"slow-mo SNOWBALL",[(0.03,"BIG:WIN")])
a3=SHOT-0.02+nf/FPS*0.35; t0,nf=place(15); seg2("t3.mp4",a3,nf); add("t3.mp4",t0,nf,"tail to VICTORY",[(786.5-a3,"BITE:YEAH")],src=a3)
from PIL import Image, ImageDraw, ImageFont
im=Image.new("RGBA",(1920,1080),(0,0,0,0)); dr=ImageDraw.Draw(im)
x0,y0,w,h=1140,140,700,640
dr.rounded_rectangle((x0,y0,x0+w,y0+h),28,fill=(8,10,14,225),outline=(41,182,216,255),width=5)
tf=ImageFont.truetype(FONT,58); f=ImageFont.truetype(FONT,50); sm=ImageFont.truetype(FONT,34)
dr.text((x0+40,y0+30),"MY GAME",font=tf,fill=(255,255,255,255))
rows=[("RESULT","VICTORY",(57,255,20)),("MODE","RESURGENCE",(255,255,255)),("KILLS","11",(255,205,0)),("K/D","7.00",(255,255,255)),("DAMAGE","5,115",(41,182,216))]
y=y0+125
for k,v,c in rows:
    dr.text((x0+40,y),k,font=sm,fill=(190,190,190,255)); vw=dr.textlength(v,font=f)
    dr.text((x0+w-40-vw,y-10),v,font=f,fill=c+(255,),stroke_width=3,stroke_fill=(0,0,0,255)); y+=96
im.save("stats.png")
t0,nf=place(11)
run(["-ss","786.0","-i",G2,"-loop","1","-i","stats.png","-f","lavfi","-t","6","-i","anullsrc=r=48000:cl=stereo","-filter_complex",
     f"[0:v]trim=end_frame=1,scale=3840:2160,loop=loop={nf}:size=1:start=0,zoompan=z='1+0.05*on/{nf}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=30,trim=end_frame={nf}[b];[1:v]format=rgba,fade=t=in:st=0.6:d=0.4:alpha=1[o];[b][o]overlay=0:0:shortest=1,fade=t=out:st={nf/30-0.8:.2f}:d=0.8[v]",
     "-map","[v]","-map","2:a","-frames:v",str(nf),"-shortest",*ENC,"card.mp4"])
add("card.mp4",t0,nf,"MY GAME stats")
json.dump(T,open("timeline.json","w"),indent=1)
open("list.txt","w").write("".join(f"file '{x['f']}'\n" for x in T))
print("total",round(beat*BL,3))
