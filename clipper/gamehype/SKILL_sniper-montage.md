---
name: mrhype420-sniper-montage
description: Build Colton's favorite MrHype420 edit, the Sniper Montage (Dec 24 2026 v3) - one-shot snipes, triples and collaterals with a slow-mo one-bullet hook, real-speed K5 edits, collaterals in slow-mo with a replay at the end. Makes the 16:9 YouTube video (SEO/AEO title, description, chapters, tags, thumbnail) and vertical Shorts, and rotates the same clips into new Shorts. Use for sniper montage, one-shot montage, the YouTube montage, or "make another one like the montage".
---

# MrHype420 Sniper Montage (Colton, Dec 24 2026: "This video is fantastic. Make it a skill.")

Colton: "This is fundamentally just better than all of the video editing that we have done so far... makes me want to keep watching."
Approved example: v3, 1:06, plan `clipper/gamehype/oneshot_styles/ytlong_plan_2026-12-24_v3.json`.

## The edit (do not drift from this)
1. **Hook cold open**: the best one-bullet multi-kill (a collateral) first, in slow-mo with a freeze on the shot, then the play from the top.
   One short true line on screen ("ONE BULLET. THREE KILLS."). The music (N2 dubstep) is quiet build, and its slam (13.73 s in the track) lands ON the hook shot.
2. **Everything else at real speed.** No slow ramps, no replays, no banner fast-forward or freeze. Each hit still gets the K5 look:
   white flash, camera roll + anamorphic flare, punch zoom, color split, bass hit + chime. Quick whip between plays (never black inside a play).
3. **Collaterals go last**, in slow-mo with an instant REPLAY (0.3x, closer). Slow-mo and replay are ONLY for the hook and collaterals
   (one bullet, 2+ kills). Colton: "There are too many slow motions of the same kill... any collaterals should be in slow motion."
4. Optional: one triple in the K3 heartbeat look (grey and muffled until the shot, color snaps back), real speed.
5. Chapters as small lower-thirds on the first play of each chapter (16:9). Branding: green "MrHype420" + "PLAY WITH ME: MRHYPE420.COM",
   cta.py end card. Vertical adds a white headline box in the top bar.
6. Each play is ONE TAKE (no cut, no black, no skipped time inside a play).

## Plays: only clean, checked ones
- One-shot kills, one-shot doubles/triples (separate scope-ins, one bullet each), collaterals. Sniper first (his MP sniper is the Signal 50).
- Check every play by eye: 10 fps strips, muzzle flash time, blood/XP popup, kill feed (MrHype4202325), ammo counter (x 930-1120, y 585-655 at 1280x720)
  drops by exactly one per kill (two kills, one drop = collateral). Skip plays with a missed shot or that are rifle/SMG sprays.
- Shot times: brightness jump in the scope area (see the detector in RUNBOOK) confirmed on the strip.
- Footage: newest stream first; deleted VODs via clipper/fetchjobs + fetch-windows.yml. Log verified plays in ledger.json.

## Build
plan.json (times in each source file, seconds):
```
{"vertical": false, "drop_at": 1.0, "headline": "WATCH TILL THE END",
 "plays": [
  {"src": "h.mp4", "a": 7.9, "b": 10.0, "shots": [8.48], "hook": true, "hook_text": "ONE BULLET. THREE KILLS.", "replay": true},
  {"src": "x.mp4", "a": 7.7, "b": 9.9, "shots": [8.98], "title": "MW4 SIGNAL 50 SNIPER MONTAGE", "chapter": "ONE SHOT. ONE KILL.", "chapter_sub": "Signal 50 quickscopes"},
  {"src": "y.mp4", "a": 8.55, "b": 15.0, "shots": [9.176, 12.045, 14.047], "style": "k3"},
  {"src": "z.mp4", "a": 7.9, "b": 9.6, "shots": [8.61], "replay": true, "chapter": "COLLATERALS", "chapter_sub": "one bullet, more than one kill"}]}
```
- "replay": true ONLY on collaterals. "hook": true only on the first play. "ban" is ignored at real speed.
- Run: `python3 clipper/gamehype/oneshot_styles/ytlong.py plan.json OUTDIR` -> OUTDIR/long_nocta_cta.mp4 (end card added).
  "vertical": true makes the 1080x1920 Short (4:5 game frame, headline box). Renders one play at a time (memory), ~30-60 s per play.
- Check: 1 fps contact sheet, the hook drop (loudness jumps at the hook shot), audio peak under 1.0, file under 90 MB.

## YouTube metadata (SEO + AEO)
- Title <= 90 chars, main keyword first: "MW4 Sniper Montage: Signal 50 Quickscopes, Triple Kills & Collaterals | Modern Warfare 4".
- Description: answer-first line (what is in it), chapters (first 0:00, each >= 10 s, from the real part lengths), 3-4 Q&A lines people search
  (what sniper, what a quickscope is, what a collateral is, "which one was cleanest? comment"), "Play with me: mrhype420.com", "Watch live: twitch.tv/MrHype420", 3 hashtags.
- Tags: mw4 sniper montage, modern warfare 4 sniper, signal 50, signal 50 mw4, mw4 quickscope, quickscope montage, cod sniper montage, call of duty sniper montage, mw4 best sniper, one shot kills, collateral, triple kill, mw4 multiplayer, mrhype420.
- Thumbnail 1280x720 from the hook frame: 2-3 big words ("ONE BULLET / 3 KILLS") + "MW4 SIGNAL 50".
- Only true facts. Map names only when sure.

## Shorts and rotations (Colton: "rotate them as many different ways as we want... we can always reuse the same clips")
- Reuse is fine for this format. Each rotation needs a NEW order or theme and a different hook: full montage, triples only, collaterals only,
  one-shot singles, a map or mode theme. Hook is always a slow-mo one-bullet multi-kill; collaterals still go last.
- Caption: sniper-lover line + ask them to watch to the end AND comment (e.g. "Which triple was the cleanest? Watch to the end and tell me."),
  + "Play with me: mrhype420.com" + #callofduty #mw4 #mrhype420 #codclips #sniper.
- Log every rotation in ledger.json "montage_rotations" (date, theme, play order, hook) and never repeat an order.

## Post
- 16:9 long video: YouTube MRHYPE 420 only, through the Mac command (needs the title field). Direct link from Higgsfield upload.
- Vertical Shorts: automatic. Higgsfield upload (media_upload, curl PUT with -H "If-None-Match: *", media_confirm), then a drivejob into
  Drive "Daily Clips/<date>/" with a .txt caption: the Mac poster schedules it to TikTok @mrhype4208, Instagram @mrhype_420, YouTube MRHYPE 420.
- Never any other account.

## Dopamine look on every edit (Colton, Dec 24 2026)
Every edit made with this skill gets the Sniper Montage K5 hit stack on each kill (white flash, camera roll, anamorphic flare, punch zoom, colour split, bass hit + chime), a slow-mo one-shot hook with the music slam on the shot, slow-mo/replay only on the hook and collaterals, real speed everywhere else. See RUNBOOK DEC 10 STANDING RULES. Don't re-edit old videos.

## Kill feed magnifier (Colton, Dec 24 2026)
Every multi-kill and collateral shows the game's kill feed enlarged from the first hit to the end of the play (held on the full feed during the replay), so viewers can see it was a double or triple. Automatic in ytlong.py; set "feed" per play when the HUD is not MW4 multiplayer.
