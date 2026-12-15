# v4 (Colton Dec 15): hook without the rooftop kill, show the drop, hard cuts instead of fast-forwards.
src = open("/home/claude/w19/build3.py").read().split("parts = []\nfor n in")[0]
exec(src)
FONTT = FONT
# hook: title goes on the new first piece (the late-game triple)
if not os.path.exists("q3/h2t.mp4"):
    run(["-i", "q/h2.mp4", "-vf",
         f"drawtext=fontfile={FONTT}:text='MY 19 KILL REBIRTH GAME':x=(w-tw)/2:y=60:fontsize=84:fontcolor=white:borderw=8:bordercolor=black:enable='lt(t,3.2)',"
         f"drawtext=fontfile={FONTT}:text='THE FULL GAME':x=(w-tw)/2:y=160:fontsize=56:fontcolor=0x39FF14:borderw=6:bordercolor=black:enable='lt(t,3.2)'",
         "-c:a", "copy", *[x for x in ENC if x not in ("-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2")], "q3/h2t.mp4"])
parts = ["q3/h2t.mp4", "q/h3.mp4", "q/h4.mp4"]
parts.append(piece("drop", 8.0, 18.0, "rt"))          # the drop, real time, so you know the game started
for i, (a, b, k) in enumerate(segs, 1):
    if k != "ff" and b - a > 0.2: parts.append(piece(f"g{i:02d}_{k}", a, b, k))   # dead time is cut, not sped up
parts.append("q/zz_card.mp4")
open("q3/list4.txt", "w").write("".join(f"file '{os.path.abspath(x)}'\n" for x in parts))
run(["-f", "concat", "-safe", "0", "-i", "q3/list4.txt", "-c", "copy", "-movflags", "+faststart", "full_v4_1080p.mp4"])
print("DONE full_v4_1080p.mp4")
