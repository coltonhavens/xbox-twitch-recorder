import subprocess,numpy as np,json
V={"A":"/tmp/vault/v_2956388876.ts","B":"/tmp/vault/v_2956337061.ts"}; WV={"A":"/tmp/vault/a_2956388876.wav","B":"/tmp/vault/a_2956337061.wav"}
R={"TRI":("A",2168,2185),"D1":("A",2185,2197),"D2":("A",299,311),"D3":("B",2546,2560),"D4":("B",2911,2924)}
def pcm(args): return np.frombuffer(subprocess.run(["ffmpeg","-v","error",*args,"-ac","1","-ar","8000","-f","f32le","-"],capture_output=True).stdout,np.float32)
def env(x): n=len(x)//80; return np.abs(x[:n*80]).reshape(n,80).mean(1)
OFF={}
for k,(s,a,b) in R.items():
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-ss",str(a),"-i",V[s],"-t",str(b-a),"-vf","fps=30,scale=1920:1080:flags=lanczos","-c:v","libx264","-preset","veryfast","-crf","15","-pix_fmt","yuv420p","-c:a","pcm_s16le","-ar","48000","-ac","2",f"{k}.mkv"],check=True)
    e1=env(pcm(["-i",f"{k}.mkv"])); e2=env(pcm(["-ss",str(a-2),"-t",str(b-a+4),"-i",WV[s]]))
    best=max(range(0,400),key=lambda L:np.corrcoef(e1[:len(e1)-10],e2[L:L+len(e1)-10])[0,1] if L+len(e1)-10<=len(e2) else -1)
    OFF[k]=round(a-2+best/100,3); print(k,a,"->",OFF[k],flush=True)
json.dump(OFF,open("off.json","w"))
