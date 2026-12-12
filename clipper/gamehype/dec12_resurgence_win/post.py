# captions, cartoon events, soundbites, music mix plan (then compose.py renders)
import json, subprocess, os
W="/home/claude/w"; os.chdir(W+"/b")
CL="/home/claude/xbox-twitch-recorder/clipper"; MUS=CL+"/music/N2_dubstep_140bpm.mp3"
BL=60/140; T=json.load(open("timeline.json"))
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
mark=lambda lab:[m[0] for x in T for m in x["marks"] if m[1]==lab][0]
X={x["f"]:x for x in T}
TH=mark("BIG:HEADSHOT"); AAR=X["a.mp4"]["t"]; FA=X["t2a.mp4"]["t"]; FZ=X["fz.mp4"]["t"]
# Colton's real lines from this stream (speaker icon lit next to MrHype4202325 / nobody else lit)
HOOK=[(0.0,0.42,"OH,"),(0.54,0.70,"WHAT"),(0.70,0.90,"A"),(0.90,1.05,"GREAT"),(1.05,1.38,"DAY.")]
LIKE=[(0.0,0.62,"THAT'S"),(0.64,0.92,"GREAT."),(1.24,1.42,"I"),(1.42,1.62,"LIKE"),(1.62,1.95,"THAT.")]
WHAT=[(0.0,0.46,"OH,"),(0.64,0.88,"WHAT"),(0.88,1.25,"HAPPENED?")]
b2=X["b2.mp4"]; d=X["d.mp4"]
B={"hook0":(435.74,1.5,mark("BITE:HOOK0"),HOOK),"hook":(435.74,1.5,FZ+0.3,HOOK),
   "like":(413.9,2.05,b2["t"]+(405.4-b2["src"]),LIKE),"what":(542.34,1.35,mark("DEATH")+0.7,WHAT)}
ch=[]; ev=[]; imp=[]
for x in T:
    first=True
    for t,l in x["marks"]:
        if l.startswith("KILL:") or l=="BIG:HEADSHOT":
            w=(l[5:] if l.startswith("KILL:") else "HEADSHOT!").split()
            ch.append({"t0":t+0.05,"t1":t+1.5,"role":"me","words":[[t+0.05+i*0.17,t+0.22+i*0.17,s] for i,s in enumerate(w)]})
            if l=="BIG:HEADSHOT": ev+=[[FA,t,8,None],[t,t+1.4,3,None],[t+1.4,t+3.2,4,"HEADSHOT"]]; imp.append(t)
            elif first: ev.append([t,t+1.2,3,None])
            else: ev.append([t,t+1.6,6,"SMOKED"]); imp.append(t)
            first=False
        elif l=="DEATH": ev.append([t,t+2.6,5,None])
        elif l=="IMPACT": imp.append(t); ev.append([t,t+1.3,3,None])
imp.append(AAR)
for n,(s,dd,at,ws) in B.items():
    ch.append({"t0":at+ws[0][0]-0.05,"t1":at+dd+0.3,"role":"me","words":[[at+a,at+b,w] for a,b,w in ws]})
    k=0
    for a,b,w in ws:
        t=at+a
        while t<at+b: ev.append([t,min(t+0.11,at+b),1 if k%2==0 else 0,None]); t+=0.11; k+=1
    if n!="what": ev.append([at+dd,at+dd+0.9,4,None])
ch.sort(key=lambda c:c["t0"])
for i in range(len(ch)-1): ch[i]["t1"]=min(ch[i]["t1"],ch[i+1]["t0"]-0.02)
ev.sort(key=lambda e:e[0]); json.dump(ch,open("chunks.json","w")); json.dump(ev,open("ev.json","w"))
TOT=AAR+X["a.mp4"]["d"]
for n,(s,dd,at,ws) in B.items():
    run(["-ss",str(s),"-t",str(dd),"-i",W+"/G.mp4","-vn","-ac","1","-ar","48000","-af",
      "highpass=f=180,lowpass=f=5000,acompressor=threshold=-30dB:ratio=6:makeup=14dB,volume=4.5,afade=t=in:d=0.03,afade=t=out:st=%.2f:d=0.06"%(dd-0.06),f"b_{n}.wav"])
WB=[(at-0.08,at+dd+0.1) for s,dd,at,ws in B.values()]
duck="+".join(f"between(t,{a:.3f},{b:.3f})" for a,b in WB)
ms=96.05-TH
mv=(f"if(between(t,{FA:.3f},{FZ:.3f}),0.42*(1-(t-{FA:.3f})/{FZ-FA:.3f}),if(between(t,{FZ:.3f},{TH:.3f}),0,"
    f"if(gt({duck},0),0.03,if(lt(t,{TH:.3f}),0.42,if(lt(t,{TH+8*BL:.3f}),0.85,0.5)))))")
gv=f"if(gt({duck},0),0.03,if(between(t,{FZ:.3f},{TH:.3f}),0.3,0.8))"
fc=[f"[1:a]aresample=48000,atrim=start={max(0,ms):.3f},asetpts=PTS-STARTPTS,atrim=0:{int((107.9-ms)/BL)*BL:.4f}[mA]",
    f"[2:a]aresample=48000,atrim=start=13.73,asetpts=PTS-STARTPTS[mB]",
    f"[mA][mB]concat=n=2:v=0:a=1,volume='{mv}':eval=frame,afade=t=out:st={TOT-1.6:.2f}:d=1.6[mus]",
    f"[0:a]volume='{gv}':eval=frame[g]"]
ins=["[g]","[mus]"]; args=["-i","game.mp4","-i",MUS,"-i",MUS]; k=3
for n,(s,dd,at,ws) in B.items():
    args+=["-i",f"b_{n}.wav"]; m_=int(at*1000); GAIN={"hook0":1.8,"hook":1.4,"like":2.6,"what":2.2}; fc.append(f"[{k}:a]pan=stereo|c0=c0|c1=c0,volume={GAIN[n]},adelay={m_}|{m_}[v{k}]"); ins.append(f"[v{k}]"); k+=1
for t in imp:
    args+=["-ss","13.73","-t","0.45","-i",MUS]; m_=int(t*1000)
    fc.append(f"[{k}:a]aresample=48000,afade=t=out:st=0.3:d=0.15,apad=pad_dur=0.8,aecho=0.8:0.6:180|360:0.4|0.25,volume=0.9,adelay={m_}|{m_}[i{k}]"); ins.append(f"[i{k}]"); k+=1
args+=["-ss","13.73","-t","1.2","-i",MUS]; m_=int((TH-1.2)*1000)
fc.append(f"[{k}:a]aresample=48000,areverse,afade=t=in:d=0.6,volume=0.8,adelay={m_}|{m_}[rv]"); ins.append("[rv]"); k+=1
fc.append("".join(ins)+f"amix=inputs={len(ins)}:duration=first:normalize=0,alimiter=limit=0.97[a]")
open("mix_fc.txt","w").write(";".join(fc))
json.dump({"args":args,"TH":TH,"TOT":TOT,"ms":ms,"WB":WB},open("mixargs.json","w"))
print("HEADSHOT at",TH,"music offset",round(ms,3),"total",TOT,"chunks",len(ch))
