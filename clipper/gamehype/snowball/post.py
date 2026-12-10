import json, subprocess
BL=60/140; T=json.load(open("timeline.json")); W=json.load(open("words.json"))
allw=sorted([w for v in W.values() for w in v])
FIX={"base,":"FACE,","bitches.":"B*TCHES.","bitch.":"B*TCH.","fuck":"F*CK","shit":"SH*T","Ferro.":"FERRELL.","guna":"HAKUNA","matata.":"MATATA."}
ch=[]; ev=[]; imp=[]
for x in T:
    if not x["speed"]: continue
    a=x["a"]; b=a+x["d"]*x["speed"]; cur=[]
    for s,e,w in allw:
        if a<=s<b-0.05:
            if w=="at" and abs(s-2728.28)<0.1: continue
            ts=x["t"]+(s-a)/x["speed"]; te=min(x["t"]+x["d"]-0.02,x["t"]+(e-a)/x["speed"])
            cur.append([round(ts,3),round(max(te,ts+0.12),3),FIX.get(w,w).upper()])
            if w.endswith((".",",","!","?")) or len(cur)>=2: ch.append(cur); cur=[]
            # mouth flaps
            k=ts; n=0
            while k<te: ev.append([round(k,3),round(min(k+0.11,te),3),1 if n%2==0 else 0,None]); k+=0.11; n+=1
    if cur: ch.append(cur)
chunks=[{"t0":c[0][0]-0.05,"t1":c[-1][1]+0.25,"role":"me","words":c} for c in ch]
for x in T:
    for t,l in x["marks"]:
        if l.startswith("CALL:"):
            w=l[5:].split(); chunks.append({"t0":t+0.05,"t1":t+1.5,"role":"me","words":[[t+0.05+i*0.17,t+0.22+i*0.17,s] for i,s in enumerate(w)]})
        if l=="IMPACT": imp.append(t); ev.append([t,t+1.3,3,None])
        if l=="DROP": imp.append(t); ev+=[[t,t+1.2,3,None],[t+1.2,t+2.8,4,"GOT HIM"]]; DROP=t
        if l=="FA": FA=t
        if l=="FZ": FZ=t
        if l=="VIC": ev.append([t,t+3,2,None])
ev.append([FA,DROP,8,None])
S2=[x for x in T if x["f"]=="s2.mp4"][0]["t"]; ev.append([S2+6.3,S2+8.8,2,None])
chunks.sort(key=lambda c:c["t0"])
for i in range(len(chunks)-1): chunks[i]["t1"]=min(chunks[i]["t1"],chunks[i+1]["t0"]-0.02)
chunks=[c for c in chunks if c["t1"]>c["t0"]+0.1]
ev.sort(key=lambda e:e[0]); json.dump(chunks,open("chunks.json","w")); json.dump(ev,open("ev.json","w"))
TOT=T[-1]["t"]+T[-1]["d"]; open("end.txt","w").write(f"{TOT+1:.3f}")
ms=96.05-DROP
mv=f"if(between(t,{FA:.3f},{FZ:.3f}),0.10*(1-(t-{FA:.3f})/{FZ-FA:.3f}),if(between(t,{FZ:.3f},{DROP:.3f}),0,if(lt(t,{DROP:.3f}),0.10,if(lt(t,{DROP+6*BL:.3f}),0.75,0.14))))"
args=["-i","game.mp4","-i","/tmp/mus/N2.mp3"]
fc=[f"[1:a]aresample=48000,atrim=start={ms:.3f},asetpts=PTS-STARTPTS,volume='{mv}':eval=frame,afade=t=out:st={TOT-1.5:.2f}:d=1.5[mus]","[0:a]volume=1.0[g]"]
ins=["[g]","[mus]"]; k=2
for t in imp:
    args+=["-ss","13.73","-t","0.45","-i","/tmp/mus/N2.mp3"]; m=int(t*1000)
    fc.append(f"[{k}:a]aresample=48000,afade=t=out:st=0.3:d=0.15,apad=pad_dur=0.8,aecho=0.8:0.6:180|360:0.4|0.25,volume=0.7,adelay={m}|{m}[i{k}]"); ins.append(f"[i{k}]"); k+=1
args+=["-ss","13.73","-t","1.2","-i","/tmp/mus/N2.mp3"]; m=int((DROP-1.2)*1000)
fc.append(f"[{k}:a]aresample=48000,areverse,afade=t=in:d=0.6,volume=0.7,adelay={m}|{m}[rv]"); ins.append("[rv]")
fc.append("".join(ins)+f"amix=inputs={len(ins)}:duration=first:normalize=0,alimiter=limit=0.97[a]")
subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*args,"-filter_complex",";".join(fc),"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","mixed.mp4"],check=True)
print("chunks",len(chunks),"drop",DROP,"music offset",round(ms,2))
