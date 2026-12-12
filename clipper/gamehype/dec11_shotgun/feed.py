import subprocess, numpy as np, cv2, json, sys
TS=sys.argv[1]; OUT=sys.argv[2]; FPS=10
p=subprocess.Popen(["ffmpeg","-v","error","-i",TS,"-vf",f"fps={FPS},crop=300:260:0:260","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
W,H=300,260; tracks=[]; live=[]; n=0
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    hsv=cv2.cvtColor(np.frombuffer(b,np.uint8).reshape(H,W,3),cv2.COLOR_BGR2HSV)
    m=(hsv[...,0]>15)&(hsv[...,0]<35)&(hsv[...,1]>80)&(hsv[...,2]>140)
    rs=m[:,10:140].sum(axis=1)
    rows=np.where(rs>=6)[0]; bands=[]
    for r in rows:
        if bands and r-bands[-1][1]<=2: bands[-1][1]=r
        else: bands.append([r,r])
    ys=[(a+c)//2 for a,c in bands if 5<=c-a<=16]
    t=n/FPS; used=set()
    for y in ys:
        cand=[tr for tr in live if id(tr) not in used and -20<=y-tr["y"]<=3]
        if cand:
            tr=min(cand,key=lambda q:abs(y-q["y"])); tr["y"]=y; tr["last"]=t; tr["hits"]+=1; used.add(id(tr))
        else:
            tr={"start":round(t,1),"y0":int(y),"y":int(y),"last":t,"hits":1}; tracks.append(tr); live.append(tr); used.add(id(tr))
    live=[tr for tr in live if t-tr["last"]<=0.6]
    n+=1
real=[{"t":tr["start"],"y":tr["y0"]} for tr in tracks if tr["hits"]>=12]
json.dump(real,open(OUT,"w")); print(len(real))
