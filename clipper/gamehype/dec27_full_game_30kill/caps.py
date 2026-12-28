import json,subprocess,os
from post import mp
L={8:["HOW@220.3-220.44 DID@220.44-220.54 I@220.54-220.68 NOT@220.68-220.82 SEE@220.82-221.02 THAT@221.02-221.26 GUY?@221.26-221.5",
      "AH,@244.6-245.7 YOU@245.8-245.96 M*****F***ER.@245.96-246.9"],
   11:["IT@335.28-335.72 WAS@335.72-335.94 ONLY@335.94-336.14 A@336.14-336.24 DOUBLE@336.24-336.44 KILL.@336.44-336.66 I@336.66-336.86 THOUGHT@336.86-337.04 IT@337.04-337.18 WAS@337.18-337.3 A@337.3-337.48 TRIPLE@337.48-337.96 KILL@337.96-338.42 FOR@338.42-338.66 SURE!@338.66-339.22"],
   12:["LET'S@381.44-381.88 GO@381.88-382.32 DUDE!@382.32-382.9 THAT@382.9-384.24 WAS@384.24-384.4 A@384.4-384.58 SICK@384.58-385.1 SHOT@385.1-385.62 DUDE!@385.62-386.1"]}
for k,lines in L.items():
    ch=[]
    for s in lines:
        ws=[]
        for tok in s.split():
            w,t=tok.rsplit("@",1); a,b=map(float,t.split("-")); A=mp(k,a); B=mp(k,b-0.001)
            if A is None or B is None: raise SystemExit(f"unmapped {k} {tok}")
            ws.append([round(A,3),round(B,3),w])
        for i in range(0,len(ws),3):
            q=ws[i:i+3]; nxt=ws[i+3][0] if i+3<len(ws) else q[-1][1]+0.6
            ch.append({"t0":q[0][0]-0.05,"t1":min(nxt,q[-1][1]+0.6)-0.02,"role":"me","words":q})
    json.dump(ch,open(f"dop/cap{k}.json","w")); print(k,ch[0]["t0"],ch[-1]["t1"])
    src=f"dop/p{k:02d}.mp4"; bak=f"dop/p{k:02d}_nocap.mp4"
    if not os.path.exists(bak): os.rename(src,bak)
    subprocess.run(["python3","/home/claude/xbox-twitch-recorder/clipper/depthcap.py",bak,f"dop/p{k:02d}_cv.mp4",f"dop/cap{k}.json"],check=True,capture_output=True)
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"dop/p{k:02d}_cv.mp4","-i",bak,"-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast","-crf","16","-pix_fmt","yuv420p","-c:a","copy","-shortest",src],check=True)
    print("capped",k)
