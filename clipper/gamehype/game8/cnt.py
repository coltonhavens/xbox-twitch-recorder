import subprocess, numpy as np, cv2, json
exec(open("/tmp/g8/ftG.py").read().split("A,B=")[0])   # fr, goldmask, tpl
p=subprocess.Popen(["ffmpeg","-v","error","-i","/tmp/g8/G.mp4","-vf","fps=30,crop=240:300:0:220","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
N=[]
while True:
    b=p.stdout.read(240*300*3)
    if len(b)<240*300*3: break
    m=goldmask(np.frombuffer(b,np.uint8).reshape(300,240,3))
    r=cv2.matchTemplate(m,tpl,cv2.TM_CCOEFF_NORMED); rr=r[:,15:35].max(axis=1); ys=[]
    for y in np.argsort(-rr):
        if rr[y]<0.45: break
        if all(abs(y-q)>9 for q in ys): ys.append(int(y))
    N.append(len(ys))
N=np.array(N); json.dump(N.tolist(),open("/tmp/g8/N.json","w"))
# smooth: mode over 0.5 s windows
S=np.array([np.bincount(N[max(0,i-7):i+8]).argmax() for i in range(len(N))])
ev=[]
for i in range(1,len(S)):
    if S[i]>S[i-1]: ev+= [round(i/30,2)]*(S[i]-S[i-1])
print(len(ev),"increases:",ev)
