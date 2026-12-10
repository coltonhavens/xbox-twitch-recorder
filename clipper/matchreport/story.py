import json, subprocess, re, numpy as np, difflib
from PIL import Image
import io
TS="/tmp/rep/full.ts"
G=[("G1","Grind","won 103-82",0,365,["IRAQ-THUGGIN","VibezPonDem","MoMo_Streborn","XXshiftygpXX","BANKPONY","yJ0SH"]),
   ("G2","Team Deathmatch","won 150-145",450,880,["Riv3rCow89","O_AND_G","corymack84","Baron the 3rd","SwerSheWas18","heavyblls202"]),
   ("G3","Team Deathmatch","lost 105-150",930,1265,["XxIamLuna7xX","waldo1788","Heav3nlyLess","Tripleups","La Popis","rose"]),
   ("G4","Domination","left at 82-74",1440,2092,[]),
   ("G5","Team Deathmatch","lost 117-150",2190,2565,["Mr71fo","Gorillapino45","toughguy","JeisiPerMar8320","TeGustaDuro","Igris the shadow"]),
   ("G6","Team Deathmatch","lost 136-150",2640,3060,["Jbird","Tweakdgoons","YoMommaFoo","AnubisFlame","Jupiter 22","SwerSheWas18"]),
   ("G7","Domination","no end screen (left during match)",3150,3720,[]),
   ("G8","Domination","won 200-161",3900,4562,["BPazWPNDR","chill_code95","jordanhead36","Xhacasoon","Googlyflathead","play"])]
def frame(t):
    b=subprocess.run(["ffmpeg","-v","error","-ss",f"{t:.2f}","-i",TS,"-frames:v","1","-f","image2pipe","-vcodec","png","-"],capture_output=True).stdout
    return np.array(Image.open(io.BytesIO(b)).convert("RGB")).astype(int)
def ocr(img,psm=7):
    p="/tmp/rep/_o.png"; Image.fromarray(img.astype(np.uint8)).save(p)
    return " ".join(subprocess.run(["tesseract",p,"-","--psm",str(psm)],capture_output=True,text=True).stdout.split())
def redmask(c):
    r,g,b=c[...,0],c[...,1],c[...,2]; m=(r>95)&(r>g*1.5)&(r>b*1.5)
    out=np.where(m,0,255); return np.kron(out,np.ones((3,3)))
def match(s,roster):
    s=re.sub(r"[^A-Za-z0-9_ ]","",s)
    if not roster or len(s)<3: return None
    best=max(roster,key=lambda n: difflib.SequenceMatcher(None,s.lower(),n.lower()).ratio())
    return best if difflib.SequenceMatcher(None,s.lower(),best.lower()).ratio()>0.45 else None
MED=["REVENGE","KINGSLAYER","QUICK SCOPE","HEADSHOT","ONE SHOT","LONGSHOT","COLLATERAL","DOUBLE KILL","TRIPLE KILL","BLOODTHIRSTY","MERCILESS","RUTHLESS","AVENGER","SURVIVOR","BUZZKILL","SAVIOR","POINT BLANK","SURGICAL","BANKRUPT","FURY","OVERKILL","COLD-BLOODED","HUNTER","BACKSTAB","KILL"]
ev=[json.loads(l) for l in open('/tmp/mp/xp_events.jsonl') if '"2952625718"' in l]
K=sorted(set(k for e in ev for k in e['kills']))
kd=[json.loads(l) for l in open('/tmp/rep/kd.jsonl')]
deathT=[r['t'] for r in kd if 'ATTACK' in r['txt'].upper()]
# collapse death frames within 6s into one death
deaths=[]
for t in deathT:
    if not deaths or t-deaths[-1]>6: deaths.append(t)
res=[]
for gid,mode,result,a,b,roster in G:
    g={"id":gid,"mode":mode,"result":result,"a":a,"b":b,"kills":[],"deaths":[]}
    for t in [k for k in K if a<=k<=b]:
        c=frame(t+0.9)
        med=ocr(np.where(c[270:430,690:1050].min(axis=2)>185,0,255).astype(np.uint8).repeat(2,0).repeat(2,1),6)
        meds=[m for m in MED if m in med.upper()]
        xp=re.findall(r"(\d+)\s*XP",ocr(np.where(c[280:330,560:720].min(axis=2)>150,0,255).astype(np.uint8).repeat(3,0).repeat(3,1),7).upper())
        f=frame(t+0.35)[300:500,0:440]
        vict=None
        for y in range(0,200-14,4):
            row=f[y:y+16]; yel=((row[:,0:200,0]>170)&(row[:,0:200,1]>140)&(row[:,0:200,2]<110)).sum()
            if yel>25:
                v=match(ocr(redmask(row[:,190:440]),7),roster)
                if v: vict=v; break
        g["kills"].append({"t":round(t,2),"medals":meds,"victim":vict,"raw":med[:60]})
    for t in [d for d in deaths if a<=d<=b]:
        c=frame(t)[185:280,860:1130]
        names=[]
        for y in range(0,95-18,6):
            m=match(ocr(redmask(c[y:y+20]),7),roster)
            if m and m not in names: names.append(m)
        g["deaths"].append({"t":round(t,1),"killers":names})
    res.append(g); print(gid,len(g["kills"]),"xp events",len(g["deaths"]),"deaths read",flush=True)
json.dump(res,open('/tmp/rep/story.json','w'),indent=1)
