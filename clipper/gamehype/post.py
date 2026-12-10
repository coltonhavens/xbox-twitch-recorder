import json, subprocess
BL=60/140; T=json.load(open("timeline.json"))
TH=[m for x in T for m in x["marks"] if m[1]=="BIG:THREE"][0][0]
AAR=[x for x in T if x["f"]=="a.mp4"][0]["t"]; R0=[x for x in T if x["f"]=="r.mp4"][0]["t"]
T2=[x for x in T if x["f"]=="t2.mp4"][0]["t"]; TE=[x for x in T if x["f"]=="t3.mp4"][0]
B={"drop0":(183.40,1.30,[m[0] for x in T for m in x["marks"] if m[1]=="BITE:DROP0"][0],[(0.10,0.42,"YOU"),(0.42,0.60,"CAN"),(0.60,0.74,"FEEL"),(0.74,0.94,"THAT"),(0.94,1.22,"DROP.")]),"cry":(23.80,1.25,[m[0] for x in T for m in x["marks"] if m[1]=="BIG:CRYX" or m[1]=="BITE:CRY"][0],[(0.05,0.30,"I'M"),(0.55,0.80,"CRYING"),(0.80,1.15,"NOW.")]),
   "drop":(183.40,1.30,TH-1.42,[(0.10,0.42,"YOU"),(0.42,0.60,"CAN"),(0.60,0.74,"FEEL"),(0.74,0.94,"THAT"),(0.94,1.22,"DROP.")])}
LAB={"DOUBLE!":"DOUBLE!","BIG:THREE":"THREE!"}
ch=[]; ev=[]; imp=[]
for x in T:
    first=True
    for t,l in x["marks"]:
        if l.startswith("KILL:") or l=="BIG:THREE":
            w=(l[5:] if l.startswith("KILL:") else "THREE!").split()
            ch.append({"t0":t+0.1,"t1":t+1.7,"role":"me","words":[[t+0.1+i*0.17,t+0.27+i*0.17,s] for i,s in enumerate(w)]})
            if l=="BIG:THREE": ev+= [[T2,t,8,None],[t,t+1.4,3,None],[t+1.4,t+3.0,4,None]]; imp.append(t)
            elif "DOUBLE" in l: ev.append([t,t+1.8,4,"DOUBLE"]); imp.append(t)
            elif "FOUR" in l: ev+=[[t,t+1.0,3,None],[t+1.0,t+2.6,4,"FOUR!"]]; imp.append(t)
            elif first: ev.append([t,t+1.4,3,None])
            else: ev.append([t,t+1.8,6,"SMOKED"])
            first=False
        elif l=="DEATH": ev.append([t,t+1.2,5,None])
        elif l=="DEATH:LUNA": ev.append([t,t+0.5,7,None])
        elif l=="IMPACT": imp.append(t); ev.append([t,t+1.3,3,None])
ST=[m[0] for x in T for m in x["marks"] if m[1]=="STAKES"][0]
ch.append({"t0":ST,"t1":ST+1.3,"role":"me","words":[[ST,ST+0.2,"THEY"],[ST+0.2,ST+0.4,"NEED"],[ST+0.4,ST+0.6,"4"],[ST+0.6,ST+0.8,"TO"],[ST+0.8,ST+1.0,"WIN"]]}); ev.append([ST,ST+1.3,3,None])
ch.append({"t0":R0+0.2,"t1":R0+2.0,"role":"me","words":[[R0+0.2,R0+0.4,"BEST"],[R0+0.4,R0+0.6,"PLAY"]]})
imp.append(AAR)
for n,(s,d,at,ws) in B.items():
    ch.append({"t0":at+ws[0][0]-0.05,"t1":at+d+0.35,"role":"me","words":[[at+a,at+b,w] for a,b,w in ws]})
    k=0
    for a,b,w in ws:
        t=at+a
        while t<at+b: ev.append([t,min(t+0.11,at+b),1 if k%2==0 else 0,None]); t+=0.11; k+=1
    ev.append([at+d,at+d+1.0,5 if n=="cry" else 4,None])
ch.sort(key=lambda c:c["t0"])
for i in range(len(ch)-1): ch[i]["t1"]=min(ch[i]["t1"],ch[i+1]["t0"]-0.02)
ev.sort(key=lambda e:e[0]); json.dump(ch,open("chunks.json","w")); json.dump(ev,open("ev.json","w"))
open("end.txt","w").write(f"{AAR:.3f}")
# soundbite audio
for n,(s,d,at,ws) in B.items():
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-ss",str(s),"-t",str(d),"-i","/tmp/rep/full.ts","-vn","-ac","1","-ar","48000","-af",
      "highpass=f=180,lowpass=f=5000,acompressor=threshold=-30dB:ratio=6:makeup=14dB,volume=4.5,afade=t=in:d=0.03,afade=t=out:st=%.2f:d=0.06"%(d-0.06),f"b_{n}.wav"],check=True)
W=[(at-0.08,at+d+0.1) for s,d,at,ws in B.values()]
duck="+".join(f"between(t,{a:.3f},{b:.3f})" for a,b in W)
ms=96.05-TH
FA=[x for x in T if x["f"]=="t2a.mp4"][0]["t"]; FZ=[x for x in T if x["f"]=="fz.mp4"][0]["t"]
mv=f"if(between(t,{FA:.3f},{FZ:.3f}),0.42*(1-(t-{FA:.3f})/{FZ-FA:.3f}),if(between(t,{FZ:.3f},{TH:.3f}),if(gt({duck},0),0.0,0.0),if(gt({duck},0),0.03,if(lt(t,{TH:.3f}),0.42,if(lt(t,{TH+8*BL:.3f}),0.85,0.5)))))"
L1=int((108.0-ms)/BL)*BL; TOT=AAR+12*BL
fc=[f"[1:a]aresample=48000,atrim=start={ms:.3f}:duration={L1:.4f},asetpts=PTS-STARTPTS[mA]",f"[{3+len(B)+len(imp)}:a]aresample=48000,atrim=start=13.73,asetpts=PTS-STARTPTS[mB]",
    f"[mA][mB]concat=n=2:v=0:a=1,volume='{mv}':eval=frame,afade=t=out:st={TOT-1.6:.2f}:d=1.6[mus]",
    f"[0:a]volume='if(gt({duck},0),0.05,0.8)':eval=frame[g]"]
ins=["[g]","[mus]"]; args=["-i","game.mp4","-i","/tmp/mus/N2.mp3"]; k=2
for n,(s,d,at,ws) in B.items():
    args+=["-i",f"b_{n}.wav"]; ms_=int(at*1000); fc.append(f"[{k}:a]pan=stereo|c0=c0|c1=c0,adelay={ms_}|{ms_}[v{k}]"); ins.append(f"[v{k}]"); k+=1
for t in imp:
    args+=["-ss","13.73","-t","0.45","-i","/tmp/mus/N2.mp3"]; ms_=int(t*1000)
    fc.append(f"[{k}:a]aresample=48000,afade=t=out:st=0.3:d=0.15,apad=pad_dur=0.8,aecho=0.8:0.6:180|360:0.4|0.25,volume=0.9,adelay={ms_}|{ms_}[i{k}]"); ins.append(f"[i{k}]"); k+=1
args+=["-ss","13.73","-t","1.2","-i","/tmp/mus/N2.mp3"]; ms_=int((TH-1.2)*1000)
fc.append(f"[{k}:a]aresample=48000,areverse,afade=t=in:d=0.6,volume=0.8,adelay={ms_}|{ms_}[rv]"); ins.append("[rv]"); k+=1
args+=["-i","/tmp/mus/N2.mp3"]
fc.append("".join(ins)+f"amix=inputs={len(ins)}:duration=first:normalize=0,alimiter=limit=0.97[a]")
subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*args,"-filter_complex",";".join(fc),"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","mixed.mp4"],check=True)
print("THREE",TH,"music offset",round(ms,3),"chunks",len(ch),"impacts",len(imp))
