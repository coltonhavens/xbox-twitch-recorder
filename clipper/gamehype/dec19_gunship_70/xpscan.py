# XP pop-up scan at 10 fps on G.mp4 (720p). saves xp counts + 5fps small crops (feed+xp+killcard) for sheets
import subprocess,numpy as np,cv2,json,sys
g=sys.argv[1]; fps=10
p=subprocess.Popen(["ffmpeg","-nostdin","-v","error","-i",f"{g}/G.mp4","-vf",f"fps={fps}","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
xp=[];crops=[];n=0;red=[]
while True:
    b=p.stdout.read(1280*720*3)
    if len(b)<1280*720*3: break
    f=np.frombuffer(b,np.uint8).reshape(720,1280,3)
    h=cv2.cvtColor(f[300:335,620:760],cv2.COLOR_BGR2HSV)
    xp.append(int(((h[...,0]>15)&(h[...,0]<38)&(h[...,1]>90)&(h[...,2]>180)).sum()))
    hh=cv2.cvtColor(cv2.resize(f,(160,90)),cv2.COLOR_BGR2HSV); red.append(float((((hh[...,0]<8)|(hh[...,0]>170))&(hh[...,1]>120)&(hh[...,2]>80)).mean()))
    if n%2==0: crops.append(np.vstack([np.hstack([f[385:475,15:315],f[295:385,620:880]]),np.hstack([f[600:690,490:790],f[140:230,500:760]])]))
    n+=1
np.save(f"{g}/cr.npy",np.array(crops)); json.dump({"xp":xp,"red":red},open(f"{g}/xp.json","w")); print(g,n)
