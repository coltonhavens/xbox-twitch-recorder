# concat -> 3D captions -> cartoon -> audio mix -> final 16:9 (size-capped) + vertical 1080x1920
import json, subprocess, os, numpy as np
from PIL import Image, ImageDraw, ImageFont
os.chdir("/tmp/sgb/b"); CL="/home/claude/xbox-twitch-recorder/clipper"
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
if not os.path.exists("game.mp4"): run(["-f","concat","-safe","0","-i","list.txt","-c:v","libx264","-preset","veryfast","-crf","16","-pix_fmt","yuv420p","-r","30","-c:a","aac","-b:a","192k","-ar","48000","-ac","2","game.mp4"])
if not os.path.exists("cap.mp4"): subprocess.run(["python3",CL+"/depthcap.py","game.mp4","cap.mp4","chunks.json"],check=True)
# cartoon
FPS=30; dur=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0","game.mp4"],capture_output=True,text=True).stdout); NF=int(dur*FPS)
BW,BH,S=420,470,360; K=CL+"/kit/k{}.png"; FONT=CL+"/fonts/Inter-ExtraBold.otf"
faces={i:Image.open(K.format(i)).convert("RGBA").resize((S,S),Image.LANCZOS) for i in range(9)}
nf=ImageFont.truetype(FONT,30); sf=ImageFont.truetype(FONT,44)
EV=[tuple(e) for e in json.load(open("ev.json"))]
def state(t):
    out=(0,None,None)
    for t0,t1,f,lab in EV:
        if t0<=t<t1: out=(f,lab,t0)
    return out
REDO=not os.path.exists("avatar.mov")
if REDO: p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgba","-s",f"{BW}x{BH}","-r","30","-i","-","-c:v","qtrle","avatar.mov"],stdin=subprocess.PIPE)
for n in (range(NF) if REDO else []):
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
if REDO: p.stdin.close(); p.wait()
M=json.load(open("mixargs.json")); fc=open("mix_fc.txt").read()
args=M["args"]; args[1]="game.mp4"
run([*args,"-filter_complex",fc,"-map","[a]","-c:a","pcm_s16le","mix.wav"])
TOT=M["TOT"]; AAR=[x["t"] for x in json.load(open("timeline.json")) if x["f"]=="a.mp4"][0]
run(["-i","cap.mp4","-i","avatar.mov","-i","mix.wav","-filter_complex",
     f"[0:v][1:v]overlay=W-w-20:H-h-10:enable='lt(t,{AAR:.3f})',format=yuv420p[v]","-map","[v]","-map","2:a",
     "-c:v","libx264","-preset","medium","-b:v","8M","-maxrate","9M","-bufsize","16M","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","final_16x9.mp4"])
# vertical: full frame 1080 wide over blurred fill, headline on top
run(["-i","final_16x9.mp4","-filter_complex",
     "[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.15[bg];[b]scale=1080:-2[fg];[bg][fg]overlay=0:(H-h)/2,"
     f"drawtext=fontfile={FONT}:text='WAIT FOR THE':x=(w-tw)/2:y=330:fontsize=86:fontcolor=white:borderw=8:bordercolor=black,"
     f"drawtext=fontfile={FONT}:text='TRIPLE':x=(w-tw)/2:y=430:fontsize=120:fontcolor=0xFFCD00:borderw=9:bordercolor=black,"
     f"drawtext=fontfile={FONT}:text='MrHype420':x=(w-tw)/2:y=1480:fontsize=64:fontcolor=0x39FF14:borderw=7:bordercolor=black[v]",
     "-map","[v]","-map","0:a","-c:v","libx264","-preset","medium","-b:v","7M","-maxrate","8M","-bufsize","14M","-pix_fmt","yuv420p","-c:a","copy","final_vertical.mp4"])
for f in ("final_16x9.mp4","final_vertical.mp4"): print(f, round(os.path.getsize(f)/1e6,1),"MB")
