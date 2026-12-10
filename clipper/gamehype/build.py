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
G="/tmp/g3c/G.mp4"
t0,nf=place(10); seg2("o.mp4",316.6,nf,extra=",fade=t=in:st=0:d=0.2",SRC=G); add("o.mp4",t0,nf,"OPEN Best Play",[(0,"IMPACT")])
# name, kills, labels, lead beats, n beats, extra marks (abs G time, label)
C=[("st",[71.3,74.7,76.1],["QUICK SCOPE","ROSE AGAIN","WALDO AGAIN"],7,26,[(78.1,"DEATH:LUNA"),(78.15,"BITE:CRY")]),
   ("s1",[90.9],["ONE SHOT"],7,13,[]),("s2",[98.9],["POINT BLANK"],7,14,[]),
   ("db",[121.4,123.1],["ONE","DOUBLE!"],7,17,[]),("d1",[32.5],["TRADE"],6,8,[(32.75,"DEATH")]),
   ("lu",[147.3],["PAYBACK ON LUNA"],7,14,[]),("d2",[215.8],["QUICK SCOPE"],7,11,[(216.93,"DEATH")]),("l2",[247.9],["LUNA AGAIN"],7,13,[])]
for nm,K,labs,lead,nb,ex in C:
    a=K[0]-lead*BL; t0,nf=place(nb); d=nf/FPS
    extra=""
    if nm=="st":
        for i,k in enumerate(K):
            nxt=K[i+1]-a if i+1<len(K) else 999
            extra+=f",drawtext=fontfile={FONT}:text='STREAK {i+3}':x=w-tw-60:y=56:fontsize=84:fontcolor=0xFFCD00:borderw=8:bordercolor=black:enable='between(t,{k-a:.2f},{nxt:.2f})'"
    m0=K[-1]-a+0.1; m1=min(d-0.05,K[-1]-a+2.4); mag=(m0,m1) if m1-m0>0.6 else None
    seg2(nm+".mp4",a,nf,extra=extra,mag=mag,SRC=G)
    mk=[(k-a,"KILL:"+l) for k,l in zip(K,labs)]+[(t-a,l) for t,l in ex]
    print(nm,"G",round(a,2),"->",round(a+d,2),"t",round(t0,2)); add(nm+".mp4",t0,nf,nm,mk)
sl0=295.07-0.35*2*BL
t0,nf=place(16); a=sl0-nf/FPS; seg2("t1.mp4",a,nf,SRC=G)
add("t1.mp4",t0,nf,"four: 1,2",[(291.6-a,"KILL:ONE"),(293.3-a,"KILL:TWO")])
t0,nf=place(7); TH=2*BL
fx=(f",crop=w=1840:h=1035:x='40+28*sin(n*9)*between(t\\,{TH:.3f}\\,{TH+0.25:.3f})':y='22+18*cos(n*11)*between(t\\,{TH:.3f}\\,{TH+0.25:.3f})',scale=1920:1080"
    f",drawbox=x=0:y=0:w=iw:h=ih:color=white@0.85:t=fill:enable='between(t,{TH:.3f},{TH+0.07:.3f})'")
seg2("t2.mp4",sl0,nf,speed=0.35,mag=(1.45,2.75),extra=fx,SRC=G)
add("t2.mp4",t0,nf,"slow-mo THREE",[(TH,"BIG:THREE")])
a3=sl0+nf/FPS*0.35; t0,nf=place(6); seg2("t3.mp4",a3,nf,mag=(297.3-a3+0.1,nf/FPS-0.05),SRC=G)
add("t3.mp4",t0,nf,"FOUR",[(297.3-a3,"KILL:FOUR!")])
print("THREE at",round(T[-2]["t"]+TH,3))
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
