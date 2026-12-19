# count his gold kill-feed lines (left column) per frame at 10 fps; increases = new kills. usage: goldcnt.py gdir
import subprocess,numpy as np,cv2,json,sys
g=sys.argv[1]
p=subprocess.Popen(["ffmpeg","-nostdin","-v","error","-ss",sys.argv[2],"-t",sys.argv[3],"-i",f"{g}/G.mp4","-vf","fps=10,crop=110:200:15:330","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
N=[]
while True:
    b=p.stdout.read(110*200*3)
    if len(b)<110*200*3: break
    h=cv2.cvtColor(np.frombuffer(b,np.uint8).reshape(200,110,3),cv2.COLOR_BGR2HSV)
    m=(h[...,0]>14)&(h[...,0]<36)&(h[...,1]>35)&(h[...,2]>80)
    rows=m[:,8:100].sum(1)>=12
    n=0;run=0
    for r in list(rows)+[False]:
        if r: run+=1
        else:
            if run>=4: n+=1
            run=0
    N.append(n)
json.dump(N,open(f"{g}/goldN_gs.json","w"))
N=np.array(N); S=np.array([np.bincount(N[max(0,i-3):i+4]).argmax() for i in range(len(N))])
ev=[]
for i in range(1,len(S)):
    if S[i]>S[i-1]: ev+=[round(float(sys.argv[2])+i/10,1)]*(S[i]-S[i-1])
json.dump(ev,open(f"{g}/goldev_gs.json","w")); print(len(ev),ev)
