import subprocess,numpy as np,cv2,json,sys
g=sys.argv[1]; fps=5
im=cv2.imread('g1/s617.png'); tpl=cv2.cvtColor(im[433:450,20:106],cv2.COLOR_BGR2GRAY); cv2.imwrite('tpl.png',cv2.resize(im[425:465,0:300],None,fx=4,fy=4))
p=subprocess.Popen(["ffmpeg","-v","error","-i",f"{g}/G.mp4","-vf",f"fps={fps}","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
feed=[];cen=[];out=[]
while True:
    b=p.stdout.read(1280*720*3)
    if len(b)<1280*720*3: break
    f=np.frombuffer(b,np.uint8).reshape(720,1280,3)
    feed.append(f[380:500,0:340].copy()); cen.append(f[60:150,1010:1280].copy())
    ban=f[85:135,1030:1270].astype(int); yel=int(((ban[...,2]>190)&(ban[...,1]>165)&(ban[...,0]<100)).sum())
    c=f[300:420,600:960].astype(int); cy=int(((c[...,2]>180)&(c[...,1]>165)&(c[...,0]<110)).sum())
    r=cv2.matchTemplate(cv2.cvtColor(f[380:560,0:180],cv2.COLOR_BGR2GRAY),tpl,cv2.TM_CCOEFF_NORMED); L=[]
    for _ in range(6):
        _,m,_,l=cv2.minMaxLoc(r)
        if m<.55: break
        L.append((l[1]+380,l[0],round(float(m),2))); r[max(0,l[1]-9):l[1]+9]=-1
    out.append((yel,cy,L))
np.save(f"{g}/feed.npy",np.array(feed)); np.save(f"{g}/ban.npy",np.array(cen)); json.dump(out,open(f"{g}/scan.json","w")); print(g,len(out))
