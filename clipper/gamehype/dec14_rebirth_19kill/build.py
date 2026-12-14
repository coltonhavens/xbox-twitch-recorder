# MrHype420 full game: 19-kill Rebirth Island Resurgence game, VOD 2958802160 (Dec 14 2026), G = VOD 1893-2545.
# Pieces cut from ONE extract (G.mp4). Long no-kill stretches play 5x with a FAST FORWARD label; everything else real time.
import json, subprocess, os, sys
sys.path.insert(0, "/home/claude/xbox-twitch-recorder/clipper/gamehype"); import cta
os.chdir("/home/claude/w19")
FONT = "/home/claude/xbox-twitch-recorder/clipper/fonts/Inter-ExtraBold.otf"
ENC = "-c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2".split()
def run(a): subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *a], check=True)
END = 643.0; FF = 5
segs = [(a, min(b, END), k) for a, b, k in json.load(open("segs.json")) if a < END]
TAG = ("drawbox=x=1000:y=690:w=270:h=24:color=black@0.55:t=fill,"
       f"drawtext=fontfile={FONT}:text='PLAY WITH ME\\: MRHYPE420.COM':x=1135-tw/2:y=694:fontsize=15:fontcolor=white")
os.makedirs("p", exist_ok=True); parts = []
# 1) hook: the 4TH PLACE stats screen (19 kills) held while he says it
run(["-ss", "636", "-i", "G.mp4", "-frames:v", "1", "p/stats.png"])
hook = (f"[0:v]scale=1280:720,zoompan=z='1+0.0006*on':d=1:s=1280x720:fps=30,"
        f"drawtext=fontfile={FONT}:text='MY 19 KILL REBIRTH GAME':x=(w-tw)/2:y=70:fontsize=58:fontcolor=white:borderw=6:bordercolor=black,"
        f"drawtext=fontfile={FONT}:text='THE FULL GAME':x=(w-tw)/2:y=140:fontsize=40:fontcolor=0x39FF14:borderw=5:bordercolor=black[v];"
        f"[1:a]volume=1.6[a]")
run(["-loop", "1", "-t", "8.7", "-i", "p/stats.png", "-ss", "634.0", "-t", "8.7", "-i", "G.mp4", "-filter_complex", hook,
     "-map", "[v]", "-map", "[a]", "-t", "8.7", *ENC, "p/00_hook.mp4"]); parts.append("p/00_hook.mp4")
# 2) the game, in order
for i, (a, b, k) in enumerate(segs, 1):
    out = f"p/{i:02d}_{k}.mp4"
    if k == "ff":
        fc = (f"[0:v]setpts=(PTS-STARTPTS)/{FF},fps=30,{TAG},"
              f"drawbox=x=(iw-300)/2:y=24:w=300:h=50:color=black@0.6:t=fill,"
              f"drawtext=fontfile={FONT}:text='FAST FORWARD  >>':x=(w-tw)/2:y=36:fontsize=28:fontcolor=0xFFCD00[v];"
              f"[0:a]atempo=2,atempo=2.5,volume=0.3[a]")
    else:
        fc = f"[0:v]setpts=PTS-STARTPTS,{TAG}[v];[0:a]asetpts=PTS-STARTPTS[a]"
    run(["-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", "G.mp4", "-filter_complex", fc, "-map", "[v]", "-map", "[a]", *ENC, out])
    parts.append(out); print(out, k, round(b - a, 1), flush=True)
# 3) mrhype420.com end card (same card as every gaming edit)
run(["-sseof", "-0.1", "-i", parts[-1], "-frames:v", "1", "p/last.png"]); cta.card_png("p/last.png", 1280, 720, "p/card.png")
run(["-loop", "1", "-t", "2.5", "-i", "p/card.png", "-ss", "13.73", "-t", "2.5", "-i", cta.MUS, "-filter_complex",
     "[0:v]fps=30,zoompan=z='1+0.0005*on':d=1:s=1280x720:fps=30,fade=t=in:st=0:d=0.12:color=white,fade=t=out:st=2.2:d=0.3[v];"
     "[1:a]atrim=0:0.45,afade=t=out:st=0.3:d=0.15,apad,atrim=0:2.5,volume=0.8[a]",
     "-map", "[v]", "-map", "[a]", "-t", "2.5", *ENC, "p/zz_card.mp4"]); parts.append("p/zz_card.mp4")
open("p/list.txt", "w").write("".join(f"file '{os.path.basename(x)}'\n" for x in parts))
run(["-f", "concat", "-safe", "0", "-i", "p/list.txt", "-c", "copy", "joined.mp4"])
print("joined.mp4 done")
