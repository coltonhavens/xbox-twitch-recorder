import json, subprocess, re, numpy as np, difflib, io
from PIL import Image
exec(open('/tmp/rep/story.py').read().split("ev=[json.loads")[0])   # reuse G, frame, ocr, redmask, match, MED
def frameL(t):
    b=subprocess.run(["ffmpeg","-v","error","-ss",f"{t:.2f}","-i",TS,"-frames:v","1","-f","image2pipe","-vcodec","png","-"],capture_output=True).stdout
    return Image.open(io.BytesIO(b))
MEDS=["REVENGE","KINGSLAYER","QUICK SCOPE","HEADSHOT","ONE SHOT, ONE KILL","LONGSHOT","COLLATERAL","DOUBLE KILL","TRIPLE KILL","BLOODTHIRSTY","MERCILESS","RUTHLESS","AVENGER","SURVIVOR","BUZZKILL","SAVIOR","POINT BLANK","SURGICAL","BACKSTAB","HUNTER","FURY KILL","CAPTURE","SECURED","DEFENDER"]
def fuzzy_meds(s):
    s=s.upper(); out=[]
    for m in MEDS:
        L=len(m); best=0
        for i in range(0,max(1,len(s)-L+1)):
            r=difflib.SequenceMatcher(None,s[i:i+L],m).ratio(); best=max(best,r)
        if best>=(0.8 if L<9 else 0.72): out.append(m)
    if "ONE SHOT, ONE KILL" in out and "HEADSHOT" in out and "HEADSHOT" not in s: out.remove("HEADSHOT")
    return out
def kill_word(s): return bool(re.search(r"K[I1lL|][L1|I][L1|I]",s.upper()))
ev=[json.loads(l) for l in open('/tmp/mp/xp_events.jsonl') if '"2952625718"' in l]
K=sorted(set(k for e in ev for k in e['kills'])); D0=sorted(set(d for e in ev for d in e['deaths']))
res=[]
for gid,mode,result,a,b,roster in G:
    g={"id":gid,"mode":mode,"result":result,"a":a,"b":b,"kills":[],"deaths":[]}
    for t in [k for k in K if a<=k<=b]:
        txt=""
        for o in (0.6,1.0,1.4):
            im=frameL(t+o).convert("L").crop((750,295,1060,420)).resize((1240,500),Image.LANCZOS).point(lambda v:0 if v>170 else 255)
            im.save("/tmp/rep/_m.png"); txt+=" "+" ".join(subprocess.run(["tesseract","/tmp/rep/_m.png","-","--psm","6"],capture_output=True,text=True).stdout.split())
        meds=fuzzy_meds(txt); vict=None
        for o in (0.35,0.8):
            f=frame(t+o)[300:500,0:440]
            for y in range(0,186,4):
                row=f[y:y+16]; yel=((row[:,0:200,0]>170)&(row[:,0:200,1]>140)&(row[:,0:200,2]<110)).sum()
                if yel>25:
                    v=match(ocr(redmask(row[:,190:440]),7),roster)
                    if v: vict=v; break
            if vict: break
        iskill = kill_word(txt) or bool(vict) or any(m in meds for m in ["ONE SHOT, ONE KILL","HEADSHOT","KINGSLAYER","REVENGE","QUICK SCOPE","LONGSHOT","COLLATERAL","DOUBLE KILL","TRIPLE KILL"])
        g["kills"].append({"t":round(t,2),"kill":iskill,"medals":meds,"victim":vict})
    dd=[]
    for d in [x for x in D0 if a<=x<=b]:
        if not dd or d-dd[-1]>4: dd.append(d)
    for d in dd:
        names=[]
        for o in (0.8,1.8,2.8):
            c=frame(d+o)[185:280,860:1130]
            for y in range(0,77,6):
                m=match(ocr(redmask(c[y:y+20]),7),roster)
                if m and m not in names: names.append(m)
            if names: break
        g["deaths"].append({"t":round(d,1),"killers":names})
    res.append(g); print(gid,"kills",sum(k['kill'] for k in g['kills']),"/",len(g['kills']),"deaths",len(g['deaths']),"named",sum(1 for x in g['deaths'] if x['killers']),flush=True)
json.dump(res,open('/tmp/rep/story2.json','w'),indent=1)
