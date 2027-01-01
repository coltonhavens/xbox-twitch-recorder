import subprocess, numpy as np, cv2, json, sys
TS=sys.argv[3]
def fr(t):
    b=subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-i",TS,"-frames:v","1","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    return np.frombuffer(b,np.uint8).reshape(720,1280,3)
def goldmask(c):
    hsv=cv2.cvtColor(c,cv2.COLOR_BGR2HSV)
    return (((hsv[...,0]>15)&(hsv[...,0]<35)&(hsv[...,1]>80)&(hsv[...,2]>140))*255).astype(np.uint8)
TT=float(sys.argv[4]); Y0=int(sys.argv[5]); tpl=goldmask(fr(TT)[Y0:Y0+14,28:124])
A,B=float(sys.argv[1]),float(sys.argv[2])
p=subprocess.Popen(["ffmpeg","-v","error","-ss",str(A),"-t",str(B-A),"-i",TS,"-vf","fps=10,crop=240:240:0:270","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
tracks=[]; live=[]; n=0
while True:
    b=p.stdout.read(240*240*3)
    if len(b)<240*240*3: break
    m=goldmask(np.frombuffer(b,np.uint8).reshape(240,240,3))
    r=cv2.matchTemplate(m,tpl,cv2.TM_CCOEFF_NORMED)
    rr=r[:,18:38].max(axis=1); ys=[]
    for y in np.argsort(-rr):
        if rr[y]<0.30: break
        if all(abs(y-q)>9 for q in ys): ys.append(int(y))
    t=A+n/10; used=set()
    for y in sorted(ys):
        cand=[tr for tr in live if id(tr) not in used and -20<=y-tr["y"]<=3]
        if cand:
            tr=min(cand,key=lambda q:abs(y-q["y"])); tr["y"]=y; tr["last"]=t; tr["hits"]+=1; used.add(id(tr))
        else:
            tr={"start":round(t,1),"y":y,"last":t,"hits":1}; tracks.append(tr); live.append(tr); used.add(id(tr))
    live=[tr for tr in live if t-tr["last"]<=0.6]
    n+=1
real=[tr for tr in tracks if tr["hits"]>=8]
print(len(real),"kills:",[tr["start"] for tr in real])
json.dump([tr["start"] for tr in real],open(sys.argv[6],"w"))
