import subprocess,re
CL='/home/claude/xbox-twitch-recorder/clipper'
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
rows=[l.split() for l in open('s7.log') if re.match(r"x\d{3}\.mp4 ",l)]
files=[];tl=0;duck=[]
for f,k,a,b,d in rows:
    d=float(d)
    if d<0.1: continue
    if k=="spot": duck.append((tl,tl+d))
    files.append(f); tl+=d
ins=[x for f in files for x in ("-i",f)]; n=len(files)
fc="".join(f"[{i}:v]fps=30,scale=1920:1080,setsar=1,format=yuv420p[v{i}];[{i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}];" for i in range(n))
fc+="".join(f"[v{i}][a{i}]" for i in range(n))+f"concat=n={n}:v=1:a=1[v][a]"
run([*ins,"-filter_complex",fc,"-map","[v]","-map","[a]","-c:v","libx264","-preset","veryfast","-crf","17","-c:a","aac","body7.mp4"])
D=tl; dx="+".join(f"between(t,{x:.2f},{y:.2f})" for x,y in duck)
mus=(f"[1:a]atrim=start=13.73,asetpts=PTS-STARTPTS,atrim=0:{D:.2f},volume='if({dx},0.05,0.2)':eval=frame,afade=t=out:st={D-1:.2f}:d=1[m];[0:a][m]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.97[a]")
run(["-i","body7.mp4","-stream_loop","2","-i",CL+"/music/N2_dubstep_140bpm.mp3","-filter_complex",mus,"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","s7_16.mp4"])
vf=("[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:2,eq=brightness=-0.15[bg];[b]scale=1080:-2:flags=lanczos[fg];[bg][fg]overlay=0:(H-h)/2[v]")
run(["-i","s7_16.mp4","-filter_complex",vf,"-map","[v]","-map","0:a","-c:v","libx264","-preset","medium","-b:v","6M","-c:a","aac","-b:a","192k","-movflags","+faststart","test_run_v3_flow.mp4"])
print("DONE",round(D,1),n)
