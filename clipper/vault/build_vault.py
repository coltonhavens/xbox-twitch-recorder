# Collect every other-player line into the Soundbite Vault: one mp3 per line + vault.csv
import json, glob, re, csv, subprocess, os, difflib
OUT = "/tmp/vault/MrHype420 Soundbite Vault"; os.makedirs(OUT + "/clips", exist_ok=True)
ISME = lambda s: ("hype" in s.lower() and "42" in s) or difflib.SequenceMatcher(None, s.lower(), "mrhype4202325").ratio() > 0.6
JUNK = {"IWinjiigperheans", "zoury i", "Aivityped202345"}
FIX = {"[PHILAJIF_I_DUSSE_SO": "[PHILA]IF_I_DUSSE_SO", "[PHILAYigg3": "[PHILA]Jigg3", "[LocoJEl Loco Bandito": "[Loco]El Loco Bandito",
       "[KANGHOSTFACE": "[KAN]GHOSTFACE", "[IdiotPanda": "IdiotPanda", "sMOkeyBear787": "sMOkeyBear737", "j yeetmaster": "j yeetmaster"}
rows = []
for f in sorted(glob.glob("/tmp/vault/lines_*.json")):
    for r in json.load(open(f)):
        sp = r.get("speaker")
        if not sp or sp in JUNK or ISME(sp): continue
        sp = FIX.get(sp, sp); t = r["text"].lower(); moods = list(r["moods"])
        if re.search(r"\bhype\b", t): moods.insert(0, "says_hype")
        if re.search(r"\b(f+u+c+k|shit|bitch|ass|damn)", t): moods.append("needs_bleep")
        cid = f"{r['vod']}_{int(r['s']*10):06d}"
        fn = f"clips/{cid}.mp3"
        subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-ss",f"{max(0,r['s']-0.15):.2f}","-t",f"{r['e']-r['s']+0.35:.2f}","-i",f"/tmp/vault/a_{r['vod']}.wav",
                        "-af","highpass=f=150,lowpass=f=6500,dynaudnorm=f=100:g=9,afade=t=in:d=0.03","-ac","1","-ar","44100","-b:a","96k",f"{OUT}/{fn}"],check=True)
        rows.append({"id": cid, "stream": r["vod"], "time_s": r["s"], "time": f"{int(r['s']//3600)}:{int(r['s']%3600//60):02d}:{int(r['s']%60):02d}",
                     "speaker": sp, "line": r["text"], "moods": " ".join(moods), "length_s": round(r["e"] - r["s"], 1), "clarity": r["conf"], "clip": fn,
                     "twitch": f"https://www.twitch.tv/videos/{r['vod']}?t={int(r['s']//3600)}h{int(r['s']%3600//60)}m{int(r['s']%60)}s"})
rows.sort(key=lambda x: (-("says_hype" in x["moods"]), -len(x["moods"].split()), -x["clarity"]))
with open(OUT + "/vault.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows), "lines saved")
