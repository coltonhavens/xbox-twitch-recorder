import subprocess,sys,numpy as np,cv2
src,out,fps=sys.argv[1],sys.argv[2],float(sys.argv[3]); rngs=[tuple(map(float,r.split('-'))) for r in sys.argv[4].split(',')]
rows=[]
for a,b in rngs:
    p=subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-i",src,"-t",str(b-a+0.01),"-vf",f"fps={fps}","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True)
    fr=np.frombuffer(p.stdout,np.uint8).reshape(-1,720,1280,3); tiles=[]
    for i,f in enumerate(fr):
        c=cv2.resize(f[120:600,240:1040],(240,144)).copy(); k=cv2.resize(f[30:68,1220:1270],(75,57)); c[0:57,165:240]=k
        cv2.putText(c,f"{a+i/fps:.2f}",(2,140),0,0.45,(0,255,255),1); tiles.append(c)
    rows.append(np.hstack(tiles))
W=max(r.shape[1] for r in rows); im=np.vstack([np.pad(r,((0,0),(0,W-r.shape[1]),(0,0))) for r in rows]); cv2.imwrite(out,im,[cv2.IMWRITE_JPEG_QUALITY,80])
