import subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
K="/home/claude/xbox-twitch-recorder/clipper/kit/k{}.png"; FONT="/home/claude/xbox-twitch-recorder/clipper/fonts/Inter-ExtraBold.otf"
FPS=30; DUR=50.633; NF=int(DUR*FPS); BW,BH=420,470; S=360
faces={i:Image.open(K.format(i)).convert("RGBA").resize((S,S),Image.LANCZOS) for i in range(9)}
nf=ImageFont.truetype(FONT,30); sf=ImageFont.truetype(FONT,44)
# (t0,t1,face,label)
EV=[(2.69,4.20,"talk",None),(4.29,5.45,3,None),(7.95,9.25,6,"SMOKED"),(10.30,11.40,2,None),
    (12.86,15.00,8,None),(15.00,16.70,3,None),(19.60,20.85,6,"SMOKED"),(23.62,23.95,3,None),(23.95,26.10,2,None),
    (26.20,27.45,6,"SMOKED"),(28.72,29.58,3,None),(29.60,31.45,2,None),(33.70,36.00,8,None),(36.00,38.55,4,None),
    (41.30,42.40,6,"SMOKED"),(42.40,43.70,8,None),(43.70,45.00,4,None),(45.00,48.43,8,None),(48.43,49.60,3,None),(49.60,50.7,2,None)]
# mouth from his voice (stream audio 183.25-184.70 placed at 2.69)
raw=subprocess.run(["ffmpeg","-v","error","-i","/tmp/sb/s2952625718.wav","-ss","183.25","-t","1.45","-af","highpass=f=250,lowpass=f=3500","-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
a=np.frombuffer(raw,np.int16).astype(float)/32768; spf=16000//FPS
env=np.array([np.sqrt((a[i*spf:(i+1)*spf]**2).mean()) for i in range(len(a)//spf)]); thr=np.percentile(env,45)
WORDS=[(2.74,3.26),(3.26,3.38),(3.38,3.62),(3.62,3.80),(3.80,4.15)]
def mouth_open(t):
    if not any(s-0.05<=t<e+0.05 for s,e in WORDS): return False
    i=int((t-2.69)*FPS); return 0<=i<len(env) and env[i]>thr and (int(t*FPS)%4<3)
def state(t):
    for t0,t1,f,lab in EV:
        if t0<=t<t1: return f,lab,t0
    return 0,None,None
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgba","-s",f"{BW}x{BH}","-r","30","-i","-","-c:v","qtrle","avatar.mov"],stdin=subprocess.PIPE)
for n in range(NF):
    t=n/FPS; f,lab,t0=state(t)
    talking = f=="talk"; fid = (1 if mouth_open(t) else 0) if talking else f
    sc=1.0
    if t0 is not None and not talking:
        k=(t-t0)/0.22
        if k<1: sc=1.0+0.16*(1-k)*np.cos(k*np.pi*1.5)
    bob=-7 if (talking and fid==1) else 0
    im=Image.new("RGBA",(BW,BH),(0,0,0,0))
    fc=faces[fid]
    if sc!=1.0: fc=fc.resize((int(S*sc),int(S*sc)),Image.BILINEAR)
    x=(BW-fc.width)//2; y=BH-60-fc.height+bob+int((S*sc-S)*0.3)
    im.alpha_composite(fc,(x,max(0,y)))
    d=ImageDraw.Draw(im)
    tw=d.textlength("MrHype420",font=nf); d.text(((BW-tw)/2,BH-52),"MrHype420",font=nf,fill=(57,255,20,255),stroke_width=5,stroke_fill=(0,0,0,255))
    if lab:
        lw=d.textlength(lab,font=sf); d.text(((BW-lw)/2,8),lab,font=sf,fill=(255,205,0,255),stroke_width=6,stroke_fill=(0,0,0,255))
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); print("frames",NF)
