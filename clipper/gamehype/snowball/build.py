import json, subprocess, cv2, numpy as np
FPS=30; BL=60/140; FONT="/home/claude/xbox-twitch-recorder/clipper/fonts/Inter-ExtraBold.otf"
ENC="-c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2".split()
OFF={"R1":2555.02,"R2":4180.02}
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
BLEEP=[(2572.6,2573.15),(2578.8,2579.25),(4240.15,4240.5),(4272.8,4273.2)]
def seg(out,R,a,b,speed=1.0,extra=""):
    src=b-a; nf=round(src/speed*FPS); d=nf/FPS; s0=a-OFF[R]
    v=f"[0:v]setpts=(PTS-STARTPTS)/{speed},fps=30,scale=1920:1080:flags=lanczos{extra}[v]"
    au=f"[0:a]atrim=0:{src:.3f},asetpts=PTS-STARTPTS,acompressor=threshold=-24dB:ratio=4:makeup=8dB"
    for x,y in BLEEP:
        if a<y and x<b: au+=f",volume=enable='between(t,{(max(x,a)-a):.3f},{(min(y,b)-a):.3f})':volume=0"
    if speed!=1: au+=f",asetrate=48000*{speed},aresample=48000,lowpass=f=2500"
    au+=f",apad,atrim=0:{d:.4f}[a0]"
    bl=[f"sine=f=1000:d={d:.3f},volume=0.25,volume=enable='"+"+".join(f"between(t,{(max(x,a)-a)/speed:.3f},{(min(y,b)-a)/speed:.3f})" for x,y in BLEEP if a<y and x<b)+"':volume=1,volume=enable='not("+"+".join(f"between(t,{(max(x,a)-a)/speed:.3f},{(min(y,b)-a)/speed:.3f})" for x,y in BLEEP if a<y and x<b)+")':volume=0[bp]"] if any(a<y and x<b for x,y in BLEEP) else []
    fc=v+";"+au+(";"+bl[0]+";[a0][bp]amix=inputs=2:normalize=0[a]" if bl else ";[a0]anull[a]")
    run(["-ss",f"{s0:.3f}","-i",f"/tmp/sw/{R}.mp4","-filter_complex",fc,"-map","[v]","-map","[a]","-frames:v",str(nf),*ENC,out]); return d
FX=lambda T0:(f",crop=w=1840:h=1035:x='40+28*sin(n*9)*between(t\\,{T0:.3f}\\,{T0+0.25:.3f})':y='22+18*cos(n*11)*between(t\\,{T0:.3f}\\,{T0+0.25:.3f})',scale=1920:1080"
    f",drawbox=x=0:y=0:w=iw:h=ih:color=white@0.85:t=fill:enable='between(t,{T0:.3f},{T0+0.07:.3f})'")
T=[]; t=0.0
def add(f,d,R,a,speed=1.0,marks=()):
    global t; T.append({"f":f,"t":round(t,3),"d":round(d,3),"R":R,"a":a,"speed":speed,"marks":[(round(t+m,3),l) for m,l in marks]}); t+=d
# HOOK
add("h1.mp4",seg("h1.mp4","R2",4189.3,4192.6),"R2",4189.3,marks=[(0,"IMPACT")])
d=seg("h2.mp4","R2",4253.6,4254.5,speed=0.35,extra=",drawbox=x=0:y=0:w=iw:h=ih:color=white@0.9:t=fill:enable='gte(t,2.50)'"); add("h2.mp4",d,"R2",4253.6,0.35)
# BODY
add("s1a.mp4",seg("s1a.mp4","R1",2563.0,2567.2),"R1",2563.0,marks=[(1.0,"IMPACT"),(1.0,"CALL:SNOWBALL!")])
add("s1b.mp4",seg("s1b.mp4","R1",2569.0,2573.3),"R1",2569.0)
add("s1c.mp4",seg("s1c.mp4","R1",2576.4,2579.4),"R1",2576.4)
add("s2.mp4",seg("s2.mp4","R1",2722.2,2731.0),"R1",2722.2,marks=[(2.4,"IMPACT")])
add("f1.mp4",seg("f1.mp4","R2",4194.6,4200.6),"R2",4194.6)
add("f2.mp4",seg("f2.mp4","R2",4206.6,4212.6),"R2",4206.6)
add("f3.mp4",seg("f3.mp4","R2",4213.8,4218.3),"R2",4213.8)
add("f4.mp4",seg("f4.mp4","R2",4228.3,4232.9),"R2",4228.3,marks=[(3.6,"IMPACT")])
add("f5.mp4",seg("f5.mp4","R2",4238.7,4241.3),"R2",4238.7)
add("f6.mp4",seg("f6.mp4","R2",4248.8,4253.9),"R2",4248.8)
d=seg("f7.mp4","R2",4253.9,4254.5,speed=0.35); add("f7.mp4",d,"R2",4253.9,0.35,marks=[(0,"FA")])
# freeze lock-on
im=cv2.imread("/tmp/sw/fz.png"); H,W=im.shape[:2]; cx,cy,rx,ry=1400,600,300,470
m=np.zeros((H,W),np.uint8); cv2.ellipse(m,(cx,cy),(rx,ry),0,0,360,255,-1); m=cv2.GaussianBlur(m,(61,61),0).astype(np.float32)/255
g=cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR)
out=((g*0.38)*(1-m[...,None])+cv2.convertScaleAbs(im,alpha=1.25,beta=10)*m[...,None]).astype(np.uint8)
gl=np.zeros_like(out); cv2.ellipse(gl,(cx,cy),(rx+10,ry+10),0,0,360,(40,40,255),14,cv2.LINE_AA); gl=cv2.GaussianBlur(gl,(0,0),9); out=cv2.add(cv2.add(out,gl),gl)
cv2.ellipse(out,(cx,cy),(rx+10,ry+10),0,0,360,(60,60,255),4,cv2.LINE_AA)
cv2.imwrite("/tmp/sw/frz_lock.png",out)
nf=round(4*BL*FPS)
run(["-loop","1","-t","3","-i","/tmp/sw/frz_lock.png","-f","lavfi","-t",f"{nf/FPS:.3f}","-i","anullsrc=r=48000:cl=stereo","-filter_complex",
     f"[0:v]scale=3840:2160,zoompan=z='1+0.1*on/{nf}':x='iw/2-(iw/zoom/2)+({cx*2}-iw/2)*0.5*on/{nf}':y='ih/2-(ih/zoom/2)':d={nf}:s=1920x1080:fps=30[v]","-map","[v]","-map","1:a","-frames:v",str(nf),*ENC,"fz.mp4"])
add("fz.mp4",nf/FPS,"R2",4254.5,0,marks=[(0,"FZ")])
KILL=4255.4
add("f8.mp4",seg("f8.mp4","R2",4254.5,4257.3,extra=FX(KILL-4254.5)),"R2",4254.5,marks=[(KILL-4254.5,"DROP"),(KILL-4254.5,"CALL:LAST ONE!")])
add("v1.mp4",seg("v1.mp4","R2",4257.3,4262.3),"R2",4257.3,marks=[(0,"VIC")])
add("e1.mp4",seg("e1.mp4","R2",4272.2,4275.3,extra=",fade=t=out:st=2.5:d=0.6"),"R2",4272.2)
json.dump(T,open("timeline.json","w"),indent=1)
open("list.txt","w").write("".join(f"file '{x['f']}'\n" for x in T))
for x in T: print(x["t"],x["d"],x["f"],x["marks"])
print("total",round(t,2))
