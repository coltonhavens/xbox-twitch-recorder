#!/usr/bin/env python3
"""Fetch a whole VOD's audio (audio_only rendition, falls back to 160p) -> 16k mono wav. usage: audiofetch.py VOD OUT.wav"""
import sys, urllib.request, subprocess, concurrent.futures as cf
sys.path.insert(0, "/home/claude/xbox-twitch-recorder/clipper")
import twitch_fetch as tf
vod, out = sys.argv[1], sys.argv[2]
for fmt in ("Audio_Only", "720p"):
    try: base, frags, _ = tf.playlist(vod, fmt); break
    except SystemExit: continue
print("format", fmt, "pieces", len(frags), "dur", round(sum(f["dur"] for f in frags)))
def get(f):
    for n in (f["name"], f["name"].replace(".ts","-muted.ts"), f["name"].replace(".ts","-unmuted.ts")):
        for _ in range(3):
            try:
                d = urllib.request.urlopen(f"{base}/{n}", timeout=40).read()
                if len(d) > 1000: return d
            except Exception: pass
    return b""
with cf.ThreadPoolExecutor(16) as ex: data = list(ex.map(get, frags))
open(out + ".ts", "wb").write(b"".join(data))
print("missing", sum(1 for d in data if not d))
subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-fflags","+genpts","-i",out+".ts","-vn","-ac","1","-ar","16000",out],check=True)
