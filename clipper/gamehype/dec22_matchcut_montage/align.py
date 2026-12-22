# nudge the first frames after each cut so the gun lands where it was in the frame before the cut, easing back over 0.4 s
import json, subprocess, numpy as np, cv2
TL=json.load(open('tl.json')); W,H=1920,1080; N=12
def frame(f, last):
    a=["ffmpeg","-v","error"]+(["-sseof","-0.1"] if last else [])+["-i",f,"-frames:v","1","-f","rawvideo","-pix_fmt","gray","-"]
    return np.frombuffer(subprocess.run(a,capture_output=True).stdout,np.uint8)[:W*H].reshape(H,W)
for k in range(1,len(TL)):
    if TL[k][4]==TL[k-1][4]: continue
    A=frame(f"s{k-1:02d}.mp4",True); B=frame(f"s{k:02d}.mp4",False)
    ra=A[560:1000,900:1600].astype(np.float32); rb=B[560:1000,900:1600].astype(np.float32)
    win=cv2.createHanningWindow(ra.shape[::-1],cv2.CV_32F)
    (dx,dy),resp=cv2.phaseCorrelate(rb,ra,win)
    print(k,"shift",round(dx,1),round(dy,1),"resp",round(resp,3))
    if resp<0.05 or max(abs(dx),abs(dy))>140 or max(abs(dx),abs(dy))<4: continue
    src=f"s{k:02d}.mp4"; tmp=f"al{k:02d}.mp4"
    p=subprocess.Popen(["ffmpeg","-v","error","-i",src,"-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
    q=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-i",src,"-map","0:v","-map","1:a",
        "-c:v","libx264","-preset","veryfast","-crf","16","-pix_fmt","yuv420p","-c:a","copy","-shortest",tmp],stdin=subprocess.PIPE)
    n=0
    while True:
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        f=np.frombuffer(b,np.uint8).reshape(H,W,3)
        if n<N:
            e=0.5*(1+np.cos(np.pi*n/N))          # 1 -> 0 smoothly
            ddx,ddy=dx*e,dy*e; s=1+e*(2*max(abs(dx)/W,abs(dy)/H)+0.004)
            M=np.float32([[s,0,(1-s)*W/2+ddx],[0,s,(1-s)*H/2+ddy]])
            f=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        q.stdin.write(f.tobytes()); n+=1
    q.stdin.close(); q.wait(); p.wait()
    subprocess.run(["mv",tmp,src])
