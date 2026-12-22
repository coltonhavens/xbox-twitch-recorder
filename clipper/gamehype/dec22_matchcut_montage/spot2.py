# consistent game-banner spotlight: find the WHOLE banner (all words of its text block), always put it dead center,
# zoom so it fills the same share of the screen every time, box drawn after the zoom so it never cuts text
import subprocess, json, cv2, numpy as np
G='/home/claude/w/g2v/G.mp4'; ANN='/home/claude/w/ann'
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
def banner_box(png, key, hint):
    tsv=subprocess.run(["tesseract",png,"-","--psm","11","tsv"],capture_output=True,text=True).stdout.splitlines()[1:]
    W=[c.split("\t") for c in tsv]; W=[c for c in W if len(c)==12 and c[11].strip() and float(c[10])>20]
    hit=[c for c in W if key in c[11].upper()]
    x,y,w,h=hint
    if hit: c=hit[0]; x,y,w,h=map(int,c[6:10])
    # grow: words on nearby lines that line up with the banner (left edge within 120 px, 70 px above/below)
    X0,Y0,X1,Y1=x,y,x+w,y+h
    for _ in range(3):
        for c in W:
            a,b,cw,ch=map(int,c[6:10])
            if ch>60 or cw>500: continue
            if a<X1+40 and a+cw>X0-120 and b<Y1+45 and b+ch>Y0-45: X0,Y0,X1,Y1=min(X0,a),min(Y0,b),max(X1,a+cw),max(Y1,b+ch)
    return X0,Y0,X1,Y1
def spot(t,key,hint,wav,out,pre=1.6,hold=2.2,post=0.8,big=False):
    run(["-ss",f"{t+0.3:.3f}","-i",G,"-frames:v","1","-vf","scale=1920:1080","f.png"])
    X0,Y0,X1,Y1=banner_box("f.png",key,hint)
    if big: Y0-=70; X0-=30; X1+=30            # streak banners: keep the icon above the name
    P=28; X0,Y0,X1,Y1=X0-P,Y0-P,X1+P,Y1+P
    bw,bh=X1-X0,Y1-Y0; cx,cy=(X0+X1)/2,(Y0+Y1)/2
    Z=max(1.4,min(3.2,min(0.5*1920/bw,0.42*1080/bh)))     # banner ~half the screen wide every time
    im=cv2.imread("f.png").astype(np.float32)
    g=cv2.cvtColor(cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR).astype(np.float32)
    dim=cv2.GaussianBlur(g,(0,0),5)*0.40
    x0,y0,x1,y1=[int(round(v)) for v in (max(0,X0),max(0,Y0),min(1920,X1),min(1080,Y1))]
    dim[y0:y1,x0:x1]=im[y0:y1,x0:x1]
    M=1200; canvas=cv2.copyMakeBorder(dim.astype(np.uint8),M,M,M,M,cv2.BORDER_CONSTANT,value=(12,12,12))
    N=int(hold*30)
    p=subprocess.Popen(["ffmpeg","-nostdin","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1920x1080","-r","30","-i","-","-i",wav,
        "-filter_complex",f"[1:a]aformat=channel_layouts=stereo,aresample=48000,apad,atrim=0:{hold}[aa]","-map","0:v","-map","[aa]","-t",f"{hold}",
        "-c:v","libx264","-preset","veryfast","-crf","17","-pix_fmt","yuv420p","-c:a","aac","b.mp4"],stdin=subprocess.PIPE)
    for n in range(N):
        e=min(1.0,n/7.0); e=1-(1-e)**3; z=1+(Z-1)*e
        # camera centre glides from the frame centre to the banner centre
        ccx=960+(cx-960)*e; ccy=540+(cy-540)*e
        cw,ch=1920/z,1080/z; ox,oy=ccx-cw/2+M,ccy-ch/2+M
        fr=cv2.resize(canvas[int(oy):int(oy+ch),int(ox):int(ox+cw)],(1920,1080),interpolation=cv2.INTER_CUBIC)
        bx0,by0=(X0+M-ox)*1920/cw,(Y0+M-oy)*1080/ch; bx1,by1=(X1+M-ox)*1920/cw,(Y1+M-oy)*1080/ch
        cv2.rectangle(fr,(int(bx0),int(by0)),(int(bx1),int(by1)),(0,205,255),6,cv2.LINE_AA)
        if n<2: fr=cv2.addWeighted(fr,0.3,np.full_like(fr,255),0.7,0)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    ENC=["-vf","fps=30,scale=1920:1080","-af","aresample=48000","-c:v","libx264","-preset","veryfast","-crf","17","-c:a","aac"]
    run(["-ss",f"{t+0.3-pre:.3f}","-t",f"{pre:.3f}","-i",G,*ENC,"a.mp4"])
    run(["-ss",f"{t+0.3:.3f}","-t",f"{post:.3f}","-i",G,*ENC,"c.mp4"])
    run(["-i","a.mp4","-i","b.mp4","-i","c.mp4","-filter_complex","[0:v][0:a][1:v][1:a][2:v][2:a]concat=n=3:v=1:a=1[v][a]","-map","[v]","-map","[a]","-c:v","libx264","-preset","veryfast","-crf","17","-c:a","aac",out])
    return (X0,Y0,X1,Y1,round(Z,2))
if __name__=="__main__":
    B=json.load(open('/home/claude/w/bb/res.json'))
    tests=[("UAV@219.45","UAV","UAV_ACQ",True),("BLOODTHIRSTY@237.0","BLOODTHIRSTY","BLOODTHIRSTY",False),("TRIPLE@420.5","TRIPLE","TRIPLE",False),
           ("KINGSLAYER@212.1","KINGSLAYER","KINGSLAYER",False),("SENTRY@589.5","SENTRY","SENTRY_ACQ",True),("MERCILESS@604.0","MERCILESS","MERCILESS",False),
           ("GUNSHIP@607.0","GUNSHIP","GUNSHIP_ACQ",True)]
    outs=[]
    for k,key,w,big in tests:
        t,box=B[k]; o=f"s2_{key}.mp4"; print(k,spot(t,key,box,f"{ANN}/{w}.wav",o,hold=2.6 if big else 1.9,big=big),flush=True); outs.append(o)
    ins=[x for o in outs for x in ("-i",o)]; n=len(outs); F='/home/claude/xbox-twitch-recorder/clipper/fonts/Inter-ExtraBold.otf'
    fc="".join(f"[{i}:v][{i}:a]" for i in range(n))+f"concat=n={n}:v=1:a=1[cv][ca];[cv]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:2,eq=brightness=-0.15[bg];[b]scale=1080:-2:flags=lanczos[fg];[bg][fg]overlay=0:(H-h)/2,drawtext=fontfile={F}:text='SPOTLIGHT TEST 2':x=(w-tw)/2:y=440:fontsize=72:fontcolor=white:borderw=6:bordercolor=black[v]"
    run([*ins,"-filter_complex",fc,"-map","[v]","-map","[ca]","-c:v","libx264","-preset","medium","-b:v","6M","-c:a","aac","-b:a","192k","-movflags","+faststart","spotlight_test2.mp4"])
