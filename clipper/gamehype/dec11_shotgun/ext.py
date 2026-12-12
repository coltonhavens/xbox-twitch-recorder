import subprocess,numpy as np,json
R={"A1":("A",3948,3999),"A2":("A",4158,4178),"A3":("A",4781,4792),"A4":("A",4883,4899),"A5":("A",5370,5385),"A6":("A",4239,4249),"A7":("A",5847,5857),
   "B1":("B",1166,1188),"B2":("B",1647,1657),"B3":("B",1772,1782),"B4":("B",2788,2826)}
V={"A":"/tmp/sg/v_2955990978.ts","B":"/tmp/sg/v_2956101972.ts"}; WV={"A":"/tmp/sg/a_2955990978.wav","B":"/tmp/sg/a_2956101972.wav"}
def pcm(args):
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error",*args,"-ac","1","-ar","8000","-f","f32le","-"],capture_output=True).stdout,np.float32)
def env(x): 
    x=np.abs(x); n=len(x)//80; return x[:n*80].reshape(n,80).mean(1)  # 100 Hz
OFF={}
for k,(s,a,b) in R.items():
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-ss",str(a),"-i",V[s],"-t",str(b-a),"-vf","fps=30,scale=1920:1080:flags=lanczos","-c:v","libx264","-preset","veryfast","-crf","15","-pix_fmt","yuv420p","-c:a","pcm_s16le","-ar","48000","-ac","2",f"{k}.mkv"],check=True)
    e1=env(pcm(["-i",f"{k}.mkv"])); e2=env(pcm(["-ss",str(a-2),"-t",str(b-a+4),"-i",WV[s]]))
    best=max(range(0,400),key=lambda L:np.corrcoef(e1[:len(e1)-10],e2[L:L+len(e1)-10])[0,1] if L+len(e1)-10<=len(e2) else -1)
    OFF[k]=round(a-2+best/100,3); print(k,a,"->",OFF[k],flush=True)
json.dump({"R":R,"OFF":OFF},open("off.json","w"))
