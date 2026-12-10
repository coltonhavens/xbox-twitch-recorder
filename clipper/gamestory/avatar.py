import subprocess, numpy as np, json
from PIL import Image, ImageDraw, ImageFont
K="/home/claude/xbox-twitch-recorder/clipper/kit/k{}.png"; FONT="/home/claude/xbox-twitch-recorder/clipper/fonts/Inter-ExtraBold.otf"
FPS=30; DUR=43.92; NF=int(DUR*FPS); BW,BH=420,470; S=360
faces={i:Image.open(K.format(i)).convert("RGBA").resize((S,S),Image.LANCZOS) for i in range(9)}
nf=ImageFont.truetype(FONT,30); sf=ImageFont.truetype(FONT,44)
L=[("L1.mp3",6.35),("L2.mp3",11.30),("L3.mp3",17.40),("L4.mp3",22.90),("L5.mp3",26.80),("L6.mp3",39.60)]
env=np.zeros(NF)
for f,st in L:
    raw=subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
    a=np.frombuffer(raw,np.int16).astype(float)/32768; spf=16000//FPS
    e=np.array([np.sqrt((a[i*spf:(i+1)*spf]**2).mean()) for i in range(len(a)//spf)])
    i0=int(st*FPS); env[i0:i0+len(e)]=e[:max(0,NF-i0)]
talk=env>0.01; thr=np.percentile(env[talk],40)
EV=[(0.81,2.6,3,None),(2.6,6.2,4,None),(14.95,17.35,5,None),(20.9,21.4,6,"SMOKED"),(21.4,22.85,6,"SMOKED"),(24.45,24.8,3,None),
    (26.05,26.75,2,None),(31.3,36.63,8,None),(36.63,39.5,4,None),(43.7,44.0,2,None)]
def ev(t):
    for a,b,f,l in EV:
        if a<=t<b: return f,l,a
    return 0,None,None
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgba","-s",f"{BW}x{BH}","-r","30","-i","-","-c:v","qtrle","avatar.mov"],stdin=subprocess.PIPE)
for n in range(NF):
    t=n/FPS; speaking=talk[n] or (n>2 and talk[n-2:n].any())
    if speaking: fid=1 if (env[n]>thr and n%4<3) else 0; lab=None; t0=None
    else: fid,lab,t0=ev(t)
    sc=1.0
    if t0 is not None:
        k=(t-t0)/0.22
        if k<1: sc=1.0+0.16*(1-k)*np.cos(k*np.pi*1.5)
    im=Image.new("RGBA",(BW,BH),(0,0,0,0)); fc=faces[fid]
    if sc!=1.0: fc=fc.resize((int(S*sc),int(S*sc)),Image.BILINEAR)
    y=BH-60-fc.height+(-7 if (speaking and fid==1) else 0)+int((S*sc-S)*0.3)
    im.alpha_composite(fc,((BW-fc.width)//2,max(0,y)))
    d=ImageDraw.Draw(im); tw=d.textlength("MrHype420",font=nf)
    d.text(((BW-tw)/2,BH-52),"MrHype420",font=nf,fill=(57,255,20,255),stroke_width=5,stroke_fill=(0,0,0,255))
    if lab:
        lw=d.textlength(lab,font=sf); d.text(((BW-lw)/2,8),lab,font=sf,fill=(255,205,0,255),stroke_width=6,stroke_fill=(0,0,0,255))
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); print("frames",NF)
