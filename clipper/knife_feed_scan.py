#!/usr/bin/env python3
"""Find every THROWING KNIFE kill/down by MrHype4202325 in a whole stream (Colton Dec 24 2026: "don't I have more
thrown knife kills"). Kill feed (left side, 1280x720 y 300-560) at 3 fps: template-match the throwing-knife icon
(kit/knife_icon.png, the thin diagonal blade; melee shows a different icon and scores ~0.4) and keep it only when
yellow text (his name) is just left of it and red text (enemy) just right of it.
usage: knife_feed_scan.py VOD OUTDIR   -> OUTDIR/<vod>_knife.json + OUTDIR/sheets/<vod>_<t>.jpg (-4 s .. +2 s, check by eye:
       MP kill, or Warzone DOWN by the knife = keep; Warzone finish of an already-downed enemy = skip)."""
import json, os, subprocess, sys, tempfile
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
try:
    from scan_multikills import get_video
except ImportError: get_video = None
T = cv2.imread(os.path.join(HERE, "kit", "knife_icon.png"), cv2.IMREAD_GRAYSCALE)
W, H, FPS = 1280, 720, 3

def detect(f):
    reg = f[300:560, 0:420]; g = cv2.cvtColor(reg, cv2.COLOR_RGB2GRAY)
    r = cv2.matchTemplate(g, T, cv2.TM_CCOEFF_NORMED); best = None
    for y, x in zip(*np.where(r > 0.65)):
        L = reg[y + 2:y + 19, max(0, x - 80):max(1, x - 4)].astype(int)
        yel = ((L[..., 0] > 150) & (L[..., 1] > 140) & (L[..., 2] < 120)).sum()
        R = reg[y + 2:y + 19, x + 24:x + 110].astype(int)
        red = ((R[..., 0] > 100) & (R[..., 0] - R[..., 1] > 40)).sum()
        if yel > 25 and red > 10 and (best is None or r[y, x] > best[0]): best = (float(r[y, x]), int(y + 300))
    return best

def scan(path, offset):
    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                          stdout=subprocess.PIPE)
    hits, i, rows = [], 0, {}
    while True:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        fr = np.frombuffer(b, np.uint8).reshape(H, W, 3); t = offset + i / FPS
        d = detect(fr)
        if d:
            # a new feed line: no hit in the last 5 s (a feed line stays ~5 s and scrolls up)
            if not hits or t - hits[-1]["t_last"] > 5: hits.append({"t": round(t, 2), "t_last": t, "score": round(d[0], 2), "n": 1})
            else: hits[-1]["t_last"] = t; hits[-1]["n"] += 1; hits[-1]["score"] = max(hits[-1]["score"], round(d[0], 2))
        i += 1
    return [h for h in hits if h["n"] >= 2], i / FPS

if __name__ == "__main__":
    vod, outdir = sys.argv[1], sys.argv[2]; os.makedirs(os.path.join(outdir, "sheets"), exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        if "--file" in sys.argv: path, offset, src = sys.argv[sys.argv.index("--file") + 1], 0.0, "file"
        else: path, offset, src = get_video(vod, d)
        hits, dur = scan(path, offset)
        for h in hits:
            a = max(0, h["t"] - 4 - offset)
            out = os.path.join(outdir, "sheets", f"{vod}_{int(h['t'])}.jpg")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.2f}", "-i", path, "-t", "6", "-vf",
                            f"fps=2,scale=480:-1,drawtext=text='%{{pts\\:flt\\:{a + offset:.2f}}}':x=4:y=4:fontsize=18:fontcolor=yellow:box=1:boxcolor=black,tile=4x3",
                            "-frames:v", "1", out])
    json.dump({"vod": vod, "source": src, "scanned_seconds": round(dur, 1), "knife": hits}, open(os.path.join(outdir, f"{vod}_knife.json"), "w"), indent=1)
    print(vod, src, "knife feed lines:", len(hits))
