import json
exec(open('/tmp/rep/story.py').read().split("ev=[json.loads")[0])
S=json.load(open('/tmp/rep/story2.json')); R={g[0]:g[5] for g in G}
for g in S:
    roster=R[g['id']]
    if not roster: continue
    for d in g['deaths']:
        names=[]
        for o in (-1.6,-1.0,-0.4,0.2):
            c=frame(d['t']+o)[185:280,860:1130]
            for y in range(0,77,5):
                m=match(ocr(redmask(c[y:y+20]),7),roster)
                if m and m not in names: names.append(m)
            if names: break
        d['killers']=names
    print(g['id'],"named",sum(1 for x in g['deaths'] if x['killers']),"/",len(g['deaths']),flush=True)
json.dump(S,open('/tmp/rep/story2.json','w'),indent=1)
