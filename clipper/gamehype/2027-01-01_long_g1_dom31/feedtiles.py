import sys,subprocess,numpy as np,cv2
src,out=sys.argv[1],sys.argv[2]; ts=[float(x) for x in sys.argv[3].split(',')]
tiles=[]
for t in ts:
    p=subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-i",src,"-frames:v","1","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True)
    f=np.frombuffer(p.stdout,np.uint8).reshape(720,1280,3)
    c=np.vstack([cv2.resize(f[370:470,0:330],(495,150)), cv2.resize(f[300:380,540:740],(495,198))]).copy()
    cv2.putText(c,f"{t:.1f}",(380,20),0,0.7,(0,255,255),2); tiles.append(c)
rows=[np.hstack(tiles[i:i+5]+[np.zeros_like(tiles[0])]*(5-len(tiles[i:i+5]))) for i in range(0,len(tiles),5)]
cv2.imwrite(out,np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,85])
