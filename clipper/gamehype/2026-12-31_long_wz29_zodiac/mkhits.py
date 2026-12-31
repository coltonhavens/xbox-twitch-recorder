import json,sys
g=sys.argv[1]; C=json.load(open(f"/home/claude/w/cfg_{g}.json")); TL=json.load(open(f"/home/claude/w/{g}/timeline.json"))
shots=[c[0] for c in C["calls"]]+[float(x) for x in sys.argv[2:]]
hits=[]
for t0,n,a,b,k in TL:
    sp=0.5 if k=="slow" else 1.0
    for s in shots:
        if a<=s<b: hits.append(round(t0+(s-a)/sp,2))
hits=sorted(set(hits)); json.dump(hits,open(f"/home/claude/w/{g}/hits.json","w")); print(len(hits),hits)
