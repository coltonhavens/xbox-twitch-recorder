import json, subprocess, os, re
os.chdir("/tmp/lhg/b"); CL="/home/claude/xbox-twitch-recorder/clipper"; MUS=CL+"/music/N2_dubstep_140bpm.mp3"
BL=60/140; T=json.load(open("timeline.json")); BI=json.load(open("/tmp/lhg/bites.json"))
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
X={x["f"]:x for x in T}
TH=[m[0] for x in T for m in x["marks"] if m[1].startswith("BIG:")][0]; FA=X["t2a.mp4"]["t"]; FZ=X["fz.mp4"]["t"]
TOT=T[-1]["t"]+T[-1]["d"]
SW=re.compile(r"^(f+u+c+k\w*|shit\w*|bitch\w*|ass)$",re.I)
def star(w):
    core=re.sub(r"[^\w']","",w); 
    return w.replace(core, core[0]+"*"*(len(core)-2)+core[-1]) if SW.match(core) and len(core)>2 else w
ch=[]; ev=[]; imp=[]; bites=[]; BW=[]
for x in T:
    first=True
    for t,l in x["marks"]:
        if l.startswith("KILL:") or l.startswith("BIG:"):
            w=l.split(":",1)[1].split(); w=[w[0]+"!"] if l.startswith("BIG:") else w
            end=t+1.4 if l.startswith("BIG:") else min(t+1.4, x["t"]+x["d"]-0.03)
            ch.append({"t0":t+0.05,"t1":end,"role":"me","words":[[t+0.05+i*0.17,t+0.22+i*0.17,s] for i,s in enumerate(w)]})
            imp.append(t)
            if l.startswith("BIG:"): ev+=[[FA,t,8,None],[t,t+1.4,3,None],[t+1.4,t+3.2,4,"TRIPLE"]]
            elif first: ev.append([t,t+1.3,3,None])
            else: ev.append([t,t+1.6,6,"SMOKED"])
            first=False
        elif l=="IMPACT": imp.append(t); ev.append([t,t+1.3,3,None])
        elif l.startswith("BITE:"):
            b=BI[l[5:]]; ws=b["words"]
            if l[5:]=="crazy": ws=ws[1:]          # drop the first word ("Ninja,")
            s0=ws[0][0]-0.08; s1=ws[-1][1]+0.15; i=len(bites)
            bl=[(w[0]-s0,w[1]-s0) for w in ws if SW.match(re.sub(r"[^\w']","",w[2]))]
            af="highpass=f=170,lowpass=f=5500,dynaudnorm=f=100:g=9,acompressor=threshold=-28dB:ratio=5:makeup=10dB"
            for a_,b_ in bl: af+=f",volume=enable='between(t,{a_:.3f},{b_:.3f})':volume=0"
            af+=f",volume=3.2,afade=t=in:d=0.03,afade=t=out:st={s1-s0-0.06:.2f}:d=0.06"
            run(["-ss",f"{s0:.2f}","-t",f"{s1-s0:.2f}","-i",f"/tmp/vault/a_{b['vod']}.wav","-af",af,"-ac","1","-ar","48000",f"bite{i}.wav"])
            bites.append((t,f"bite{i}.wav",bl)); BW.append((t-0.05,t+s1-s0+0.1))
            words=[[t+w[0]-s0,t+w[1]-s0,star(w[2]).upper()] for w in ws]
            for j in range(0,len(words),2):
                g=words[j:j+2]; ch.append({"t0":g[0][0]-0.04,"t1":g[-1][1]+0.18,"role":"voice","name":b["speaker"],"words":g})
            ev.append([t,t+s1-s0,2,None])   # cartoon laughs while they talk
imp.append(TOT-0.01)
ch.sort(key=lambda c:c["t0"])
for i in range(len(ch)-1): ch[i]["t1"]=min(ch[i]["t1"],ch[i+1]["t0"]-0.02)
ch=[c for c in ch if c["t1"]>c["t0"]+0.1]
ev.sort(key=lambda e:e[0]); json.dump(ch,open("chunks.json","w")); json.dump(ev,open("ev.json","w"))
bd="+".join(f"between(t,{a:.3f},{b:.3f})" for a,b in BW) or "0"
ms=96.05-TH; L1=int((107.9-ms)/BL)*BL
mv=(f"if(between(t,{FA:.3f},{FZ:.3f}),0.42*(1-(t-{FA:.3f})/{FZ-FA:.3f}),if(between(t,{FZ:.3f},{TH:.3f}),0,"
    f"if(gt({bd},0),0.07,if(lt(t,{TH:.3f}),0.42,if(lt(t,{TH+8*BL:.3f}),0.85,0.5)))))")
gv=f"if(gt({bd},0),0.3,0.8)"
fc=[f"[1:a]aresample=48000,atrim=start={max(0,ms):.3f}:duration={L1:.4f},asetpts=PTS-STARTPTS[mA]",
    f"[2:a]aresample=48000,atrim=start=13.73,asetpts=PTS-STARTPTS[mB]",
    f"[mA][mB]concat=n=2:v=0:a=1,volume='{mv}':eval=frame,afade=t=out:st={TOT-1.4:.2f}:d=1.4[mus]",
    f"[0:a]volume='{gv}':eval=frame[g]"]
ins=["[g]","[mus]"]; args=["-i","game.mp4","-i",MUS,"-i",MUS]; k=3
for t,f,bl in bites:
    args+=["-i",f]; m_=int(t*1000); fc.append(f"[{k}:a]pan=stereo|c0=c0|c1=c0,adelay={m_}|{m_}[b{k}]"); ins.append(f"[b{k}]"); k+=1
    for a_,b_ in bl:
        args+=["-f","lavfi","-t",f"{b_-a_:.3f}","-i","sine=f=1000:sample_rate=48000"]; m2=int((t+a_)*1000)
        fc.append(f"[{k}:a]volume=0.2,pan=stereo|c0=c0|c1=c0,adelay={m2}|{m2}[s{k}]"); ins.append(f"[s{k}]"); k+=1
for t in imp:
    args+=["-ss","13.73","-t","0.45","-i",MUS]; m_=int(t*1000)
    fc.append(f"[{k}:a]aresample=48000,afade=t=out:st=0.3:d=0.15,apad=pad_dur=0.8,aecho=0.8:0.6:180|360:0.4|0.25,volume=0.8,adelay={m_}|{m_}[i{k}]"); ins.append(f"[i{k}]"); k+=1
args+=["-ss","13.73","-t","1.2","-i",MUS]; m_=int((TH-1.2)*1000)
fc.append(f"[{k}:a]aresample=48000,areverse,afade=t=in:d=0.6,volume=0.8,adelay={m_}|{m_}[rv]"); ins.append("[rv]")
fc.append("".join(ins)+f"amix=inputs={len(ins)}:duration=first:normalize=0,alimiter=limit=0.97[a]")
open("mix_fc.txt","w").write(";".join(fc)); json.dump({"args":args,"TH":TH,"TOT":TOT,"ms":ms},open("mixargs.json","w"))
print("TRIPLE at",round(TH,2),"total",round(TOT,2),"bites",len(bites),"chunks",len(ch))
