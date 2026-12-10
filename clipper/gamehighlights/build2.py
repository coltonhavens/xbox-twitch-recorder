import subprocess, json
FPS=30; TS="/tmp/rep/full.ts"; FONT="/home/claude/xbox-twitch-recorder/clipper/fonts/Inter-ExtraBold.otf"
ENC="-c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2".split()
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
def magfc(m0,m1):
    return (f",split[base][src];[src]crop=540:210:0:495,eq=contrast=1.45:brightness=-0.12:saturation=1.5,unsharp=5:5:1.0,scale=972:378:flags=lanczos,pad=984:390:6:6:color=0x29B6D8,format=yuva420p,"
            f"fade=t=in:st={m0:.2f}:d=0.12:alpha=1,fade=t=out:st={m1-0.15:.2f}:d=0.15:alpha=1[mg];[base][mg]overlay=24:H-h-24:enable='between(t,{m0:.2f},{m1:.2f})'")
def streak(n): return f",drawtext=fontfile={FONT}:text='STREAK {n}':x=w-tw-60:y=56:fontsize=84:fontcolor=0xFFCD00:borderw=8:bordercolor=black"
def seg(out,a,b,speed=1.0,mag=None,extra="",fin=None,fout=None):
    src=b-a; d=src/speed; nfr=round(d*FPS); d=nfr/FPS
    v=f"[0:v]trim=start=0:duration={src+0.1:.3f},setpts=(PTS-STARTPTS)/{speed},fps=30,scale=1920:1080:flags=lanczos"+(magfc(*mag) if mag else "")+extra
    if fin: v+=f",fade=t=in:st=0:d={fin}"
    if fout: v+=f",fade=t=out:st={d-fout:.3f}:d={fout}"
    v+="[v]"
    if speed==1: au=f"[0:a]atrim=0:{src:.3f},asetpts=PTS-STARTPTS"
    elif speed>1: au=f"[0:a]atrim=0:{src:.3f},asetpts=PTS-STARTPTS,atempo={min(speed,2.0)}"+(f",atempo={speed/2.0}" if speed>2 else "")+",volume=0.6"
    else: au=f"[0:a]atrim=0:{src:.3f},asetpts=PTS-STARTPTS,asetrate=48000*{speed},aresample=48000,lowpass=f=2500,volume=1.4"
    au+=f",apad,atrim=0:{d:.3f}"+(f",afade=t=out:st={d-fout:.3f}:d={fout}" if fout else "")+"[a]"
    run(["-ss",f"{a:.3f}","-i",TS,"-filter_complex",v+";"+au,"-map","[v]","-map","[a]","-frames:v",str(nfr),*ENC,out]); return d
T=[]; t=0
def add(f,d,tag,marks=()):
    global t; T.append({"f":f,"t":round(t,3),"d":round(d,3),"tag":tag,"marks":[(round(t+m,3),lab) for m,lab in marks]}); t+=d
BL=60/140
K={"k1":1006.81,"k2":1011.86,"k3":1021.85,"s1":1040.75,"s2":1049.93,"lu":1098.20,"tr":1165.98,"t1":1242.15,"t2":1244.10,"t3":1245.96}
add("o.mp4",seg("o.mp4",1265.3,1269.6,fin=0.2),"OPEN Best Play banner",[(0.0,"IMPACT")])
a=K["k1"]-3.0; b=K["k3"]+3.0
streakfx=(f",drawtext=fontfile={FONT}:text='STREAK 1':x=w-tw-60:y=56:fontsize=84:fontcolor=0xFFCD00:borderw=8:bordercolor=black:enable='between(t,{K['k1']-a:.2f},{K['k2']-a:.2f})'"
          f",drawtext=fontfile={FONT}:text='STREAK 2':x=w-tw-60:y=56:fontsize=84:fontcolor=0xFFCD00:borderw=8:bordercolor=black:enable='between(t,{K['k2']-a:.2f},{K['k3']-a:.2f})'"
          f",drawtext=fontfile={FONT}:text='STREAK 3':x=w-tw-60:y=56:fontsize=84:fontcolor=0xFFCD00:borderw=8:bordercolor=black:enable='gte(t,{K['k3']-a:.2f})'")
add("st.mp4",seg("st.mp4",a,b,extra=streakfx,mag=(K["k3"]-a+0.1,K["k3"]-a+2.6)),"3-kill streak, real time uncut",
    [(K["k1"]-a,"KILL:ONE SHOT"),(K["k2"]-a,"KILL:KINGSLAYER"),(K["k3"]-a,"KILL:QUICK SCOPE")])
for nm,k,lab in [("s1",K["s1"],"KILL:ONE SHOT"),("s2",K["s2"],"KILL:POINT BLANK")]:
    add(nm+".mp4",seg(nm+".mp4",k-3.0,k+3.0,mag=(3.1,5.6)),nm,[(3.0,lab)])
add("d1.mp4",seg("d1.mp4",972.0,975.8),"death",[(2.6,"DEATH")])
add("d2.mp4",seg("d2.mp4",K["tr"]-3.0,K["tr"]+3.2),"quick scope trade, then dies",[(3.0,"KILL:QUICK SCOPE"),(4.5,"DEATH")])
add("lu.mp4",seg("lu.mp4",K["lu"]-3.0,K["lu"]+3.0,mag=(3.1,5.6)),"kills XxIamLuna7xX",[(3.0,"KILL:LUNA DOWN")])
a=K["t1"]-3.0; sl0=K["t3"]-0.30
add("t1.mp4",seg("t1.mp4",a,sl0),"triple: shots 1,2",[(K["t1"]-a,"KILL:ONE"),(K["t2"]-a,"KILL:TWO")])
add("t2.mp4",seg("t2.mp4",sl0,sl0+0.98,speed=0.35,mag=(1.6,2.75)),"slow-mo third shot + pop-ups",[(0.857,"BIG:THREE")])
add("r.mp4",seg("r.mp4",1272.1,1284.4),"BEST PLAY replay (game's own)",[(0.0,"IMPACT")])
nfr=150
run(["-ss","1290.0","-i",TS,"-loop","1","-i","stats.png","-f","lavfi","-t","5","-i","anullsrc=r=48000:cl=stereo","-filter_complex",
     "[0:v]trim=end_frame=1,scale=3840:2160,loop=loop=150:size=1:start=0,zoompan=z='1+0.05*on/150':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=30,trim=end_frame=150[b];[1:v]format=rgba,fade=t=in:st=0.6:d=0.4:alpha=1[o];[b][o]overlay=0:0:shortest=1,fade=t=out:st=4.2:d=0.8[v]",
     "-map","[v]","-map","2:a","-frames:v","150",*ENC,"a.mp4"])
add("a.mp4",5.0,"After Action Report + MY GAME stats")
json.dump(T,open("timeline.json","w"),indent=1)
open("list.txt","w").write("".join(f"file '{x['f']}'\n" for x in T))
for x in T: print(f"{x['t']:7.2f} {x['d']:5.2f} {x['tag']}  {x['marks']}")
print("total",round(t,2))
