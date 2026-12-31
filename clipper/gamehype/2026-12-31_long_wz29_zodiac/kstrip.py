import subprocess,sys,numpy as np,cv2
src,out,fps=sys.argv[1],sys.argv[2],float(sys.argv[3]); rngs=[tuple(map(float,r.split('-'))) for r in sys.argv[4].split(',')]
rows=[]
for a,b in rngs:
    p=subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-i",src,"-t",str(b-a+0.01),"-vf",f"fps={fps},crop=60:40:1214:30,scale=120:80","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True)
    fr=np.frombuffer(p.stdout,np.uint8).reshape(-1,80,120,3); tiles=[]
    for i,f in enumerate(fr):
        c=np.zeros((96,120,3),np.uint8); c[:80]=f; cv2.putText(c,f"{a+i/fps:.1f}",(2,93),0,0.4,(0,255,255),1); tiles.append(c)
    for j in range(0,len(tiles),16):
        r=tiles[j:j+16]; r+= [np.zeros_like(tiles[0])]*(16-len(r)); rows.append(np.hstack(r))
W=max(r.shape[1] for r in rows); im=np.vstack([np.pad(r,((0,0),(0,W-r.shape[1]),(0,0))) for r in rows]); cv2.imwrite(out,im)
