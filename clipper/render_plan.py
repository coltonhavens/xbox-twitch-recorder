#!/usr/bin/env python3
"""Render one clip from a plan file (the daily Claude run writes these; GitHub Actions renders them).

plan JSON:
{ "vod": "2929897580", "start": 4521.2, "end": 4590.7,        # VOD seconds, one continuous moment
  "title": "Trying my absolute hardest\\nagainst BOTS",
  "meaning": "one sentence: what this clip is about",
  "type": "gameplay" | "talk",        # gameplay = always real time; talk = no-talk gaps fast-forwarded
  "words": [{"w","s","e","spk"}],     # VOD seconds (small.en word timings); spk: me (default) | team | enemy
  "fix": {"wrong": "right"},
  "moods": [[from, to, "calm|rage|shocked|sad|laugh"]],     # VOD seconds
  "name": "2026-11-16_tryhard_vs_bots",
  # optional (Dec 15, Colton: "put in the full context"):
  "pieces": [[a,b],[c,d]],            # VOD seconds, joined in order (setup, then payoff); replaces start/end
  "zooms": [{"t0","t1","box":"feed"|"banner"}],   # VOD seconds: blow up the kill feed / top-right banner (the 720 crop hides both)
  "bleep": [[s,e]],                   # VOD seconds: tone over a swear
  "boost": [[s,e]] or [[s,e,gain]],  # VOD seconds: his line louder (Dec 16; default x2.2 = ~7 dB, limiter after it)
  "covers": [{"t0","t1","from"}] }    # VOD seconds: show the picture from "from" over t0-t1 (black loading screens), sound untouched
  # slow-mo (Dec 28): a piece can carry a 3rd value = speed, e.g. [a, b, 0.35] plays a..b at 0.35x (pitch drops with it).
  # Words/zooms/memes map to the FIRST piece holding that VOD time, so a slow-mo replay of an earlier piece gets no captions of its own.
usage: render_plan.py PLAN.json OUTDIR   -> OUTDIR/<name>.mp4 (TikTok-ready, ~3 Mbps)"""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
plan = json.load(open(sys.argv[1])); outdir = sys.argv[2]
os.makedirs(outdir, exist_ok=True)
if plan.get("type") == "streak":                       # sniper streak: one unbroken window, gaps fast-forwarded
    subprocess.run(["python3", os.path.join(HERE, "make_streak.py"), sys.argv[1], outdir], check=True)
    raise SystemExit(0)
if plan.get("type") == "montage":                      # beat-synced kill montage: its own renderer
    subprocess.run(["python3", os.path.join(HERE, "make_montage.py"), sys.argv[1], outdir], check=True)
    raise SystemExit(0)
PIECES = [[float(p[0]), float(p[1]), float(p[2]) if len(p) > 2 else 1.0] for p in plan.get("pieces") or [[plan["start"], plan["end"]]]]
TOTAL = sum((b - a) / sp for a, b, sp in PIECES)
def rel(t):
    """VOD seconds -> seconds in the joined clip (None if that moment is not in any piece)"""
    off = 0.0
    for a, b, sp in PIECES:
        if a <= t <= b: return round(off + (t - a) / sp, 2)
        off += (b - a) / sp
if not [w for w in plan["words"] if rel(w["s"]) is not None]:
    raise SystemExit(f"{plan['name']}: no captions. Every clip needs on-screen captions (his words, or callouts like DOWN!/DOUBLE KILL!)")
with tempfile.TemporaryDirectory() as d:
    win = os.path.join(d, "window.mp4"); parts = []
    for i, (a, b, sp) in enumerate(PIECES):
        f = os.path.join(d, f"p{i}.mp4"); parts.append(f)
        subprocess.run(["python3", os.path.join(HERE, "twitch_fetch.py"), "window", str(plan["vod"]), str(a), str(b), f], check=True)
    bl = "+".join(f"between(t,{rel(x):.2f},{rel(y):.2f})" for x, y in plan.get("bleep", []))
    bo = "".join(f"if(between(t,{rel(x[0]):.2f},{rel(x[1]):.2f}),{x[2] if len(x) > 2 else 2.2}," for x in plan.get("boost", []))
    bo = bo + "1" + ")" * len(plan.get("boost", [])) if bo else ""
    cov = []
    for i, c in enumerate(plan.get("covers", [])):
        f = os.path.join(d, f"cov{i}.mp4"); cov.append(f)
        subprocess.run(["python3", os.path.join(HERE, "twitch_fetch.py"), "window", str(plan["vod"]), str(c["from"]), str(c["from"] + c["t1"] - c["t0"]), f], check=True)
    if len(parts) == 1 and PIECES[0][2] == 1.0 and not bl and not bo and not cov:
        os.replace(parts[0], win)
    else:
        n = len(parts)
        fc = "".join(f"[{i}:v]fps=30,scale=1280:720,setsar=1,trim=0:{b - a:.3f},setpts=(PTS-STARTPTS)/{sp},fps=30[v{i}];"
                     f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{b - a:.3f},asetpts=PTS-STARTPTS"
                     + (f",asetrate={int(48000 * sp)},aresample=48000,atrim=0:{(b - a) / sp:.3f}" if sp != 1.0 else "") + f"[a{i}];"
                     for i, (a, b, sp) in enumerate(PIECES))
        fc += "".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]"
        if cov:
            fc = fc.replace("a=1[v][a]", "a=1[vb0][a]")
            for i, c in enumerate(plan["covers"]):
                o = rel(c["t0"]); last = "v" if i == len(cov) - 1 else f"vb{i + 1}"
                fc = (f"[{n + i}:v]fps=30,scale=1280:720,setsar=1,trim=0:{c['t1'] - c['t0']:.3f},setpts=PTS-STARTPTS+{o}/TB[c{i}];" + fc
                      + f";[vb{i}][c{i}]overlay=0:0:eof_action=pass:enable='between(t,{o},{o + c['t1'] - c['t0']:.3f})'[{last}]")
        if bo:
            fc = fc.replace("a=1[v][a]", "a=1[v][a0]").replace("a=1[vb0][a]", "a=1[vb0][a0]") + f";[a0]volume='{bo}':eval=frame,alimiter=limit=0.95:level=0[a]"
        if bl:
            fc += (f";[a]volume='if(gt({bl},0),0,1)':eval=frame[q];sine=f=1000:r=48000:d={TOTAL:.3f},volume='if(gt({bl},0),0.35,0)':eval=frame,"
                   "aformat=channel_layouts=stereo[s];[q][s]amix=inputs=2:normalize=0:duration=first[a2]")
        subprocess.run(["ffmpeg", "-v", "error", "-y", *[x for f in parts + cov for x in ("-i", f)], "-filter_complex", fc, "-map", "[v]",
                        "-map", "[a2]" if bl else "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-c:a", "aac", "-b:a", "192k", win], check=True)
    moods = []; off = 0.0
    for a, b, sp in PIECES:
        moods += [[off + (max(lo, a) - a) / sp, off + (min(hi, b) - a) / sp, m] for lo, hi, m in plan["moods"] if hi > a and lo < b]; off += (b - a) / sp
    cont = {
        "vod": win, "a": 0.0, "b": TOTAL, "title": plan["title"], "fix": plan.get("fix", {}), "setup": plan.get("setup"), "setup_until": plan.get("setup_until"),
        "realtime": plan.get("type", "gameplay") == "gameplay",
        "words": [{"w": w["w"], "s": rel(w["s"]), "e": round(rel(w["s"]) + w["e"] - w["s"], 2), "spk": w.get("spk", "me")} for w in plan["words"] if rel(w["s"]) is not None],
        "moods": moods,
        "memes": [{"t": rel(m["t"]), "kind": m["kind"]} for m in plan.get("memes", []) if rel(m["t"]) is not None],
        "zooms": [{"t0": rel(z["t0"]), "t1": round(rel(z["t0"]) + z["t1"] - z["t0"], 2), "box": z["box"]} for z in plan.get("zooms", [])],
        "out": os.path.join(d, "full.mp4"), "tmp": os.path.join(d, "c"),
    }
    json.dump(cont, open(os.path.join(d, "cont.json"), "w"))
    subprocess.run(["python3", os.path.join(HERE, "make_continuous.py"), os.path.join(d, "cont.json")], check=True)
    final = os.path.join(outdir, plan["name"] + ".mp4")
    fdur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", cont["out"]],
                                capture_output=True, text=True).stdout.strip() or 60)
    mr = min(8.0, max(2.0, 82 * 8 / fdur - 0.3))          # Dec 31: long whole-run clips (2+ min) went over 90 MB at a fixed 8M cap
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", cont["out"], "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                    "-maxrate", f"{mr:.2f}M", "-bufsize", f"{2 * mr:.2f}M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", final], check=True)
caption = plan.get("caption") or (" ".join(plan["title"].split()) + " #callofduty #warzone #mrhype420 #codclips #gaming")
open(os.path.join(outdir, plan["name"] + ".txt"), "w").write(caption + "\n")   # TikTok caption, read by the poster
print("rendered", final, os.path.getsize(final))
assert os.path.getsize(final) < 90e6, "over 90 MB"
