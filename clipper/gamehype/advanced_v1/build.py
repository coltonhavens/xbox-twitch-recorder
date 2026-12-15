# "Advanced edit" v1 (Colton Dec 15: reverse-engineered from 3 pro CoD shorts): speed ramp into optical-flow slow-mo with a
# push-in + roll on the scope, music build -> drop ON the shot with white flash, RGB split, shake and zoom punch, his real
# line after the kill as 3D tracked captions, vibrance grade + vignette, vertical 1:1 center with blurred fill.
# Source: VOD 2958802160 (19-kill Rebirth game), G = VOD 1893 + g. Sniper down on [LLH]DaTbOiLaNnDeN.
import subprocess, json, os, sys
sys.path.insert(0, "/home/claude/xbox-twitch-recorder/clipper/gamehype"); import cta
os.chdir("/home/claude/w19/adv")
CL = "/home/claude/xbox-twitch-recorder/clipper"; G = "/home/claude/w19/G.mp4"
FONT = CL + "/fonts/Inter-ExtraBold.otf"
def run(a): subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *a], check=True)
V = "-c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p -r 30".split()
GRADE = "eq=saturation=1.32:contrast=1.08:brightness=0.01,vignette=PI/5"
A0, S0, SHOT, B1, END = 498.0, 500.8, 501.9, 503.2, 506.0
SL = 0.35
# a) real time: scope in, first hit, re-scope
run(["-ss", f"{A0}", "-t", f"{S0 - A0}", "-i", G, "-vf", f"scale=1920:1080:flags=lanczos,{GRADE}", "-an", *V, "a.mp4"])
# b) optical-flow slow-mo with push-in toward the reticle + slight roll
n_b = int(round((SHOT - S0) / SL * 30))
run(["-ss", f"{S0}", "-t", f"{SHOT - S0}", "-i", G, "-vf",
     f"setpts=PTS/{SL},minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale=1920:1080:flags=lanczos,"
     f"zoompan=z='1+0.28*pow(on/{n_b},1.6)':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1920x1080:fps=30,"
     f"rotate=a='0.035*sin(2*PI*t/3.2)*t/3':fillcolor=black,{GRADE}", "-frames:v", str(n_b), "-an", *V, "b.mp4"])
# c) the shot: white flash, RGB split, decaying shake + zoom punch, real time
run(["-ss", f"{SHOT}", "-t", f"{B1 - SHOT}", "-i", G, "-vf",
     "scale=1920:1080:flags=lanczos,"
     "zoompan=z='if(lt(on,9),1.16-0.017*on,1.0)':x='iw/2-iw/zoom/2+22*sin(on*2.3)*exp(-on/5)':y='ih/2-ih/zoom/2+16*cos(on*1.9)*exp(-on/5)':d=1:s=1920x1080:fps=30,"
     "rgbashift=rh=-10:bh=10:enable='lt(t,0.3)',eq=brightness=0.55:enable='lt(t,0.07)',eq=brightness=0.25:enable='between(t,0.07,0.14)',"
     f"{GRADE}", "-an", *V, "c.mp4"])
# d) his line, real time
run(["-ss", f"{B1}", "-t", f"{END - B1}", "-i", G, "-vf", f"scale=1920:1080:flags=lanczos,{GRADE}", "-an", *V, "d.mp4"])
open("l.txt", "w").write("".join(f"file '{x}.mp4'\n" for x in "abcd"))
run(["-f", "concat", "-safe", "0", "-i", "l.txt", "-c", "copy", "land.mp4"])
dur = lambda f: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
DA, DB = dur("a.mp4"), dur("b.mp4")
TB = DA + DB                               # output time of the shot (actual piece lengths)
o = lambda g: TB + (g - SHOT)              # real-time part after the shot
words = [("LET'S", 503.22, 503.78), ("GO!", 503.78, 504.08), ("WHAT", 504.08, 504.46), ("A", 504.46, 504.68),
         ("F***ING", 504.68, 504.90), ("SHOT", 504.90, 505.28), ("THAT", 505.28, 505.48), ("WAS!", 505.48, 505.9)]
ch = [{"t0": TB + 0.02, "t1": TB + 1.05, "role": "me", "words": [[TB + 0.02, TB + 1.05, "DOWN!"]]}]
for i in range(0, len(words), 3):
    g = words[i:i + 3]; nxt = words[i + 3][1] if i + 3 < len(words) else g[-1][2] + 0.5
    ch.append({"t0": o(g[0][1]) - 0.05, "t1": o(nxt), "role": "me", "words": [[o(a), o(b), w] for w, a, b in g]})
json.dump(ch, open("ch.json", "w"))
subprocess.run(["python3", "/home/claude/w19/adv/depthcap_c.py", "land.mp4", "cap.mp4", "ch.json"], check=True)
D = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "cap.mp4"], capture_output=True, text=True).stdout)
# audio: game (slowed + muffled in the ramp), music build -> drop on the shot, impact boom, his line boosted, music ducked
vs, ve = o(503.12), o(505.95)
af = (f"[0:a]atrim={A0}:{A0 + DA:.3f},asetpts=PTS-STARTPTS,volume=0.8[ga];"
      f"[1:a]atrim={S0}:{SHOT},asetpts=PTS-STARTPTS,atempo=0.5,atempo=0.7,lowpass=f=900,volume=1.1,apad,atrim=0:{DB:.3f}[gb];"
      f"[2:a]atrim={SHOT}:{END},asetpts=PTS-STARTPTS,asplit[gc][gv];"
      f"[gc]volume='if(between(t,{vs - TB:.2f},{ve - TB:.2f}),0.35,1.15)':eval=frame[gc2];"
      f"[gv]highpass=f=180,lowpass=f=5000,acompressor=threshold=0.03:ratio=6:attack=5:release=120:makeup=5,"
      f"volume='if(between(t,{vs - TB:.2f},{ve - TB:.2f}),2.4,0)':eval=frame[gv2];"
      f"[ga][gb][gc2]concat=n=3:v=0:a=1[g0];[g0][gv2]amix=inputs=2:normalize=0[game];"
      f"[3:a]atrim={13.73 - TB:.3f}:{13.73 - TB + D:.3f},asetpts=PTS-STARTPTS,"
      f"volume='if(lt(t,{TB:.3f}),0.55+0.25*t/{TB:.3f},if(between(t,{vs:.2f},{ve:.2f}),0.10,0.62))':eval=frame[mus];"
      f"[4:a]adelay={int(TB * 1000)}|{int(TB * 1000)},volume=1.3[boom];"
      f"[game][mus][boom]amix=inputs=3:normalize=0:duration=longest,alimiter=limit=0.97[a]")
run(["-i", G, "-i", G, "-i", G, "-i", CL + "/music/N2_dubstep_140bpm.mp3", "-i", CL + "/music/boom.wav",
     "-filter_complex", af, "-map", "[a]", "-t", f"{D:.3f}", "-c:a", "pcm_s16le", "mix.wav"])
# vertical: blurred fill + 1:1 center (the scope) + headline
run(["-i", "cap.mp4", "-i", "mix.wav", "-filter_complex",
     "[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.25[bg];"
     "[b]crop=1080:1080:420:0[fg];[bg][fg]overlay=0:420,"
     f"drawtext=fontfile={FONT}:text='WHAT A SHOT':x=(w-tw)/2:y=250:fontsize=96:fontcolor=white:borderw=8:bordercolor=black,"
     f"drawtext=fontfile={FONT}:text='REBIRTH ISLAND':x=(w-tw)/2:y=360:fontsize=44:fontcolor=0xFFCD00:borderw=5:bordercolor=black[v]",
     "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-b:v", "8M", "-maxrate", "9M", "-bufsize", "16M",
     "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "adv_vertical.mp4"])
print(cta.do("adv_vertical.mp4", True, add_tag=True))
