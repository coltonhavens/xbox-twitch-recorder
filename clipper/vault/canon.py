# Clean OCR'd speaker tags into real gamertags; set r["speaker"] (gamertag) or None (likely Colton / party).
import json, glob, re, difflib, collections
files = sorted(glob.glob("/tmp/vault/lines_*.json"))
def norm(s): return re.sub(r"[^a-z0-9]", "", s.lower().replace("}", "]").replace("{", "["))
def clean(s):
    s = re.sub(r"^[^A-Za-z\[]*", "", s); s = re.sub(r"^[a-z]{1,2} (?=[A-Z\[])", "", s)
    return s.strip()
allt = collections.Counter()
for f in files:
    for r in json.load(open(f)):
        for t in r.get("speaker_tags", []): allt[clean(t)] += 1
canon = []
for t, c in allt.most_common():
    if len(norm(t)) < 4: continue
    m = [k for k in canon if difflib.SequenceMatcher(None, norm(k), norm(t)).ratio() >= 0.72]
    if m: canon_counts[m[0]] += c
    elif c >= 3: canon.append(t); canon_counts = locals().get("canon_counts", collections.Counter()); canon_counts[t] = c
canon_counts = locals().get("canon_counts", collections.Counter())
good = [k for k in canon if canon_counts[k] >= 4 and sum(ch.isalpha() for ch in k) >= 4 and not re.search(r"\s[a-z]{1,2}\s", k)]
for f in files:
    R = json.load(open(f))
    for r in R:
        best, br = None, 0
        for t in r.get("speaker_tags", []):
            for k in good:
                q = difflib.SequenceMatcher(None, norm(k), norm(clean(t))).ratio()
                if q > br: best, br = k, q
        r["speaker"] = best if br >= 0.72 else None
    json.dump(R, open(f, "w"), indent=0)
print("gamertags:", [(k, canon_counts[k]) for k in good])
