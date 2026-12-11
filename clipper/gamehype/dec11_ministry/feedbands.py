import subprocess, numpy as np, cv2, json, sys
G=sys.argv[1]; out=sys.argv[2]; X0,X1,Y0,Y1=26,124,220,520
def gm(c):
    hsv=cv2.cvtColor(c,cv2.COLOR_BGR2HSV)
    return ((hsv[...,0]>=8)&(hsv[...,0]<=28)&(hsv[...,1]>120)&(hsv[...,2]>150))
def bands(m):
    rows=m.sum(1); on=rows>=12; b=[]; i=0
    while i<len(on):
        if on[i]:
            j=i
            while j<len(on) and on[j]: j+=1
            if 4<=j-i<=16: b.append((i+j)//2)
            i=j
        else: i+=1
    return b
if __name__=="__main__":
    W=X1-X0; H=Y1-Y0
    p=subprocess.Popen(["ffmpeg","-v","error","-i",G,"-vf",f"fps=30,crop={W}:{H}:{X0}:{Y0}","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
    tracks=[]; live=[]; n=0; N=[]
    while True:
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        ys=bands(gm(np.frombuffer(b,np.uint8).reshape(H,W,3))); N.append(len(ys))
        t=n/30; used=set()
        for y in sorted(ys):
            cand=[tr for tr in live if id(tr) not in used and -20<=y-tr["y"]<=4]
            if cand:
                tr=min(cand,key=lambda q:abs(y-q["y"])); tr["y"]=y; tr["last"]=t; tr["hits"]+=1; used.add(id(tr))
            else:
                tr={"start":round(t,2),"y":y,"last":t,"hits":1}; tracks.append(tr); live.append(tr); used.add(id(tr))
        live=[tr for tr in live if t-tr["last"]<=0.6]
        n+=1
    json.dump({"tracks":tracks,"N":N},open(out,"w"))
    for h in (20,30,36,45): print(h,len([t for t in tracks if t["hits"]>=h]))
