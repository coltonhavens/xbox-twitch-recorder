# captions, cartoon events, concat, 3D captions, cartoon overlay, music/soundbite mix -> final 16:9
import json, subprocess, os
W="/home/claude/w/2955678543"; os.chdir(W+"/b")
CL="/home/claude/xbox-twitch-recorder/clipper"; MUS=CL+"/music/N2_dubstep_140bpm.mp3"
BL=60/140; T=json.load(open("timeline.json"))
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
mark=lambda lab:[m[0] for x in T for m in x["marks"] if m[1]==lab][0]
X={x["f"]:x for x in T}
TH=mark("BIG:COLLAT"); AAR=X["a.mp4"]["t"]; FA=X["t2a.mp4"]["t"]; FZ=X["fz.mp4"]["t"]
# real lines: (G start, dur, placed at, words relative)
HOOK=[(0.06,0.16,"LET'S"),(0.16,0.30,"GO"),(0.30,0.42,"GET"),(0.42,0.50,"A"),(0.50,0.76,"QUAD"),(0.76,1.05,"FEED")]
B={"hook0":(51.35,1.15,mark("BITE:HOOK0"),HOOK),"hook":(51.35,1.15,FZ+0.35,HOOK)}
ch=[]; ev=[]; imp=[]
for x in T:
    first=True
    for t,l in x["marks"]:
        if l.startswith("KILL:") or l=="BIG:COLLAT":
            w=(l[5:] if l.startswith("KILL:") else "COLLAT!").split()
            ch.append({"t0":t+0.05,"t1":t+1.6,"role":"me","words":[[t+0.05+i*0.17,t+0.22+i*0.17,s] for i,s in enumerate(w)]})
            if l=="BIG:COLLAT": ev+=[[FA,t,8,None],[t,t+1.4,3,None],[t+1.4,t+3.0,4,"DOUBLE"]]; imp.append(t)
            elif first: ev.append([t,t+1.4,3,None])
            else: ev.append([t,t+1.8,6,"SMOKED"]); imp.append(t)
            first=False
        elif l=="DEATH": ev.append([t,t+1.4,5,None])
        elif l=="IMPACT": imp.append(t); ev.append([t,t+1.3,3,None])
imp.append(AAR)
# real reaction inside t3 (game audio, Colton's mic): "double kill" G382.24-383.0, "Collat" G384.9-385.44
t3=X["t3.mp4"]; a3=t3["src"]; R=[(382.24,382.62,"DOUBLE"),(382.62,383.0,"KILL!")],[(384.9,385.44,"COLLAT!")]
REAL=[]
RB=[]
for grp in R:
    RB.append((grp[0][0]-0.08,grp[-1][1]-grp[0][0]+0.22,t3["t"]+grp[0][0]-a3-0.08))
    ws=[[t3["t"]+s-a3,t3["t"]+e-a3,w] for s,e,w in grp]
    ch.append({"t0":ws[0][0]-0.05,"t1":ws[-1][1]+0.6,"role":"me","words":ws}); REAL.append((ws[0][0]-0.1,ws[-1][1]+0.15))
    for s,e,w in ws:
        k=s;n=0
        while k<e: ev.append([k,min(k+0.11,e),1 if n%2==0 else 0,None]); k+=0.11; n+=1
for n,(s,d,at,ws) in B.items():
    ch.append({"t0":at+ws[0][0]-0.05,"t1":at+d+0.3,"role":"me","words":[[at+a,at+b,w] for a,b,w in ws]})
    k=0
    for a,b,w in ws:
        t=at+a
        while t<at+b: ev.append([t,min(t+0.11,at+b),1 if k%2==0 else 0,None]); t+=0.11; k+=1
    ev.append([at+d,at+d+0.9,4,None])
ch.sort(key=lambda c:c["t0"])
for i in range(len(ch)-1): ch[i]["t1"]=min(ch[i]["t1"],ch[i+1]["t0"]-0.02)
ev.sort(key=lambda e:e[0]); json.dump(ch,open("chunks.json","w")); json.dump(ev,open("ev.json","w"))
TOT=AAR+X["a.mp4"]["d"]
for n,(s,d,at,ws) in B.items():
    run(["-ss",str(s),"-t",str(d),"-i",W+"/G.mp4","-vn","-ac","1","-ar","48000","-af",
      "highpass=f=180,lowpass=f=5000,acompressor=threshold=-30dB:ratio=6:makeup=14dB,volume=4.5,afade=t=in:d=0.03,afade=t=out:st=%.2f:d=0.06"%(d-0.06),f"b_{n}.wav"])
for i,(s,d,at) in enumerate(RB):
    run(["-ss",str(s),"-t",str(d),"-i",W+"/G.mp4","-vn","-ac","1","-ar","48000","-af",
      "highpass=f=180,lowpass=f=5000,acompressor=threshold=-30dB:ratio=6:makeup=14dB,volume=4.5,afade=t=in:d=0.03,afade=t=out:st=%.2f:d=0.06"%(d-0.06),f"r_{i}.wav"])
WB=[(at-0.08,at+d+0.1) for s,d,at,ws in B.values()]
duck="+".join(f"between(t,{a:.3f},{b:.3f})" for a,b in WB)
rduck="+".join(f"between(t,{a:.3f},{b:.3f})" for a,b in REAL)
ms=96.05-TH
mv=(f"if(between(t,{FA:.3f},{FZ:.3f}),0.42*(1-(t-{FA:.3f})/{FZ-FA:.3f}),if(between(t,{FZ:.3f},{TH:.3f}),0,"
    f"if(gt({duck},0),0.03,if(gt({rduck},0),0.025,if(lt(t,{TH:.3f}),0.42,if(lt(t,{TH+8*BL:.3f}),0.85,0.5))))))")
L1=int((107.9-ms)/BL)*BL
gv=f"if(gt({duck},0),0.05,if(gt({rduck},0),0.12,0.8))"
fc=[f"[1:a]aresample=48000,atrim=start={ms:.3f}:duration={L1:.4f},asetpts=PTS-STARTPTS[mA]",
    f"[2:a]aresample=48000,atrim=start=13.73,asetpts=PTS-STARTPTS[mB]",
    f"[mA][mB]concat=n=2:v=0:a=1,volume='{mv}':eval=frame,afade=t=out:st={TOT-1.6:.2f}:d=1.6[mus]",
    f"[0:a]volume='{gv}':eval=frame[g]"]
ins=["[g]","[mus]"]; args=["-i","game.mp4","-i",MUS,"-i",MUS]; k=3
for n,(s,d,at,ws) in B.items():
    args+=["-i",f"b_{n}.wav"]; m_=int(at*1000); fc.append(f"[{k}:a]pan=stereo|c0=c0|c1=c0,adelay={m_}|{m_}[v{k}]"); ins.append(f"[v{k}]"); k+=1
for i,(s_,d_,at) in enumerate(RB):
    args+=["-i",f"r_{i}.wav"]; m_=int(at*1000); fc.append(f"[{k}:a]pan=stereo|c0=c0|c1=c0,adelay={m_}|{m_}[r{k}]"); ins.append(f"[r{k}]"); k+=1
for t in imp:
    args+=["-ss","13.73","-t","0.45","-i",MUS]; m_=int(t*1000)
    fc.append(f"[{k}:a]aresample=48000,afade=t=out:st=0.3:d=0.15,apad=pad_dur=0.8,aecho=0.8:0.6:180|360:0.4|0.25,volume=0.9,adelay={m_}|{m_}[i{k}]"); ins.append(f"[i{k}]"); k+=1
args+=["-ss","13.73","-t","1.2","-i",MUS]; m_=int((TH-1.2)*1000)
fc.append(f"[{k}:a]aresample=48000,areverse,afade=t=in:d=0.6,volume=0.8,adelay={m_}|{m_}[rv]"); ins.append("[rv]"); k+=1
fc.append("".join(ins)+f"amix=inputs={len(ins)}:duration=first:normalize=0,alimiter=limit=0.97[a]")
open("mix_fc.txt","w").write(";".join(fc))
json.dump({"args":args,"TH":TH,"TOT":TOT,"ms":ms},open("mixargs.json","w"))
print("COLLAT at",TH,"music offset",round(ms,3),"total",TOT,"chunks",len(ch))
