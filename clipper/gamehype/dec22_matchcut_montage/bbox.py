import subprocess,json,os,re
G='/home/claude/w/g2v/G.mp4'
EV={'UAV':[219.45,563.0],'SENTRY':[589.5],'GUNSHIP':[607.0],'BLOODTHIRSTY':[237.0,567.0],'MERCILESS':[604.0],'KINGSLAYER':[212.1,98.5,113.0],'COLLATERAL':[160.5],'TRIPLE':[65.5,420.5,483.5],'QUICK':[208.5,354.0,541.5],'BUZZKILL':[353.0,605.0]}
res={}
for key,ts in EV.items():
    for e in ts:
        best=None
        for k in range(-15,16):
            t=round(e+k*0.1,2); f=f"bb/{key}_{t}.png"
            subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-ss",f"{t:.2f}","-i",G,"-frames:v","1","-vf","scale=1920:1080",f],check=True)
            tsv=subprocess.run(["tesseract",f,"-","--psm","11","tsv"],capture_output=True,text=True).stdout
            hit=None
            for line in tsv.splitlines()[1:]:
                c=line.split("\t")
                if len(c)==12 and key in c[11].upper() and float(c[10])>30:
                    hit=(int(c[6]),int(c[7]),int(c[8]),int(c[9])); break
            os.remove(f)
            if hit: best=(t,hit); break
        res[f"{key}@{e}"]=best; print(key,e,best,flush=True)
json.dump(res,open('bb/res.json','w'))
