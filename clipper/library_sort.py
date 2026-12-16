#!/usr/bin/env python3
"""Re-sort Kill Library files after an eye check. Moves only, never deletes or overwrites. Folder: <archive>/Kill Library.
job = {"apply": bool, "moves": [{"name": file, "from": "Triple Kills", "to": "Double Kills"}]}   apply=false only lists."""
import json, os, sys
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
job = json.load(open(sys.argv[1])); oauth = json.loads(os.environ.pop("XTR_DRIVE_AUTH"))["oauth"]
api = build("drive", "v3", credentials=Credentials.from_authorized_user_info(oauth), cache_discovery=False)
F = "application/vnd.google-apps.folder"
def ls(p):
    out, tok = [], None
    while True:
        r = api.files().list(q=f"'{p}' in parents and trashed = false", fields="nextPageToken,files(id,name,mimeType,capabilities(canEdit))", pageSize=200, pageToken=tok).execute(num_retries=3)
        out += r["files"]; tok = r.get("nextPageToken")
        if not tok: return out
lib = [x for x in ls("1X9VfSes_byvkygreHfdvGNHzVXjvAYBG") if x["name"] == "Kill Library"]
if not lib: raise SystemExit("this credential cannot see Kill Library")
lib = lib[0]["id"]; dirs = {x["name"]: x["id"] for x in ls(lib) if x["mimeType"] == F}; files = {d: ls(i) for d, i in dirs.items()}
for d in files: print(f"LIB {d}: {len(files[d])} files, editable {sum(x['capabilities']['canEdit'] for x in files[d])}")
for m in job["moves"]:
    hit = [x for x in files.get(m["from"], []) if x["name"] == m["name"]]
    if not hit: print("LIB missing", m["name"]); continue
    if not job["apply"]: print("LIB would move", m["name"], "->", m["to"]); continue
    if m["to"] not in dirs: dirs[m["to"]] = api.files().create(body={"name": m["to"], "mimeType": F, "parents": [lib]}, fields="id").execute()["id"]
    if any(x["name"] == m["name"] for x in files.get(m["to"], [])): print("LIB already in target, left alone", m["name"]); continue
    api.files().update(fileId=hit[0]["id"], addParents=dirs[m["to"]], removeParents=dirs[m["from"]], fields="id").execute(num_retries=3); print("LIB moved", m["name"], "->", m["to"])
