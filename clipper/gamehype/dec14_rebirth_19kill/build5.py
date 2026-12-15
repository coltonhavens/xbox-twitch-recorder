# v5 (Colton Dec 15): v4 + the airstrike call-in (tablet -> BOMBING RUN banner), kill-feed magnifier on the airstrike
# downs/kills, AIRSTRIKE callouts, and a dubstep bed under the whole video (ducked under his lines, drop on the snowball).
import os
src = open("/home/claude/w19/build3.py").read().split("parts = []\nfor n in")[0]
src = src.replace('mags = [d for d in DOUBLES if kind == "rt"', 'mags = [d for d in DOUBLES + MAGX if kind == "rt"')
MAGX = [171.25, 219.8, 223.1]            # feed lines: bombing-run downs (Moxle8569, Big CERTIFIED) + the two bombing-run kills
exec(src)
_chunks = chunks_for
AIR = [(155.3, 156.5, "AIRSTRIKE!"), (219.55, 220.6, "AIRSTRIKE KILL!"), (222.8, 223.9, "AIRSTRIKE KILL!")]
def chunks_for(a, b):
    ch = _chunks(a, b)
    for c in ch:                                        # the 169.5 down came from his bombing run
        if len(c["words"]) == 1 and abs(c["words"][0][0] + a - (169.5 - SHOT)) < 0.05: c["words"][0][2] = "AIRSTRIKE!"
    for t0, t1, w in AIR:
        if a <= t0 and t1 <= b and not any(c["t0"] < t1 - a and c["t1"] > t0 - a for c in ch):
            ch.append({"t0": t0 - a, "t1": t1 - a, "role": "me", "words": [[t0 - a, t1 - a, w]]})
    return sorted(ch, key=lambda c: c["t0"])
for n in ("g14_rt", "g16_rt", "g20_rt"):               # re-render the pieces that change
    for ext in (".mp4",):
        if os.path.exists(f"q3/{n}{ext}") and not os.path.exists(f"q3/{n}.v5"):
            os.remove(f"q3/{n}{ext}"); open(f"q3/{n}.v5", "w").write("redo")

plan = [("hook", "q3/h2t.mp4", 596.6, 603.0, "rt"), ("hook", "q/h3.mp4", 500.0, 505.9, "rt"), ("hook", "q/h4.mp4", 209.0, 212.6, "rt")]
plan.append(("p", piece("drop", 8.0, 18.0, "rt"), 8.0, 18.0, "rt"))
for i, (a, b, k) in enumerate(segs, 1):
    if k == "ff" or b - a <= 0.2: continue
    if i == 14: plan.append(("p", piece("air", 150.8, 156.6, "rt"), 150.8, 156.6, "rt"))   # calling in the airstrike
    plan.append(("p", piece(f"g{i:02d}_{k}", a, b, k), a, b, k))
open("q3/list5.txt", "w").write("".join(f"file '{os.path.abspath(p[1])}'\n" for p in plan) + f"file '{os.path.abspath('q/zz_card.mp4')}'\n")
run(["-f", "concat", "-safe", "0", "-i", "q3/list5.txt", "-c", "copy", "v5_nomusic.mp4"])

# music: N2 dubstep (140 bpm, drop at 13.73 s) looped from 0 so the drop lands on the snowball throw in the hook;
# ~0.30 under gameplay, ~0.04 under his lines, faded out before the end card (the card has its own sting)
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
t = 0.0; duck = []
for _, f, a, b, k in plan:
    d = dur(f); sp = 0.5 if k == "slow" else 1.0
    for x, y in VOICE:
        if y > a and x < b: duck.append((t + (max(x, a) - a) / sp, t + (min(y, b) - a) / sp))
    t += d
END = t
dx = "+".join(f"between(t,{x - 0.1:.2f},{y + 0.15:.2f})" for x, y in duck) or "0"
mus = (f"[1:a]atrim=0:{END:.2f},asetpts=PTS-STARTPTS,volume='if(gt({dx},0),0.04,0.30)':eval=frame,"
       f"afade=t=in:st=0:d=0.8,afade=t=out:st={END - 1.2:.2f}:d=1.2[m];"
       f"[0:a][m]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.97[a]")
run(["-i", "v5_nomusic.mp4", "-stream_loop", "3", "-i", CL + "/music/N2_dubstep_140bpm.mp3", "-filter_complex", mus,
     "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "full_v5_1080p.mp4"])
print("DONE full_v5_1080p.mp4", round(END, 1))
