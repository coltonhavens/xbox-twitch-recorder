import json, subprocess, os, sys
sys.path.insert(0, "/home/claude/xbox-twitch-recorder/clipper/gamehype"); import cta
os.chdir("/home/claude/w3d")
CL = "/home/claude/xbox-twitch-recorder/clipper"; FONT = CL + "/fonts/Inter-ExtraBold.otf"
def run(a): subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *a], check=True)
m = json.load(open("marks.json")); GS, SO, END = m["game_start"], m["shot"], m["end"]
A, SLOW0, SHOT, LINE1, T0 = 5733.3, 5735.9, 6736.35 - 1000, 5741.3, 5725.0
o = lambda g: SO + (g - SHOT)
words = [("I", 5738.84, 5739.3), ("COULD", 5739.64, 5739.82), ("HEAR", 5739.82, 5740.04), ("SOMEBODY", 5740.04, 5740.54), ("AROUND", 5740.54, 5741.1)]
ch = []
for grp in (words[:2], words[2:3], words[3:4], words[4:]):
    ch.append({"t0": o(grp[0][1]) - 0.05, "t1": o(grp[-1][2]) + 0.35, "role": "me", "words": [[o(a), o(b), w] for w, a, b in grp]})
for a, b in zip(ch, ch[1:]): a["t1"] = min(a["t1"], b["t0"] - 0.02)
json.dump(ch, open("ch.json", "w"))
subprocess.run(["python3", "/home/claude/w3d/depthcap_v.py", "land.mp4", "cap.mp4", "ch.json"], check=True)
vs, ve = o(5738.7), o(5741.15)
af = (f"[0:a]atrim={A - T0:.3f}:{SLOW0 - T0:.3f},asetpts=PTS-STARTPTS,volume=0.85[ga];"
      f"[0:a]atrim={SLOW0 - T0:.3f}:{SHOT - T0:.3f},asetpts=PTS-STARTPTS,atempo=0.5,atempo=0.6,lowpass=f=800,volume=1.2[gb];"
      f"[0:a]atrim={SHOT - T0:.3f}:{LINE1 - T0:.3f},asetpts=PTS-STARTPTS,asplit[gc][gv];"
      f"[gc]volume='if(between(t,{vs - SO:.2f},{ve - SO:.2f}),0.35,1.1)':eval=frame[gc2];"
      f"[gv]highpass=f=180,lowpass=f=5000,acompressor=threshold=0.03:ratio=6:attack=5:release=120:makeup=5,"
      f"volume='if(between(t,{vs - SO:.2f},{ve - SO:.2f}),2.6,0)':eval=frame[gv2];[gc2][gv2]amix=inputs=2:normalize=0[gcc];"
      f"anullsrc=r=48000:cl=stereo,atrim=0:{GS:.3f}[sil];"
      f"[sil][ga][gb][gcc]concat=n=4:v=0:a=1,apad[game];"
      f"[1:a]atrim={13.73 - SO:.3f}:{13.73 - SO + END + 0.2:.3f},asetpts=PTS-STARTPTS,"
      f"volume='if(lt(t,{SO:.3f}),0.5+0.3*t/{SO:.3f},if(between(t,{vs:.2f},{ve:.2f}),0.1,0.65))':eval=frame,afade=t=out:st={END - 0.8:.2f}:d=0.8[mus];"
      f"[2:a]adelay={int(SO * 1000)}|{int(SO * 1000)},volume=1.4[boom];"
      f"[game][mus][boom]amix=inputs=3:normalize=0:duration=longest,atrim=0:{END:.3f},alimiter=limit=0.97[a]")
run(["-i", "w.mp4", "-i", CL + "/music/N2_dubstep_140bpm.mp3", "-i", CL + "/music/boom.wav", "-filter_complex", af,
     "-map", "[a]", "-c:a", "pcm_s16le", "mix.wav"])
RED, GOLD, GRN = "0xE62028", "0xFFCD00", "0x00A046"
st = lambda y: (f"drawbox=x=0:y={y}:w=1080:h=7:color={RED}:t=fill,drawbox=x=0:y={y+7}:w=1080:h=7:color={GOLD}:t=fill,"
                f"drawbox=x=0:y={y+14}:w=1080:h=7:color={GRN}:t=fill")
fc = ("[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=34:3,eq=brightness=-0.32:saturation=1.3[bg];"
      "[b]crop=864:1080:528:0,scale=1080:1350:flags=lanczos[fg];[bg][fg]overlay=0:285," + st(264) + "," + st(1635) + ","
      f"drawtext=fontfile={FONT}:text='MRHYPE420':x=(w-tw)/2:y=150:fontsize=72:fontcolor=0x39FF14:borderw=7:bordercolor=black,"
      f"drawtext=fontfile={FONT}:text='PLAY WITH ME\\: MRHYPE420.COM':x=(w-tw)/2:y=1730:fontsize=44:fontcolor=white:borderw=5:bordercolor=black[v]")
run(["-i", "cap.mp4", "-i", "mix.wav", "-filter_complex", fc, "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-preset", "medium",
     "-b:v", "9M", "-maxrate", "10M", "-bufsize", "16M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "v3d.mp4"])
print(cta.do("v3d.mp4", True, add_tag=False))
