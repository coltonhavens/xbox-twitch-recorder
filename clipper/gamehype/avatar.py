import subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
K="/home/claude/xbox-twitch-recorder/clipper/kit/k{}.png"; FONT="/home/claude/xbox-twitch-recorder/clipper/fonts/Inter-ExtraBold.otf"
FPS=30; DUR=82.321029; NF=int(DUR*FPS); BW,BH=420,470; S=360
faces={i:Image.open(K.format(i)).convert("RGBA").resize((S,S),Image.LANCZOS) for i in range(9)}
nf=ImageFont.truetype(FONT,30); sf=ImageFont.truetype(FONT,44)
# (t0,t1,face,label)
EV=[(2.69,4.20,"talk",None),(4.29,5.45,3,None),(7.95,9.25,6,"SMOKED"),(10.30,11.40,2,None),
    (12.86,15.00,8,None),(15.00,16.70,3,None),(19.60,20.85,6,"SMOKED"),(23.62,23.95,3,None),(23.95,26.10,2,None),
    (26.20,27.45,6,"SMOKED"),(28.72,29.58,3,None),(29.60,31.45,2,None),(33.70,36.00,8,None),(36.00,38.55,4,None),
    (41.30,42.40,6,"SMOKED"),(42.40,43.70,8,None),(43.70,45.00,4,None),(45.00,48.43,8,None),(48.43,49.60,3,None),(49.60,50.7,2,None)]
import json
EV=[tuple(e) for e in json.load(open("/tmp/g3c/ev.json"))]
def state(t):
    out=(0,None,None)
    for t0,t1,f,lab in EV:
        if t0<=t<t1: out=(f,lab,t0)
    return out
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgba","-s",f"{BW}x{BH}","-r","30","-i","-","-c:v","qtrle","/tmp/g3c/avatar.mov"],stdin=subprocess.PIPE)
for n in range(NF):
    t=n/FPS; fid,lab,t0=state(t); sc=1.0
    if t0 is not None:
        k=(t-t0)/0.22
        if k<1: sc=1.0+0.16*(1-k)*np.cos(k*np.pi*1.5)
    im=Image.new("RGBA",(BW,BH),(0,0,0,0)); fc=faces[fid]
    if sc!=1.0: fc=fc.resize((int(S*sc),int(S*sc)),Image.BILINEAR)
    y=BH-60-fc.height+int((S*sc-S)*0.3); im.alpha_composite(fc,((BW-fc.width)//2,max(0,y)))
    d=ImageDraw.Draw(im); tw=d.textlength("MrHype420",font=nf)
    d.text(((BW-tw)/2,BH-52),"MrHype420",font=nf,fill=(57,255,20,255),stroke_width=5,stroke_fill=(0,0,0,255))
    if lab:
        lw=d.textlength(lab,font=sf); d.text(((BW-lw)/2,8),lab,font=sf,fill=(255,205,0,255),stroke_width=6,stroke_fill=(0,0,0,255))
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); print("avatar frames",NF)
