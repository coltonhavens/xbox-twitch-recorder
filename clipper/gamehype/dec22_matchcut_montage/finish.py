import json,subprocess
CL='/home/claude/xbox-twitch-recorder/clipper'; F=CL+'/fonts/Inter-ExtraBold.otf'
TL=json.load(open('tl.json'))
dur=lambda f: float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
END=dur('body.mp4')
drop=[t+(60.85-a)/sp for t,a,b,sp,f in TL if a<=60.85<b][0]
ln=[t+(63.8-a) for t,a,b,sp,f in TL if a<=63.8<b and sp==1][0]
fs=[t+(358.35-a) for t,a,b,sp,f in TL if a<=358.35<b][0]
X=drop-(96.05-67.0); A0=13.73-fs; B0=96.05-drop
mus=(f"[1:a]atrim=start={A0:.3f}:end={A0+X+0.3:.3f},asetpts=PTS-STARTPTS[ma];[1:a]atrim=start={B0+X-0.3:.3f},asetpts=PTS-STARTPTS[mb];"
     f"[ma][mb]acrossfade=d=0.3[mm];[mm]atrim=0:{END:.2f},volume='if(between(t,{ln:.2f},{ln+1.6:.2f}),0.05,if(lt(t,{drop-0.4:.2f}),0.24,0.42))':eval=frame,afade=t=out:st={END-1.0:.2f}:d=1.0[m];"
     f"[0:a]volume='if(between(t,{ln:.2f},{ln+1.6:.2f}),2.6,0.8)':eval=frame[g];[g][m]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.97[a]")
subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-i","body.mp4","-i",CL+"/music/N2_dubstep_140bpm.mp3","-filter_complex",mus,"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","mont16.mp4"],check=True)
cuts=[q[0] for p,q in zip(TL,TL[1:]) if q[4]!=p[4]]
for k,c in enumerate(cuts):
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-i","body.mp4","-ss",f"{c-4/30:.3f}","-frames:v","8","-vf","scale=240:-1,tile=8x1","-update","1",f"y{k}.png"])
subprocess.run("ffmpeg -nostdin -v error -y "+" ".join(f"-i y{k}.png" for k in range(len(cuts)))+f" -filter_complex vstack=inputs={len(cuts)} strip30.jpg",shell=True)
vf=(f"[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:2,eq=brightness=-0.15[bg];[b]scale=1080:-2:flags=lanczos[fg];"
    f"[bg][fg]overlay=0:(H-h)/2,drawtext=fontfile={F}:text='SNIPER MULTI-KILLS':x=(w-tw)/2:y=420:fontsize=88:fontcolor=white:borderw=8:bordercolor=black,"
    f"drawtext=fontfile={F}:text='FROM MY 70 KILL GAME':x=(w-tw)/2:y=525:fontsize=60:fontcolor=0x39FF14:borderw=6:bordercolor=black[v]")
subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-i","mont16.mp4","-filter_complex",vf,"-map","[v]","-map","0:a","-c:v","libx264","-preset","medium","-b:v","7M","-maxrate","8M","-bufsize","14M","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart","match_cut_montage_v2.mp4"],check=True)
print("FIN",END,cuts)
