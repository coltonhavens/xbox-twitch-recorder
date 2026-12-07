#!/usr/bin/env python3
"""Sniper Streak video (Colton, Dec 5): ONE unbroken window of the stream, from just before the first streak kill
to the end (death or VICTORY). Nothing is cut out, so it is proof he never died. Every kill and every line of his
plays in real time; the stretches in between are fast-forwarded so each gap takes about GAP_OUT seconds, with a
FAST FORWARD callout. A big counter (1 IN A ROW, 2 IN A ROW...) lands on each counted down.

plan = {"type": "streak", "vod", "a", "b",                       # VOD seconds, the whole unbroken window
        "downs": [{"t": VOD s, "label": "1 IN A ROW"}, ...],     # label "" = real down that doesn't count (other gun)
        "keep": [[a, b], ...],                                   # extra real-time spans (his lines, the end screen)
        "words": [[w, VOD s, VOD e], ...],                       # his own words to caption (real time spans only)
        "vo": {"file", "at", "words": [[w, s, e]]},              # optional voice-over in his cloned voice (output s)
        "end_label": "NO DEATHS. PB: 7", "title", "name", "caption"}
usage: make_streak.py PLAN.json OUTDIR"""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
PRE, POST, GAP_OUT, MAXSP = 1.8, 1.5, 2.0, 24.0

def run(*a): subprocess.run(list(a), check=True)

def atempo(sp):
    parts = []
    while sp > 2.0: parts.append("atempo=2.0"); sp /= 2.0
    parts.append(f"atempo={sp:.4f}"); return ",".join(parts)

def main(plan_path, outdir):
    plan = json.load(open(plan_path)); os.makedirs(outdir, exist_ok=True)
    A, B = float(plan["a"]), float(plan["b"])
    keep = [[max(A, d["t"] - PRE), min(B, d["t"] + POST)] for d in plan["downs"]] + [list(map(float, k)) for k in plan.get("keep", [])]
    keep.sort(); merged = []
    for s, e in keep:
        if merged and s <= merged[-1][1] + 2.0: merged[-1][1] = max(merged[-1][1], e)   # gaps under 2 s stay real time
        else: merged.append([s, e])
    merged[0][0] = A; merged[-1][1] = max(merged[-1][1], B) if merged[-1][1] >= B - 2.0 else merged[-1][1]
    spans, t = [], A
    for s, e in merged:
        if s > t: spans.append((t, s, min(MAXSP, max(2.0, (s - t) / GAP_OUT))))
        spans.append((s, e, 1.0)); t = e
    if t < B: spans.append((t, B, min(MAXSP, max(2.0, (B - t) / GAP_OUT))))

    def out_time(src):                               # source VOD second -> output second
        o = 0.0
        for s, e, sp in spans:
            if src >= e: o += (e - s) / sp
            else: return o + max(0.0, src - s) / sp
        return o

    with tempfile.TemporaryDirectory() as d:
        win = os.path.join(d, "win.mp4")
        if plan.get("src_file"):   # local clip already fetched; a/b/downs are seconds inside that file
            run("ffmpeg", "-v", "error", "-y", "-ss", str(A), "-i", plan["src_file"], "-t", str(B - A), "-c:v", "libx264",
                "-preset", "veryfast", "-crf", "16", "-c:a", "aac", "-b:a", "192k", win)
        else:
            run("python3", os.path.join(HERE, "twitch_fetch.py"), "window", str(plan["vod"]), str(A), str(B), win)
        parts = []
        for i, (s, e, sp) in enumerate(spans):
            f = os.path.join(d, f"s{i}.mp4")
            vf = "scale=1280:720,fps=30,setsar=1" + (f",setpts=PTS/{sp:.4f}" if sp != 1 else "")
            af = "aresample=48000" + (f",{atempo(sp)},volume=0.3" if sp != 1 else "")
            run("ffmpeg", "-v", "error", "-y", "-ss", f"{s - A:.3f}", "-t", f"{e - s:.3f}", "-i", win, "-vf", vf, "-af", af,
                "-ac", "2", "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "aac", "-b:a", "192k", f)
            parts.append(f)
        lst = os.path.join(d, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
        raw = os.path.join(d, "raw.mp4")
        run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", raw)
        L = out_time(B)
        words, moods = [], []
        for dn in plan["downs"]:
            ot = round(out_time(dn["t"]), 2)
            if dn.get("label"):
                words.append({"w": dn["label"], "s": ot, "e": round(ot + 1.0, 2), "spk": "callout"})
            moods.append([ot, round(ot + 1.5, 2), "shocked"])
        for s, e, sp in spans:
            if sp != 1:
                o = round(out_time(s), 2)
                words.append({"w": f"FAST FORWARD {sp:.0f}x", "s": o, "e": round(o + min(1.2, (e - s) / sp), 2), "spk": "callout"})
        for w, ws, we in plan.get("words", []):
            if A <= ws < B: words.append({"w": w, "s": round(out_time(ws), 2), "e": round(out_time(we), 2), "spk": "me"})
        if plan.get("end_label"):
            words.append({"w": plan["end_label"], "s": round(L - 1.6, 2), "e": round(L, 2), "spk": "callout"})
        vo = plan.get("vo")
        if vo:
            at = float(vo.get("at", 0.2)); dur = max(e for _, _, e in vo["words"]) + 0.3
            vof = vo["file"] if os.path.isabs(vo["file"]) else os.path.join(HERE, vo["file"])
            mixed = os.path.join(d, "raw_vo.mp4"); duck = f"if(between(t,{at:.2f},{at + dur:.2f}),0.35,1)"
            run("ffmpeg", "-v", "error", "-y", "-i", raw, "-i", vof, "-filter_complex",
                f"[0:a]volume='{duck}':eval=frame[g];[1:a]aresample=48000,adelay={int(at*1000)}|{int(at*1000)},volume=1.5[v];"
                "[g][v]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", mixed)
            raw = mixed
            words += [{"w": w, "s": round(at + ws, 2), "e": round(at + we, 2), "spk": "me"} for w, ws, we in vo["words"]]
            moods.append([round(at, 2), round(at + dur, 2), "calm"])
        words.sort(key=lambda w: w["s"])
        spec = {"src": raw, "start": 0, "end": round(L, 2), "title": plan["title"], "words": words,
                "moods": sorted(moods) + [[0, L, "calm"]], "out": os.path.join(d, "full.mp4")}
        json.dump(spec, open(os.path.join(d, "spec.json"), "w"))
        run("python3", os.path.join(HERE, "render_clip.py"), os.path.join(d, "spec.json"))
        out = os.path.join(outdir, plan["name"] + ".mp4")
        run("ffmpeg", "-v", "error", "-y", "-i", spec["out"], "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-maxrate", "8M", "-bufsize", "16M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out)
    cap = plan.get("caption") or (" ".join(plan["title"].split()) + " #callofduty #warzone #mrhype420 #gaming")
    open(os.path.join(outdir, plan["name"] + ".txt"), "w").write(cap + "\n")
    print("streak", out, f"source {B - A:.0f}s -> {L:.1f}s", [(round(s, 1), round(e, 1), round(sp, 1)) for s, e, sp in spans])

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
