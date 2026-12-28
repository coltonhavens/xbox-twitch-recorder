import json,os,subprocess,sys
D="dop"; plan=json.load(open("full_plan.json"))["plays"]
FPS=30
def segs(k):
    j=json.load(open(f"{D}/p{k:02d}.json")); out=[]; t=0.0; rep=j["m"].get("rep",1e9)
    for s in j["p"]:
        if s[0]=="play":
            _,a,b,sp=s; d=round((b-a)/sp*FPS)/FPS
            if t < rep-1e-6: out.append((t,a,b,sp))
            t+=d
        else: t+=round(s[2]*FPS)/FPS
    return out,j["d"]
def mp(k,x):
    S,_=segs(k)
    for t0,a,b,sp in S:
        if a<=x<b: return t0+(x-a)/sp
    return None
if __name__=="__main__":
    print([round(json.load(open(f"{D}/p{k:02d}.json"))["d"],2) for k in range(len(plan)) if os.path.exists(f"{D}/p{k:02d}.json")])
