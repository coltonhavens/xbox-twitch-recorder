import sys,subprocess,numpy as np,cv2
g=sys.argv[1]; out=sys.argv[2]; step=float(sys.argv[3]); pre=float(sys.argv[4]); n=int(sys.argv[5]); cols=int(sys.argv[6]); ts=[float(x) for x in sys.argv[7:]]
W=1920//cols; H=W*9//16; rows=[]
for t in ts:
    a=t-pre
    r=subprocess.run(["ffmpeg","-v","error","-ss",f"{a:.3f}","-i",f"{g}/G.mp4","-t",f"{step*n+.2:.3f}","-vf",f"fps={1/step},scale={W}:{H}","-frames:v",str(n),"-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    f=np.frombuffer(r,np.uint8).reshape(-1,H,W,3).copy()
    if len(f)<n: f=np.concatenate([f,np.zeros((n-len(f),H,W,3),np.uint8)])
    for i in range(n): cv2.putText(f[i],f"{a+i*step:.2f}",(W//2-50,24),0,.75,(0,0,0),4); cv2.putText(f[i],f"{a+i*step:.2f}",(W//2-50,24),0,.75,(0,255,255),2)
    for i in range(0,n,cols): rows.append(np.hstack(f[i:i+cols]))
cv2.imwrite(out,np.vstack(rows),[1,85])
