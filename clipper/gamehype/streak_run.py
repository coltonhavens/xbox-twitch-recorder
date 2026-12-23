"""STREAK RUN edit: one life only, the life that earned the big streak.
Hook (slow-mo of the payoff + 2 lines of massive text) -> spawn -> every kill of
that life in order -> streak earned/used/working -> VICTORY. Cut from an already
built journey edit (counters, spotlights, house mix baked in) so nothing is redone.
usage: streak_run.py SRC16 LIFE_START LIFE_END HOOK_A HOOK_B LINE1 LINE2 OUTBASE
"""
import sys, subprocess
CL='/home/claude/xbox-twitch-recorder/clipper'; FONT=CL+'/fonts/Inter-ExtraBold.otf'
src,ls,le,ha,hb,l1,l2,out=sys.argv[1:9]; ls,le,ha,hb=map(float,(ls,le,ha,hb))
open('h1.txt','w').write(l1); open('h2.txt','w').write(l2)
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
hd=hb-ha
def dt(f,t0,y,size,color): return (f"drawtext=fontfile={FONT}:textfile={f}:x=(w-tw)/2:y={y}:fontsize={size}:fontcolor={color}"
    f":borderw=12:bordercolor=black:shadowx=6:shadowy=6:shadowcolor=black@0.6:enable='gte(t,{t0})'")
fc=(f"[0:v]setpts=PTS-STARTPTS,drawbox=x=0:y=0:w=iw:h=ih:color=black@0.35:t=fill,"
    f"{dt('h1.txt',0.15,330,190,'white')},{dt('h2.txt',0.75,560,150,'0x39FF14')}[hv];"
    "[0:a]asetpts=PTS-STARTPTS[ha];"
    "[1:v]setpts=PTS-STARTPTS[bv];[1:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.15[ba];"
    "[hv][ha][bv][ba]concat=n=2:v=1:a=1[v][a]")
run(["-ss",str(ha),"-t",str(hd),"-i",src,"-ss",str(ls),"-to",str(le),"-i",src,"-filter_complex",fc,"-map","[v]","-map","[a]","-c:v","libx264","-preset","veryfast","-crf","18","-c:a","aac","-ar","48000",out+"16.mp4"])
vf=("[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:2,eq=brightness=-0.15[bg];"
    "[b]scale=1080:-2:flags=lanczos[fg];[bg][fg]overlay=0:(H-h)/2[v]")
run(["-i",out+"16.mp4","-filter_complex",vf,"-map","[v]","-map","0:a","-c:v","libx264","-preset","medium","-b:v","3.5M","-maxrate","4.5M","-bufsize","9M","-c:a","copy","-movflags","+faststart",out+"V.mp4"])
subprocess.run(["python3",CL+"/gamehype/cta.py",out+"16.mp4",out+"V.mp4"],check=True)
