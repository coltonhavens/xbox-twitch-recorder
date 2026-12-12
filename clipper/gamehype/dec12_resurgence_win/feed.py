import subprocess, numpy as np, cv2, json
fr=cv2.imread("f/g400.png"); tpl=cv2.cvtColor(fr[402:418,18:106],cv2.COLOR_BGR2GRAY)
cv2.imwrite("f/tpl.png",cv2.resize(fr[400:420,14:110],None,fx=4,fy=4))
X0,Y0,W,H=0,280,140,280
p=subprocess.Popen(["ffmpeg","-v","error","-i","G.mp4","-vf",f"fps=10,crop={W}:{H}:{X0}:{Y0},format=gray","-f","rawvideo","-"],stdout=subprocess.PIPE)
out=[]; n=0
while True:
    b=p.stdout.read(W*H)
    if len(b)<W*H: break
    g=np.frombuffer(b,np.uint8).reshape(H,W)
    r=cv2.matchTemplate(g,tpl,cv2.TM_CCOEFF_NORMED)
    ys=[]
    rr=r.copy()
    for _ in range(6):
        _,mv,_,ml=cv2.minMaxLoc(rr)
        if mv<0.6: break
        ys.append((ml[1]+Y0,ml[0],round(float(mv),2))); rr[max(0,ml[1]-8):ml[1]+8,:]=-1
    out.append(ys); n+=1
json.dump(out,open("feed.json","w")); print(n)
