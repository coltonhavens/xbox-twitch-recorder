import json,subprocess,numpy as np,cv2
for nm,ts in [("A","/tmp/sg/v_2955990978.ts"),("B","/tmp/sg/v_2956101972.ts")]:
    ks=json.load(open(f"/tmp/sg/mine{nm}.json")); tiles=[]
    for t in ks:
        b=subprocess.run(["ffmpeg","-v","error","-ss",str(t+0.1),"-i",ts,"-frames:v","1","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
        f=np.frombuffer(b,np.uint8).reshape(720,1280,3)
        c=cv2.resize(f[598:632,960:1170],(315,51))
        cv2.putText(c,str(round(t,1)),(2,12),cv2.FONT_HERSHEY_SIMPLEX,0.42,(0,255,255),1); tiles.append(c)
    while len(tiles)%8: tiles.append(np.zeros_like(tiles[0]))
    rows=[np.hstack(tiles[i:i+8]) for i in range(0,len(tiles),8)]
    cv2.imwrite(f"/tmp/sg/am{nm}.jpg",np.vstack(rows))
