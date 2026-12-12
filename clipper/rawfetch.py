#!/usr/bin/env python3
"""Download raw 720p HLS pieces for VOD [a,b] and join them byte-for-byte (clean, no re-encode). usage: rawfetch.py VOD A B OUT.ts"""
import sys, urllib.request, concurrent.futures as cf
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import twitch_fetch as tf
vod, a, b, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
base, frags, _ = tf.playlist(vod, "720p")
sel = [f for f in frags if f["start"] + f["dur"] > a and f["start"] < b]
def get(f):
    for _ in range(3):
        try: return urllib.request.urlopen(f"{base}/{f['name']}", timeout=40).read()
        except Exception: pass
    return b""
with cf.ThreadPoolExecutor(12) as ex: data = list(ex.map(get, sel))
with open(out, "wb") as fh:
    for d in data: fh.write(d)
print(out, "start", sel[0]["start"], "pieces", len(sel), "missing", sum(1 for d in data if not d))
