import json, subprocess, os
os.chdir("/tmp/sgb/b2"); O=json.load(open("/tmp/sgb/off.json"))["OFF"]
CL="/home/claude/xbox-twitch-recorder/clipper"; MUS=CL+"/music/N2_dubstep_140bpm.mp3"
BL=60/140; T=json.load(open("timeline.json"))
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
mark=lambda lab:[m[0] for x in T for m in x["marks"] if m[1]==lab][0]
X={x["f"]:x for x in T}
TH=mark("BIG:9TH KILL"); AAR=X["a.mp4"]["t"]; FA=X["t2a.mp4"]["t"]; FZ=X["fz.mp4"]["t"]
# real words (VOD time, small.en word timing). B = stream 2956101972.
WB=[];_old=[(1181.94,1182.26,"GET"),(1182.26,1182.5,"THE"),(1182.5,1182.86,"F*CK"),(1182.86,1183.24,"OUTTA"),(1183.24,1183.5,"HERE!"),
    (2794.58,2794.98,"GOT"),(2794.98,2795.18,"THAT"),(2795.18,2795.6,"SNIPER."),(2795.74,2795.82,"HE"),(2795.82,2795.98,"READY"),(2795.98,2796.12,"TO"),
    (2796.12,2796.24,"F*CK"),(2796.24,2796.42,"HIM"),(2796.42,2796.7,"UP."),(2796.9,2796.98,"AND"),(2796.98,2797.08,"HE"),(2797.08,2797.2,"GOT"),(2797.2,2797.36,"THE"),(2797.36,2797.8,"SHOTTY."),
    (2801.86,2802.22,"THEY"),(2802.22,2802.46,"COMING"),(2802.46,2802.8,"OUT."),
    (2804.16,2804.52,"LOOK,"),(2804.66,2804.76,"I"),(2804.76,2804.96,"TOLD"),(2804.96,2805.12,"YOU"),(2805.12,2805.28,"THEM"),(2805.28,2805.62,"FOOTSTEPS"),(2805.62,2805.94,"IS"),(2805.94,2806.3,"REAL,"),(2806.48,2806.6,"MAN."),
    (2806.68,2806.74,"WHEN"),(2806.74,2806.8,"YOU"),(2806.8,2806.96,"HEAR"),(2806.96,2807.08,"THEM,"),(2807.08,2807.24,"YOU"),(2807.24,2807.7,"GOT"),(2807.7,2808.0,"THEM.")]
ME={1181.94}  # Colton's own line (mouth flaps); the rest is his teammate
ch=[]; ev=[]; imp=[]; REAL=[]
for x in T:
    if not x.get("R") or not x["R"].startswith("B"): continue
    a=x["src"]; b=a+x["d"]; cur=[]
    for s,e,w in WB:
        if a<=s<b-0.05:
            ts=x["t"]+s-a; te=min(x["t"]+x["d"]-0.02,x["t"]+e-a); cur.append([round(ts,3),round(max(te,ts+0.12),3),w])
            if w.endswith((".",",","!","?")) or len(cur)>=2: ch.append({"t0":cur[0][0]-0.05,"t1":cur[-1][1]+0.25,"role":"me","words":cur}); cur=[]
    if cur: ch.append({"t0":cur[0][0]-0.05,"t1":cur[-1][1]+0.25,"role":"me","words":cur})
    ws=[(x["t"]+s-a,x["t"]+e-a,s) for s,e,w in WB if a<=s<b-0.05]
    if ws: REAL.append((ws[0][0]-0.1,ws[-1][1]+0.15))
    me=False
    for s,e,s0 in ws:
        if s0 in ME: me=True
        if me:
            k=s;n=0
            while k<e: ev.append([k,min(k+0.11,e),1 if n%2==0 else 0,None]); k+=0.11; n+=1
for x in T:
    first=True
    for t,l in x["marks"]:
        if l.startswith("KILL:") or l.startswith("BIG:"):
            w=l.split(":",1)[1].split()
            if l.startswith("BIG:"): w=[w[0],w[1]+"!"] if len(w)>1 else [w[0]+"!"]
            ch.append({"t0":t+0.05,"t1":min(t+1.6,x["t"]+x["d"]-0.03) if x["f"] not in ("t2.mp4",) else t+1.6,"role":"me","words":[[t+0.05+i*0.17,t+0.22+i*0.17,s] for i,s in enumerate(w)]})
            if l=="BIG:9TH KILL": w=["9TH","KILL!"]; ev+=[[FA,t,8,None],[t,t+1.4,3,None],[t+1.4,t+3.0,4,"9 KILLS"]]; imp.append(t)
            elif l=="BIG:TRIPLE": ev+=[[t,t+1.4,3,None],[t+1.4,t+3.2,6,"TRIPLE"]]; imp.append(t)
            elif first: ev.append([t,t+1.4,3,None]); imp.append(t)
            else: ev.append([t,t+1.8,6,"SMOKED"]); imp.append(t)
            first=False
        elif l=="DEATH": ev.append([t,t+1.6,5,None])
        elif l=="IMPACT": imp.append(t); ev.append([t,t+1.3,3,None])
imp.append(AAR)
# hook bite: teammate "Got that sniper." + "And he got the shotty." (B 2794.55-2795.62, 2796.88-2797.78)
P=[(2794.55,1.07),(2796.88,0.90)]; HD=P[0][1]+0.12+P[1][1]
HW=[(0.03,0.43,"GOT"),(0.43,0.63,"THAT"),(0.63,1.05,"SNIPER."),(1.19,1.31,"AND"),(1.31,1.39,"HE"),(1.39,1.52,"GOT"),(1.52,1.68,"THE"),(1.68,2.05,"SHOTTY!")]
at=mark("BITE:HOOK")
G=[[0,1],[2],[3,4],[5,6],[7]]
for g in G: ch.append({"t0":at+HW[g[0]][0]-0.03,"t1":at+HW[g[-1]][1]+0.12,"role":"me","words":[[at+HW[i][0],at+HW[i][1],HW[i][2]] for i in g]})
for j,(ps,pd) in enumerate(P):
    run(["-ss",str(ps-O["B4"]),"-t",str(pd),"-i","/tmp/sgb/B4.mkv","-vn","-ac","1","-ar","48000","-af",
     "highpass=f=180,lowpass=f=5000,acompressor=threshold=-30dB:ratio=6:makeup=14dB,volume=4.0,afade=t=in:d=0.03,afade=t=out:st=%.2f:d=0.06"%(pd-0.06),f"hp{j}.wav"])
run(["-i","hp0.wav","-f","lavfi","-t","0.12","-i","anullsrc=r=48000:cl=mono","-i","hp1.wav","-filter_complex","[0:a][1:a][2:a]concat=n=3:v=0:a=1[a]","-map","[a]","b_hook.wav"])
WBH=[(at-0.08,at+HD+0.1)]
ch.sort(key=lambda c:c["t0"])
for i in range(len(ch)-1): ch[i]["t1"]=min(ch[i]["t1"],ch[i+1]["t0"]-0.02)
ch=[c for c in ch if c["t1"]>c["t0"]+0.1]
ev.sort(key=lambda e:e[0]); json.dump(ch,open("chunks.json","w")); json.dump(ev,open("ev.json","w"))
TOT=AAR+X["a.mp4"]["d"]
duck="+".join(f"between(t,{a:.3f},{b:.3f})" for a,b in WBH)
rduck="+".join(f"between(t,{a:.3f},{b:.3f})" for a,b in REAL) or "0"
ms=96.05-TH
mv=(f"if(between(t,{FA:.3f},{FZ:.3f}),0.42*(1-(t-{FA:.3f})/{FZ-FA:.3f}),if(between(t,{FZ:.3f},{TH:.3f}),0,"
    f"if(gt({duck},0),0.03,if(gt({rduck},0),0.03,if(lt(t,{TH:.3f}),0.42,if(lt(t,{TH+8*BL:.3f}),0.85,0.5))))))")
L1=int((107.9-ms)/BL)*BL
gv=f"if(gt({duck},0),0.05,if(gt({rduck},0),3.4,0.8))"
fc=[f"[1:a]aresample=48000,atrim=start={max(0,ms):.3f}:duration={L1:.4f},asetpts=PTS-STARTPTS[mA]",
    f"[2:a]aresample=48000,atrim=start=13.73,asetpts=PTS-STARTPTS[mB]",
    f"[mA][mB]concat=n=2:v=0:a=1,volume='{mv}':eval=frame,afade=t=out:st={TOT-1.6:.2f}:d=1.6[mus]",
    f"[0:a]volume='{gv}':eval=frame[g]"]
ins=["[g]","[mus]"]; args=["-i","game.mp4","-i",MUS,"-i",MUS,"-i","b_hook.wav"]; k=4
m_=int(at*1000); fc.append(f"[3:a]pan=stereo|c0=c0|c1=c0,adelay={m_}|{m_}[hk]"); ins.append("[hk]")
for t in imp:
    args+=["-ss","13.73","-t","0.45","-i",MUS]; m_=int(t*1000)
    fc.append(f"[{k}:a]aresample=48000,afade=t=out:st=0.3:d=0.15,apad=pad_dur=0.8,aecho=0.8:0.6:180|360:0.4|0.25,volume=0.9,adelay={m_}|{m_}[i{k}]"); ins.append(f"[i{k}]"); k+=1
args+=["-ss","13.73","-t","1.2","-i",MUS]; m_=int((TH-1.2)*1000)
fc.append(f"[{k}:a]aresample=48000,areverse,afade=t=in:d=0.6,volume=0.8,adelay={m_}|{m_}[rv]"); ins.append("[rv]"); k+=1
fc.append("".join(ins)+f"amix=inputs={len(ins)}:duration=first:normalize=0,alimiter=limit=0.97[a]")
open("mix_fc.txt","w").write(";".join(fc))
json.dump({"args":args,"TH":TH,"TOT":TOT,"ms":ms},open("mixargs.json","w"))
print("DOUBLE at",TH,"music offset",round(ms,3),"total",TOT,"chunks",len(ch))
