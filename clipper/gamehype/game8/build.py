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
G="/tmp/g8/G.mp4"; E="/tmp/g8/E.mp4"; SH=0.15
import os
FX=lambda T0:(f",crop=w=1840:h=1035:x='40+28*sin(n*9)*between(t\\,{T0:.3f}\\,{T0+0.25:.3f})':y='22+18*cos(n*11)*between(t\\,{T0:.3f}\\,{T0+0.25:.3f})',scale=1920:1080"
    f",drawbox=x=0:y=0:w=iw:h=ih:color=white@0.85:t=fill:enable='between(t,{T0:.3f},{T0+0.07:.3f})'")
def still(out,img,nf,z1,cx,cy):
    fc=(f"[0:v]scale=3840:2160,zoompan=z='1+{z1-1}*on/{nf}':x='max(0,min(iw-iw/zoom,{cx*2}-iw/zoom/2))*min(1,on/{nf}*1.6)+(iw/2-iw/zoom/2)*max(0,1-on/{nf}*1.6)':"
        f"y='max(0,min(ih-ih/zoom,{cy*2}-ih/zoom/2))*min(1,on/{nf}*1.6)+(ih/2-ih/zoom/2)*max(0,1-on/{nf}*1.6)':d={nf}:s=1920x1080:fps=30[v]")
    run(["-loop","1","-t",f"{nf/FPS+1:.3f}","-i",img,"-f","lavfi","-t",f"{nf/FPS:.3f}","-i","anullsrc=r=48000:cl=stereo","-filter_complex",fc,"-map","[v]","-map","1:a","-frames:v",str(nf),*ENC,out])
FZ_T=531.15; SHOT=531.2
t0,nf=place(6); a=FZ_T-nf/FPS*0.35
seg2("tz.mp4",a,nf,speed=0.35,extra=f",drawbox=x=0:y=0:w=iw:h=ih:color=white@0.9:t=fill:enable='gte(t,{nf/FPS-0.07:.3f})'",SRC=G)
add("tz.mp4",t0,nf,"TEASE",[(0,"IMPACT"),(0.45,"BITE:DROP0")])
t0,nf=place(6); seg2("o.mp4",8.3,nf,SRC=E); add("o.mp4",t0,nf,"VICTORY banner",[(0,"IMPACT")])
C=[("a1",[64.4],["ONE"],3,5,[],1),("a2",[68.5,69.0],["TWO","THREE"],3,6,[],2),("a3",[72.6],["FOUR"],3,5,[],4),
   ("f1",[415.9,416.7],["ONE","DOUBLE!"],3,7,[],0),("h1",[582.0,582.05],["DOUBLE!",""],3,5,[],0),
   ("d1",[264.0,266.4],["ONE","DOUBLE!"],3,11,[],0),("e1",[325.7,327.2],["ONE","DOUBLE!"],3,9,[],0),
   ("b1",[148.1,149.2],["ONE","TWO"],3,12,[(150.33,"DEATH"),(150.4,"BITE:CRY")],0),("h2",[587.5,589.8],["ONE MORE","AND ANOTHER"],3,11,[],0)]
for nm,K,labs,lead,nb,ex,sk in C:
    t0,nf=place(nb); d=nf/FPS; a=K[0]-SH-lead*BL; extra=""
    if sk:
        extra=f",drawtext=fontfile={FONT}:text='STREAK {sk+len(K)-1}':x=w-tw-60:y=56:fontsize=84:fontcolor=0xFFCD00:borderw=8:bordercolor=black:enable='gte(t,{K[-1]-SH-a:.2f})'"
    m0=K[-1]-a+0.1; m1=min(d-0.05,K[-1]-a+2.4); mag=(m0,m1) if m1-m0>0.5 else None
    seg2(nm+".mp4",a,nf,extra=extra,mag=mag,SRC=G)
    mk=[(k-SH-a,"KILL:"+l) for k,l in zip(K,labs) if l]+[(t-a,l) for t,l in ex]
    print(nm,"G",round(a,2),"->",round(a+d,2),"t",round(t0,2)); add(nm+".mp4",t0,nf,nm,mk)
sl0=FZ_T-0.35*2*BL
t0,nf=place(11); a=sl0-nf/FPS; seg2("t1.mp4",a,nf,SRC=G)
add("t1.mp4",t0,nf,"finish 1,2",[(526.6-SH-a,"KILL:ONE"),(526.9-SH-a,"KILL:DOUBLE!")])
t0,nf=place(2); seg2("t2a.mp4",sl0,nf,speed=0.35,SRC=G); add("t2a.mp4",t0,nf,"slow-mo into lock")
t0,nf=place(4); still("fz.mp4","frz_lock.png",nf,1.10,900,560); add("fz.mp4",t0,nf,"FREEZE lock-on")
t0,nf=place(5); seg2("t2.mp4",SHOT,nf,speed=0.35,mag=(0.6,2.1),extra=FX(0.0),SRC=G); add("t2.mp4",t0,nf,"slow-mo TRIPLE",[(0.0,"BIG:THREE")])
a3=SHOT+nf/FPS*0.35; t0,nf=place(4); seg2("t3.mp4",a3,nf,SRC=G); add("t3.mp4",t0,nf,"tail")
from PIL import Image, ImageDraw, ImageFont
W_,H_=1920,1080; im=Image.new("RGBA",(W_,H_),(0,0,0,0)); dr=ImageDraw.Draw(im)
x0,y0,w,h=1140,120,700,840
dr.rounded_rectangle((x0,y0,x0+w,y0+h),28,fill=(8,10,14,225),outline=(41,182,216,255),width=5)
tf=ImageFont.truetype(FONT,58); f=ImageFont.truetype(FONT,50); sm=ImageFont.truetype(FONT,34)
dr.text((x0+40,y0+30),"MY GAME",font=tf,fill=(255,255,255,255))
rows=[("RESULT","WON 200-161",(57,255,20)),("MODE","DOMINATION",(255,255,255)),("KILLS","33",(255,255,255)),("ELIMINATIONS","36",(255,205,0)),("SCORE","4,225",(41,182,216)),("TEAM RANK","#2",(255,205,0))]
y=y0+125
for k,v,c in rows:
    dr.text((x0+40,y),k,font=sm,fill=(190,190,190,255)); vw=dr.textlength(v,font=f)
    dr.text((x0+w-40-vw,y-10),v,font=f,fill=c+(255,),stroke_width=3,stroke_fill=(0,0,0,255)); y+=76
im.save("stats.png")
t0,nf=place(12)
run(["-ss","11.5","-i",E,"-loop","1","-i","stats.png","-f","lavfi","-t","6","-i","anullsrc=r=48000:cl=stereo","-filter_complex",
     f"[0:v]trim=end_frame=1,scale=3840:2160,loop=loop={nf}:size=1:start=0,zoompan=z='1+0.05*on/{nf}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=30,trim=end_frame={nf}[b];[1:v]format=rgba,fade=t=in:st=0.6:d=0.4:alpha=1[o];[b][o]overlay=0:0:shortest=1,fade=t=out:st={nf/30-0.8:.2f}:d=0.8[v]",
     "-map","[v]","-map","2:a","-frames:v",str(nf),"-shortest",*ENC,"a.mp4"])
add("a.mp4",t0,nf,"MY GAME stats")
json.dump(T,open("timeline.json","w"),indent=1)
open("list.txt","w").write("".join(f"file '{x['f']}'\n" for x in T))
print("total",round(beat*BL,3))
