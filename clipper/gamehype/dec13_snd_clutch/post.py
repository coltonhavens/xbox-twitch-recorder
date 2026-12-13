# captions, cartoon events, soundbites, music mix plan (then compose.py renders)
import json, subprocess, os
R="/home/claude/work/v/R/"; W="/home/claude/w2"; os.chdir(W+"/b")
CL="/home/claude/xbox-twitch-recorder/clipper"; MUS=CL+"/music/N2_dubstep_140bpm.mp3"
BL=60/140; T=json.load(open("timeline.json"))
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
mark=lambda lab:[m[0] for x in T for m in x["marks"] if m[1]==lab][0]
X={x["f"]:x for x in T}
TH=mark("BIG:GAME WINNER"); CARD=X["card.mp4"]["t"]; FA=X["t2a.mp4"]["t"]; FZ=X["fz.mp4"]["t"]; nd=X["nd.mp4"]
# real lines from this stream, speaker checked on the in-game voice-chat tag
# (region file, start, dur, role, name, words [(rel start, rel end, text)])
SICK=("f.mkv",64.10,2.05,"me",None,[(0.08,0.44,"LET"),(0.44,0.56,"ME"),(0.56,0.74,"CHECK"),(0.74,0.98,"THIS"),(0.98,1.16,"KILL"),(1.16,1.40,"OUT,"),(1.46,1.64,"IT'S"),(1.64,1.82,"PRETTY"),(1.82,2.0,"SICK.")])
LETSGO=("f.mkv",61.76,0.62,"team","EJ-ordan-2323",[(0.04,0.30,"LET'S"),(0.30,0.55,"GO!")])
BUDDY=("n.mkv",56.90,1.45,"me",None,[(0.05,0.35,"LET'S"),(0.35,0.70,"GO"),(0.70,1.40,"BUDDY!")])
CLIP=("n.mkv",63.38,0.98,"me",None,[(0.02,0.24,"LET'S"),(0.24,0.38,"GO"),(0.38,0.62,"CLIP"),(0.62,0.92,"THAT!")])
OMG=("f.mkv",43.33,1.35,"team","DeadShott89x",[(0.02,0.27,"OH"),(0.27,0.49,"MY"),(0.49,0.89,"GOD,"),(0.89,1.25,"DUDE.")])
B={"hook0":(SICK,mark("BITE:HOOK0")),"letsgo":(LETSGO,mark("BITE:LETSGO")),
   "buddy":(BUDDY,nd["t"]+(56.90-nd["src"])),"clip":(CLIP,mark("BITE:CLIP")),
   "omg":(OMG,FZ+0.35),"sick":(SICK,mark("BITE:SICK"))}
ch=[]; ev=[]; imp=[]
for x in T:
    first=True
    for t,l in x["marks"]:
        if l.startswith("KILL:") or l in ("BIG:GAME WINNER","NINJA"):
            w=(l[5:] if l.startswith("KILL:") else ("GAME WINNER!" if l=="BIG:GAME WINNER" else "NINJA DEFUSE!")).split()
            ch.append({"t0":t+0.05,"t1":t+1.5,"role":"me","words":[[t+0.05+i*0.17,t+0.22+i*0.17,s] for i,s in enumerate(w)]})
            if l=="BIG:GAME WINNER": ev+=[[FA,t,8,None],[t,t+1.4,3,None],[t+1.4,t+3.2,4,"GG"]]; imp.append(t)
            elif l=="NINJA": ev+=[[t-3.0,t,8,None],[t,t+1.6,3,None]]; imp.append(t)
            elif first: ev.append([t,t+1.2,3,None])
            else: ev.append([t,t+1.6,6,"SMOKED"]); imp.append(t)
            first=False
        elif l=="IMPACT": imp.append(t); ev.append([t,t+1.3,3,None])
imp.append(CARD)
for n,((src,s,dd,role,name,ws),at) in B.items():
    # captions max 2 words per chunk
    for i in range(0,len(ws),2):
        grp=ws[i:i+2]
        ch.append({"t0":at+grp[0][0]-0.05,"t1":at+grp[-1][1]+0.25,"role":role,"name":name,"words":[[at+a,at+b,w] for a,b,w in grp]})
    if role=="me":
        k=0
        for a,b,w in ws:
            t=at+a
            while t<at+b: ev.append([t,min(t+0.11,at+b),1 if k%2==0 else 0,None]); t+=0.11; k+=1
        ev.append([at+dd,at+dd+0.9,4,None])
    else: ev.append([at,at+dd+0.6,2,None])
ch.sort(key=lambda c:c["t0"])
for i in range(len(ch)-1): ch[i]["t1"]=min(ch[i]["t1"],ch[i+1]["t0"]-0.02)
ev.sort(key=lambda e:e[0]); json.dump(ch,open("chunks.json","w")); json.dump(ev,open("ev.json","w"))
TOT=CARD+X["card.mp4"]["d"]
for n,((src,s,dd,role,name,ws),at) in B.items():
    run(["-ss",str(s),"-t",str(dd),"-i",R+src,"-vn","-ac","1","-ar","48000","-af",
      "highpass=f=180,lowpass=f=5000,acompressor=threshold=-30dB:ratio=6:makeup=14dB,volume=4.5,afade=t=in:d=0.03,afade=t=out:st=%.2f:d=0.06"%(dd-0.06),f"b_{n}.wav"])
WB=[(at-0.08,at+B[n][0][2]+0.1) for n,(_,at) in B.items()]
duck="+".join(f"between(t,{a:.3f},{b:.3f})" for a,b in WB)
ms=96.05-TH
mv=(f"if(between(t,{FA:.3f},{FZ:.3f}),0.42*(1-(t-{FA:.3f})/{FZ-FA:.3f}),if(between(t,{FZ:.3f},{TH:.3f}),0,"
    f"if(gt({duck},0),0.03,if(lt(t,{TH:.3f}),0.42,if(lt(t,{TH+8*BL:.3f}),0.85,0.5)))))")
gv=f"if(gt({duck},0),0.05,if(between(t,{FZ:.3f},{TH:.3f}),0.3,0.8))"
fc=[f"[1:a]aresample=48000,atrim=start={max(0,ms):.3f},asetpts=PTS-STARTPTS,atrim=0:{int((107.9-ms)/BL)*BL:.4f}[mA]",
    f"[2:a]aresample=48000,atrim=start=13.73,asetpts=PTS-STARTPTS[mB]",
    f"[mA][mB]concat=n=2:v=0:a=1,volume='{mv}':eval=frame,afade=t=out:st={TOT-1.6:.2f}:d=1.6[mus]",
    f"[0:a]volume='{gv}':eval=frame[g]"]
ins=["[g]","[mus]"]; args=["-i","game.mp4","-i",MUS,"-i",MUS]; k=3
GAIN={"hook0":1.6,"letsgo":2.0,"buddy":1.6,"clip":1.6,"omg":1.8,"sick":1.4}
for n,(_,at) in B.items():
    args+=["-i",f"b_{n}.wav"]; m_=int(at*1000); fc.append(f"[{k}:a]pan=stereo|c0=c0|c1=c0,volume={GAIN[n]},adelay={m_}|{m_}[v{k}]"); ins.append(f"[v{k}]"); k+=1
for t in imp:
    args+=["-ss","13.73","-t","0.45","-i",MUS]; m_=int(t*1000)
    fc.append(f"[{k}:a]aresample=48000,afade=t=out:st=0.3:d=0.15,apad=pad_dur=0.8,aecho=0.8:0.6:180|360:0.4|0.25,volume=0.9,adelay={m_}|{m_}[i{k}]"); ins.append(f"[i{k}]"); k+=1
args+=["-ss","13.73","-t","1.2","-i",MUS]; m_=int((TH-1.2)*1000)
fc.append(f"[{k}:a]aresample=48000,areverse,afade=t=in:d=0.6,volume=0.8,adelay={m_}|{m_}[rv]"); ins.append("[rv]"); k+=1
fc.append("".join(ins)+f"amix=inputs={len(ins)}:duration=first:normalize=0,alimiter=limit=0.97[a]")
open("mix_fc.txt","w").write(";".join(fc))
json.dump({"args":args,"TH":TH,"TOT":TOT,"ms":ms,"WB":WB,"B":{n:at for n,(_,at) in B.items()}},open("mixargs.json","w"))
print("WINNER at",TH,"music offset",round(ms,3),"total",TOT,"chunks",len(ch)); print({n:round(at,2) for n,(_,at) in B.items()})
