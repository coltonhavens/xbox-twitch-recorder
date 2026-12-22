# freeze on the GAME's own banner: punch-in + spotlight on its real position, announcer after it pops
import subprocess,sys,json
G='/home/claude/w/g2v/G.mp4'; ANN='/home/claude/w/ann'
def spot(t,box,wav,out,pre=1.6,hold=2.0,post=0.8,zoom=1.6):
    if box[3]<20: zoom=2.4
    x,y,w,h=box
    # for medals the text is small: widen the box to include the icon/XP line
    pad=40 if h<20 else 25
    if h>=20: y=y-55; h=h+70; x=x-40; w=w+80
    x0,y0,x1,y1=x-pad-(60 if h<20 else 0),y-pad,x+w+pad,y+h+pad
    cx,cy=(x0+x1)/2,(y0+y1)/2
    raw=out+".raw.mp4"
    # A: real time up to the pop (t), B: freeze frame at t+0.25 with punch-in to the banner + spotlight, C: real time after
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-ss",f"{t-pre:.3f}","-t",f"{pre+0.25:.3f}","-i",G,"-vf","fps=30,scale=1920:1080","-af","aresample=48000","-c:v","libx264","-preset","veryfast","-crf","17","-c:a","aac","a.mp4"],check=True)
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-ss",f"{t+0.25:.3f}","-i",G,"-frames:v","1","-vf","scale=1920:1080","f.png"],check=True)
    import cv2, numpy as np
    im=cv2.imread("f.png").astype(np.float32)
    dim=cv2.GaussianBlur(cv2.cvtColor(cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR).astype(np.float32),(0,0),4)*0.45+im*0.15
    X0,Y0,X1,Y1=int(x0),int(y0),int(x1),int(y1)
    dim[Y0:Y1,X0:X1]=np.clip(im[Y0:Y1,X0:X1]*1.05,0,255)
    base=dim.astype(np.uint8); cv2.rectangle(base,(X0-5,Y0-5),(X1+5,Y1+5),(0,205,255),5,cv2.LINE_AA)
    N=int(hold*30)
    p=subprocess.Popen(["ffmpeg","-nostdin","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1920x1080","-r","30","-i","-","-i",wav,
        "-filter_complex",f"[1:a]aformat=channel_layouts=stereo,aresample=48000,apad,atrim=0:{hold}[aa]","-map","0:v","-map","[aa]","-t",f"{hold}",
        "-c:v","libx264","-preset","veryfast","-crf","17","-pix_fmt","yuv420p","-c:a","aac","b.mp4"],stdin=subprocess.PIPE)
    for n in range(N):
        e=min(1.0,n/8.0); e=1-(1-e)**3; z=1+(zoom-1)*e
        cw,ch=1920/z,1080/z
        ox=min(max(0,cx-cw/2),1920-cw); oy=min(max(0,cy-ch/2),1080-ch)
        fr=cv2.resize(base[int(oy):int(oy+ch),int(ox):int(ox+cw)],(1920,1080),interpolation=cv2.INTER_CUBIC)
        if n<2: fr=cv2.addWeighted(fr,0.3,np.full_like(fr,255),0.7,0)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-ss",f"{t+0.25:.3f}","-t",f"{post:.3f}","-i",G,"-vf","fps=30,scale=1920:1080","-af","aresample=48000","-c:v","libx264","-preset","veryfast","-crf","17","-c:a","aac","c.mp4"],check=True)
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-i","a.mp4","-i","b.mp4","-i","c.mp4","-filter_complex","[0:v][0:a][1:v][1:a][2:v][2:a]concat=n=3:v=1:a=1[v][a]","-map","[v]","-map","[a]","-c:v","libx264","-preset","veryfast","-crf","17","-c:a","aac",out],check=True)
B=json.load(open('/home/claude/w/bb/res.json'))
tests=[("UAV@219.45","UAV_ACQ"),("BLOODTHIRSTY@237.0","BLOODTHIRSTY"),("SENTRY@589.5","SENTRY_ACQ"),("MERCILESS@604.0","MERCILESS"),("GUNSHIP@607.0","GUNSHIP_ACQ")]
outs=[]
for k,w in tests:
    t,box=B[k]; o=f"sp_{k.split('@')[0]}.mp4"; spot(t,box,f"{ANN}/{w}.wav",o,hold=2.6 if 'ACQ' in w else 1.8); outs.append(o); print(o,flush=True)
ins=[x for o in outs for x in ("-i",o)]
n=len(outs); F='/home/claude/xbox-twitch-recorder/clipper/fonts/Inter-ExtraBold.otf'
fc="".join(f"[{i}:v][{i}:a]" for i in range(n))+f"concat=n={n}:v=1:a=1[cv][ca];[cv]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:2,eq=brightness=-0.15[bg];[b]scale=1080:-2:flags=lanczos[fg];[bg][fg]overlay=0:(H-h)/2,drawtext=fontfile={F}:text='GAME BANNER SPOTLIGHT TEST':x=(w-tw)/2:y=440:fontsize=64:fontcolor=white:borderw=6:bordercolor=black[v]"
subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*ins,"-filter_complex",fc,"-map","[v]","-map","[ca]","-c:v","libx264","-preset","medium","-b:v","6M","-c:a","aac","-b:a","192k","-movflags","+faststart","spotlight_test.mp4"],check=True)
print("done")
