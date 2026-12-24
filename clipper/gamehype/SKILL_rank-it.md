---
name: mrhype420-rank-it
description: Build a MrHype420 "Rank It" video - 3 full Call of Duty plays stacked A/B/C on a vertical screen, each plays in turn, then all 3 at once lined up on the final kill, then "Comment A, B or C?" and the mrhype420.com end card. Use for rank it, rank these, A B or C, or the daily comparison video.
---

# MrHype420 Rank It (Colton approved Dec 23 2026)

Colton: "v4 is super fun like that... we should do videos like that with full clips... not just one kill but one kill is also good.
You can do this with throwing knives, snowballs and any other type of kill... let's try making a video a day doing just that."
The other four test styles (counter, slow replay, tier ladder, fake broadcast) felt "cheesy and lame": no tier cards, no fake TV graphics.

## The format
- Vertical 1080x1920. Header "RANK THESE" + one short line. Three panels A/B/C (1080x500 each, full game frame, no tight crop).
- Each play runs in turn at real speed: live panel has a yellow border, the other two dim. Every kill: short white flash in the panel + bass hit + chime.
- Then "ALL 3 AT ONCE": the three plays together, lined up on each one's FINAL kill, slow-mo through it, music drop on that moment.
- Then "COMMENT / A, B or C?" over the dimmed panels, then cta.py's 2.5 s mrhype420.com card. Footer line "PLAY WITH ME: MRHYPE420.COM" the whole time.
- About 20-30 s.

## Picking the 3 plays (the whole job)
- A play = a FULL clip: from ~1 s before the first action (scope-in, knife wind-up, snowball throw) to ~0.8 s after the last kill. One kill is fine; a multi-kill is better.
- Theme the three: all one-shot snipes, all throwing knives, all snowballs, all pistol, all multi-kills, or one weird mix of kill types. Same game or same map is a bonus ("Same game. Same sniper. Which one?").
- Top tier (Colton Dec 23): separate scope-ins, one bullet per kill, zero misses. The Shipment quickscope KINGSLAYER triple is the bar.
- Sources: the newest stream first; if none, the scan pool and ledger multikills/oneshots (fetch deleted VODs with clipper/fetchjobs + fetch-windows.yml).
- Never a play that is already posted on its own or in another video: check ledger.json ("rankit" list, used_in fields) and the GoHighLevel post history. Never invent anything.

## Check every play by eye (truth only)
- Frame strip at 10 fps around each kill: muzzle flash time, blood / XP popup, kill feed (MrHype4202325), ammo counter (bottom right, x 930-1120 y 585-655 in 1280x720): one bullet per kill means it drops by one each kill.
- Medals and banners (QUICK SCOPE, KINGSLAYER, DOUBLE/TRIPLE KILL) are read off the screen. A "collateral" needs 2 kills from 1 bullet (ammo drops once). The Dec 22 montage's "collateral" on Shipment was really a scoped kill then a hip shot (ammo 7 > 6 > 5).
- Panel labels: short, true, from the screen ("3 SNIPES IN 2 SECONDS", "SCOPED, THEN HIP SHOT", "3 QUICKSCOPES, 0 MISSES").

## Build
1. Write config.json:
   {"title":"RANK THESE","sub":"Same game. Same sniper. Which one?","panels":[{"src":"raw.mp4","a":10.2,"b":14.0,"keys":[11.28,12.18,13.2],"label":"3 SNIPES IN 2 SECONDS"}, ... x3]}
   keys = each kill's shot time in that file (seconds), checked by eye.
2. python3 clipper/gamehype/oneshot_styles/rankit.py config.json "Rank It N - <theme>.mp4"  (runs cta.py itself, final < 90 MB).
3. Look at a 2 fps contact sheet: each panel live in turn, flashes on the kills, all three line up, end card. Check audio peaks (< 1.0).
4. Add {"date","theme","panels":[{"vod","a","b"}]} to ledger.json "rankit" and set used_in on pool entries. Commit + push.

## Post (one a day, vertical)
- TikTok @mrhype4208, Instagram @mrhype_420 (Reel), YouTube MRHYPE 420 (Short) via the mrhype420-cod-poster rules, never other accounts.
- Schedule it at least 6 hours after the day's hype edit.
- Caption: one short line in his voice that asks for the vote ("Which one was cleanest? A, B or C") + "Play with me: mrhype420.com" + 3-5 hashtags (#callofduty #mw4 or #warzone #mrhype420 #codclips #gaming). YouTube title: "Rank These: <theme> | COD Multiplayer" (or Call of Duty Warzone), max 90 characters. No em dashes, no made-up claims.

## Dopamine look on every edit (Colton, Dec 24 2026)
Every edit made with this skill gets the Sniper Montage K5 hit stack on each kill (white flash, camera roll, anamorphic flare, punch zoom, colour split, bass hit + chime), a slow-mo one-shot hook with the music slam on the shot, slow-mo/replay only on the hook and collaterals, real speed everywhere else. See RUNBOOK DEC 10 STANDING RULES. Don't re-edit old videos.

## Kill feed magnifier (Colton, Dec 24 2026)
Multi-kill panels (2+ keys, or "collateral": true) show the game's kill feed enlarged in the panel's top-right corner from the first kill while the panel is live. Automatic in rankit.py; set "feed" for non-MW4-multiplayer HUDs.
