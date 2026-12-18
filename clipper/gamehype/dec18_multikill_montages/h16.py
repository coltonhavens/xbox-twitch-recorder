# 16:9 YouTube cut of a no-music montage: KEEP/raw.mp4 + KEEP/spec.json (kept by local_montage.py) -> OUT.mp4
# 3D callouts on every down (depthcap), title on the first 2.6 s, kill-feed magnifier on every DOUBLE/TRIPLE/QUAD, MrHype420 tag.
import json, sys, subprocess, os
CL = "/home/claude/xbox-twitch-recorder/clipper"; FONT = CL + "/fonts/Inter-ExtraBold.otf"
keep, out = sys.argv[1:3]; S = json.load(open(f"{keep}/spec.json")); raw = f"{keep}/raw.mp4"
def run(a): subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *a], check=True)
run(["-i", raw, "-vf", "scale=1920:1080:flags=lanczos,fps=30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-c:a", "copy", f"{keep}/g1080.mp4"])
ch = []
for w in S["words"]:
    ch.append({"t0": w["s"], "t1": w["e"] + (0.5 if w["spk"] == "callout" else 0.25), "role": "me", "words": [[w["s"], w["e"], w["w"].upper()]]})
ch.sort(key=lambda c: c["t0"])
for i in range(len(ch) - 1): ch[i]["t1"] = min(ch[i]["t1"], ch[i + 1]["t0"] - 0.02)
json.dump(ch, open(f"{keep}/chunks.json", "w"))
subprocess.run(["python3", CL + "/depthcap.py", f"{keep}/g1080.mp4", f"{keep}/cap.mp4", f"{keep}/chunks.json"], check=True, stdout=subprocess.DEVNULL)
mags = [(w["s"] + 0.15, w["s"] + 2.3) for w in S["words"] if w["spk"] == "callout" and w["w"] in ("DOUBLE!", "TRIPLE!", "QUAD!")]
t1, t2 = S["title"].split("\n")
fc = "[0:v]split[b][s];[s]crop=600:150:0:585,eq=contrast=1.4:saturation=1.4,unsharp=5:5:1.0,scale=1020:255,pad=1032:267:6:6:color=0x29B6D8[m];[b][m]overlay=24:H-h-24:enable='" + "+".join(f"between(t,{a:.2f},{b:.2f})" for a, b in mags) + "'"
fc += (f",drawtext=fontfile={FONT}:text='{t1}':x=(w-tw)/2:y=70:fontsize=92:fontcolor=white:borderw=9:bordercolor=black:enable='lt(t,2.6)'"
       f",drawtext=fontfile={FONT}:text='{t2}':x=(w-tw)/2:y=175:fontsize=120:fontcolor=0xFFCD00:borderw=10:bordercolor=black:enable='lt(t,2.6)'"
       f",drawtext=fontfile={FONT}:text='MrHype420':x=w-tw-36:y=h-th-30:fontsize=54:fontcolor=0x39FF14:borderw=6:bordercolor=black[v]")
run(["-i", f"{keep}/cap.mp4", "-i", raw, "-filter_complex", fc, "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-preset", "medium",
     "-b:v", "8M", "-maxrate", "9M", "-bufsize", "16M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", out])
print("done", out)
