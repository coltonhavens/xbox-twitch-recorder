import sys,subprocess,numpy as np,cv2
src,out=sys.argv[1],sys.argv[2]; ts=[float(x) for x in sys.argv[3].split(',')]
tiles=[]
for t in ts:
    p=subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-i",src,"-frames:v","1","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True)
    f=np.frombuffer(p.stdout,np.uint8).reshape(720,1280,3)
    c=np.vstack([cv2.resize(f[610:710,420:860],(440,100)), cv2.resize(f[360:480,0:360],(440,146))]).copy()
    cv2.putText(c,f"{t:.1f}",(2,18),0,0.6,(0,255,255),2); tiles.append(c)
rows=[np.hstack(tiles[i:i+6]+[np.zeros_like(tiles[0])]*(6-len(tiles[i:i+6]))) for i in range(0,len(tiles),6)]
cv2.imwrite(out,np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,85])
