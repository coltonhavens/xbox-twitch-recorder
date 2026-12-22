import subprocess, json, cv2, numpy as np, os
from spot2 import run, G, ANN
def find_center(key, t0, t1):
    t=t0
    while t<=t1:
        run(["-ss",f"{t:.2f}","-i",G,"-frames:v","1","-vf","scale=1920:1080,crop=1200:560:360:40","fc.png"])
        for line in subprocess.run(["tesseract","fc.png","-","--psm","11","tsv"],capture_output=True,text=True).stdout.splitlines()[1:]:
            c=line.split("\t")
            if len(c)==12 and key in c[11].upper() and float(c[10])>30 and int(c[9])>=18:
                x,y,w,h=map(int,c[6:10]); return round(t,2),(360+x+w/2,40+y+h/2,w,h)
        t+=0.1
    return None
def spot(t,center,kind,wav,out,pre=1.6,hold=2.2,post=0.8):
    cx,cy,ww,wh=center
    if kind=="streak": bw,bh=600,250; cy=cy-25     # icon above, PRESS line below
    else: bw,bh=560,140
    X0,Y0,X1,Y1=cx-bw/2,cy-bh/2,cx+bw/2,cy+bh/2
    Z=0.55*1920/bw if kind=="streak" else 0.5*1920/bw
    run(["-ss",f"{t:.3f}","-i",G,"-frames:v","1","-vf","scale=1920:1080","f.png"])
    im=cv2.imread("f.png").astype(np.float32)
    g=cv2.cvtColor(cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR).astype(np.float32)
    dim=cv2.GaussianBlur(g,(0,0),5)*0.40
    x0,y0,x1,y1=[int(round(v)) for v in (max(0,X0),max(0,Y0),min(1920,X1),min(1080,Y1))]
    dim[y0:y1,x0:x1]=np.clip((im[y0:y1,x0:x1]-128)*1.35+105,0,255)
    M=1200; canvas=cv2.copyMakeBorder(dim.astype(np.uint8),M,M,M,M,cv2.BORDER_CONSTANT,value=(12,12,12))
    N=int(hold*30)
    p=subprocess.Popen(["ffmpeg","-nostdin","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1920x1080","-r","30","-i","-","-i",wav,
        "-filter_complex",f"[1:a]aformat=channel_layouts=stereo,aresample=48000,apad,atrim=0:{hold}[aa]","-map","0:v","-map","[aa]","-t",f"{hold}",
        "-c:v","libx264","-preset","veryfast","-crf","17","-pix_fmt","yuv420p","-c:a","aac","b.mp4"],stdin=subprocess.PIPE)
    for n in range(N):
        e=min(1.0,n/7.0); e=1-(1-e)**3; z=1+(Z-1)*e
        ccx=960+(cx-960)*e; ccy=540+(cy-540)*e
        cw,ch=1920/z,1080/z; ox,oy=ccx-cw/2+M,ccy-ch/2+M
        fr=cv2.resize(canvas[int(oy):int(oy+ch),int(ox):int(ox+cw)],(1920,1080),interpolation=cv2.INTER_CUBIC)
        bx0,by0=(X0+M-ox)*1920/cw,(Y0+M-oy)*1080/ch; bx1,by1=(X1+M-ox)*1920/cw,(Y1+M-oy)*1080/ch
        cv2.rectangle(fr,(int(bx0),int(by0)),(int(bx1),int(by1)),(0,205,255),6,cv2.LINE_AA)
        if n<2: fr=cv2.addWeighted(fr,0.3,np.full_like(fr,255),0.7,0)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    ENC=["-vf","fps=30,scale=1920:1080","-af","aresample=48000","-c:v","libx264","-preset","veryfast","-crf","17","-c:a","aac"]
    run(["-ss",f"{t-pre:.3f}","-t",f"{pre:.3f}","-i",G,*ENC,"a.mp4"])
    run(["-ss",f"{t:.3f}","-t",f"{post:.3f}","-i",G,*ENC,"c.mp4"])
    run(["-i","a.mp4","-i","b.mp4","-i","c.mp4","-filter_complex","[0:v][0:a][1:v][1:a][2:v][2:a]concat=n=3:v=1:a=1[v][a]","-map","[v]","-map","[a]","-c:v","libx264","-preset","veryfast","-crf","17","-c:a","aac",out])
if __name__=="__main__":
    T=[("UAV",219.45,"streak","UAV_ACQ"),("BLOODTHIRSTY",237.0,"medal","BLOODTHIRSTY"),("TRIPLE",420.5,"medal","TRIPLE"),("SENTRY",589.5,"streak","SENTRY_ACQ"),
       ("MERCILESS",604.0,"medal","MERCILESS"),("GUNSHIP",607.0,"streak","GUNSHIP_ACQ")]
    outs=[]; found={}
    for key,e,kind,w in T:
        r=find_center(key,e-3.0,e+3.0)
        print(key,e,r,flush=True)
        if not r: continue
        found[key]=r; o=f"s3_{key}.mp4"; spot(r[0]+0.35,r[1],kind,f"{ANN}/{w}.wav",o,hold=2.6 if kind=="streak" else 1.9); outs.append(o)
    json.dump(found,open("centers.json","w"))
    ins=[x for o in outs for x in ("-i",o)]; n=len(outs); F='/home/claude/xbox-twitch-recorder/clipper/fonts/Inter-ExtraBold.otf'
    fc="".join(f"[{i}:v][{i}:a]" for i in range(n))+f"concat=n={n}:v=1:a=1[cv][ca];[cv]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:2,eq=brightness=-0.15[bg];[b]scale=1080:-2:flags=lanczos[fg];[bg][fg]overlay=0:(H-h)/2[v]"
    run([*ins,"-filter_complex",fc,"-map","[v]","-map","[ca]","-c:v","libx264","-preset","medium","-b:v","6M","-c:a","aac","-b:a","192k","-movflags","+faststart","spotlight_test3.mp4"])
    for o in outs: run(["-sseof","-1.5","-i",o,"-frames:v","1","-vf","scale=480:-1",o+".png"])
