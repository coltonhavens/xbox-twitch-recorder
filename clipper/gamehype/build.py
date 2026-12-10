import json, subprocess
exec(open('/tmp/g3b/build.py').read().split("T=[]; t=0")[0])  # run, magfc, FONT, ENC, TS
BL=60/140
def seg2(out,a,nf,speed=1.0,mag=None,extra="",SRC=None):
    import os
    if os.path.exists(out) and out!='t2.mp4': return
    src=nf/FPS*speed
    v=f"[0:v]trim=start=0:duration={src+0.1:.3f},setpts=(PTS-STARTPTS)/{speed},fps=30,scale=1920:1080:flags=lanczos"+(magfc(*mag) if mag else "")+extra+"[v]"
    if speed==1: au=f"[0:a]atrim=0:{src:.3f},asetpts=PTS-STARTPTS"
    else: au=f"[0:a]atrim=0:{src:.3f},asetpts=PTS-STARTPTS,asetrate=48000*{speed},aresample=48000,lowpass=f=2500,volume=1.4"
    au+=f",apad,atrim=0:{nf/FPS:.4f}[a]"
    run(["-ss",f"{a:.3f}","-i",SRC or TS,"-filter_complex",v+";"+au,"-map","[v]","-map","[a]","-frames:v",str(nf),*ENC,out])
T=[]; beat=0
def place(nbeats):
    global beat; t0=beat*BL; t1=(beat+nbeats)*BL; beat+=nbeats
    return t0, round(t1*FPS)-round(t0*FPS)
def add(f,t0,nf,tag,marks=()):
    T.append({"f":f,"t":round(t0,3),"d":round(nf/FPS,3),"tag":tag,"marks":[(round(t0+m,3),lab) for m,lab in marks]})
G="/tmp/g3c/G.mp4"; SH=0.35   # shot fires ~0.35 s before the kill-feed line
FX=lambda T0:(f",crop=w=1840:h=1035:x='40+28*sin(n*9)*between(t\\,{T0:.3f}\\,{T0+0.25:.3f})':y='22+18*cos(n*11)*between(t\\,{T0:.3f}\\,{T0+0.25:.3f})',scale=1920:1080"
    f",drawbox=x=0:y=0:w=iw:h=ih:color=white@0.85:t=fill:enable='between(t,{T0:.3f},{T0+0.07:.3f})'")
def dt(txt,y=56,col="0xFFCD00",en=""): return f",drawtext=fontfile={FONT}:text='{txt}':x=(w-tw)/2:y={y}:fontsize=92:fontcolor={col}:borderw=9:bordercolor=black"+(f":enable='{en}'" if en else "")
# tease: slow-mo walk into the third shot of the finish, cut on the flash
t0,nf=place(6); s3=295.13; a=s3-nf/FPS*0.35
seg2("tz.mp4",a,nf,speed=0.35,extra=f",drawbox=x=0:y=0:w=iw:h=ih:color=white@0.9:t=fill:enable='gte(t,{nf/FPS-0.07:.3f})'",SRC=G)
add("tz.mp4",t0,nf,"TEASE",[(0,"IMPACT"),(0.45,"BITE:DROP0")])
t0,nf=place(6); seg2("o.mp4",318.0,nf,SRC=G); add("o.mp4",t0,nf,"Best Play banner",[(0,"IMPACT")])
# clips: name, feed kill times, labels, lead beats (before first SHOT), n beats, extra marks, streak no. of first kill
C=[("db",[121.4,123.1],["ONE","DOUBLE!"],3,9,[],0),
   ("k1",[56.8],["ONE SHOT"],3,5,[],1),("k2",[62.0],["KINGSLAYER"],3,5,[],2),("k3",[71.3],["QUICK SCOPE"],3,5,[],3),
   ("k4",[74.7,76.1],["ROSE AGAIN","WALDO AGAIN"],3,8,[],4),("kd",[],[],0,4,[(78.1,"DEATH:LUNA"),(78.15,"BITE:CRY")],5),
   ("lu",[147.3],["PAYBACK ON LUNA"],3,5,[],0),("l2",[247.9],["LUNA AGAIN"],3,5,[],0),
   ("d2",[215.8],["QUICK SCOPE"],3,8,[(216.93,"DEATH")],0),
   ("s1",[90.9],["ONE SHOT"],3,5,[],0),("s2",[98.9],["POINT BLANK"],3,5,[],0),
   ("d1",[32.5],["TRADE"],3,6,[(32.75,"DEATH")],0)]
for nm,K,labs,lead,nb,ex,sk in C:
    t0,nf=place(nb); d=nf/FPS
    a=(K[0]-SH-lead*BL) if K else 77.85
    extra=""
    if sk:
        for i in range(max(1,len(K))):
            k0=(K[i]-SH-a) if K else 0; k1=(K[i+1]-SH-a) if i+1<len(K) else 999
            extra+=f",drawtext=fontfile={FONT}:text='STREAK {sk+i}':x=w-tw-60:y=56:fontsize=84:fontcolor=0xFFCD00:borderw=8:bordercolor=black:enable='between(t,{k0:.2f},{k1:.2f})'"
    mag=None
    if K:
        m0=K[-1]-a+0.1; m1=min(d-0.05,K[-1]-a+2.4); mag=(m0,m1) if m1-m0>0.5 else None
    seg2(nm+".mp4",a,nf,extra=extra,mag=mag,SRC=G)
    mk=[(k-SH-a,"KILL:"+l) for k,l in zip(K,labs)]+[(t-a,l) for t,l in ex]
    print(nm,"G",round(a,2),"->",round(a+d,2),"t",round(t0,2)); add(nm+".mp4",t0,nf,nm,mk)
# stakes: score panel push-in (98-146, LOSING, they need 4 to win)
def still(out,img,nf,z1,cx,cy):
    fc=(f"[0:v]scale=3840:2160,zoompan=z='1+{z1-1}*on/{nf}':x='max(0,min(iw-iw/zoom,{cx*2}-iw/zoom/2))*min(1,on/{nf}*1.6)+(iw/2-iw/zoom/2)*max(0,1-on/{nf}*1.6)':"
        f"y='max(0,min(ih-ih/zoom,{cy*2}-ih/zoom/2))*min(1,on/{nf}*1.6)+(ih/2-ih/zoom/2)*max(0,1-on/{nf}*1.6)':d={nf}:s=1920x1080:fps=30[v]")
    run(["-loop","1","-t",f"{nf/FPS+1:.3f}","-i",img,"-f","lavfi","-t",f"{nf/FPS:.3f}","-i","anullsrc=r=48000:cl=stereo","-filter_complex",fc,"-map","[v]","-map","1:a","-frames:v",str(nf),*ENC,out])
import os
if not os.path.exists("scf.png"): run(["-ss","289.9","-i",G,"-frames:v","1","-vf","scale=1920:1080:flags=lanczos","scf.png"])
t0,nf=place(5); still("sc.mp4","scf.png",nf,3.0,150,360); add("sc.mp4",t0,nf,"STAKES score",[(0.9,"STAKES")])
sF=295.13; SHOT=295.17; sl0=sF-0.35*2*BL
t0,nf=place(11); a=sl0-nf/FPS; seg2("t1.mp4",a,nf,SRC=G)
add("t1.mp4",t0,nf,"finish 1,2",[(291.6-SH-a,"KILL:ONE"),(293.3-SH-a,"KILL:TWO")])
t0,nf=place(2); seg2("t2a.mp4",sl0,nf,speed=0.35,SRC=G); add("t2a.mp4",t0,nf,"slow-mo into lock")
t0,nf=place(4); still("fz.mp4","frz_lock.png",nf,1.10,815,555); add("fz.mp4",t0,nf,"FREEZE lock-on")
t0,nf=place(5); TH=0.0
seg2("t2.mp4",SHOT,nf,speed=0.35,mag=(0.4,2.1),extra=FX(TH),SRC=G)
add("t2.mp4",t0,nf,"slow-mo THREE",[(TH,"BIG:THREE")])
a3=SHOT+nf/FPS*0.35; t0,nf=place(6); seg2("t3.mp4",a3,nf,mag=(297.3-a3+0.1,nf/FPS-0.05),SRC=G)
add("t3.mp4",t0,nf,"FOUR",[(297.3-SH-a3,"KILL:FOUR!")])
print("THREE at",[m for x in T for m in x["marks"] if m[1]=="BIG:THREE"])
t0,nf=place(25); seg2("r.mp4",323.0,nf,SRC=G); add("r.mp4",t0,nf,"BEST PLAY replay",[(0,"IMPACT")])
from PIL import Image, ImageDraw, ImageFont
W_,H_=1920,1080; im=Image.new("RGBA",(W_,H_),(0,0,0,0)); dr=ImageDraw.Draw(im)
x0,y0,w,h=1140,120,700,840
dr.rounded_rectangle((x0,y0,x0+w,y0+h),28,fill=(8,10,14,225),outline=(41,182,216,255),width=5)
tf=ImageFont.truetype(FONT,58); f=ImageFont.truetype(FONT,50); sm=ImageFont.truetype(FONT,34)
dr.text((x0+40,y0+30),"MY GAME",font=tf,fill=(255,255,255,255))
rows=[("BEST PLAY","YES",(57,255,20)),("KILLS","17",(255,255,255)),("BEST STREAK","5",(255,205,0)),("4 KILLS IN 6 SEC","YES",(255,205,0)),("DOUBLE KILL","1",(255,205,0)),
      ("QUICK SCOPES","3",(41,182,216)),("KINGSLAYER","1",(230,32,40)),("KILLED LUNA (39 KILLS)","2X",(230,32,40)),("RESULT","LOST 105-150",(230,32,40))]
y=y0+125
for k,v,c in rows:
    dr.text((x0+40,y),k,font=sm,fill=(190,190,190,255)); vw=dr.textlength(v,font=f)
    dr.text((x0+w-40-vw,y-10),v,font=f,fill=c+(255,),stroke_width=3,stroke_fill=(0,0,0,255)); y+=76
im.save("stats.png")
t0,nf=place(12)
run(["-ss","339.5","-i",G,"-loop","1","-i","stats.png","-f","lavfi","-t","6","-i","anullsrc=r=48000:cl=stereo","-filter_complex",
     f"[0:v]trim=end_frame=1,scale=3840:2160,loop=loop={nf}:size=1:start=0,zoompan=z='1+0.05*on/{nf}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=30,trim=end_frame={nf}[b];[1:v]format=rgba,fade=t=in:st=0.6:d=0.4:alpha=1[o];[b][o]overlay=0:0:shortest=1,fade=t=out:st={nf/30-0.8:.2f}:d=0.8[v]",
     "-map","[v]","-map","2:a","-frames:v",str(nf),"-shortest",*ENC,"a.mp4"])
add("a.mp4",t0,nf,"MY GAME stats")
json.dump(T,open("timeline.json","w"),indent=1)
open("list.txt","w").write("".join(f"file '{x['f']}'\n" for x in T))
print("total",round(beat*BL,3))
