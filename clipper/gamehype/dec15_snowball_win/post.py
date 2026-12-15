# captions, cartoon events, soundbites, music mix plan (then compose.py renders)
import json, subprocess, os
W="/home/claude/w"; os.chdir(W+"/b")
CL="/home/claude/xbox-twitch-recorder/clipper"; MUS=CL+"/music/N2_dubstep_140bpm.mp3"
BL=60/140; T=json.load(open("timeline.json"))
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
mark=lambda lab:[m[0] for x in T for m in x["marks"] if m[1]==lab][0]
X={x["f"]:x for x in T}
TH=mark("BIG:WIN"); AAR=X["card.mp4"]["t"]; FA=X["t2a.mp4"]["t"]; FZ=X["fz.mp4"]["t"]
# Colton's real lines from this stream (speaker icon lit next to MrHype4202325 / nobody else lit)
GOTS=[(0.0,0.39,"GOT"),(0.39,0.53,"HIM"),(0.53,0.71,"WITH"),(0.71,1.53,"SNOWBALLS!")]
DUMB=[(0.0,0.38,"YOU"),(0.38,0.62,"DUMB"),(0.62,1.45,"F***ER!")]
GOT2=[(0.0,0.58,"GOT"),(0.58,0.79,"HIM"),(0.79,1.14,"WITH...")]+[(a+1.29,b+1.29,w) for a,b,w in GOTS]
LAF=[(0.0,1.2,"HAHAHA!")]
LOST=[(0.0,0.32,"NO,"),(0.54,0.60,"WE"),(0.60,1.05,"LOST?")]
YEAH=[(0.0,0.65,"YEAH!")]
e=X["e.mp4"]; l=X["l.mp4"]; at1=lambda x,t: x["t"]+t-x["src"]
G1,G2="g1","g2"   # (game, start, length, output time, words) - all Colton, voice tag MrHype4202325 lit
B={"hook0":(G1,624.45,1.6,mark("BITE:HOOK0"),GOTS),"dumb":(G1,616.5,1.5,at1(e,616.5),DUMB),"laf":(G1,620.8,1.35,at1(e,620.8),LAF),
   "got2":(G1,623.16,2.95,at1(e,623.16),GOT2),"lost":(G1,927.8,1.1,at1(l,927.8),LOST),"hook":(G1,624.45,1.6,FZ+0.1,GOTS),"yeah":(G2,786.5,0.8,mark("BITE:YEAH"),YEAH)}
ch=[]; ev=[]; imp=[]
for x in T:
    first=True
    for t,l in x["marks"]:
        if l.startswith("KILL:") or l=="BIG:WIN":
            w=(l[5:] if l.startswith("KILL:") else "SNOWBALL WIN!").split()
            ch.append({"t0":t+0.05,"t1":t+1.5,"role":"me","words":[[t+0.05+i*0.17,t+0.22+i*0.17,s] for i,s in enumerate(w)]})
            if l=="BIG:WIN": ev+=[[FA,t,8,None],[t,t+1.4,3,None],[t+1.4,t+3.2,4,"GG"]]; imp.append(t)
            elif first: ev.append([t,t+1.2,3,None])
            else: ev.append([t,t+1.6,6,"SMOKED"]); imp.append(t)
            first=False
        elif l=="LOST": ev.append([t,t+2.6,5,None])
        elif l=="IMPACT": imp.append(t); ev.append([t,t+1.3,3,None])
imp.append(AAR)
for n,(g,s,dd,at,ws) in B.items():
    
    for i in range(0,len(ws),3 if n=="lost" else 2):
        q=ws[i:i+(3 if n=="lost" else 2)]; ch.append({"t0":at+q[0][0]-0.05,"t1":at+q[-1][1]+0.35,"role":"me","words":[[at+a,at+b,w] for a,b,w in q]})
    k=0
    for a,b,w in ws:
        t=at+a
        while t<at+b: ev.append([t,min(t+0.11,at+b),1 if k%2==0 else 0,None]); t+=0.11; k+=1
    if n!="lost": ev.append([at+dd,at+dd+0.9,4,None])

    if n=="laf": ev=[v for v in ev if not (v[2] in (0,1) and at-0.01<=v[0]<at+dd)]+[[at,at+dd,2,None]]
ch.sort(key=lambda c:c["t0"])
for i in range(len(ch)-1): ch[i]["t1"]=min(ch[i]["t1"],ch[i+1]["t0"]-0.02)
ev.sort(key=lambda e:e[0]); json.dump(ch,open("chunks.json","w")); json.dump(ev,open("ev.json","w"))
TOT=AAR+X["card.mp4"]["d"]
for n,(g,s,dd,at,ws) in B.items():
    run(["-ss",str(s),"-t",str(dd),"-i",W+"/"+g+"/G.mp4","-vn","-ac","1","-ar","48000","-af",
      "highpass=f=180,lowpass=f=5000,acompressor=threshold=-30dB:ratio=6:makeup=14dB,volume=4.5,afade=t=in:d=0.03,afade=t=out:st=%.2f:d=0.06"%(dd-0.06),f"b_{n}.wav"])
# bleep the swear: mute 0.70-1.12 s of "dumb", 1 kHz tone over it
run(["-i","b_dumb.wav","-filter_complex","[0:a]volume='if(between(t,0.70,1.12),0,1)':eval=frame[v];sine=f=1000:r=48000:d=1.5,volume='if(between(t,0.70,1.12),0.9,0)':eval=frame[s];[v][s]amix=inputs=2:normalize=0:duration=first","b_dumb2.wav"]); os.replace("b_dumb2.wav","b_dumb.wav")
WB=[(at-0.08,at+dd+0.1) for g,s,dd,at,ws in B.values()]
duck="+".join(f"between(t,{a:.3f},{b:.3f})" for a,b in WB)
ms=96.05-TH
mv=(f"if(between(t,{FA:.3f},{FZ:.3f}),0.42*(1-(t-{FA:.3f})/{FZ-FA:.3f}),if(between(t,{FZ:.3f},{TH:.3f}),0,"
    f"if(gt({duck},0),0.03,if(lt(t,{TH:.3f}),0.42,if(lt(t,{TH+8*BL:.3f}),0.85,0.5)))))")
gv=f"if(between(t,{B['dumb'][3]+0.68:.3f},{B['dumb'][3]+1.14:.3f}),0,if(gt({duck},0),0.03,if(between(t,{FZ:.3f},{TH:.3f}),0.3,0.8)))"
NB=49  # first 21 s from the loud drop section (13.73), then the build into the 96.05 drop; N2 goes silent at 57-67 s and ends at ~104 s
fc=[f"[1:a]aresample=48000,asplit=2[m1][m2];[m1]atrim=start=13.73,asetpts=PTS-STARTPTS,atrim=0:{NB*BL:.4f}[mP];[m2]atrim=start={ms+NB*BL:.3f},asetpts=PTS-STARTPTS,atrim=0:{TH+16*BL-NB*BL:.4f}[mA]",
    f"[2:a]aresample=48000,atrim=start=13.73,asetpts=PTS-STARTPTS[mB]",
    f"[mP][mA][mB]concat=n=3:v=0:a=1,volume='{mv}':eval=frame,afade=t=out:st={TOT-1.6:.2f}:d=1.6[mus]",
    f"[0:a]volume='{gv}':eval=frame[g]"]
ins=["[g]","[mus]"]; args=["-i","game.mp4","-i",MUS,"-i",MUS]; k=3
for n,(g,s,dd,at,ws) in B.items():
    args+=["-i",f"b_{n}.wav"]; m_=int(at*1000); GAIN={}; fc.append(f"[{k}:a]pan=stereo|c0=c0|c1=c0,volume={GAIN.get(n,1.8)},adelay={m_}|{m_}[v{k}]"); ins.append(f"[v{k}]"); k+=1
for t in imp:
    args+=["-ss","13.73","-t","0.45","-i",MUS]; m_=int(t*1000)
    fc.append(f"[{k}:a]aresample=48000,afade=t=out:st=0.3:d=0.15,apad=pad_dur=0.8,aecho=0.8:0.6:180|360:0.4|0.25,volume=0.9,adelay={m_}|{m_}[i{k}]"); ins.append(f"[i{k}]"); k+=1
args+=["-ss","13.73","-t","1.2","-i",MUS]; m_=int((TH-1.2)*1000)
fc.append(f"[{k}:a]aresample=48000,areverse,afade=t=in:d=0.6,volume=0.8,adelay={m_}|{m_}[rv]"); ins.append("[rv]"); k+=1
fc.append("".join(ins)+f"amix=inputs={len(ins)}:duration=first:normalize=0,alimiter=limit=0.97[a]")
open("mix_fc.txt","w").write(";".join(fc))
json.dump({"args":args,"TH":TH,"TOT":TOT,"ms":ms,"WB":WB},open("mixargs.json","w"))
print("WIN at",TH,"music offset",round(ms,3),"total",TOT,"chunks",len(ch))
