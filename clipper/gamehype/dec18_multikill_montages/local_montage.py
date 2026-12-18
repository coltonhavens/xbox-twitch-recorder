# Dec 18 2026: run make_montage.py's no-music montage on stream windows already on disk (Twitch-deleted VODs come
# from fetch-windows.yml artifacts). usage: python3 local_montage.py PLAN.json OUTDIR SOURCES.json KEEPDIR
# SOURCES.json = [{"vod","w0","src"}]: src file starts at VOD second w0. KEEPDIR keeps raw.mp4 + spec.json for the 16:9 cut.
import json, os, sys, subprocess, tempfile, shutil
CL = "/home/claude/xbox-twitch-recorder/clipper"; sys.path.insert(0, CL)
import make_montage as mm
plan, outdir, srcs, keep = sys.argv[1:5]; S = json.load(open(srcs)); os.makedirs(keep, exist_ok=True)
def run(*a):
    a = list(a)
    if len(a) > 2 and a[1].endswith("twitch_fetch.py") and a[2] == "window":
        vod, s, e, out = a[3], float(a[4]), float(a[5]), a[6]
        src = [x for x in S if x["vod"] == vod and x["w0"] <= s + 0.05 and s < x["w0"] + 60]
        if not src: raise SystemExit(f"no local window for {vod} {s}")
        x = src[0]; ss = s - x["w0"]
        if ss < 0: raise SystemExit(f"window {vod} {s} starts before local file {x['w0']}")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-i", x["src"], "-t", f"{e - s:.3f}",
                        "-vf", "scale=1280:720,fps=30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                        "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2", out], check=True)
        return
    if len(a) > 1 and a[1].endswith("render_clip.py"):
        shutil.copy(json.load(open(a[2]))["src"], os.path.join(keep, "raw.mp4")); shutil.copy(a[2], os.path.join(keep, "spec.json"))
    subprocess.run(a, check=True)
mm.run = run
mm.main(plan, outdir)
