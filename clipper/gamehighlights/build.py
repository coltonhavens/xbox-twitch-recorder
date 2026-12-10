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
add("o.mp4",seg("o.mp4",1265.3,1269.6,fin=0.2),"OPEN Best Play banner",[(0.0,"IMPACT")])
# streak: real time on kills, sped up between (gaps > 2 s)
add("k1.mp4",seg("k1.mp4",1006.1,1008.9,extra=streak(1)),"streak kill 1 (one shot)",[(0.81,"KILL:ONE SHOT")])
add("g1.mp4",seg("g1.mp4",1008.9,1011.2,speed=2.5,extra=streak(1)),"gap x2.5")
add("k2.mp4",seg("k2.mp4",1011.2,1014.4,extra=streak(2)),"KINGSLAYER",[(0.96,"KILL:KINGSLAYER")])
add("g2.mp4",seg("g2.mp4",1014.4,1020.4,speed=3.0,extra=streak(2)),"gap x3")
add("k3.mp4",seg("k3.mp4",1020.4,1023.6,extra=streak(3)),"BUZZKILL QUICK SCOPE",[(1.01,"KILL:QUICK SCOPE")])
add("s1.mp4",seg("s1.mp4",1039.9,1043.1),"one shot 1041",[(1.01,"KILL:ONE SHOT")])
add("s2.mp4",seg("s2.mp4",1048.6,1051.9),"POINT BLANK QUICK SCOPE waldo1788",[(1.06,"KILL:POINT BLANK")])
add("d1.mp4",seg("d1.mp4",973.6,975.0),"death",[(0.9,"DEATH")])
add("d2.mp4",seg("d2.mp4",1164.9,1168.6),"quick scope trade, then dies",[(1.01,"KILL:QUICK SCOPE"),(2.4,"DEATH")])
add("s3.mp4",seg("s3.mp4",1096.4,1099.9,mag=(1.75,2.65)),"kills XxIamLuna7xX (39 kills)",[(1.26,"KILL:LUNA DOWN")])
add("t1.mp4",seg("t1.mp4",1240.6,1245.3),"triple: shots 1,2",[(1.11,"KILL:ONE"),(2.86,"KILL:TWO")])
add("t2.mp4",seg("t2.mp4",1245.3,1245.3+4*BL*0.35,speed=0.35),"slow-mo third shot",[(0.43,"BIG:THREE")])
add("t3.mp4",seg("t3.mp4",1245.9,1248.1,mag=(0.1,1.6)),"tail")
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
