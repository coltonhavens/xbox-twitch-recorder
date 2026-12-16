import subprocess,numpy as np,cv2,json,sys
g=sys.argv[1]; fps=10
p=subprocess.Popen(["ffmpeg","-v","error","-i",f"{g}/G.mp4","-vf",f"fps={fps}","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
im=cv2.imread('f2.png'); tpl=cv2.cvtColor(im[436:452,27:121],cv2.COLOR_BGR2GRAY)
xp=[];crops=[];feed=[]
while True:
    b=p.stdout.read(1280*720*3)
    if len(b)<1280*720*3: break
    f=np.frombuffer(b,np.uint8).reshape(720,1280,3)
    c=f[300:335,620:760]; h=cv2.cvtColor(c,cv2.COLOR_BGR2HSV)
    xp.append(int(((h[...,0]>15)&(h[...,0]<38)&(h[...,1]>90)&(h[...,2]>180)).sum()))
    r=cv2.matchTemplate(cv2.cvtColor(f[380:470,0:200],cv2.COLOR_BGR2GRAY),tpl,cv2.TM_CCOEFF_NORMED); L=[]
    for _ in range(4):
        _,m,_,l=cv2.minMaxLoc(r)
        if m<.6: break
        L.append((l[1]+380,l[0],round(float(m),2))); r[max(0,l[1]-8):l[1]+8]=-1
    feed.append(L)
    crops.append(np.vstack([np.hstack([f[385:475,15:315],f[295:385,620:880]]),np.hstack([f[600:690,490:790],f[140:230,500:760]])]))
np.save(f"{g}/cr.npy",np.array(crops)); json.dump([xp,feed],open(f"{g}/xp.json","w")); print(g,len(xp))
