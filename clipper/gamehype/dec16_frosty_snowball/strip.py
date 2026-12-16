import sys,subprocess,numpy as np,cv2
# strip.py G out pre step n W t...
g,out,pre,step,n,W=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]); ts=[float(x) for x in sys.argv[7:]]
H=W*9//16; rows=[]
for t in ts:
    a=t-pre
    r=subprocess.run(["ffmpeg","-v","error","-ss",f"{a:.3f}","-i",f"{g}/G.mp4","-t",f"{step*n+.2:.3f}","-vf",f"fps={1/step}:round=near,scale={W}:{H}","-frames:v",str(n),"-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    f=np.frombuffer(r,np.uint8).reshape(-1,H,W,3).copy()
    if len(f)<n: f=np.concatenate([f,np.zeros((n-len(f),H,W,3),np.uint8)])
    for i in range(n):
        cv2.putText(f[i],f"{a+i*step:.2f}",(4,H-6),0,.5,(0,0,0),3); cv2.putText(f[i],f"{a+i*step:.2f}",(4,H-6),0,.5,(0,255,255),1)
    rows.append(np.hstack(f))
cv2.imwrite(out,np.vstack(rows),[1,86])
