import subprocess, json
FPS=30; TS="/tmp/rep/full.ts"; FONT="/home/claude/xbox-twitch-recorder/clipper/fonts/Inter-ExtraBold.otf"
ENC="-c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2".split()
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
def magfc(m0,m1):
    return (f",split[base][src];[src]crop=540:210:0:495,eq=contrast=1.45:brightness=-0.12:saturation=1.5,unsharp=5:5:1.0,scale=972:378:flags=lanczos,pad=984:390:6:6:color=0x29B6D8,format=yuva420p,"
            f"fade=t=in:st={m0:.2f}:d=0.12:alpha=1,fade=t=out:st={m1-0.15:.2f}:d=0.15:alpha=1[mg];[base][mg]overlay=24:H-h-24:enable='between(t,{m0:.2f},{m1:.2f})'")
def seg(out,a,d,speed=1.0,mag=None,extra=""):
    nfr=round(d*FPS); d=nfr/FPS; sl=d*speed
    v=f"[0:v]trim=start=0:duration={sl+0.1:.3f},setpts=(PTS-STARTPTS)/{speed},fps=30,scale=1920:1080:flags=lanczos"+(magfc(*mag) if mag else "")+extra+"[v]"
    au=f"[0:a]atrim=0:{sl:.3f},asetpts=PTS-STARTPTS"+("" if speed==1 else f",asetrate=48000*{speed},aresample=48000,lowpass=f=2500,volume=1.4")+f",apad,atrim=0:{d:.3f}[a]"
    run(["-ss",f"{a:.3f}","-i",TS,"-filter_complex",v+";"+au,"-map","[v]","-map","[a]","-frames:v",str(nfr),*ENC,out]); return d
def hold(out,a,d,zoom=0.06):
    nfr=round(d*FPS); d=nfr/FPS
    run(["-ss",f"{a:.3f}","-i",TS,"-f","lavfi","-t",f"{d:.3f}","-i","anullsrc=r=48000:cl=stereo","-filter_complex",
         f"[0:v]trim=end_frame=1,scale=3840:2160,loop=loop={nfr}:size=1:start=0,zoompan=z='1+{zoom}*on/{nfr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=30,trim=end_frame={nfr}[v]",
         "-map","[v]","-map","1:a","-frames:v",str(nfr),*ENC,out]); return d
T=[]; t=0
def add(f,d,tag): 
    global t; T.append({"f":f,"t":round(t,3),"d":round(d,3),"tag":tag}); t+=d
add("s0.mp4",  seg("s0.mp4",1240.9,6.2,mag=(4.9,5.9)), "cold open triple, slam at first shot (+0.81)")
add("s1a.mp4", hold("s1a.mp4",1256.0,1.9), "DEFEAT 105-150 scoreboard")
add("s1b.mp4", seg("s1b.mp4",1267.2,3.0), "BEST PLAY banner")
deaths=[968.6,975.1,982.6,994.3,1000.6]
for i,d in enumerate(deaths):
    dur=seg(f"s2_{i}.mp4",d-(1.5 if i==1 else 2.6),1.3,extra=f",drawtext=fontfile={FONT}:text='DEATHS\\: {i+1}':x=w-tw-60:y=60:fontsize=96:fontcolor=0xE62028:borderw=8:bordercolor=black")
    add(f"s2_{i}.mp4",dur,f"death {i+1}")
add("s3a.mp4", seg("s3a.mp4",1006.1,2.4), "first kill (rose)")
add("s3b.mp4", seg("s3b.mp4",1011.4,2.8), "KINGSLAYER waldo1788")
add("s4.mp4",  seg("s4.mp4",1096.2,3.7,mag=(1.85,2.75)), "kills XxIamLuna7xX")
hud=(",split[b2][h];[h]crop=390:225:0:225,scale=858:495:flags=lanczos,pad=870:507:6:6:color=0x29B6D8[hz];[b2][hz]overlay=W/2-w/2:H/2-h/2-40")
add("s5.mp4",  seg("s5.mp4",1235.6,5.3,extra=hud), "score panel 98-146, 5:24")
add("s6a.mp4", seg("s6a.mp4",1240.9,4.4), "triple normal")
add("s6b.mp4", seg("s6b.mp4",1245.3,4*60/140,speed=0.35), "slow-mo third shot (+0.43), SLAM")
add("s6c.mp4", seg("s6c.mp4",1245.9,1.5,mag=(0.1,1.4)), "tail, feed")
add("s7.mp4",  seg("s7.mp4",1267.2,4.5,extra=",fade=t=out:st=3.9:d=0.6"), "BEST PLAY banner outro")
json.dump(T,open("timeline.json","w"),indent=1)
open("list.txt","w").write("".join(f"file '{x['f']}'\n" for x in T))
for x in T: print(f"{x['t']:7.3f} {x['d']:5.2f} {x['tag']}")
print("total",round(t,3))
