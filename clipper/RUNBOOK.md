# TOP RULE (Colton, Dec 31 2026, overrides EVERYTHING below): WHOLE RUNS ONLY
"Getting the kills and watching the count is the video. If you don't do that then who cares." / "This type of video should never be made again."
(about 2026-12-30_should_have_stayed_right_there: titled "Eight kills in one life", showed only kills 7-8 because kills 1-6 were in the Dec 14 hype edit.)
- A clip about a run (kills in a row, one life, a streak, "N kills") shows EVERY kill of it from the first, in order, with the count going up
  (callouts from the game's kill cards / HUD counter), and ends on the death or the win + his line. Title number = kills shown.
- Never clip only the end or middle of a run; never split one run into several partial clips. The old "don't reuse hype-edit moments" and
  "never re-clip seconds" rules do NOT apply to whole runs. If the whole run can't be shown, skip it.

# READ FIRST: clipper/SKILL_clip-needs-context.md (every clip needs a setup -> payoff story, Colton Dec 23 2026).

# MrHype420 daily clipper — runbook for the daily Claude run

Goal: **5 new vertical Call of Duty clips per day** from Colton's Twitch streams (twitch.tv/mrhype420),
saved to Google Drive → stream archive folder → `Daily Clips/<date>/`. Not posted anywhere yet.

Division of work:
- **You (the daily Claude run):** find moments, check them, write 5 plan files, push them to the `clipper` branch.
- **GitHub Actions (`render-clips.yml`, runs on that push):** downloads only those stream windows, renders, uploads to Drive.

## Setup each run
```
pip install --break-system-packages -q faster-whisper yt-dlp numpy pillow
cd <repo>/clipper
```
`ledger.json` = what's already transcribed and clipped. Never clip the same seconds twice.

## 1. Pick streams
`python3 twitch_fetch.py list` → newest first. Skip a stream that is still live (`audio` prints `"live": true`).
Work newest unprocessed streams first, then the backlog, until you have 5 good clips. **(Dec 6-13 override, Colton: "I just want them to be new clips": NO backlog. Only streams from Dec 1 2026 onward; if they run dry, make fewer clips and say so in the report.)**
Transcribe each new stream once: `python3 preview.py transcribe VOD transcripts/VOD.json` and record it in the ledger.

## 2. Find moments in the transcript
Look for one continuous stretch (usually 45–90 s, can be 20–40 s for a pure rant) with:
- **One clear meaning you can say in one sentence** ("trying my hardest against bots and still getting wrecked").
  If you can't, skip it.
- **What he says matches what's on screen.**
- **A payoff at the end** — best line, the down, the death after the brag. Clip ends right on it.
- If he says **"clip that"**, the 30–60 s before it is a candidate automatically.

Formats that work (from the top-50 CoD TikTok study): encounter stories (one fight / one player, setup → payoff),
relatable rants, reactions to new game content. ~60/40 personality to skill.

## 3. Check every candidate before planning it
`python3 preview.py window VOD START END /tmp/cand1` → accurate word timings + `sheet.jpg`.
**Look at sheet.jpg.** Confirm the gameplay is followable and matches the words. Tighten START/END so it opens
in the action and ends on the payoff.

## 4. Colton's rules (non-negotiable)
- **Continuous gameplay. No jump cuts inside a clip.** `type: "gameplay"` = real time throughout.
  `type: "talk"` only when the commentary is the point; no-talk gaps then play fast-forwarded, never cut.
- Full context: include the whole conversation around the moment, not a 15 s punchline.
- Captions sit under the headline, never over the gameplay (renderer already does this).
- **Highlights / snipe montages: only shots that DOWN the enemy** (read the kill banner "ENEMY DOWNED"/"ELIMINATION"
  with `down_check.py`), every shot a down, no misses. A hitmarker is not a good shot. For now: personality first.
- A clip where he plays badly needs a trending meme sound — there are no sound files yet, so **skip
  "I suck" clips** unless the commentary alone carries it.
- Don't reuse the same moment. Don't invent words — captions come from the transcript (fix obvious mishearings only).


## Automatic clip triggers (always clip these, talking or not)
Scan the game HUD, not just the transcript:
- **"Clip it" / "clip that"** (Whisper often hears "flip that"): clip the 30–60 s before it. Transcribe the whole
  stream once with base.en **without** VAD too — the VAD pass misses lines over loud game audio.
- **Multi-kills:** 2+ different enemy names in the top-right "ENEMY DOWNED" banner within ~10 s = double, 3 = triple,
  4 = quad. Scan the banner (crop 1000,80 → 280x60 on 1280x720) at 1 fps, OCR only frames that changed, ignore
  "TEAMMATE DOWN/DEAD/REVIVED". Verify names on a banner contact sheet before trusting OCR. Multi-kill clips are
  `type: "gameplay"` (real time), start ~10 s before the first down, end on the last down or his reaction.
- **Assassinations / finishing moves** (getting behind someone): always a clip on their own.
- **Longshots:** always a clip. Run `medal_scan.py VOD '[down times]'` on every confirmed down; it reads the
  center medal/popup band, the kill banner and the weapon box for "LONGSHOT". Also catch him saying "long shot",
  "from way over there", "how far was that". Confirm on a contact sheet (popup visible) before clipping.
- **Throwing knife kills:** always a clip. (The XP popup reads "THROWING KNIFE ELIMINATION"; seen on 2930265100 at ~1369.) Same scan looks for "THROWING KNIFE" / "KNIFE"; also catch him saying
  "knife", "threw it", "tomahawk". Confirm by eye: the knife throw is on screen and the banner shows the down.
  Start ~5 s before the throw, end on the down or his reaction.
- **Headshot montages (later):** only shots the scorecard / popup confirms (HEADSHOT, ONE SHOT ONE KILL), no misses.
- Small.en without VAD hallucinates filler ("death", "five", repeated lines) on game audio — keep only real lines
  you can match to his voice; drop the rest rather than caption garbage.

## Colton's feedback (Nov 16)
- **Keep intros short:** start ~5 s before the first real action (the first shot / the down), not 15-20 s.
- **Every clip has on-screen captions.** If he doesn't talk, add short callout words at the moments that matter
  (e.g. "DOWN!" at each down, "DOUBLE KILL!" on the second) using the banner times.

## Personality clips — APPROVED by Colton Nov 21 ("yes this is good")
At least 2 of the 5 daily clips are personality moments: rants, roasts/trash talk, hype, laughing fits, sarcasm.
Personality beats skill for growth. ONE complete moment per clip: the setup on screen (what happened) + his
reaction + the payoff line at the end (e.g. bot_pistol_rant: dies to a bot's pistol → rant → "I'm so good, I'm the
best"). Never stitch single lines from different moments (Colton rejected that: "it has nothing in it").
Use `type: "talk"` (silences fast-forward), word timings from **medium.en** (small.en hallucinates on game audio),
moods following the moment (shocked → rage → laugh). Sarcastic "I'm so good" after losing counts as personality.
Saved candidates: 2930265100 2096–2132 sarcastic "I'm so good" after 12th place; 2935372195 ~5624–5640 "trying to
kill those bots huh, what are you trying to prove"; 2934307253 ~2310–2320 "go play a real game"; 2934307253 ~1022
"killed me with a pistol… dog water".
**If plans already exist for the date (added by hand), make only enough to reach 5 total.**

## Colton's favorites (use as the bar)
- **2026-11-19_rooftop_sniper_quad** ("Four downs from one roof, sniper QUAD", posted Nov 21 4 PM): "really good, love
  that clip". One spot, one continuous fight, four confirmed sniper downs building to a QUAD, real time, callouts.
- **bot_pistol_rant** (personality): "yes this is good".

## Full-game video format — APPROVED by Colton Nov 25 (20-kill win, VOD 2939971395, ~719–1601 s)
For a big game (personal best, 15+ kills, a win): 1) hook = the end screen (show the WHOLE stats screen, letterboxed,
so the kill count is readable) + his reaction line ("I have 20 kills, that's my personal best"); 2) a short
montage of the best 3–4 shots right after the hook; 3) his drop/landing talk (where to go, where the money is); 4)
EVERY kill in the order it happened, none skipped, ~4 s each (shot → down), with a counter (big yellow number + 'DOWNS' label, top-left of the gameplay square) that goes up on each down; get to the first kill fast (cut from 'where do y'all want to go' + the spots straight to the drop + money talk, then kill 1); 5) after every 3 kills, one of his lines
(callouts, laughing, trash talk); 6) end on the last kill + VICTORY. ~3 min. Show Colton the first 30 s before
rendering the rest. Builder used: clipper/examples_full_game_2939971395.py. Kill times = banner OCR at 4 fps.
Colton wants 10+ short clips cut from this game later (not done yet).

## The stranger test (Colton, Nov 25) — applies to EVERY clip
Only his voice is on the stream audio (teammates/randoms/enemies are not recorded). So:
- **Skip moments that only work as a two-sided conversation** (he answers someone we can't hear, asks a question
  and waits, reacts to a teammate's line). Exception: there's a cool kill in it — then it's a gameplay clip.
- **Keep** good-looking gameplay (multi-kills, clean snipes, wins) and **his lines that make sense to a stranger who
  wasn't on his team** — a rant, a roast, a reaction, a tip, a callout that explains itself.
- **Setup line** (Colton approved Nov 25): when his line needs a few words of context, add `"setup": "a bot just
pistoled me..."` to the plan (short, plain words, under ~6 words). It shows in yellow under the headline for the first
2.2 s, then his captions take over. Never put words in his mouth: the setup states what happened on screen.
- Test before picking: "If I scrolled past this with no context, would I get it in the first 2 seconds?" If no, skip.
- Colton rated the Nov 26 samples (tip, recap, sniper replay, business talk) 4–5/10: missing other voices made
  half-conversations fall flat. Prefer self-contained lines + strong gameplay.

## Old streams (Twitch deletes VODs after ~7 days) — Nov 26
`twitch_fetch.py window` falls back to the recorder's Drive copy `Xbox Game Recordings/MrHype420-<vod>.mp4`
(byte-range jump, ~25 s per clip) when Twitch no longer has the VOD. That fallback only works inside GitHub Actions
(it needs XTR_DRIVE_AUTH), so: plans for expired VODs still RENDER fine, but this session can't preview/transcribe
them. For backlog picks from expired VODs, rely on the saved transcripts + ledger notes, and keep windows generous.

## Breathing room (Colton, Nov 26: "too close to the action… jerky… I can't see what's going on")
Every kill/shot cut: start at least **1 s before the FIRST bullet** (not before the down banner — the down shows
~0.5–1 s after the shot) and end **1.5–2 s after the down**. Find the first bullet from the magazine count dropping
(crop 960,600 → 110x40, read at 6 fps). Never cut mid-recoil or on the banner frame. Full-game videos: ~4–5 s per kill.
Montages: same lead-in; fewer kills is better than jerky kills.

## Meme reactions — ON (Colton approved the corner style + timing, Nov 26)
Gameplay keeps playing in the center; the meme pops up SMALL in the top-left of the gameplay for ~1.8 s:
- hit (headshot / clean one-shot down): smoking cartoon (kit/k6) + "SMOKED" + chime (music/satisfying.wav)
- clear miss (sniper fires, mag count drops, no down within 2 s): blank-stare cartoon (kit/k8) + "BRO" + sad trombone
  (music/embarrassed.wav)
Add to a clip plan as `"memes": [{"t": <VOD seconds>, "kind": "smoked"|"bro"}]` (render_plan → make_continuous →
render_clip map the time, draw the meme and mix the sound). Pop the meme ~0.1 s after the down banner (SMOKED) or
~0.3 s after the missed shot (BRO). Use in kill-streak and sniper clips, about 1 in 3 clips, max 2 memes per clip;
only on a confirmed headshot/one-shot down or a confirmed miss (mag count drop, no down within 2 s).
## Caption colors (who is talking) — Colton, Nov 21
Every caption word carries `spk`: `me` (Colton: white, current word yellow), `team` (teammates: blue + small
TEAMMATE label), `enemy` (proximity chat: red + ENEMY label), `callout` (DOWN!/HEADSHOT! words we add: like `me`,
but they don't move the avatar's mouth). Default is `me`. Mark `team`/`enemy` only when it's clear from the
conversation who said it (answers to his questions, callouts about him, enemy trash talk on proximity). The voice
score (`kit/colton_voice.npy`, resemblyzer) is a hint only: game audio makes it unreliable. Unsure → leave `me`.

## Daily montage — ON for a 1-week test (Colton, Nov 21: "I like them all, let's run them for the next week")
Every night: 5 clips (≥2 personality) + **1 montage, 10–15 s** = 6 plans. The Mac poster has a 6th slot at 21:00.
Rotate the montage style by day. **Themed days are LOCKED (Colton Dec 4, "Love it")** — see "Themed montage days" below.
Captions/callouts on every kill.
Name montage plans `5_<style>_montage.json`.
## (montage details)
Write one plan with `"type": "montage"` (format at the top of `make_montage.py`). Rendered by the same push.
- **Current style: sniper HEADSHOT montage, 30 s max.** Only downs where the XP popup next to the crosshair reads
  HEADSHOT ELIMINATION (it can show ~2 s after ENEMY DOWNED, under ONE SHOT ONE KILL / LONGSHOT) and the weapon is a sniper (`headshot_scan.py` → check each one on a frame). No misses, no hitmarker-only.
- **The headshot must be the shot that DOWNS him** (Colton, Nov 21). Finishing someone already on the ground with a
  headshot does NOT count. Test: read the magazine count (bottom right, crop 960,600 → 110x40). The HEADSHOT popup
  must come from the same shot as ENEMY DOWNED: if the mag count drops again between the down and the HEADSHOT popup,
  it was a finisher → reject. (Nov 21 check: 2 of 4 "headshots" were finishers.)
- **Make it look like one clip:** cut scope-to-scope on the shot, same color grade on every cut, prefer kills from
  the same map/session, and hide cuts in the recoil/flash.
- **Cut shot to shot:** each kill = the shot and the down; nothing between (no reloads, walking, menus).
  Use the exact banner time (make_montage refines it at 8 fps).
- **Team wipes in slow motion:** put the wipe's index in `"slowmo"`; it plays 0.4x over a whole bar, then the next
  headshot snaps back to full speed.
- **Music:** slow, spacious half-time track (`trap_slow_1`). Every down lands on a beat with its own drop (music cuts
  out right before, 808 hit on the down; NO zoom punch (it blurred the shot, Colton Nov 26)). `phonk_1` is too fast for this. Only cleared, commercial-use
  tracks in `music/` (the TikTok account is a business account: no popular copyrighted songs).
- Keep a pool: add every confirmed sniper headshot / wipe to `ledger.json` → `"headshots"` so later montages have
  material. Don't reuse a headshot in two montages within 2 weeks.
- Other styles (later, when Colton asks): triple-kill fights kept whole (same fight, not stitched from different
  fights), squad wipes, every kill from last night, top 5 of the week, reaction first.

## Brother hello pool (Colton, Nov 21) — for the "me and my brother every morning" montage
Every stream where **Havens07** is in the squad list (bottom left, crop 20,590 → 280x120): find the moment he joins /
the first minute you two talk, and save the hello (2–4 s, both voices if audible, word timings from medium.en) to
`ledger.json` → `"brother_hellos"` as {vod, a, b, words}. Don't clip it on its own. When the pool has 5+ different
days, build one 10–15 s montage: one hello per day, back to back, day label on each ("MON", "TUE"...), short.
Nov 18 (2932398326) has his side only: "Oh buddy" 2.5–4.6, "Hey buddy" 45.4–46.6. Havens07's voice may not be on the
stream audio at all (party chat not captured): if a hello has only Colton, keep it but flag it.

## 5. Write the plan (one JSON per clip)
`plans/<YYYY-MM-DD>/<n>_<slug>.json` — format documented at the top of `render_plan.py`. All times are VOD seconds.
- `title`: 2 short lines, the meaning in plain words ("Trying my absolute hardest\nagainst BOTS").
- `moods` (MrHype420 face): calm, rage, shocked, sad, laugh — follow the moment.
- `name`: `<date>_<slug>`.

## 6. Push
Add the 5 plans + updated `ledger.json` + new transcripts in one commit to the `clipper` branch and push.
That push starts the render job. Then check the run: `Actions → Render daily MrHype420 clips to Drive`.
If GitHub access isn't available in the session, stop and report it — don't try other uploads.

## 7. Report (SendUserMessage)
For each clip: title, the one-sentence meaning, stream + timestamp, length. Plus the Drive folder.

## Kill montages v2 (Colton, Nov 26 night) — overrides the beat-synced montage rules above
- **No music.** Game audio only (`"music": false` plan, `make_montage.py no_music`). No zoom punch.
- Each shot plays in **real time**: ~2.4 s before the down (you see the shot), ~2 s after.
- **Never cut inside a run.** If he hits several shots in a row in one fight (plates breaking, a down, then another down), play the whole run as ONE unbroken piece. A run like that is worth more than separate scene-to-scene kills, so build montages around runs first. Hits within ~6 s of each other are merged automatically; for longer runs set the kill's "post" to cover it.
- **Sound bite about every 3 kills,** and it must come from a real fight on the montage's topic: him reacting to his own shot or talking trash to the enemy he just hit (e.g. "That's right... Clip that shot, dude"). Never lobby/pre-game talk, never a line about something else. Put it on that kill with "words" + a longer "post" so it plays straight through.
- Rough length 20-35 s.
- **Headline must match what's in the video (Colton Nov 26).** If the kills come from different games, the headline says it's a montage ("SNIPER MONTAGE", "HEADSHOT MONTAGE", "TRIPLE KILL MONTAGE"). Never a headline like "Five shots, FIVE DOWNS" that makes a viewer expect one game; save that kind for an unbroken run from ONE game.

## Personality in EVERY clip (Colton Nov 26 — top rule, overrides any older "2 of 5" rule)
"I'm not really that good. Personality is what makes me stand out."
- Every clip and every montage must have Colton's own voice in it: reacting to his shot, talking trash to the enemy, hyping, roasting himself, a funny line. A silent kill, however clean, is never a clip by itself.
- Pick moments by personality first, skill second. A messy fight with a great line beats a clean kill with no talking.
- Gameplay clips: include his reaction after the kill (let it play), with captions.
- Montages: a real-fight sound bite at least every 3 kills (more is better), plus silent kills only in between those.
- Still apply the stranger test: the line must make sense to someone who doesn't know him and wasn't in the party.

## THE GOAL of every edit (Colton Nov 26, after seeing the v2 clips)
"This type of editing is just better. Makes me feel like I'm watching the stream or shows what it's like playing the game with me, which is what we want."
- Edit like a viewer is sitting next to him: real time, his voice, unbroken runs, no music, no flashy effects.
- When in doubt, cut less, not more. Approved examples: 2026-11-27_two_downs_two_sit_downs, 2026-11-27_trash_talk_then_missed_easy_shots, 2026-11-27_zip_line_team_wipe, the no-music SNIPER MONTAGE.
- Stream quality: blocky scope shots are in the source (720p ~2.8 Mbps). Colton was told to raise the Xbox stream to 1080p / up to 6000 kbps; check a new stream's bitrate with ffprobe and report if it is still low.

## REPOSTS ARE OFF (Colton Dec 5: "I don't wanna repost any of my old videos anymore until we start getting good views")
- Make **no reposts** (no `_r2`..`_r5` plans) and do not reschedule or re-cut any old @mrhype4208 clip. All daily clips are new moments.
- The old-account weekly face-video repeats are OFF too.
- This stays off until Colton says to turn it back on. Keep the ledger `reposts` history as is.
- The section below is kept only for reference and does NOT apply.

## (OFF) Second chances: repost low-view clips up to 5 times (Colton Nov 26)
"With them getting 4 or 6 views we don't know if it can get views." Every clip gets up to 5 tries to reach ~200 views.
- **Who qualifies:** a @mrhype4208 post that has been live 48 h+ and has fewer than 5 likes (GHL gives no per-video views; under 5 likes is the stand-in for under ~200 views). Skip the old-account weekly repeats.
- **How to find them:** GHL `social-media-posting_get-posts` (location 3GWBlKHTxotVFwehqNhh, TikTok account 6afa6587056a1e58e0327c12_3GWBlKHTxotVFwehqNhh_00083BtNWTFcRuTnAYcyj9g3Bcb26fW4Brs_business, type published, last 10 days), read `insights.like`. Match a post to its plan by the media file name (`2026-11-24-throwing-knife-then-headshot.mp4` = plan `2026-11-24_throwing_knife_then_headshot`), stripping any `_r2`..`_r5` suffix.
- **Never repost the identical file** (TikTok shows duplicates to almost nobody). Each try is a fresh cut from the same plan: copy the plan to `clipper/plans/<today>/r_<orig>_r<N>.json` with `"name": "<orig>_r<N>"` and change at least: a new headline (different words/angle), a new opening (start 1-3 s later so the first second is the action or his line, or add/change the setup line), and a new caption. Keep every other rule (his voice, real time, breathing room).
- **How many:** at most 2 reposts a night; they count toward the 5 daily clips (so 3 new + 2 reposts). Oldest/lowest first.
- **Track tries** in ledger.json under `"reposts": {"<orig name>": {"tries": N, "last": "YYYY-MM-DD", "likes": [..]}}` (the original post is try 1). Stop at 5 tries, or as soon as any version gets 5+ likes.
- Reposts are the one exception to "never re-clip a moment".

## Stay 3-4 days ahead (Colton Nov 26)
"Schedule days in advance so if my computer is off one day we still have videos going out."
- The Mac poster now schedules every finished clip it finds (not just 6 a day) into the next free slots, up to 4 days ahead. A day with the Mac off still posts from that queue.
- To fill the queue: each night check GHL (get-posts, type scheduled, @mrhype4208, next 4 days). If fewer than 20 posts are scheduled, make up to 8 clips that night instead of 5 (no reposts, still every rule above; never pad with weak clips; the 3.9 h stream 2939971395 and other backlog streams still have plenty of unclipped moments).

## Sniper multi-kill montage (Colton Dec 4: "This is actually really good", approved into the rotation)
Fridays (rotation above). Built from sniper RUNS: 2+ confirmed sniper downs in ONE fight within ~10 s (doubles,
triples, squad wipes). Example plan: `clipper/examples_sniper_multikill_2026-12-04.json` (no-music montage format).
- Check the weapon on a frame (scope / sniper in hand) for every down. Banner times from the ledger notes are fine.
- Each run plays whole, in real time (never cut inside a run), ~1.6-1.8 s before the first shot, ~1.8 s after the last down.
  Callouts: DOWN!, DOUBLE KILL!, TRIPLE!, SQUAD WIPED!.
- His personality: add his own line right after a run when he reacts to it (separate piece with "words" + "post").
  End on his best line. At least one line in every montage.
- Aim for ~30 s (3-4 runs). If the runs push it past ~40 s, drop the run with no voice first.
- Fresh footage only: don't reuse a run already posted in a clip or montage in the last 2 weeks (check ledger "clipped").
- **Two versions (Colton wants both):** Warzone runs -> headline "SNIPER MULTI-KILL\nMONTAGE". Multiplayer runs ->
  headline "MULTIPLAYER SNIPER\nMONTAGE"; when a stream has multiplayer games, prefer the multiplayer version that Friday.
  Never mix Warzone and multiplayer runs in one montage.
- Not enough fresh runs (fewer than 3)? Fall back to the sniper one-shot montage and say so in the report.

## Themed montage days (Colton Dec 4 — overrides any older day rotation)
The day = the day the montage POSTS (Mountain time). Only the daily montage is themed; the 5 clips stay mixed.
| Day | Name | What's in it |
|---|---|---|
| Mon | (no theme, Colton Dec 23) | NO forced montage. Monday = just the best clips. A triple montage only if 3+ triples with the game's TRIPLE KILL medal exist; otherwise none |
| Tue | ONE SHOT TUESDAY | sniper one-shot downs (confirmed downs, not finishers) |
| Wed | HEADSHOT WEDNESDAY | sniper headshots that DOWN the enemy (pool needs 4+ unused, else one-shots) |
| Thu | TRIPLE THREAT THURSDAY | triple kills, each from ONE fight |
| Fri | SNIPER FRIDAY | sniper multi-kill runs (see "Sniper multi-kill montage"); multiplayer weeks -> MULTIPLAYER SNIPER FRIDAY |
| Sat | SQUAD WIPE SATURDAY | whole squads wiped, each wipe one unbroken fight; no fresh wipes -> headshots |
| Sun | BEST OF THE WEEK SUNDAY | his best kills of the week |
- **Headline:** line 1 = the day name, line 2 = what it is and says MONTAGE when kills are from different games,
  e.g. `"SNIPER FRIDAY\nMULTI-KILL MONTAGE"`, `"ONE SHOT TUESDAY\nSNIPER MONTAGE"`. Same day name every week, same spelling.
- **Caption:** starts with the day name, ends with "New <Day Name> every week." then the usual hashtags, e.g.
  "Sniper Friday: doubles, a triple and a squad wipe. New Sniper Friday every week. #callofduty #warzone #mrhype420 #codmontage #gaming"
- If the day's style has no fresh material, use the fallback named above but keep the day's own name only if it fits;
  otherwise use the fallback's style with the day name dropped, and say so in the report.
- All kill-montage v2 rules still apply (no music, real time, never cut inside a run, his voice in every montage).

## Sniper Streak series (Colton Dec 5)
Counts his sniper downs in ONE life (only dying ends it; other-gun downs don't count and don't break it; every counted
down needs the sniper on screen: scope + small mag count). Renderer: `"type": "streak"` -> `make_streak.py`
(example `examples_sniper_streak_1.json`). Rules:
- **No cuts (Colton: "no proof I did not die" with cuts).** One unbroken window from ~3 s before the first counted
  down to the death or the VICTORY screen. Kills, his lines and the end play in real time; gaps are fast-forwarded to
  ~2 s each with a FAST FORWARD callout. Headline: "SNIPER STREAK #N\nNO CUTS. NO DEATHS."
- Counter callouts "1 IN A ROW", "2 IN A ROW"...; end label "NO DEATHS. PB: X" or "NEW PB: X" or "STREAK OVER: X".
- **Voice-over:** a calm line in his own cloned voice over the first snipe (ElevenLabs voice "Colton havens"
  WCHlmHpIvrEJaYpmgYP7, model eleven_multilingual_v2, NOT the energetic one; casual, like talking to a friend while
  watching), e.g. "Alright, sniper streak number two. My best is seven. Let's see if I can beat it." Cartoon stays in
  its corner (no big intro card). Save the mp3 to `kit/vo/sniper_streak_N.mp3`.
- Personal best: 7 (streak #1, VOD 2944595531, 10319-10516, ended in VICTORY). Make a new one when a streak hits 5+.
- Streak #1 posted via plans/2026-12-05/s_sniper_streak_1.json (Colton approved Dec 5). Name streak plans `s_sniper_streak_<N>.json`.

## No-new-streams alarm (Colton Dec 6: clips were quietly recycled from old streams for a week)
At the START of every nightly run, list VODs (`twitch_fetch.py list`) and compare the newest one with the ledger.
- If no VOD is newer than 48 hours, the FIRST line of the nightly report to Colton must say:
  "NO NEW STREAMS on twitch.tv/mrhype420 since <date of newest VOD>. Tonight's clips are from old streams."
  plus one line on the likely cause (stream not saved / not published on Twitch, or not streamed).
- Never present clips from old streams as new without that line. Repost (`_r2`) and backlog clips must be labeled as such in the report.
- Also check the Drive backup (`gh run list -w "Archive completed Twitch VODs to Drive" -L 3`); if the last 3 runs failed, say so in the report.

## Dec 6-13: new clips only (Colton Dec 6)
- Every clip, montage and streak posted this week is cut from streams dated Dec 1 2026 or later. No reposts, no backlog, no re-cuts of anything already posted.
- 20 new VODs (Dec 1-5) are public now (VOD list in ledger notes / `twitch_fetch.py list`); work them newest first. Twitch deletes VODs after 7 days; clip the Dec 1-2 ones first if time is short, or use the Drive copy.
- Keep the themed days (Multi-Kill Monday ... Best of the Week Sunday). Domination matches have the most multiplayer kills (Colton); the "DOMINATION" label sits under the minimap (crop x15-215, y160-200 at 1280x720). His multiplayer tag in the kill feed is MrHype4202325 (feed crop x0-470, y330-500): his name on the LEFT of a line = his kill, on the RIGHT = his death.
- Colton also wants knife-only and throwing-knife clips from these streams.
- Fetch new VODs with raw HLS pieces joined byte-for-byte; the 720p window re-encode smeared these streams.

## Stream quality check (Colton Dec 6: new multiplayer streams too blurry to use)
Every nightly run, for each new VOD: read its 720p playlist resolution and measure bitrate on 3 pieces (25/50/75%).
- Target: 1280x720, at least 4.5 Mbps. Streams Nov 27-Dec 5 came in at only 1.4-3.1 Mbps (Xbox upload / Xbox Twitch app setting), which smears multiplayer badly.
- If a new stream is under 720p or under 3.5 Mbps, the FIRST lines of the nightly report say so with the numbers and remind Colton: set 720p (and the highest bitrate his upload allows) in the Twitch app on his Xbox, and check upload speed (Settings > General > Network settings > Test network speed); wired is best.
- Do not post multiplayer clips from streams under 3.5 Mbps unless Colton approves the clip after seeing it. Warzone clips at ~3 Mbps are OK (he approved those).

## HOLD (Colton Dec 6: Dec 1-5 streams are "trash", smeared even in Warzone)
- Do NOT clip or post anything from VODs dated Dec 1-5 2026 (2945981558 through 2950643035). The smearing is in Twitch's copy (his upload dropped to ~1.4 Mbps), not fixable.
- Until a new stream passes a visual check (look at frames during fast action: no purple/green smears or big blocks) AND Colton approves a sample, make no new clips. Report "holding: stream quality" instead.
- Already-scheduled posts from Nov 27-30 streams are fine and stay.
- Why (Colton Dec 6): he streamed Dec 1-5 from his mom's house on her Wi-Fi (~1.4 Mbps upload). His home connection was fine (Nov 27-30 streams clean). Resume automatically for any new stream that measures >= 2.5 Mbps AND shows no purple/green smears or large blocks in fast-action frames; mention in the report that clipping resumed. Streams that fail the check stay on hold (likely streamed away from home again).

## UNTIL WED DEC 9 (Colton Dec 6, overrides the "Dec 6-13 new clips only / NO backlog" rule above)
- He's at his mom's until Wednesday (weak Wi-Fi). Clip from the OLD clean streams (Nov 27-30 and earlier backlog, incl. Drive copies): new, never-posted moments only. Still no reposts, no re-cuts of anything already posted. Keep the themed days.
- Dec 1-5 streams (and any stream while he's away) stay on hold EXCEPT clean moments Claude hand-picks with a sharpness check and Colton approves after seeing them. Never auto-post from those streams.
- After Wednesday, go back to newest streams first once a home stream passes the quality check.

## Dec 5 night stream (2950643035) clean picks (Colton reviewed Dec 6)
- APPROVED standalone clip: 15565.2-15597.4 (4 sniper kills, one life, clean). Post as its own clip.
- MONTAGE POOL (solid snipes, not full clips on their own): 8628.9-8660.9 and 16323.6-16344.7 (one life each, clean).
- Lesson: count kills by distinct enemy names in the feed (a feed line stays up ~5 s); deaths = the ~0.5 s fully black respawn screen (mean luma < 8). A standalone streak clip needs 3+ REAL kills in one life; 2 solid snipes go to the montage pool.

## Quickscope montage (Colton Dec 6)
- Quickscope = scope view up <= ~0.8 s (dark scope ring around the crosshair; detector in Claude's scan/scope.py idea: ring luma < 40 and 8+ darker than inside/outside) followed by HIS kill in the feed. Long holds (seconds) are hardscopes: not in this montage.
- Each piece: start ~1.5 s before the scope comes up, end 3 s AFTER the scope drops (Colton: "you cut away" before the kill when pieces ended ~2 s after scope-in). Real time, no music. Merge overlapping pieces into one.
- Only clean (sharpness-checked) footage. Headline says MONTAGE when kills come from different games.
- LAG CHECK (Colton Dec 6: "has a bad lag"): run `ffmpeg -vf freezedetect=n=0.003:d=0.25` on every piece. Reject a piece if a freeze overlaps the action (scope-in to 2.5 s after the shot); a freeze only in the first/last 0.5 s gets trimmed. Weak-Wi-Fi streams freeze often.
- Count kills honestly by eye before telling Colton a number; feed-based counts over-report.
- MONTAGE ORDER (Colton Dec 6: "finish one clip then go to the next, not jump back and forth"): group pieces by game, play each game's pieces in time order, then move to the next game. Never interleave games. Pieces from the same fight that are within a few seconds of each other become ONE continuous piece.
- Run the lag check on the FINISHED montage too; trim any freeze at a piece's edge and re-check.

## KILLS MUST BE SEEN ON SCREEN (Dec 6)
Colton: "that was only one kill in this." The kill feed showed 3 of his lines, but on screen you only see one.
- A kill counts only if the viewer SEES it: enemy in the scope or sights, shot, enemy drops.
- Kill feed lines alone never count (feed lines can land at the death screen or be unclear on screen).
- Before sending any clip, step through it frame by frame and list each visible kill with its time. If fewer than claimed, say the real number.
- Feed check: his line is the GOLD name "MrHype4202325" on the LEFT. Read the killer name on every line at full resolution from the clip itself, never from the death-screen recap. (Dec 6 miss: two kills by teammate "Faze Amor5743" were credited to him.)

## SPEED RULE (Dec 6)
Colton: "the best clips is when i can do this faster unless i do this like 4 or more."
- 3-kill clips: the kills must come FAST (aim: all 3 within ~10 s of each other). A slow triple with long fast-forward gaps is a weak clip.
- 4+ kills in one life: longer gaps are fine (use the Sniper Streak fast-forward format).
- When ranking candidates: more kills first, then shortest time between first and last kill.

## NEW CLIPS ONLY, REPOSTS ONLY FOR BIG HITS (Colton Dec 9)
"From this point on, let's just create new clips and post them... until we have a clip do really, really well, and then we'll only repost the really, really, really good clips."
- Every post is a brand-new clip. No reposts, no re-cuts, no old-account repeats.
- A repost is allowed only for a clip that did REALLY well, and only after Colton picks it. Never repost on Claude's own judgment of "good enough".
- Every new CoD clip goes to TikTok @mrhype4208 + YouTube MRHYPE 420 (titled, never "Untitled") + Instagram @mrhype_420 (Reel). Nothing else goes to the YouTube/IG gaming accounts.

## KILL CLIP TIMING (Colton Dec 9, YouTube hook review)
- Start each piece ~0.5 s before the first shot.
- After a kill, HOLD until the XP pop-up, medals and banners (DOUBLE KILL etc.) have shown (~0.8-1.2 s). He gets satisfaction from the pop-ups/awards: never cut them off.
- After that, keep going ONLY if another kill comes. Misses, waiting, dying = cut.
- Between scoped kills from different clips use a quick through-the-scope transition (circle open from screen center, ~0.25 s) instead of a hard cut.
- Cliffhanger: slow-mo + freeze right before the best shot (collateral), enemies outlined; pay it off at the end of the video.
- No on-screen text until Colton asks for it.
- MATCH CUTS (Colton: "so clean!!"): when going from one clip to the next, cut where his movement and gun position match in both (e.g. running, gun in the same spot) so it feels like one continuous run. Prefer these over any transition. Use the scope circle only between scoped kills.
- KILL FEED MAGNIFIER (Colton Dec 9): on double kills and up, pop a ~1.8x zoom of the kill feed (his MrHype4202325 lines with the weapon icons) in the bottom-left, cyan border, ~1.5 s right after the kills, clip keeps playing (no freeze, no move). Contrast-boost it; skip it when the feed is smeared and unreadable.
- SOUNDBITES (Colton Dec 9): every YouTube video gets his personality: hype/excited/funny mic lines from the same game, game audio ducked under them. Keep out lines about real political figures; bleep swears.

## CAPTIONS: WHO IS TALKING (Colton, Dec 9)
- Never assume a voice is Colton. Check the voice-chat list at top right (speaker icon lit next to a gamertag) and match that name's kill-feed color: cyan = teammate, red = enemy.
- Colton (MrHype4202325): rasta words (red, gold, green), no tag.
- Teammate: cyan words with a "TEAMMATE <gamertag>" tag above.
- Enemy: red words with an "ENEMY <gamertag>" tag above. Enemy trash talk is a great hook, so use it.
- depthcap.py chunks take "role": "me" | "team" | "enemy" and "name".

## MUSIC (Colton, Dec 9)
- Dubstep with drops. Triple kills and collaterals land ON the drop. Find the drop by low-pass (<150Hz) energy jump, then offset the track so the drop hits the kill frame.
- Music sits under game audio (~0.4 build, ~0.75 on the drop), ducks to ~0.13 under any talking, then comes back up.
- Cliffhanger freeze: tape-stop the music (slow + low-pass) through the slow-mo, then silence on the freeze. Save the next drop for the payoff.
- Colton is fine either way: pick the song first and cut clips to its beats/drops, or cut clips first. For long-form, song first is simpler.

## CUTTING TO THE BEAT (Colton, Dec 9: "timing of the songs with the edits is most important")
- Find BPM + beat phase of the track (comb filter on <120Hz onsets). ElevenLabs dubstep comes out at 140 BPM, beat 0.4286s.
- Every clip is a whole number of beats long, so every cut is on a beat. Clip starts 2 beats before the first shot, so shots land on beats.
- Triples / collaterals: put the drop on the exact muzzle-flash frame. Build plays under the kills before it.
- Generated tracks without clear breakdowns: build your own drop by cutting a riser + drop section in, at a clip cut on a beat.
- Ignore XP "10 XP" pop-ups (objective points) and enemy killcams ("KILLED BY") when picking kills.
- clipper/beatcut.py = the body builder used for the first full test.

## OUTLINE FREEZE = TRIPLES + COLLATERALS ONLY (Colton, Dec 9)
- The slow-mo + freeze + wallhack outline treatment is only for triple kills (or better) and collaterals. Doubles get normal cuts.
- The outline never lands in silence: hit it with a bass impact (drop's first hit + echo tail), a 2-frame white flash and a 0.2s shake. On the payoff, a reversed impact swells into the drop on the shot.

## IDEA: SOUNDBITE VIDEO (Colton, Dec 9)
- A video driven by what's being said: Colton's hype lines, teammate lines, enemy trash talk, each with speaker-colored 3D captions, cutting straight into the sniper shots. Needs the full-stream soundbite scan first.

## SOUNDBITE MIX LEVELS (Colton, Dec 9: "turn the music down and the sound bite up")
- Colton wants soundbites LOUD (asked twice). Under any soundbite: music ~0.02-0.03, game/background ~0.05.
- Voice: highpass 180Hz + lowpass 5kHz + compressor (thr -30dB, 6:1, +14dB makeup) then x4.5, limiter at 0.97.
- Then lower everything that is NOT a soundbite by ~3dB (x0.68) so voices sit 9-14dB above the rest. Check with RMS: voice window vs the 2s around it.

## MRHYPE420 CARTOON IN LONG-FORM (Colton, Dec 9: "add my little character from my TikTok videos")
- kit/k0-k8 cartoon (transparent PNGs) sits bottom-right of the 16:9 video, ~360px tall, green "MrHype420" tag under it (same look as TikToks). Kill feed magnifier keeps bottom-left.
- Mouth (k0 closed / k1 open) flaps only on Colton's own lines, from his voice loudness gated to word times.
- Reacts to every big moment with a pop-in bounce: k3 shocked on drops/triples/collateral, k6 smoking + yellow "SMOKED" on clean doubles and one-shots, k8 blank stare during slow-mo/freeze suspense, k2 laughing at teammate/enemy soundbites, k4 hype-yell on slow-mo triple shots.
- Renderer: clipper/montage2/avatar.py (event list -> qtrle overlay, then overlay=W-w-6:H-h+18).

## HYPE SNIPER VIDEOS = the saved skill (Colton, Dec 9)
Colton named this format "Hype Sniper Videos" and saved it as the `hype-sniper-videos` skill. First posted: Collateral Montage v2
(YouTube 16:9 + vertical 1080x1920 for TikTok/IG, files in Mac: Colton Havens Content Bot/MrHype420 Clips To Post/).
YouTube title used: "MW4 Sniper Montage: Triple Kills, Quickscopes and a Collateral | COD Multiplayer".

## GAME STORY VIDEOS (Colton, Dec 10: built from a match report, first one = VOD 2952625718 Game 3)
- Source: clipper/matchreport/ report for one game. Story beats from facts ONLY after checking the kill feed by eye (the report's victim/killer reads can be wrong: Game 3's first kill was rose, the triple was La Popis/Tripleups/Heav3nlyLess, and 2 of the 7 "deaths" were the class menu -> real number 5).
- Structure: cold open = the game's best moment with a drop on the first shot -> result (DEFEAT/VICTORY scoreboard + BEST PLAY banner) -> beats (rough start death montage with red DEATHS counter, first kill, KINGSLAYER, rival kills with kill-feed magnifier, score panel zoom for the stakes) -> payoff replay with slow-mo + slam -> closing line over BEST PLAY.
- Narration: MrHype420 cartoon talking in Colton's cloned ElevenLabs voice "Colton havens" (WCHlmHpIvrEJaYpmgYP7, eleven_multilingual_v2), calm and conversational, one line per beat; use the returned word timings for rasta 3D captions and mouth flaps. Music 0.05 and game 0.08 under narration.
- Scripts: clipper/gamestory/ (build.py, mix.py, avatar.py).

## GAME HIGHLIGHT VIDEOS (Colton, Dec 10: "I want to feel and experience the game", replaces narrated recaps)
Viewer must feel like they're in the match. NO narration/explaining. Per game:
1. Open on the game's BEST PLAY banner if he got it (win or lose).
2. Real-time highlights of that game with hot mics: stack doubles (and better) with single one-shots between, the kill streak (sped up between kills, never cut, STREAK counter), a couple of deaths somewhere in the middle, then the best part (slow-mo on the final shot of a triple+).
3. End on the game's own BEST PLAY replay, played as the game shows it (Game 3: 1272.1-1284.4).
4. Close on the After Action Report (freeze it; it's only up ~2 s) with a MY GAME card: best play, kills, triples/doubles, best streak, quick scopes, medals, result.
- Hold 2 s after each kill (he said cuts were still a tad early) so XP pop-ups and medals fully finish.
- Depth: 3D rasta medal callouts (ONE SHOT, KINGSLAYER, QUICK SCOPE, THREE!), kill feed magnifier, impact hits, cartoon reactions (no talking).
- Only count kills confirmed by eye in the kill feed (Game 3: 10 of 17 found by XP scan).
- Scripts: clipper/gamehighlights/.
- (Dec 10, v2) "You're cutting way too fast, the shots don't line up with the kill feed, I can't tell what's happening":
  - Kill time = the frame his gold line ENTERS the kill feed (shotfeed.py), not the XP pop-up (XP can be 0.5 s early or late).
  - Every kill: 3 s before (see the aim) and 3 s after. No speed-ups; streaks play real time, uncut.
  - Magnifier from kill+0.1 to kill+2.6; callouts at the kill frame.
  - Check the tail for a killcam/death right after a kill (Game 3: died ~0.7 s after the triple) and end before it.
- (Dec 10, v3) "Did we lose the match-cut rule? Is this really all my kills?"
  - MATCH CUTS ARE ALWAYS ON: every cut between clips goes through matchcut.best_cut, searching +-0.5 s around the planned cut (never shortening below 2.5 s after the last kill, never past a death).
  - matchcut.py fix: on .ts sources, put -t AFTER -i (input-side -to/-t read ~2.4x too many frames and returned cut times outside the window).
  - COUNT KILLS FROM THE KILL FEED, not XP pop-ups: gamertag template match + line tracking (gamehighlights/feedtrack.py). Game 3: XP scan found 10, feed found 16 of 17 (5-kill streak, a double, second Luna kill, an early trade). Always compare with the scoreboard kill count.
  - Check for a death right after a clip's last kill inside the rendered clip (red-screen onset), not with single-frame seeks (single-frame -ss on .ts can be ~0.5-1 s off).

## FULL GAME HYPE EDIT (Colton, Dec 10) — clipper/gamehype/
- Full game story order, sniper-montage style: dubstep under everything, every clip a whole number of beats (first kill on a beat), biggest multi-kill shot on the track's drop with flash + shake + slow-mo, Colton's own soundbites from the same stream (none spoken in that game), cartoon, rasta 3D callouts, MY GAME stats card.
- Opening fight: only the quick part (2-3 shots close together). Cut slow kills with long gaps.
- NEVER cut clips with separate -ss seeks into the .ts: each seek lands up to ~1.7 s off, so callouts/beats drift. Extract the whole game ONCE (-ss start -i full.ts -t len -> G.mp4), re-run the kill-feed tracker on G (ftG.py, 30 fps, hits>=36), find death onsets (red-screen ratio) in G, and cut everything from G.
- Game 3 result on G: all 17 of 17 kills found, and the "triple" was really 4 kills in ~6 s (4th at G 297.3, 610 XP, dies 1.3 s later).
- Track too short: concat a beat-aligned second section (N2 from its 13.73 slam) so music runs to the end.
- (Dec 10, v3) Colton: "best clips in the front, the very best in the back, a tease of it in the front" + "kills need to happen faster".
  - Order: TEASE (slow-mo walk into the best shot, cut on a white flash before it lands, "4 KILLS. 6 SECONDS.") -> BEST PLAY banner -> best clips (double, streak) -> rival/Luna kills -> deaths in the middle -> singles -> the full best play at the END -> game replay -> stats.
  - Each kill = its own short clip: 3 beats before the SHOT (just before scope-in, usually 0.4-0.9 s before the feed line) and 2 beats after. Back-to-back kills <1.5 s apart stay in one real-time piece. Streak counter on each.
  - The shot fires ~0.35 s before the kill-feed line: beats and callouts go on the SHOT, the feed magnifier on the feed line.
- (Dec 10, v5) Added: hook line over the tease ("You can feel that drop."), STAKES score push-in before the finish (98-146 LOSING -> "THEY NEED 4 TO WIN"), lock-on FREEZE on the real enemy (dark/desaturated frame, red ring + gold brackets, no AI-invented outlines) with the music faded to silence, the line playing in the silence and a reversed swell into the drop on the shot. No on-screen stat text in the tease (Colton: "we don't need that 4 kills in 6 seconds").
- Vertical v1: full 16:9 frame scaled to 1080 wide over a blurred fill. Small on phones; a tighter crop needs the cartoon/magnifier re-placed for 9:16.

## DAILY GAMING EDITS (Colton, Dec 10 2026)
- Runs daily ~noon MT as a scheduled task. Each run: newest VOD(s) not yet in clipper/gamehype/done.json -> one Hype Sniper Video (hype-sniper-videos skill) if there are sniper kills, and one Full Game Hype Edit (cod-full-game-hype-edit skill) of the best game, both 16:9 + vertical, fresh soundbites from that stream.
- Files: rawfetch.py (whole-VOD 720p .ts), music/N2_dubstep_140bpm.mp3 (drops at 13.73 s and 96.05 s), gamehype/avatar.py.
- Posting: Colton chose "videos + one Mac command": the run sends the videos and copy, puts them in his Mac folder "Colton Havens Content Bot/MrHype420 Clips To Post" if his Mac is reachable, and gives ONE Claude Code command he pastes to post (TikTok @mrhype4208 vertical, Instagram @mrhype_420 vertical Reel, YouTube MRHYPE 420 16:9 with title). The cloud run never posts.
- FILE SIZE (Dec 10): GoHighLevel's media upload rejects files over ~100 MB (the 119 MB snowball 16:9 failed 5 times; a 71 MB re-encode of the same 1920x1080 went through). Deliver every final under 90 MB: libx264 -b:v 8M -maxrate 9M -bufsize 16M for ~70 s, lower for longer videos; check the size before delivering.

## DEC 10 STANDING RULES (override everything above)
- HOUSE EDITING FRAMEWORK for ALL CoD/Warzone edits (clips, montages, full games): see skills cod-full-game-hype-edit + hype-sniper-videos and the FULL GAME HYPE EDIT section. Colton: "they are just so much better."
- NO RECYCLING: no second-chance reposts, no re-cuts of posted clips, no old TikToks (the "N-day-XXk" weekly repeats). Old videos aren't getting views. Every post is a new moment.
- ACCOUNT FIREWALL: gaming accounts (TikTok @mrhype4208, Instagram @mrhype_420, YouTube MRHYPE 420) get ONLY Call of Duty content. Business / podcast / coaching posts must never include them. Any poster that "posts to all connected accounts" must exclude these three IDs: 6afa6587056a1e58e0327c12_..., 6b19e1a86c4e0bea266cb980_..., 6b19da1a52c3a19e51e0d182_... (a business podcast clip went to @mrhype_420 on Dec 10 because a poster targeted every connected account).
- ONE POST PER VIDEO PER ACCOUNT (Colton, Dec 24 2026: "I don't wanna have them scheduled twice unless they're like a long video for YouTube"): never schedule the same file twice on the same account. Daily Clips videos are scheduled ONLY by the Mac poster (never also directly in GHL). The only allowed repeat: a long YouTube video can also go out as a Short/vertical cut. Before scheduling anything, read GHL get-posts (scheduled + published, the 3 gaming accounts) and skip any file already there. Dec 24: 16 duplicate TikTok/Instagram posts (the direct-GHL :15 slots + Knife Rank It 1 at 22:00) were made by scheduling Daily Clips videos both ways; deleted with a Mac command.
- DOPAMINE ON EVERY EDIT (Colton, Dec 24 2026: "From now on, I want all my edits to have the dopamine added on it... even if they follow other styles or they're just other clips... I like it the best"): every CoD edit, whatever the format (hype edit, kill reel, journey, Rank It, story clip, montage, nightly clip), gets the Sniper Montage K5 hit stack on every kill: 1-frame white flash, camera roll (alternating +/-6 deg), anamorphic flare, 15% punch zoom, colour split, bass hit + chime; a slow-mo one-shot HOOK with the N2 slam on the shot; slow-mo + replay only on the hook and collaterals, everything else real speed; quick whip between plays, never inside a play (ONE TAKE RULE). Code: ytlong.py fx (K5 branch) for montages/Shorts; rankit.py k5_hit() does the same per panel (added Dec 24). For other builders copy those values. Do NOT re-edit videos already made (Colton: "You don't need to redo the videos you have, just from now on").
- KILL FEED MAGNIFIER STAYS (Colton, Dec 24 2026: "one of the things missing from these new edits is the highlighting kill feed... in slow motion you can't tell that they're double kills"): every multi-kill and collateral in every edit shows the game's own kill feed enlarged (cyan border) from the first hit to the end of the play, and during the replay it holds the feed after the last kill so every line is readable. ALL VIDEOS (Colton Dec 24: "let's do it to all videos"): ytlong.py (montages, Shorts), cine3.py (K5/K3 style tests, per play: "feed", "collateral": true for one-shot doubles) and rankit.py (small, top-right corner of each live multi-kill panel, 360 px wide: Colton Dec 24 "make those kill feeds a little smaller" on comparison videos; "collateral": true / "feed" per panel) do it automatically; hype edits, kill reels, journeys and nightly clips must add it too (engine e["mags"] or the ffmpeg crop+overlay in dec22_matchcut_montage/sample7.py). ytlong.py does it automatically (FEED_MP box 0,360,360,480 at 720p for MW4 multiplayer; set "feed": [x0,y0,x1,y1] per play for Warzone/other HUDs; check one frame that the lines are inside the box). Other builders: engine e["mags"].

## DAILY GAMING EDIT Dec 11 (VOD 2955678543, Game 1 Domination on Ministry, WON 200-187)
- Built: Full Game Hype Edit "collateral finish" (gamehype/dec11_ministry/: build.py, post.py, compose.py). Finish = collateral double at G 381.03 (Hollow Boomajj + Surface Hoar), Colton on mic: "double kill" 382.24, "Collat" 384.9; hook line "Let's go get a quad feed" 51.4.
- rawfetch.py needs a number for the end (use 99999), not END.
- Hugging Face can 429 the faster-whisper model download: wait ~20 s and retry.
- Feed tracker: the gamertag template from another stream missed most kills on this one (beige walls pass the old hue 15-35 mask; his name pixels are hue 8-28). Faster path that worked: shot onsets from the game audio (10 ms RMS jump > 6 dB) + one frame at shot+0.6 s to read the XP pop-up/medal, plus 0.25 s feed strips around multi-kills. Shot times go straight on the beat (no -0.35 shift).
- Red-screen death detection gave 0 on this stream (hit screen is dark, not red). Find deaths by eye on 0.2 s strips.
- Colton's reaction lines inside the game mix were ~10 dB under the drop: cut them from G as their own compressed soundbites (r_*.wav) and duck game to 0.12 under them.
- compose.py is the missing last stage (concat, depthcap, cartoon, mix, 8M-capped 16:9 + vertical); both finals ~40 MB.

## DEC 12 STANDING RULE: mrhype420.com CALL TO ACTION ON EVERY GAMING EDIT
Every finished MrHype420 edit (Hype Sniper, Full Game hype edit, daily clips/shorts, any CoD video) gets the
mrhype420.com call to action before it is delivered or posted. Run as the LAST step, after compose:
    python3 clipper/gamehype/cta.py final_16x9.mp4 final_vertical.mp4
It writes final_16x9_cta.mp4 and final_vertical_cta.mp4. Those are the files to deliver and post.
- "PLAY WITH ME: MRHYPE420.COM" sits under the green MrHype420 tag for the whole video.
- A 2.5 s end card plays AFTER the video (never cuts the last reaction): WANT TO PLAY WITH ME? /
  MRHYPE420.COM (green) / rasta stripe / GET MY GAMERTAG / laughing cartoon (kit k2).
- Both outputs must stay under 90 MB (the script checks).
- Nightly clips (render-clips workflow -> render_plan.py -> render_clip.py) get it automatically: render_clip.py
  draws the tag line under the game and appends the same card via `cta.do(out, True, add_tag=False)`.
- New track: music/sneaky_1.mp3 (playful sneaky bed, no drop) for hide/sneak/defuse plays; keep it quiet so game sounds lead.


## SOUNDBITE VAULT (Colton, Dec 12 2026)
Every line other players say (teammates, enemies, lobby) gets saved so any line can go on any clip
(Colton: a line does NOT have to match the clip it came from; it's fine if it sounds like it's about that kill).
Speaker = the in-game voice-chat tag (speaker icon + gamertag, found anywhere on the right of the screen with
vault/tpl.png template + tesseract). MrHype4202325 shows up there too when Colton talks, so that tag = Colton.
The resemblyzer voice score is NOT reliable (no clean split); use the on-screen tag.
Pipeline per stream (run ONE heavy step at a time: 8 GB memory limit, whisper on a 2 h file OOMs):
  python3 vault/trc.py a_VOD.wav trn_VOD.jsonl        # chunked base.en, quiet voices boosted
  python3 vault/classify.py VOD trn_VOD.jsonl          # lines + mood tags
  python3 vault/speaker2.py VOD v_VOD.ts               # gamertag per line from the screen
  python3 vault/canon.py; python3 vault/build_vault.py; python3 vault/retext.py   # clean tags, cut mp3s, small.en text
(paths inside the scripts point at /tmp/vault; adjust if you move them). Vault lives on Colton's Mac in
"Colton Havens Content Bot/MrHype420 Soundbite Vault" (vault.csv + clips/). Note: the Shotgun Night line
"Get the f*ck outta here" (VOD 2956101972 ~1182 s) was said by Butch coolidge, not Colton.
## DAILY GAMING EDIT Dec 12 (VOD 2956703804, Warzone Resurgence on Zodiac, VICTORY, 22 kills, 7.67 K/D, 9,528 damage)
- Built: Full Game Hype Edit "22 kill win" (gamehype/dec12_resurgence_win/: build.py, post.py, compose.py, feed.py). G = VOD 945-1745.
- Finish = HEADSHOT ELIMINATION on AERIALZ1337 at G 786.95 (120 XP pop 787.2), final squad wiped ~792 by the team, VICTORY 793.8. Colton's kill was the headshot, not the very last elimination: never caption it as "game-winning kill".
- Warzone kill feed: his name is TEAL on the LEFT (x 18-106, y ~400-470 at 720p). Template match (feed.py, 10 fps, score>0.65) finds the fight clusters; shoe icon = down, skull = elimination. Read lines by eye on 2x feed crops (sheet.sh style: full frame over feed zoom).
- Top-right "10" under the people icon is squads/players left, not his kills. VICTORY screen row = his own KILLS / K/D / DAMAGE / CONTRACTS / WINSTREAKS.
- Speaker check in Warzone: a speaker icon appears right of the name in the squad list (bottom-left). HAVENS07's headset icon is static, ignore it.
- Colton talked mostly to family off-mic this stream; usable real lines: "Oh, what a great day." (G 435.8), "That's great. I like that." (413.9), "Oh, what happened?" (542.4). Whisper base.en with VAD merged the whole stream into giant segments: use small.en in 30 s chunks on G.
- Don't name a timeline clip a.mp4 (the stats card uses a.mp4 and overwrote it). Soundbites needed extra gain (x1.4-2.6) to sit ~8 dB over the game here.
- Stream bitrate ~2.8 Mbps (Warzone, looks clean).

## DEC 12 MIX SHIFT (Colton, Dec 12 weekly review: "Ok sounds good")
Why: week ending Dec 12, Dec 10 (collateral sniper montage + snowball Full Game Hype Edit) got ~5 likes per post;
clip-only days got under 1. GHL per-post numbers were not syncing, so this is a day-level read: recheck each week.
- **Nightly 5 clips = 3 sniper / multi-kill gameplay + 2 personality.** Sniper/multi-kill = confirmed sniper downs,
  collaterals, doubles, triples, quads (SMOKED meme where it fits). Plain single-kill gameplay is last pick.
  Personality stays at exactly 2 (best rant/roast/hype of the night). Stranger test still applies.
- **Daily montage:** themed days stay as locked Dec 4. When a day's theme has no fresh material, fall back to a
  sniper montage (one-shots or headshots), not another style.
- **Daily gaming edits task:** the Full Game Hype Edit / Hype Sniper vertical goes to TikTok every day one is built.
- **Weekly repeats are OFF (Dec 10 rule)** but "N-day-XXk" old TikToks were still posted Dec 10-12 and queued for
  Dec 13 + Dec 14 at 10:00 MT by the poster account (createdBy 6a0bbc6c...). Colton (Dec 12): leave those two queued
  posts alone, just don't repost old TikToks after that. Never schedule an "N-day-XXk" file, and don't delete
  already-queued ones.

## THE MOMENT MUST BE IN THE CLIP (Colton, Dec 13 2026 — overrides anything above)
Why: 2026-12-12_called_my_own_best_play posted with ~25 s of "I think I got best play... come on best play" buildup
and ended on the BEST PLAY banner, before the replay (the replay had been used in the hype edit). Colton: "you need
the moment in the clip, not just the sound bite... I wanna avoid clips like that."
- If his line is ABOUT a moment (best play, a shot, a kill, a clutch, "clip that"), the clip must SHOW that moment.
  Never end a clip before the thing he's talking about. Banners/announcements (BEST PLAY, VICTORY, medal) are not the
  moment; the replay / the shot is.
- Max ~5 s from the clip start to the first real action. No long buildup, waiting screens, menus or walking.
- Lines and moments are often far apart (the line comes way before or way after: "clip that" 20 s later, best-play
  talk over the scoreboard, a replay shown a minute later). Then JOIN them: cut out the dead time and put the line
  right next to the moment (line just before as the setup, or just after as the reaction). Both pieces from the same
  stream, each piece real time, each piece still starts just before the shot. Use the no-music montage format
  (kill montage v2: pieces with "words" + "post", "music": false) and test-render it before pushing.
- If the moment can't be shown (already used in a hype edit, not on screen, cut off), skip the clip. Never post the
  line or the buildup alone.
- Check before every plan: "Does the clip contain the payoff the line promises, within ~5 s of starting?" If no, fix or skip.

## SOUNDBITES MUST ADD TO THE CLIP (Colton, Dec 13 2026, after the snowball + "You're in my lobby" join)
"Make the soundbite related to or enhance the clip." The lobby line was really him talking to his brother, so it
didn't go with the snowball kill (clip was still fine).
- A joined soundbite has to fit what's on screen: a hype line, a reaction, or someone reacting to that kind of play
  ("Geez, you killed me too fast", "Dang it", "Let's go", trash talk at the enemy). If it doesn't add to the moment,
  pick a different line or no line.
- Do NOT skip party / brother / lobby talk in general. Sometimes it's the best part: a back-and-forth between him and
  his brother, or people talking crap in the lobby, can be the WHOLE clip on its own (when their voices are on the
  stream audio and it lands for a stranger).
- This replaces any older rule that skips two-sided conversations just because they're conversations: judge by
  whether it's good and whether the viewer can follow it.

## MUTED VOD STRETCHES (Dec 13 2026)
Twitch mutes stretches of a VOD (copyright audio): those HLS pieces are named `NNN-muted.ts` and have NO sound at all
(no game, no voice). The Drive backup comes from the same VOD, so it's silent too. A Dec 13 clip
(close_range_double_haha_nice, VOD 2956703804 ~3450) went out with no sound for its first 5 s because of this.
- `twitch_fetch.py window` now refuses any window that touches a muted piece (set ALLOW_MUTED=1 only to inspect it).
  So previews and renders fail loudly instead of making silent clips: pick another moment.
- Before planning a stretch, a quick check: `python3 -c "import twitch_fetch as tf; print([f['start'] for f in tf.playlist('VOD','720p')[1] if 'muted' in f['name']])"`.

## DAILY GAMING EDIT Dec 13 (VOD 2957740272, Search and Destroy night, theme edit "ninja defuse + game winner")
- Stream = 4 finished S&D games (Cachette W 6-2, Shoothouse W 6-5 with 11 kills, Game 3 L 3-6, Game 4 W 6-4) + an unfinished 5th. MW4 HUD.
- Built: gamehype/dec13_snd_clutch/ (build.py, post.py, compose.py, xpscan.py). Regions cut ONCE from full.ts into R/<name>.mkv (30 fps) and every cut taken from those, not separate .ts seeks.
- Moments: Shoothouse quick scope + 3 kills in ~5 s at critical health (DOUBLE KILL medal); Game 3 NINJA DEFUSE (1000 XP, 2 vs 2, BOMB DEFUSED) with Colton on mic "Let's go buddy" / "Let's go clip that" (tag MrHype4202325 lit); Game 4 match point, game-winning one-shot on TexasSniper (on a 5 kill streak), VICTORY, teammate EJ-ordan "Let's go", Colton "Let me check this kill out, it's pretty sick".
- MW4 kill finder that worked: yellow XP pop-up in the center crop (x560-860, y280-360 at 720p; hue 15-38, sat>90, val>190, >150 px) -> candidate list -> confirm each by eye on feed+center crops (snowy/yellow maps give many false hits). Kill feed = left side, y ~380-450 at 720p.
- Dropped the Game 3 1v5 one-shot: the enemy drop is not clearly on screen (KILLS MUST BE SEEN rule).
- Unused but strong for the nightly clips: Colton "Make sure you clip that ninja defuse" (VOD ~2291) is about the defuse already used here, so skip it.

## DAILY GAMING EDIT Dec 14 (VOD 2958577219, Game 3 Domination on Kill Block, VICTORY 200-155, 33 kills, BEST PLAY)
- Built: gamehype/dec14_killblock_bestplay/ (build.py, post.py, compose.py, xpscan.py). G = VOD 1000-1745, extracted once.
- Best play = one 6-kill life. The game prints its own kill counter under the MW4 card (bottom center, "1ST KILL" ..
  "6TH KILL"): use it to count a life's kills instead of guessing from XP pops (two XP pops here were not kills).
- Colton spent most of this stream talking to his AI about business (off-topic), so only short game lines are usable:
  "Oh no, I sneezed right when I got that kill, that's crazy" (G 285.5), "Oh my god!" (589.5, death),
  "Play the game, baby!" (695.1), "Then I got one more." (718.9), "Yeah!" (704.4). All with MrHype4202325 tag lit.
- small.en without VAD hallucinates "death of death" over game noise: use medium.en with vad_filter on short windows.
- Same day: VOD 2958701826 (2 Domination defeats) and 2958722806 (S&D defeat 3-6) were skimmed only, nothing strong; marked done.
- Ran in ~35 min: 1 edit (not a big day: other games were defeats, game 2/4 BEST PLAY went to enemies).

## FULL GAME KILL REEL (Colton Dec 15 2026: "Love it!! When I have games that have 10 kills or more let's do this")
Standing format for EVERY game where the end screen (placement / VICTORY / After Action) shows 10+ kills for him.
Approved example: VOD 2958802160 Rebirth Resurgence, 19 kills, 4TH PLACE -> gamehype/dec14_rebirth_19kill/
(build2.py = pieces/captions/cartoon/audio, build3.py = kill windows + counter + slow-mo, build4.py = hard cuts + drop,
build5.py = airstrike + music; FINAL = v5, 3:57). 16:9 for YouTube MRHYPE 420 only (not TikTok/IG).
Order and rules (from Colton's 5 rounds of notes on that video):
1. HOOK ~15-20 s: 3 of the best moments of the game, real time, best last (multi-kill, sniper down + his hype line,
   snowball/odd-weapon down + his line). Title on the first piece: "MY <N> KILL <MAP/MODE> GAME" / "THE FULL GAME".
   Never put a weak/messy kill in the hook. Never open on the placement/stats screen.
2. THE DROP ~10 s real time (so viewers know the game started). Skip the lobby/plane talk.
3. Then ONLY the fights: each kill window = ~3 s before the first shot -> ~2 s after the last down/kill; windows less
   than 3 s apart merge. Everything else is CUT (hard cut, no fast-forward). His real lines play whole.
4. KILL COUNTER top-right ("KILLS" + big yellow number) ticking on each of HIS eliminations from the kill feed
   (his gamertag on the LEFT, no down/shoe icon after the weapon icon = elimination; shoe icon = down). Read every
   kill by eye on feed crops (feedscan.py + 1 fps crops). If fewer kills are visible than the end screen says, the
   counter stays honest and jumps to the game's total on the stats screen; tell Colton the visible count.
5. SLOW-MO (0.5x) on multi-kill finishes (doubles/triples) and standout finishes (e.g. snowball triple).
6. Killstreaks he calls in (airstrike / bombing run banner with his name): show the call-in + an "AIRSTRIKE!" callout,
   and kill-feed magnifier on the killstreak downs/kills ("AIRSTRIKE KILL!").
7. House framework throughout: his lines boosted ~7-11 dB over the game, 3D rasta captions (swears starred),
   DOWN!/DOUBLE! callouts on the shot, kill-feed magnifier on multi-kills, MrHype420 cartoon reacting (SMOKED on
   sniper downs), PLAY WITH ME tag + mrhype420.com end card.
8. MUSIC: N2 dubstep bed under everything (~0.30), ducked to ~0.04 under his lines, first drop on a hook kill,
   fade out before the end card.
9. End: his last fight -> death/placement screen with his own line about the game -> end card.
Deliver: 1080p master under 400 MB (chat upload limit; ~5-6 Mbps) for direct YouTube upload + 720p 2-pass copy
under 90 MB for GoHighLevel. Drive connector can't upload files over ~7 MB, so deliver in chat.
Detection kit: scan.py (yellow banner onsets = ENEMY DOWNED / TEAMMATE / killstreak banners), feedscan.py (his
gamertag lines + shoe-icon white-pixel test), medium.en word timings in short windows (small.en drifts).
Note the game in ledger.json vods.<id>.note ("FULL GAME kill reel built, VOD a-b") so the reel is never rebuilt. Do NOT block the whole window in "clipped": Colton (Dec 15) wants vertical TikTok clips cut from every kill-reel game's best moments too (triples, snowball/odd-weapon finishes, his lines), like plans/2026-12-15.
Before building one, check ledger.json vods.<id>.clipped: a game already marked "FULL GAME" is done (VOD 2958802160's 19-kill Rebirth game, VOD 1893-2545, is done: v5 delivered Dec 15). Never build it twice.

## MULTI-KILL HUNT + POOL (Colton Dec 15: "you should always be looking for triple kills... every day, and organizing" + "triple kills and double kills and one shot kills or one shot downs. These can all be used later")
ONE-SHOTS go in the pool too: any single shot that downs or kills (sniper / marksman; ONE SHOT ONE KILL medal, or the
mag count drops by exactly one and the down/kill banner follows within ~1 s with no earlier hit on that enemy). Log them
in ledger.json "oneshots": {"vod","game","t_shot","t_down","victim","weapon","down_or_kill","headshot":bool,
"his_line","used_in"}. Clean one-shots + his line can be clips; the rest feed sniper/one-shot montages and kill reels.
Every nightly run, for EVERY new stream (not just the clip candidates):
1. Scan the whole stream for multi-kills: yellow banner onsets top-right (gamehype/dec14_rebirth_19kill/scan.py on the
   stream, 4 fps) + his kill-feed lines (feedscan.py: his gamertag on the LEFT; shoe icon = down, no shoe = kill).
   Multiplayer: his gold/teal name in the feed + medals (DOUBLE KILL / TRIPLE KILL / KILLCHAIN). Check each by eye.
2. Log every double, triple, quad, squad wipe, collateral and killstreak (airstrike/bombing run) multi-down into
   ledger.json "multikills": {"vod","game","t_first","t_last","n","kind","victims":[..],"weapon","his_line":"text + VOD
   time or null","used_in":null}. Fill used_in when a clip/montage/hype edit/kill reel uses it.
3. Triples and better ALWAYS become a clip (they come first, ahead of the 3-clip quota's other picks): one continuous
   window if he talks during/after it; otherwise join his best real line about it from the same stream (Dec 13
   "moment must be in the clip" join format). No line at all -> still clip it with callouts, and say so in the report.
   Doubles are clips when they are fast (<=10 s, SPEED RULE) or have a line; the rest stay in the pool for montages.
4. Report a one-line tally per stream: "Multi-kills: X doubles, Y triples, Z quads, W one-shots (pool now N unused)".
Backfill (Dec 15): scan_multikills.py + .github/workflows/scan-multikills.yml scanned 50 streams (Twitch + Drive
copies) in parallel; candidates in scan_results/2026-12-15_backfill.json (ledger "scan_pool"). Nightly runs: pull
unused verified-by-eye triples+ from that pool when a night has no fresh triple. New scans: push
clipper/scanjobs/<name>.json {"vods": [...]} and download the scan-<vod> artifacts.

## POOL CLIPS + POOL MONTAGES (Colton Dec 15: "these can be their own clips then montage clips of a few all together")
From the scan pool (ledger "scan_pool" -> scan_results/2026-12-15_backfill.json) and ledger "multikills"/"oneshots":
- OWN CLIPS: every night, if no fresh triple came from the new stream, make 1 clip from an unused pool triple-or-better
  (best first: fastest span, most downs, has his voice). Check it by eye first (contact sheet in the scan-<vod>
  artifact, or a preview window + kill feed): real downs, his downs, count right. Voice rule: use his line from that
  fight if there is one, else join his best real line about it from the same stream, else callouts only (say so).
- MONTAGES: on MULTI-KILL MONDAY and TRIPLE THREAT THURSDAY (post days, Mountain time) add 1 montage of 3-4 pool
  triples (each one fight, played whole, real time, from different games; kill montage v2 format: no music, his line
  at least every 3 kills; headline "<DAY NAME>\nTRIPLE KILL MONTAGE"). On SNIPER FRIDAY a montage of 4-6 verified
  one-shot downs from "oneshots" (check the mag count drops once). Montages count toward the night's 3-5 clips.
- Mark verified + used_in in the pool for everything used; never use the same multi-kill twice within 2 weeks.

## DAILY GAMING EDIT Dec 15 (VOD 2959458530, Casual Resurgence on Zodiac: 2ND PLACE 17 kills, then VICTORY 11 kills)
- Built: hype edit "won the game with a snowball" (gamehype/dec15_snowball_win/) + 2 Full Game Kill Reels (gamehype/killreel/).
- NEW: killreel/reel.py is a config-driven kill reel builder: `python3 reel.py g1 plan` prints the windows, `python3 reel.py g1`
  renders. cfg.py holds one dict per game (title, hook, calls, ticks, lines, bleep, mags, slow, stats). It replaces editing build2-5 by hand.
- KILL COUNT RULE (matched the end screen exactly in both games, 17 and 11): the game's KILLS number counts enemies HE downed
  (or killed outright). Finishing a teammate's down shows ELIMINATION XP and his name in the feed but is NOT in KILLS
  (After Action: eliminations 12 = kills 10 + assists 2). Call those "FINISHED!" and do not tick the counter.
- Magnifier goes bottom-left (overlay 24:H-h-24, crop 560:160:0:562 at 1080p). At 24:330 it covered the 3D callouts.
- 2 CPUs: extract G with -preset ultrafast; run reels in the background with nohup (10 min command limit); do not run two
  encodes at once at the end. Whole run ~1.5 h for 3 videos.
- Skipped by rule: VOD 2959549470 (593 s, under 10 minutes). VOD 2958962421 still owes 3 kill reels (see ledger note): not in done.json.
- N2 music gaps: the track is near silent at 57-67 s and ends at ~104 s. With the finish on the 96.05 drop, play 13.73 s onward for
  the first ~21 s, then jump to the build (see dec15_snowball_win/post.py, NB), and loop back to 13.73 about 16 beats after the drop.
  Check with a 0.5 s RMS pass; swap.py replaces only the audio in finished files.

## SHOW THE WHOLE STORY (Colton, Dec 15 2026, overrides anything above) — every clip, nightly clips included
About 2026-12-15_airstrike_look_at_me_wiping: "First of all you didn't show that I sent an airstrike and then you didn't show the
kill feed so it looks like I just got one kill and then I celebrated. You have to put in the full context of the clip for the
clips to make sense, not just me shouting and then I'm excited about things."
1. CAUSE -> RESULT -> REACTION, all on screen. If the clip is about an airstrike / bombing run / killstreak / trap, it must SHOW him
   calling it in (marker in hand + the game's "BOMBING RUN <his name>" banner), then the kills, then his line.
2. The viewer must be able to COUNT the kills he's celebrating. Kills that happen off screen (airstrikes) or 2+ kills: blow up the
   kill feed while the lines are there. The nightly 720 crop cuts off the kill feed AND the top-right banners, so nobody ever sees them
   unless you add a "zooms" entry.
3. Setup and kills far apart? Join them with "pieces" and cut the waiting. Never drop the setup to save seconds.
4. Before rendering, watch it muted as a stranger: what did he do, how many did he get, why is he hyped? If any answer is missing, fix it.
render_plan.py now takes "pieces" (joined windows), "zooms" (box "feed" or "banner") and "bleep". Example:
gamehype/dec15_airstrike_fix/plan.json (the fixed airstrike clip). Not in plans/ on purpose: it is not queued to post.

## OLD STREAMS ARE IN (Colton, Dec 15 2026, overrides "new streams only" / "NO backlog" rules above)
"Go back to older streams and find cool moments from there too. Doesn't have to just be from the new stuff."
- Unused moments from ANY stream since Nov 16 are fair game for hype edits, montages and clips. Still never re-post a finished video
  and never reuse a moment marked used_in or inside a "clipped" window.
- Pool: scan_results/2026-12-15_backfill.json. The scan OVERCOUNTS (it counts TEAMMATE DOWN banners too: "5" was 3, "4" was 2).
  Read victims from the kill feed before any number goes on screen. Verified ones go in ledger "multikills".
- Getting footage Twitch deleted: push clipper/fetchjobs/<name>.json {"windows":[{"vod","start","end","name"}]} ->
  fetch-windows.yml saves the windows as an artifact ("windows", 7 days). Full 720p with sound.
- First one: gamehype/dec16_old_sniper_13 (13 sniper downs from 4 fights, finish = no-scope, his line "So the shots are hitting there").
- WATCH FIRST (Colton, same night): "I want to watch some of these before we post it." Send videos to watch, say nothing posts until he OKs it.

## FINISHED EDITS GO TO GOOGLE DRIVE (Colton, Dec 15 2026: "Put them in Google Drive, I don't want these going only to my Mac")
- Every approved edit: push clipper/drivejobs/<name>.json {"folder":"Approved Videos","sub":"<dates>","files":[{"name","url","sha256"}]};
  drive-upload.yml saves them to <stream archive folder>/Approved Videos/<sub>/ and checks size + checksum.
  url = public link from Higgsfield media_upload + PUT + media_confirm. Name files by post day and account.
- NEVER put hype edits / kill reels in "Daily Clips": the Mac poster auto-schedules whatever it finds there (double posts).
- In the Mac post command give the direct links, so nothing has to be downloaded by hand.

## KILL LIBRARY LABELS ARE NOT RELIABLE (checked by eye Dec 15 2026, after Colton said many "triples" are not triples)
Drive "Kill Library" is made outside this repo (no write access from here). 14 files in "Triple Kills", only 5 real:
- REAL (3 enemies): 2956337061 00-16-01 (labeled QUAD, is 3), 00-43-56, 01-20-33 (last alive, 1v2); 2924608207 02-30-44; 2929897580 00-57-49.
- 2 enemies: 2956337061 01-32-11 (collateral), 2926711016 00-14-19. 1 enemy: 2924608207 00-25-42 + 01-41-47 (labeled 5X), 2926711016 00-10-34,
  2929897580 00-34-12 + 02-24-51. NONE: 2924608207 00-54-26 + 01-39-23 (he is downed and pinging).
Why: it counts ping lines ("Danger!", "an enemy"), counts one victim twice (down + finish, or a misread name), and counts teammates' kills.
Doubles likely have the same problem. Always read the kill feed yourself; count DIFFERENT victims on HIS lines only.
- Scan pool part 2 (Dec 16): scan_results/2026-12-16_missed_streams.json = 6 older saved streams the first scan missed (2924509352, 2924608207,
  2926195809, 2926401218, 2926711016, 2929844026) + the 3 newest. All saved streams are now scanned once. Still candidates only: check by eye.
  The scan also MISSES some (VOD 2959458530: it found 5 multi-kills, the hand check for the kill reels found more).

## NIGHTLY NOTES Dec 16
- scan_multikills.py MISSES multiplayer collaterals: it skipped the best moment of VOD 2959779910 (7 kills in 15 s, three of them with one
  bullet, 4351-4366) because there is no "TRIPLE KILL" text on them. For multiplayer also run the yellow XP pop-up scan (xpscan.py) and read the
  kill feed (crop 360x110 at 0,390) around every hit: 2+ gold "MrHype4202325" lines with a gold bar on their left = multi-kill.
- `python3 voicetag.py local_720p.mp4 START END` prints when his voice-chat tag is lit (works with -c copy .mp4 of the raw .ts). Use it before
  giving Colton any line. If it never lights, his mic was off: the talking is teammates.
- render_plan.py got two options: "boost" (his line louder, default ~7 dB, limiter after) and "covers" (show other footage from the same VOD
  over a black loading screen while he keeps talking).

## DAILY GAMING EDIT Dec 16 (VODs 2959779910 + 2960082655: MW4 multiplayer only, his mic off)
- Big day: 2 hype edits + 3 Full Game Kill Reels (Stay Frosty 37 kills, Snowball Fight 15, Shoot House 13). The 10+ kills rule counts multiplayer
  scoreboards too. Work folder: gamehype/dec16_frosty_snowball/.
- MULTIPLAYER KILL COUNT THAT MATCHED THE SCOREBOARD EXACTLY IN ALL 3 GAMES (37, 15, 13): xp.py (10 fps: yellow XP pop-up x620-760 y300-335 + his
  name in the feed) then xs.py (sheet of feed + pop-up + the killed-player card at x490-790 y600-690). The card prints "1ST KILL", "2ND KILL".. for
  the life, so count cards, not pop-ups. 100-440 XP pop-ups with KILL = kill; 10/20/25/50 XP = assists and medals. One-bullet multi-kills: read the gold-bar lines.
- NEW: gamehype/dec16_frosty_snowball/hype.py is a config-driven hype edit builder (`python3 hype.py sniper` reads hype_sniper.json): tease, banner, kill
  clips on the beat, freeze, drop, card, captions, cartoon, mix, 16:9 + vertical in one run. Copy a json, change the times. hchk.py NAME = check sheet + RMS.
- killreel/reel.py: new keys "team" [[gamertag, "WORD@a-b .."]] (real teammate lines, cyan), "clean" [[a,b]] (no cartoon/counter over the BEST PLAY banner);
  a callout fired in a short slow-mo piece now holds into the next piece (before, it flashed for 0.4 s).
- Sniper shots sit ~0.13 s before the XP pop-up; snowball hits ~0.03 s before it.
- Borrowed lines (his voice tag lit): VOD 2957978413 3243.4-3246.0 "Let's go! You see that shot, dude?"; VOD 2958802160 3018.6-3023.8 "I just downed him.. the
  f***ing snowballs. That was hard, that was hard, dude." VOD 2956337061 337-341 "Should I snipe? They're bad. I'm gonna snipe" is NOT Colton (HotBox4reel / PapaBear).
- YouTube day slots: check the GHL calendar first (the read tool works in the cloud). Dec 16-19 were already full, so these were planned from Dec 20 on.
- Start background jobs as `(setsid nohup cmd > log 2>&1 </dev/null &)`; never run the same job twice, two copies write the same G.mp4 and break it.

## NIGHTLY NOTES Dec 17
- Streams under 10 minutes still count: VOD 2959549470 (593 s) was skipped by every task and had a 30-kill Domination win with his mic on. Log every VOD
  that `twitch_fetch.py list` shows and the ledger does not have.
- make_montage.py (no-music format) got per-kill "cut" (start a new piece: his line after dead time), "bleep", "boost" and "zooms", same meaning as in
  render_plan.py. Example: plans/2026-12-17/5_triple_threat_thursday_montage.json.
- Finished plans that did not fit tonight's 5-clip limit: clipper/plans_queue/2026-12-18_ready/ (both test-rendered, look good). Move them to
  plans/<date>/ and change the date in "name" and the number in the filename.

## DAILY GAMING EDIT Dec 17 (VOD 2958962421, the Dec 14 evening stream that still owed 3 kill reels; no stream newer than Dec 16)
- Built: hype edit "bought me back, 1v3 for the win" + 3 Full Game Kill Reels (Rebirth 14 kills VICTORY, Zodiac 11 VICTORY, Zodiac 10 2ND PLACE).
  Work folder: gamehype/dec17_rebirth_clutch/ (cfg.py = the 3 reel configs, hype_clutch.json).
- KILL COUNTER FROM THE GAME ITSELF (Warzone): the top-right HUD prints squads left / players left / HIS KILLS (skull icon). hud.py G out.jpg t1 t2 ..
  makes a sheet of it. Read it just before and after every fight: exact tick times, and it matched the end screen in all 3 games (14, 11, 10).
  It ticks on the ELIMINATION, not the down. While SPECTATING it shows the teammate's number, not his. Downed enemies who bleed out tick later, off screen.
- Same HUD proves a clutch: 2 squads + 4 players left + all 3 teammates with the skull = a real 1v3.
- Always read the lines AFTER a win too: his best lines about the last fight came 3-20 s after VICTORY, over the cutscene.
- dec16_frosty_snowball/hype.py: new clip type ["say", start, beats, bite, offset] (his line over its own footage), "big2" (extra callouts inside the slow-mo
  finish), "tail_mag_end" (stop the feed magnifier before the VICTORY screen).
- killreel/: the Dec 15 copies of ev.py and sheet.py had swapped names, fixed (ev.py G = feed + banner sheets, sheet.py = frame sheets). scan.py needs a
  name template from the stream itself (clean frame with his line in the feed).
- STILL OWED: VOD 2959549470 (593 s, 30-kill Domination win). The daily task skips streams under 10 minutes, so it is not built.

## DAILY GAMING EDIT Dec 18 (VOD 2958802160, the Dec 14 afternoon stream; no stream newer than Dec 16)
- It was never in done.json because the 19-kill Rebirth game was built by hand Dec 14-15. Checked the other 5 games by end screen:
  4TH 6 kills (7 deaths, no multi-kill), 4TH 2, 10TH 2, 7TH 2, 10TH 0. Nothing strong outside the used game: no hype edit, no new kill reel. Marked done.
- yt-dlp was missing in the cloud box: pip install --break-system-packages yt-dlp before twitch_fetch.py list.
- Fast skim of a whole VOD: ffmpeg -skip_frame nokey -i full.ts -vf "fps=1/20,scale=320:180,tile=6x6" (full decode of 70 min times out the 2 min shell limit).
- HUD kill sheet for a whole game in one pass: -vf "fps=1/15,crop=100:40:1165:25,scale=200:80,tile=8x7" on the 720p .ts. Ignore values while dead/spectating.

## MULTI-KILL MONTAGES (Colton, Dec 18 2026: "We have a ton of triple kills and double kills, just put them to montages")
- When a day has no strong new stream, build montages from the pool instead of building nothing.
- Built: TRIPLE KILL MONTAGE (12 fights: 10 triples + 2 quads, 16:9 for YouTube, ~3 min; vertical = best 6, 85 s) and
  DOUBLE KILL MONTAGE (6 doubles, 16:9 + vertical, 47 s). Work folder: gamehype/dec18_multikill_montages/.
- local_montage.py runs make_montage.py's no-music montage on windows already on disk (fetch-windows.yml artifact for
  Twitch-deleted VODs; it reads windows from SOURCES.json). h16.py makes the 16:9 cut from the kept raw.mp4 + spec.json.
- The vertical montage (render_clip.py) already has PLAY WITH ME + the mrhype420.com card: do NOT run cta.py on it again.
  cta.py now lowers the bitrate itself for long videos (stays under 90 MB).
- The scan pool "used" info is incomplete: the 8-kill sniper life VOD 2956388876 2171-2192 was used in Dec 12 Look at Hype Go,
  both 2956703804 triples (1413, 1549) were in dec12_resurgence_win, 2955990978 5297-5390 in dec11_sniper_shotgun. Grep gamehype/*
  for the VOD id and read the time ranges before using a pool candidate.
- Fast checking: one compact sheet per window at 1 fps (HUD kills + ENEMY DOWNED banner + MP kill card + XP + feed), 2 windows per image.
  Most pool "triples" are 3 downs spread over 15-25 s; tight ones (under ~8 s) were only ~1 in 5.
- Run ffmpeg with -nostdin (or </dev/null) inside `while read` loops: it eats the loop's input.
- His mic lines: almost none in these old windows (only "Yeah, I got you" before a double), so the montages are game audio only.

## DAILY GAMING EDIT Dec 19 (VOD 2958328566, Dec 13/14 short stream: 4 MW4 multiplayer games, his mic on)
- No new stream since Dec 16, so the newest VOD not in done.json was used. Game 2 = Domination on Shipment, VICTORY 200-166, 70 kills / 77 elims /
  34 deaths, his FIRST GUNSHIP ("This is the first time I've ever got this", "That's my best game yet", "Make a video out of that entire game").
- Built: hype edit (gamehype/dec19_gunship_70/hype_gunship.json, hype.py) + 70-kill FULL GAME kill reel (cfg_g2.json, reel.py). Work dir /home/claude/w.
- OWED (VOD kept out of done.json): kill reels for game 1 (Domination DEFEAT 97-200, 31 kills, VOD 0-505) and game 3 (snow-map Domination DEFEAT
  170-200, 32 kills, VOD ~1420-2100). Game 4 S&D VICTORY 6-5 has 7 elims (no reel).
- hype.py (dec19 copy): a kill clip can carry a 5th item ["bite", G time] = his real line inside that clip (no separate "say" piece needed).
- reel.py (dec19 copy): "counter_label". The kill feed shows ELIMINATIONS (77 here: kills 70 + 7, e.g. MAYDAY = enemy streak shot down),
  so a feed-based counter is labeled ELIMS and jumps to the scoreboard ELIMINATIONS number on the stats screen.
- Gunship view: feed gold is dim (HSV S~57, V~107). goldcnt.py thresholds S>70/V>120 miss every gunship kill; use S>35/V>80 for that stretch.
  Gold-line counting (feed crop 110x200 at 15,330, 10 fps) over-counts when a line flickers (one 584.0 event counted 4x): look at before/after feed crops.
- Gunship shells land ~1 s after the trigger; put callouts/drop on the impact (feed line), not the trigger.
- Line timings from small.en drift by up to 40 s inside long VAD segments: re-run medium.en on 10-20 s windows for every bite.

## NIGHTLY NOTES Dec 20
- No stream newer than Dec 16 again: clips came from unused moments in the Dec 13-14 VODs still on Twitch (preview locally, no fetch job needed).
- The scan pool has no unused verified triple left (all checked Dec 17-18, the good ones are in the Dec 18 montage). Don't re-check it; scan the next new stream instead.
- Fastest way to find clips in an already-transcribed stream: grep the transcript for short reaction lines, fetch a 30-60 s window, run medium.en (vad on) + voicetag.py on it, then a 2 fps full-frame sheet + a 4 fps feed-crop sheet (crop 470x200 at 0,330 for MW4) to read his gold lines. voicetag.py also works on Warzone HUDs.
- goldcnt.py over-counts badly on a whole MW4 game (138 events for 31 kills): only use it to point at stretches, then read the feed by eye.
- Still unscanned for multi-kills: VOD 2958328566 game 3 (snow map Domination, 32 kills, ~1420-2100; 1435-1460 is private talk).

## DAILY GAMING EDIT Dec 20 (VOD 2958328566 again: the 2 owed kill reels + a new hype edit from game 3; still no stream newer than Dec 16)
- Built: hype edit "one bullet, two kills" (G3 snow-map Domination: quick scope, 4 kills in 9.4 s inside a 7-kill life, knife trade, BLOODTHIRSTY,
  collateral finish = his last kills of the game; DEFEAT 170-200 card) + Full Game Kill Reels G1 (31 kills) and G3 (32 kills). Work folder gamehype/dec20_snow_collat/.
- MW4 MULTIPLAYER KILL COUNT, FASTEST WAY YET: the victim card under the crosshair prints a red "1ST KILL / 2ND KILL .." label at x~610-670 y~672-690 (720p).
  card.py = red-label onsets at 10 fps (on xp.py's crop stack), csheet.py = one cell per onset (feed + XP + card). Read the labels: each new label = one kill,
  and the 1ST/2ND/3RD order shows deaths in between and any missed kill. G1: 31 of 31. Death cards (killer's card, "#1234567", no label) also trigger: skip them.
- A trade kill (he kills while dying) shows NO card: the death card covers it. G3 was 31 cards vs 32 on the scoreboard; orphan.py (XP pop-ups with no card
  near) found it: knife kill on FastEddie at G 319.0 (VOD 1739.0), both feed lines on screen. Count it, call it KNIFED!.
- The scoreboard KILLS column is the number to match (G3: 32 kills, 32 elims, 20 deaths). Elims can equal kills.
- tesseract OCR on the label was useless (too small/blurred): read the sheets by eye.
- Collateral freeze: find the muzzle flash at 30 fps (here 640.067) and put the ring on the enemy in the 1920x1080 frame (not the scope center).
- G3 has private talk at VOD 1435-1460 and 1600-1610 (and he says "damn" 5 times): kept out / bleeped. Game 1 has no lobby drop (stream starts mid-game):
  the "drop" piece is just the first 8 s of the stream.
- GHL calendar (read tool) showed no YouTube/TikTok/IG posts scheduled after Dec 20 21:00 UTC at run time, so the reels were planned Dec 21 and Dec 22.

## NIGHTLY NOTES Dec 21
- Still no stream newer than Dec 16 (VOD 2960082655). Two short Dec 14 streams marked "nothing strong" had never been scanned kill by kill: 2958701826 had a
  6-kill life and two fast triples. "Skimmed" is not "scanned": run card.py on every multiplayer VOD.
- FAST MULTIPLAYER SCAN: raw .ts -> 30 fps G.mp4 -> gamehype/dec20_snow_collat/xp.py, card.py, csheet.py (one cell per kill card). Keep pieces under ~950 s:
  xp.py holds every crop in memory and a 19-minute piece was killed at 8 GB. Never run two at once.
- PyAV here rejects faster-whisper's file reader (metadata_errors): decode with ffmpeg to 16 kHz float and pass the array to transcribe().
- Montages: a line from the same VOD within ~6 s of the next kill's start gets merged. Put "cut": true on the first kill after a joined line.
- Unused triple for Triple Threat Thursday: 2958701826 48.6-51.2 (check what is visible first).

## NIGHTLY NOTES Dec 22
- Still no stream newer than Dec 16 (VOD 2960082655). Only 4 VODs left on Twitch (2959458530, 2959549470, 2959779910, 2960082655); they expire in the next day or two, after that every preview needs a fetch-windows job.
- 2959549470 (mic ON) is now mined out: card.py over the whole 593 s (G = the local window, symlinked as G.mp4) + voicetag.py found one more story, the end of the 7-kill quad life (clipped). Nothing else with his voice.
- 2959458530 lines checked with voicetag + medium.en: 'snipe his b***-ass, oh nice' ~990 is while SPECTATING (not his gameplay), 'Who just sniped that?' 720.6 is about a teammate going down: both skipped. Bomb glider down at 442.3 (LORD_ACE_MADDOG) has no line.
- fetch-windows job for one window took ~3 min end to end (artifact zip via gh api .../actions/artifacts/<id>/zip).
- Unused for later: 2958701826 4th kill 63.3 (scope shot, then he dies to an explosion at 64.5), doubles 380.0/380.6 and 629/631.4 (visibility not checked).

## MORE KILLS PER CLIP + SLOW-MO SWITCHES (Colton, Dec 22 2026, reviewing 2026-12-20_four_kills_in_seven_seconds)
"These clips need to be a little bit more kills in them." / "When I shot my sniper and then switched to the shotgun that switch would have been cool in slow motion." / "It feels like it cut the edit too soon."
- AIM FOR 4+ KILLS PER CLIP. Build each clip around a whole life or a whole fight: join every kill of that life with "pieces" (cut the walking, keep each kill whole), so a 3-kill moment becomes 4-6 kills when the same life has more. A clip with only 2-3 kills needs a strong line of his or a standout play (collateral, quick scope, knife) to carry it.
- DON'T END ON THE LAST BULLET. Hold until the medal (DOUBLE/TRIPLE KILL) and XP pop-ups have shown; they can come 2-4 s after the kill (2026-12-22_three_kills_seven_seconds ended at 4231.0, its TRIPLE KILL medal showed at 4232.65). If he dies right after, either show the death (~1 s, it's part of the story) or end ~1.5 s before it, never on the frame before it (2026-12-20 four kills ended 344.45, killed 344.5: looked like it was cut mid-fight).
- SLOW-MO ON WEAPON SWITCHES: sniper kill -> swap to shotgun/pistol -> kill gets 0.5x from the first kill to the second shot (example: VOD 2958328566 sniper kill 336.25, shotgun out 337.0, shotgun kill ~337.5). render_plan.py now does slow-mo (Dec 28): a piece [a, b, 0.35] plays a..b at 0.35x (pitch drops with it); example plans/2026-12-28/1_asked_for_slowmo_quickscope.json (real-time play, his line, then a 0.35x replay of the shot).

## VERTICAL GAME EDIT: EVERY GAME, WIN OR LOSE (Colton, Dec 22 2026: "Can we do this with all games I play even if I lose")
For the Daily MrHype420 gaming edits task (and any run that processes a new stream). One ~60-100 s vertical TikTok/IG video per finished game,
VICTORY or DEFEAT, any mode. First one: 70-kill Shipment game (VOD 2958328566 game 2, G = VOD 630), 27 kills, 1:35, sent to Colton Dec 22 to watch
(not posted, not in Daily Clips). Builder: gamehype/dec22_vertical_game/ (reel_v.py = reel.py + "pre"/"post" keys, cfg_g2v.json, vertical.sh).
Colton's recipe:
1. MUSIC + HOT MICS: N2 dubstep under everything, ducked under his real lines (voice tag lit), lines boosted with 3D captions.
2. HOOK: 3 cool kills of that game (best last), title "MY <N> KILL GAME" + a second line (FIRST GUNSHIP EVER, LOST BY 2, ...).
3. THE GAME START: ~6 s of the spawn/drop so viewers know the game began.
4. THE EDITS: every one-shot kill and every double, triple, collateral and streak multi-kill. If that is more than ~30 kills, keep the best ~25-30
   (all multi-kills first, then the cleanest one-shots, then lines). Windows 1.6 s before the shot to 1.6 s after (hold for medals), kills <1.2 s apart merge.
5. TRIPLES AND BETTER IN SLOW-MO (0.5x over the finishing shot; cfg "slow"), kill-feed magnifier on multi-kills.
6. Kill counter = the game's real running total (it jumps across cuts; label ELIMS if the feed counts eliminations). End on the result screen
   (VICTORY or DEFEAT scoreboard) with his line about the game, then the mrhype420.com card.
7. vertical.sh "MY <N> KILL GAME" "<line 2>" -> vertical.mp4 (blurred fill, under 90 MB). Send it to Colton to watch first; it goes to Drive
   "Approved Videos" only after he OKs it (never Daily Clips).
A game with fewer than 6 one-shots/multi-kills is too thin for its own video: say so in the report and leave its kills to the nightly clips.

## MATCH-CUT MULTI-KILL MONTAGES (Colton, Dec 22 2026: "the transitions from each clip is flawless... make that like a standard way that we edit all of our multi clips together")
Montage of doubles/triples/collaterals where every cut joins two moments that LOOK THE SAME: scoped-in -> scoped-in, running -> running with the gun
in the same spot, same direction of camera move. Hard cut on the matching frame, no transition effect.
Sample 1 sent Dec 22 (not posted): 70-kill Shipment game (G = VOD 2958328566 from 630): 4 sniper doubles -> collateral (slow-mo) -> quickscope/
KINGSLAYER triple (slow-mo) -> triple with "There's three in a row" as the payoff, 7 fights, 17 kills, 38 s. Builder: gamehype/dec22_matchcut_montage/
(cuts.py finds the cuts, mc2.py = matchcut.py + a scope-ring edge term, build.py renders: callouts on the shots, slow-mo on triples/collats,
N2 music with the drop on the last triple's final shot, his line boosted, vertical blur-fill version).
How the cut is picked: for each join, search the end of fight A from last kill +0.8 s (medals shown) to +2.1 s, and the start of fight B from
2.2 s to 0.4 s before its first shot; score every frame pair on gun/viewmodel position (bottom right), camera motion (optical flow),
whole-screen layout, scope ring edges in the center, and scoped-or-not; take the best pair. Check the 0.4 s around every cut on a strip before
delivering; a cut that still jumps (scoped -> hip) gets its windows moved by hand.
Fights from the SAME game and map match best. Still to add: cartoon + kill-feed magnifier, and the scoped detector misses MW4's in-frame scope.
STATUS: APPROVED Dec 22 ("this is good... you did great"): the standard way to join multi-kills in every montage and game edit.

## THE JOURNEY EDIT: GAME IN ORDER WITH EVERY KILLSTREAK (Colton, Dec 22 2026: "show me when I reach each kill streak... then show the endgame total kills and K/D... every time I get a UAV or something better, that makes it feel like I'm on the journey, like watching me actually play live")
Standard for every vertical game edit from now on (it upgrades VERTICAL GAME EDIT above). Example: gamehype/dec22_matchcut_montage/build3.py
(70-kill Shipment game, 89 s, sent Dec 22): the game IN TIME ORDER:
1. Multi-kills (triples+ in slow-mo, kill-feed magnifier on every multi-kill, callouts on the shots), joined with MATCH CUTS (section above).
2. EVERY KILLSTREAK the moment it pops ("UAV EARNED!", "GUNSHIP EARNED!" 3D callout over the game's own banner), then the streak in use
   (call-in + his line, gunship kills with GUNSHIP TRIPLE slow-mo). UAV or better always gets shown.
3. End: VICTORY/DEFEAT screen with his line, then a stats card over the scoreboard: result + score, TOTAL KILLS, DEATHS, K/D (= kills / deaths
   from the scoreboard, e.g. 70/34 = 2.06; the scoreboard's own ratio is ELIM/D), plus the game's headline (FIRST GUNSHIP EVER).
4. Music: N2 first drop on the first kill, the 96.05 drop on the biggest finish; ducked under his lines. Then cta.py (PLAY WITH ME + end card).
Finding the streaks: the earned banner is top-left of center (crop x300-720 y160-360 at 720p, 2 fps): tesseract --psm 11, look for
"TO USE OR HOLD TO CHANGE" / UAV / GUNSHIP / COUNTER / CRUISE etc. (Shipment game: UAV 219.4, UAV 562.3, GUNSHIP 606.7 G seconds).
"PORTABLE RADAR READY" (bottom right) is a field upgrade, not a killstreak.

## STREAK / MEDAL SPOTLIGHT (Colton, Dec 22 2026, testing): highlight the GAME's own banner, never our own text
"I like when you highlight in the middle of the screen... box it and then zoom in. But some boxes are cutting off half of the text. Be consistent."
- MW4 draws streak banners (UAV / SENTRY / GUNSHIP + "PRESS .. TO USE OR HOLD TO CHANGE") and medal banners (BLOODTHIRSTY / MERCILESS /
  TRIPLE KILL ..) in FIXED places at the top center. Use fixed boxes, not OCR boxes: streak = 600x250 centered (960,295) at 1080p,
  medal = 560x140 centered (960,248). Never box the small medal list right of the crosshair (tiny, messy).
- Freeze ~0.3 s AFTER the banner pops (fully drawn), punch in so the box sits dead center (pad the frame so it never clamps),
  dim + desaturate everything else, box drawn after the zoom, then the announcer line ("UAV... ACQUIRED!").
- Builder: gamehype/dec22_matchcut_montage/spot3.py (spot) + spot4.py (6-cut demo). Banner times for the 70-kill game: UAV 219.6, BLOODTHIRSTY 237.3,
  TRIPLE KILL 420.6, SENTRY 589.45, MERCILESS 605.1, GUNSHIP 607.45 (G seconds).
- Show Colton a short demo (a few cuts) before running any new effect on a whole video.
- WHAT GETS THE SPOTLIGHT (Colton Dec 22): RARE things only. Every killstreak (UAV, SENTRY, GUNSHIP..) + rare medals (MERCILESS and rarer;
  BLOODTHIRSTY is a judgment call, use it when it's the start of a big life). Triple kills: at most 1-2 per video, the best ones, never every triple.
  Doubles/one-shots never. Goal = pacing: fast, slow, fast, slow, so people keep watching. Space the freezes out (aim for one every ~20-30 s,
  never two back to back unless it's a streak chain like MERCILESS -> GUNSHIP).

## THE FLOW RULE (Colton, Dec 22 2026: "I just want the entire flow of the game from start to finish, what it felt like if you were spectating me live... just keeping the good parts")
- No length target. The whole game in order, every kill (tight windows, slow parts cut), a counter that counts up (THIS LIFE big + GAME total).
- Streaks: show EARNED (spotlight + announcer) -> show him USING it (UAV tablet call-in, sentry pulled out and placed, gunship tablet + plane
  flying in) -> show what it does (gunship kills one after another). Never skip from the banner to the next highlight.
- Highlights only SLOW the flow down; they never replace kills. Deaths shown only when they end a streak (3+ kills).
- 70-kill game (G = VOD 2958328566 from 630) use moments: UAV call-in 576.0-577.8 ("UAV REVEAL ASSIST" from 577), sentry out 590.4 -> placed 592.0,
  gunship tablet 608.5-610, plane 610-616. Sentry kills: not confirmed in the feed yet.
- Builder for one life: gamehype/dec22_matchcut_montage/sample7.py (+ fin7.py; skip pieces under 0.1 s before the concat, they break it).

## HOUSE MIX + JOURNEY FULL GAME (Colton, Dec 22 2026: "why do I have to redo everything for every edit")
- EVERY edit mixes through clipper/gamehype/housemix.py: music bed 0.10 under the game (fades in over 1.5 s), music 0.02 + game 0.45 under
  his lines and the announcer, his voice cleaned/compressed x2.4 (~10+ dB over the game). Never hand-write a new mix.
- New builders must start from the newest approved builder (house framework, house mix, counters, spotlight), not from scratch.
- Kill truth for a game = the game's own kill cards ("1ST KILL".."10TH KILL", read by eye on csheet.py sheets) + kill-feed ticks for
  missing ones; check against the game's medals (BLOODTHIRSTY = 5th in a life, MERCILESS = 10th) and the streak pops
  (here UAV = 4th, SENTRY = 7th, GUNSHIP = 10th). Feed ticks alone missed kills (counter showed 9 at MERCILESS).
- Full game journey (70-kill Shipment, sent Dec 22, 4:19): hook line -> SHIPMENT/DOMINATION loading screen -> spawn -> every kill in order
  with KILL STREAK (resets on death; Colton Dec 22: label it KILL STREAK, not THIS LIFE) + ELIMS (game total, 77 = scoreboard) -> streak-ending deaths (3+ kill lives) -> UAV earned + tablet ->
  death with 9 -> last life: UAV, BLOODTHIRSTY, SENTRY earned + placed, MERCILESS, GUNSHIP earned + tablet + plane, 16 gunship kills -> VICTORY.
  Builder: gamehype/dec22_matchcut_montage/journey_full.py + finF.py (counts in journey_counts.json).
- OPENING (Colton Dec 22): his best line as a MASSIVE word-by-word title filling the middle of the phone screen (dim the frame under it) ->
  2-3 multi-kills back to back -> the big moment + his line (gunship: "Somehow I got this...") -> the game's own loading screen with the
  announcer ("Shipment... DOMINATION!" + one line on what's coming) -> then the game from the spawn. Builder: dec22_matchcut_montage/opening.py.

## MONTAGE TRIPLES MUST SHOW THE GAME'S MEDAL (Colton, Dec 22 2026, after the Multi-Kill Monday montage posted)
"It's so weak... we picked like the worst ones... some are just my gun and kills three in a row... if they did get triple kills we need to see
the TRIPLE KILL logo so people know the game called it a triple kill."
- A piece in a triple-kill montage must include the game's own TRIPLE KILL (or better) medal on screen. No medal visible = not in the montage.
- Pick the BEST triples (fast, enemies visible, his voice/medal), not just any feed-counted three. More clips is better (he has plenty).
- He'd like a stronger triple montage later (not urgent; the posted one stays up).
- KILL STREAK COUNTER MUST RESET ON EVERY DEATH (Colton Dec 22): deaths come from "KILLED BY" OCR + the killer's death cards, AND every
  "1ST KILL" card means he died after his previous kill (add a reset before that kill if no death was found). The counter's cut points
  include the death times, not just the kills. Check a few resets on frames before delivering (0 right before each new life's first kill).

## SKILL PLAY EDITS (Dec 23 2026, Colton: "we need more stuff that shows my skill play")
- SKILL FILTER on every clip: on-screen multi-kill, streak earned/working, rare medal, clutch or hard shot. No "just streaming" clips.
- New style STREAK RUN: one life, spawn to payoff streak to VICTORY. Tool: gamehype/streak_run.py (cuts it from a journey edit).
  First one: Dec 22 Shipment final life (10 straight -> GUNSHIP -> 16 gunship kills), 99 s, w/mc/sr/sr_16_cta.mp4 + sr_V_cta.mp4.
- Style MULTI-KILL ONLY: doubles/triples+ only, game medal visible, match cuts.
- Full rules: gamehype/SKILL_cod-skill-play-edits.md
- 70-kill journey posted Dec 23 ~01:21 UTC to TikTok @mrhype4208 + IG @mrhype_420 reel via GHL. YouTube needs the Mac command (title).


## EVERY CLIP NEEDS CONTEXT: A STORY, NOT A MOMENT (Colton, Dec 23 2026; read before picking ANY clip)
Colton watched the posted clips: "you just show me die but there's no context... just me dying and sucking isn't worth a share."
Bad examples that posted:
- "That shotgun was working me. So I brought mine" showed ONE death to the shotgun, then the knife. No proof the shotgun was working him.
- "Said we were looking for a clip. Second shot found it" = says "looking for a clip", misses, dies. Not a clip.
Rules (on top of the SKILL FILTER in gamehype/SKILL_cod-skill-play-edits.md):
1. Every clip is SETUP -> PAYOFF. A stranger who never saw the stream must get in the first 3 s why it's a video, and get a payoff at the end.
2. The headline/caption claim must be SHOWN. "That shotgun was working me" = show EVERY death to that shotgun (cut across lives/minutes,
   small "1", "2", "3" death stack), THEN the revenge. "Looking for a clip" = show him saying it 2-3 times + the misses, THEN the punchline.
3. A death alone is never a clip. Deaths only as part of a story: repeated fails building to a meme/relatable punchline, a streak ending,
   or the setup for revenge. One death + one line = cut it.
4. Search wider than one fight: the setup can be minutes earlier in the same game (same enemy, same gun, same line repeated). Use the kill
   feed (same enemy name) and the transcript (same line said again) to find it.
5. Montage Monday is gone: Monday is just the best clips. Fewer clips that pass these rules beat 3-5 weak ones; if only 1-2 pass, make 1-2 and say so.
6. In the nightly report, give each clip's story in one line (setup -> payoff). If you can't write it, don't make the clip.
STREAK RUN scheduled Dec 23: drivejobs/2026-12-23_streak_run_schedule.json put it in Daily Clips/2026-12-23 (+ .txt caption) for the Mac poster.
- Context test Dec 23 (gamehype/context_tests/same_3_guys.json, not posted): the shotgun clip re-done with its context. Reading every KILLED BY card in the
  84 s before it showed 7 deaths to 3 players (Bobby x3, Dixin x1, Ambush44 x3), and the next life he killed all 3. That's the story the old
  clip missed. Method: OCR "KILLED BY" at 2 fps, then read the killer names by eye from crops; callouts "#N NAME (AGAIN)" (max ~16 chars or they overflow).
- Colton loved it ("Yes!") and asked for a "payback feels good" moment: added a 2.8 s freeze on the last kill (feed magnifier showing the names) with
  massive "PAYBACK" / "FEELS GOOD" (green) + the HeyGen Wade announcer saying it (pitch -3, bass, echo). Revenge clips end on a beat like that.
  Scheduled via drivejobs/2026-12-23_same_3_guys_schedule.json (Daily Clips/2026-12-23).
- Colton on the caption: lead with the feeling, not the play-by-play ("When payback feels good", not "killed by Bobby and 3 guys several times").
  Headline + caption now "When payback / FEELS GOOD"; the deaths stay as on-screen callouts. Relatable meme-style captions ("When ...") for story clips.
- upload_to_drive.py now REPLACES a same-name file whose size changed (fixed captions / re-edits), instead of adding a second file with the same name.

## NIGHTLY NOTES Dec 23
- Still no stream newer than Dec 16; Twitch now lists only 2960082655 (mic off, singles: mined). Every preview needs a fetch-windows job (~4 min).
- Story hunt via transcript lines ("same guy", "same team", "again") + KILLED BY cards: 2954745284 ~822 and 2958962421 ~4360 have no revenge/punchline on screen (see ledger notes). 0 clips made: nothing passed the context rule.
- Warzone feed lines scroll: read them from a 420x260 crop at (0,300) on 720p frames, 2 fps, not a fixed 60 px strip.

## ONE-SHOT DOPAMINE MONTAGES (Colton, Dec 23 2026: "one shot clips and triple or double kills with a one shot are the entire reason I even play... I should want to binge watch these... create the most dopamine effect for each video clip")
- Pool: ONLY clean one-shot kills / one-shot downs (and doubles/triples where every kill is one shot). Must SEE one bullet + hitmarker + feed/DOWNED banner. Vet every clip by eye. No blurry stretches, no posted clips.
- Every clip gets the DOPAMINE STACK (tension -> release -> reward):
  1. Tension 0.6-1.0 s before the shot: music low-pass sweep + riser, slight slow-down (100% -> 70%), vignette closes, game audio ducks. Nothing else happening.
  2. Release ON the beat drop: speed ramp to 30% on impact then back to 100%, 2-4 frame freeze, 1-frame white flash, 2-frame RGB split, punch-in 115% easing out, decaying screen shake.
  3. Reward layers (sound first): boosted real gunshot + sub-bass hit + reward chime on the hitmarker + whoosh into the next clip. Game's own medal/banner enlarged (never our own fake medal). Kill-feed magnifier. Counter ticks with a pop.
  4. One-word 3D pop ("ONE TAP", "NO SCOPE", "DOUBLE") only if true on screen. His real hype line beats any announcer.
  5. Zero dead air: next payoff within ~2 s. Hard cut everything between.
  6. Variable reward: not every clip gets the full stack. Every 4th-5th gets a bigger one (longer slow-mo, double replay, crowd roar). Best clip last, end loops back to the first shot.
- Five styles (pick per test): 1 ONE TAP Counter (beat-synced, counter, loop), 2 Slow Truth (real speed then 0.25x replay with tracer), 3 The Ladder (singles -> doubles -> triples -> quad, tier cards), 4 Rank It (side by side, comment LEFT/RIGHT, bracket), 5 Hype Broadcast (scorebug, replays, two HeyGen announcer voices, cartoon).
- HeyGen: announcer voice lines only, short, never imitate a real person.
- TOP-TIER CLIP (Colton Dec 23): "I shot 3 different times, zoomed out each shot and did not miss a single shot... this is the highest clip for what I'm looking for."
  Separate scope-ins per kill + one bullet per kill + zero misses (mag count proves it) beats a fast spray triple or a collateral. Same tier: the Paris Domination three-snipe TRIPLE KILL (VOD 2959549470 ~75-79).
- 5-style test built on that clip (VOD 2958328566, fetch window 828-850; shots 9.176/12.045/14.047, ammo 6>5>4>3, banner 17.74):
  gamehype/oneshot_styles/ (engine.py = dopamine stack renderer, styles.py v1..v5). HeyGen voices: Wade (announcer), Lewis (color). Waiting on Colton's pick.

## RANK IT = DAILY VIDEO (Colton, Dec 23 2026: "v4 is super fun... the others feel cheesy and lame... let's try making a video a day doing just that")
- Skill: clipper/gamehype/SKILL_rank-it.md (sent to Colton as mrhype420-rank-it). Builder: gamehype/oneshot_styles/rankit.py config.json OUT.mp4.
- One a day, vertical, full plays (one kill is fine), any kill type: snipes, throwing knives, snowballs, pistols. Ledger key "rankit" tracks used plays.
- Rank It 1 built Dec 23 (Shipment snipes), not posted yet.
- The Dec 22 "collateral" on Shipment (VOD 2958328566 ~789) is NOT a collateral: scoped kill (ammo 7>6) then a hip shot kill (6>5) = DOUBLE KILL.
- ONE TAKE RULE (Colton Dec 23, after the cinematic tests): "you're skipping darkness into the next clip, which doesn't allow my brain to know that it's all in the same clip". Inside one play: never cut to black, never skip time, no title cards between kills. Only speed ramps (slow-mo, short fast-forward through dead running) and in-place freezes. Black/titles only after the play ends. Builder: gamehype/oneshot_styles/cine2.py take().
- Colton's picks (Dec 23): K5 roll + flare is the favorite, K3 heartbeat (blurred/grey until the shot, color snaps back) second: "makes it easier to see what is happening". Don't write "no misses" on screen, the picture shows it.
  3-play test: gamehype/oneshot_styles/cine3.py (combined source + plays json; canyon double VOD 2958701826 ~380, Paris triple 2959549470 ~75, Shipment quickscope triple 2958328566 ~837). Plays join with a whip (K5) or a hard cut (K3).

## K5 / K3 STYLE TEST: 10 VIDEOS (Colton, Dec 23 2026: "make and post 10 videos total using each style... one video a day of each... if they both work after 10 videos we will just keep doing both")
- Each day: ONE set of 3 clean plays (one-shot kills/downs, multi-kills best, separate maps if possible), cut twice: K5 roll + flare and K3 heartbeat.
  Builder: gamehype/oneshot_styles/cine3.py (combined source + plays.json; env HEADLINE, TAG, COMB_LEN, CTA=1 -> *_final.mp4 with the mrhype420.com card).
  Branding: white headline box top (short hook, true), green "MrHype420" + "PLAY WITH ME: MRHYPE420.COM" bottom bar, cta.py end card. No "no misses" text.
- Posting: automatic, Colton chose it. Upload to Higgsfield (media_upload + PUT with If-None-Match: * + media_confirm), then a drivejob into
  "Daily Clips/<date>/" with a .txt caption per video: the Mac poster schedules it to @mrhype4208 / @mrhype_420 / MRHYPE 420. File names start
  style_test_dayN_k5_... / _k3_... so the results can be compared. Log in ledger.json "style_test".
- Day 1 (Dec 23): canyon double (2958701826 ~380) + Shipment 3 snipes in 2 s + Shipment quickscope triple. Headline "WATCH THE LAST ONE".
- Clean unused MP sniper plays are nearly gone (checked Dec 23: VOD 2945830890's scanner "triples/quad" are AR/SMG fights with deaths, not usable).
  New streams are the main source now; if a day has no 3 clean plays, skip that day and say so (never pad).
- After day 5: read views and retention per style (GHL get-posts insights / platform stats) and report which did best.
- CAPTIONS for the K5/K3 videos (Colton Dec 23): always ask them to watch to the end AND to comment, sniper-lover angle. Examples:
  "Sniping was my first love. Watch till the last one and rate it 1 to 10 in the comments." /
  "If you love sniping clips, watch to the end and rate the last one 1 to 10." Vary the line daily, keep the end + comment ask.

## YOUTUBE LONG-FORM SNIPER MONTAGE, 1 A DAY (Colton, Dec 23 2026: "do this but for a full youtube video... 2 to 5 min... keyword driven SEO and AEO... 1 a day")
- SPEED RULE v3 (Colton Dec 24, after v2): slow-mo and replay ONLY on the hook cold open and on collaterals (one bullet, 2+ kills). Every other play
  runs fully at real speed (no slow ramps, no banner fast-forward/freeze) with the K5 look (flash, roll, flare, zoom). Music: the N2 slam (13.73 s) lands
  on the hook shot (plan "drop_at"). Collaterals chapter goes LAST. Example: ytlong_plan_2026-12-24_v3.json. This edit is the favorite: Colton wants it
  as a skill and as Shorts too (reusing the same clips in new orders is fine for this format).
- REPLAY RULE (Colton Dec 24): instant replay + extra slow-mo ONLY on one-bullet multi-kills (collateral doubles/triples), the top-rank clips.
  Every other play runs at regular speed with the K5 edits (no replay). In plan.json set "replay": true only on those plays.
- Builder: gamehype/oneshot_styles/ytlong.py plan.json OUTDIR (16:9, K5 roll + flare per play, instant REPLAY (collaterals only) at 0.3x,
  K3 heartbeat on the finale, chapter lower-thirds, hook cold open, MrHype420 tag + PLAY WITH ME line, N2 bed, cta.py 16:9 card). Example plan: ytlong_plan_2026-12-23.json.
- Needs ~13+ clean plays for ~2:15. First one (Dec 23) used every clean verified MP Signal 50 play on hand, so the next ones need new streams
  (or a Warzone chapter from the verified Mosin one-shot downs in ledger "oneshots"). Never pad; skip the day and say so.
- SEO/AEO: weapon name from the HUD (his MP sniper is the Signal 50), game "MW4 / Modern Warfare 4", what happens (quickscopes, triple kills, collaterals).
  Title <= 90 chars with the main keyword first. Description: answer line first, chapters (first 0:00, each >= 10 s), short Q&A lines people search
  (what sniper, what a quickscope is, what a collateral is), "Play with me: mrhype420.com", twitch.tv/MrHype420, 3 hashtags. Tags list. Thumbnail 1280x720
  (big 2-3 word hook from the best play + "MW4 SIGNAL 50"). Map names only when sure (official list: Cachette, Coal, Lithium, Lotus, Mumbai, Munition,
  Nautical, Reactor U92, Rooftops, Sentry, Silkworm, Transit 213, Kill Block).
- Posted to YouTube MRHYPE 420 only (long-form) through the Mac command with the title field.
- SNIPER MONTAGE = SKILL (Colton Dec 24: "This video is fantastic. Make it a skill."): clipper/gamehype/SKILL_sniper-montage.md (sent as mrhype420-sniper-montage).
  ytlong.py now also makes the vertical Short ("vertical": true, "headline"). Dec 24: v3 16:9 to YouTube (Mac command) + 3 vertical rotations
  (full, triples only, collaterals only) queued in Daily Clips/2026-12-24. Rotations are logged in ledger.json "montage_rotations"; reuse of clips is fine,
  never repeat an order. Until he streams again (January), keep rotating the verified plays.

## THROWING KNIFE MONTAGE (Dec 24 2026, same skill as the Sniper Montage)
Colton: "take the same editing skill and do it for throwing knives". Same tool: gamehype/oneshot_styles/ytlong.py with a plan whose "shots" are knife IMPACT times (kill feed knife icon appears ~0.05-0.1 s later).
Pool checked by eye (fetchjobs/2026-12-24_throwing_knife_pool.json, 16 windows, kill at window second 10):
- CLEAN MP throws: 2955228694 ~605.55 balcony throw (feed knife -> NJ9YDeezNuutz); 2955228694 ~3426.2 S&D first blood by the tractor; 2958722806 ~297.95 S&D thrown hatchet first blood on austinkilla21; 2959549470 ~190.95 knife then snipes at 195.05 and 198.62 (3 kills one life; the 4th, 207.5, came after a MISSED shot at 206.06, so cut before it).
- Warzone finishers (knife on an already-downed enemy, label them as finishers): 2938405331 ~376.6 (after a sniper down), 2959458530 ~1521.9.
- REJECTED: 2956337061 2338.9 (game says MELEE KILL), 2958328566 1739 (trade, he dies), 2945830890 Gun Game (he dies), 2938405331 2027 (no kill visible), others are SMG fights or unclear.
v1 = plans knife_montage_plan_2026-12-24_v1.json, vertical 28.9 s. Only ~6 clean knife plays exist, so one Short, no 16:9 long video until he streams more knife kills in January.

## THROWING KNIFE VAULT (Dec 24 2026)
Colton: "we should always be finding throwing knife kills on a regular basis and creating a collection of those in a Google Drive".
- Scanner: clipper/knife_feed_scan.py (kill feed, 3 fps, template kit/knife_icon.png + his yellow name left + red enemy right; melee scores ~0.4 and is skipped). Run it on whole streams with clipper/knifejobs/<name>.json {"vods": [...]} -> knife-scan.yml (artifacts knife-<vod>: <vod>_knife.json + sheets). It misses Warzone feed lines in some HUDs (2938405331 376 was not caught).
- First pass Dec 24 over 57 streams: 186 feed lines -> ~108 MP throwing knife kills, 2 real Warzone knife DOWNS (2931992210 6767.3 prone in flowers, 2939971395 2633.3), ~45 Warzone finishes (NOT wanted), rest bad/unclear. 2951673665 (~50) and 2955990978 (~20) are knife-heavy MP streams; 2951673665 has heavy video corruption in places.
- KEEP: MP knife/hatchet kills he threw; Warzone knife throws that down/kill a STANDING enemy. NEVER: Warzone finishes on downed enemies ("those aren't impressive"), melee, trades, unclear.
- COOL FACTOR (Colton): distance and maneuvers score extra: long throws, jumping off stairs and turning to hit, turning while being shot, low health, 1vX, through smoke, knife then more kills.
- Drive: fetchjobs with "drive": {"folder": "Throwing Knife Vault", "sub": ...} (fetch-windows.yml uploads the windows under the MrHype420 archive folder / Throwing Knife Vault). Names start LONG_/MID_/CLOSE_. Never "Daily Clips" (auto-posted).
- Montage v2 (knife_montage_plan_2026-12-24_v2.json, 36 s vertical): balcony hook, LONG THROWS (2945830890 15765, 2955990978 4705, 2945830890 16316, 2955990978 3153), WARZONE KNIFE DOWNS (2931992210 6767, 2939971395 2633), 2954152641 1277 quickscope then hatchet, finale knife then two snipes (2959549470).
- POSSIBLE KNIFE STREAKS from the Dec 24 scan (kill feed showed knife lines back to back for 7-17 s; check by eye, log the real ones as STREAK): 2951673665 5543 and 6963 and 2592 and 2618; 2955990978 4705 and 3936; 2956101972 441; 2956337061 2548 and 2634; 2956388876 348, 3152 and 3435; 2959779910 4093.
- DAILY (from Dec 24, scheduled task steps 11-12): scan new streams into the vault, and one Throwing Knife Short a day to Daily Clips. Long throws: "replay": true + "replay_after": true in the plan (real speed, then slow-mo replay).
- TIMING RULE (Colton Dec 24, knife doubles v1: "the dopamine hit... needs to be as soon as the knife hits the guy" + "too many replays"): impact = the XP popup onset next to the crosshair, NOT the kill feed (the feed line slides in up to ~1 s late). Tool: clipper/knife_impact_xp.py clip.mp4,a,b (prints onsets; stacked kills can merge, so confirm each by eye). Replays: at most ONE per video, on the best play (usually the finale). Put the best play's hit as the slow-mo hook too (a tiny hook piece of the finale, then the finale again at the end).
- Knife Rank It: rankit.py works for knives (rankit_knife_1.json): A long throw, B long throw, C knife double. Throwing-knife Rank It goes in the daily Rank It rotation once the vault has fresh plays.
- FULL YOUTUBE KNIFE VIDEO (Dec 24): every vault kill back to back, 16:9 (Colton: "an actual sideways YouTube video not a short"), 5:08, 107 plays (100+ kills): hook = snow double first hit (only slow-mo), CLOSE -> MID -> LONG -> WARZONE knife downs -> doubles/streaks, snow run last. Plan gamehype/oneshot_styles/knife_youtube_long_2026-12-24.json (each single = impact-1.8 to impact+0.9, impact from knife_impact_xp.py). Render ~45 min (nohup).
- TITLE STYLE (Colton Dec 24): "Throwing Knives? Watch Till the End" (and the same for snipers: "Sniper Rifles? Watch Till the End"), then the SEO keywords: e.g. "Throwing Knives? Watch Till the End: 100+ MW4 Throwing Knife Kills | Modern Warfare 4".

## NIGHTLY NOTES Dec 24
- Twitch now lists ZERO VODs (2960082655 expired). Last stream is still Dec 16. Every preview needs a fetch-windows job.
- Unused ledger multikills/oneshots: all doubles with no line of his (his_line null), so none pass the voice + context + 4-kill rules alone. 0 clips made.
- GHL had only 3 @mrhype4208 posts scheduled for Dec 24-28 (2 of them old "N-day-47k" repeats queued earlier); 8 finished videos from Dec 23-24 sat in Daily Clips unscheduled, so the Mac poster had not run.
- "Archive completed Twitch VODs to Drive" (main) failed its last 3 runs: CalledProcessError on old VODs 2923236977 / 2945981558 (already expired on Twitch).
- Dec 24 (Colton OK): 8 Daily Clips videos the Mac poster had not picked up were scheduled DIRECTLY in GHL to TikTok @mrhype4208 + Instagram @mrhype_420 (not YouTube) at :15 slots: rankit_throwing_knives_1 Dec24 18:15Z, style_test_day1_k5 Dec24 22:15Z, sniper_montage_r1 Dec25 02:15Z, throwing_knife_doubles_1 Dec25 18:15Z, style_test_day1_k3 Dec25 22:15Z, streak_run_10_then_gunship Dec26 02:15Z, sniper_montage_r2 Dec26 18:15Z, sniper_montage_r3 Dec26 22:15Z. If the Mac poster later schedules these same files, delete its TikTok/Instagram duplicates (keep its YouTube Shorts).
- SAVE EVERYTHING (Colton Dec 24: "you are saving all of these into a Google Drive right?"): every finished video also goes to Drive. Shorts are in "Daily Clips/<date>/" already; every finished YouTube video (sniper montage, knife montage, kill reels) + its thumbnail also gets a drivejob into "Approved Videos/<date> ...". Dec 24 batch: Approved Videos/2026-12-24 knives and snipers (folder 1LEkf4JcR7vVpk0NRTDT64T9uAu08vmMD).

## DAILY RUN Dec 24 (scheduled task, evening)
- No new stream (Twitch lists 0 VODs). Built: Throwing Knife Short (knife_short_2026-12-24_k2.json, hook = 2956337061 2548 third knife), Knife Rank It 2 (rankit_knife_2.json), sniper rotation r4 (singles + doubles, snow collateral hook). All three in Daily Clips/2026-12-24.
- ledger.json "knife_vault" now exists: 110 entries (103 vault singles from the knife YouTube long plan + 7 checked doubles/streaks). New STREAK: 2956337061 2548 (3 knives in 6 s). New DOUBLE (one life): 2956388876 3152 (2 hatchets), 3435. Rejected streak candidates are listed in "knife_vault_note".
- XP onset is not always the knife: LONG_MP_2951673665_2877's onset (8.55) is a SNIPER kill; the knife hit is ~7.2. Check every vault impact by eye before using it.
- Not built: Rank It (sniper/any), K5/K3 style test day 2, YouTube montage. Leftover sniper candidates (q2 canyon double 629 = 3 shots for 2 kills, Paris double p5 and city double 5185 end in a death) are not clean; every clean MP sniper play is already in youtube_long. Needs new streams.
- Engine gotcha: plans reference /home/claude/work/{yt/raw,oneshot_test/raw,k53/raw,tk/st,vault/clips}; a missing src gives "IndexError: list index out of range" in engine.frame. Recreate those paths from the fetch-windows artifacts first.

## KNIFE STREAKS = TOP GRADE + ALWAYS HUNTING (Colton, Dec 24 2026)
- "Two or more kills in a row with a thrown knife is super satisfying... a knife and then two back to back... four kills in a row in one clip. That's probably my highest grade." Grade: 4+ knives one life > 3 > 2 > long single > the rest. Knife + snipe combos in one life rank just under pure knife runs.
- "Make sure you save these... when I start streaming more, we'll just keep adding to that arsenal." Every verified streak/double goes to Drive "Throwing Knife Vault/streaks and doubles" (fetchjob with "drive"), named STREAK_/DOUBLE_MP_<vod>_<sec>_<what>, and to ledger knife_vault. First batch Dec 24: fetchjobs/2026-12-24_knife_vault_streaks.json (10 clips).
- "Make sure you're actually looking for these kind of kills on a regular basis... from all my streams, past ones too": ledger "knife_streak_candidates" holds the unchecked knife clusters from the 57 past streams (feed hits within 20 s). EVERY daily run, new stream or not: fetch + check the top 2-3 unchecked ones by eye and mark them; on new streams run the same cluster pass after knife-scan.yml. Report how many are left.
- Favorite edit: Throwing Knife Streaks Short (knife_short_streaks_k3.json, queued for Dec 25). When there are enough new runs, make more streak-only Shorts and a streaks Rank It.

## NIGHTLY NOTES Dec 25
- Still no stream newer than Dec 16 (Twitch lists 0 VODs). 0 clips made: nothing passed voice + context + kills-on-screen.
- Checked 11 old-stream windows from transcript lines (fetchjobs/2026-12-25_nightly*.json, results in ledger vods notes). Base.en lines inside long segments
  ("quick scope", "I got him", "let's go") are mostly teammates/party or sit on menus: run voicetag.py before trusting any line.
- New pool entry: 2956388876 ~5998 game-winning one-shot in S&D (VICTORY 6-5, final killcam his), mic off: one-shot montage / Rank It material.
- GHL queue Dec 25 09:00Z: 9 @mrhype4208 posts through Dec 26 22:15Z, but 2 are duplicates (the Mac poster re-scheduled throwing-knife-doubles-1 at Dec 25
  18:00Z next to the direct 18:15Z one, and sniper-montage-r3-collaterals at Dec 25 16:00Z next to the direct Dec 26 22:15Z one) and 2 are old
  "N-day-XXk" repeats (5-fri-47k Dec 25 14:00Z, 6-sat-32k Dec 26 14:00Z) the Mac poster keeps adding. The Dec 24 Daily Clips videos are not scheduled yet.

## DAILY RUN Dec 25 (scheduled task, evening)
- No new stream (Twitch lists 0 VODs). Built + queued in Daily Clips/2026-12-25 (drivejobs/2026-12-25_daily_run.json): style test DAY 2 (K5 + K3), sniper rotation r5 (one map: Shipment, hook = p3 third quickscope), Knife Rank It 3 (rankit_knife_3.json: 5483 long / 4705 two knives / 2548 three in 6 s).
- Style test day 2 plays (checked frame by frame, shot = muzzle-flash frame): 2958701826 ~113.1 and ~150.6 Domination quickscopes (q4_game1_singles, enemy in scope, ammo 7>6, 120 XP) + 2956388876 ~5997.9 S&D final-round one-shot (2 VS 0, VICTORY 6-5). Source /home/claude/work/st2/comb.mp4 (shots 3.80/10.13/15.42, ban 16.55). Audio onsets ran ~0.1-0.4 s LATE vs the flash frame here: trust frames.
- Not built: sniper/any Rank It (only ~2 clean unused one-shots left: 2958701826 ~133.4, 2958962421 ~1017.6 Mosin down), YouTube montage (0 new plays), knife Short (the Dec 25 Short was queued by the Dec 24 run).
- Knife streak candidates checked (fetchjobs/2026-12-25_knife_streak_check_daily.json): 2955990978 3153 + 4829 and 2951673665 4702 all REJECTED (he dies between the knives). 12 unchecked left.
- rankit.py died silently once under nohup next to two other renders (no error in log, only the .v.mp4 left): rerun in the foreground.

## NIGHTLY NOTES Dec 26
- Still no stream newer than Dec 16 (Twitch lists 0 VODs; no new MrHype420-*.mp4 in Drive since Dec 17). 0 clips made: the 2 unused multikills fail the rules (2954745284 4559: 4 downs over 28 s, no voice; 2958328566 1040: third enemy not on screen), the 4 unused oneshots have no line of his, and every scan-pool triple was checked Dec 17-18.
- GHL queue Dec 26 08:47Z: only 4 @mrhype4208 posts through Dec 30, 2 of them old "N-day-XXk" repeats (6-sat-32k Dec 26 14:00Z, 7-sun-27k Dec 27 14:00Z). Last real clip posts Dec 26 22:15Z. The Dec 24 + Dec 25 Daily Clips videos are still not scheduled: the Mac poster has not run.
- "Archive completed Twitch VODs to Drive" (main) is still failing every run.

## DAILY RUN Dec 26 (scheduled task, evening)
- No new stream (Twitch lists 0 VODs). Built + queued in Daily Clips/2026-12-26 (drivejobs/2026-12-26_daily_run.json): style test DAY 3 (K5 + K3, headline "3 MAPS. 3 SNIPES."), sniper rotation r6 (doubles then collaterals, hook = j_dom collateral, first time as hook), Throwing Knife Short k4 (knife_short_2026-12-26_k4.json: 4 long throws, 3435 double, 2663 three-knife streak finale + hook), Knife Rank It 4 (rankit_knife_4.json: 605 long / 3435 two knives / 5543 four knives).
- Style test day 3 plays (fetchjobs/2026-12-26_daily_checks.json, checked by eye, shot = muzzle-flash frame): 2958701826 ~689.24 canyon long scoped one-shot, 2958701826 ~133.31 snow quickscope, 2958577219 ~2638.98 rooftops quickscope on an enemy jumping off a ledge. All three ammo 7>6. Only unused one-shot left: 2958962421 ~1017.6 Mosin down (Warzone). Day 4 needs new streams.
- Not built: sniper/any Rank It (no 3 clean unused plays), YouTube montage (0 new plays).
- Knife streak candidates 2951673665 2512 / 2574 / 13142 all REJECTED (deaths between, heavy corruption). 9 unchecked left.
- New source paths: /home/claude/work/ks (fetch artifacts of knife_vault_streaks + streak_2663, names as in those jobs), /home/claude/work/d26. Artifacts expire 7 days after their run (Dec 23 ones on Dec 30): refetch after that.

## NIGHTLY NOTES Dec 27
- Still no stream newer than Dec 16 (Twitch lists 0 VODs; Drive has no new MrHype420-*.mp4 since Dec 17). 0 clips made: unused multikills/oneshots unchanged since Dec 26 (all fail voice/context/speed rules), scan pool done.
- Re-swept every saved transcript for "clip that/it/this" lines outside clipped windows: all 16 hits are already clipped, already checked and skipped in the ledger notes (e.g. 2936703038 3584), or the same line with base.en drift (2956703804 5162 = the 5302 "clip that shot" clip). Transcript leads are exhausted: new clips need a new stream.
- GHL queue Dec 27 08:47Z: 3 @mrhype4208 posts through Dec 31: style-test-day2-k5 Dec 27 16:00Z (the Mac poster did schedule this one) + 2 old "N-day-XXk" repeats (7-sun-27k Dec 27 14:00Z, 1-mon-613k Dec 28 14:00Z). Nothing real after Dec 27 16:00Z; the rest of the Dec 24-26 Daily Clips videos are still unscheduled.
- "Archive completed Twitch VODs to Drive" (main) still failing every run (last 5 failed, newest Dec 27 05:50Z).

## DAILY RUN Dec 27 (scheduled task, evening)
- No new stream (Twitch lists 0 VODs). Built + queued in Daily Clips/2026-12-27 (drivejobs/2026-12-27_daily_run.json): sniper rotation r7 (six one-shot singles incl. the S&D game winner, then collaterals; hook = h_frosty collateral 23.02, first time as hook), Throwing Knife Short k5 (knife_short_2026-12-27_k5.json, hook = 5543 fourth knife, finale = 5543 four knives), Knife Rank It 5 (rankit_knife_5.json: 809 long / 2678 two long knives / 3936 three in 4 s).
- Not built: style test day 4 (no 3 clean unused one-shots; only the 2958962421 ~1017.6 Mosin down is left), sniper/any Rank It (same), YouTube montage (0 new plays). Needs new streams.
- WZ knife downs (2931992210 6767, 2939971395 2633): the hit frame is too small/far to confirm at the vault resolution (no XP onset on 6767). Left out of Shorts until checked on a closer crop.
- S&D game winner m1 (2956388876 ~5997.9): the round-end fade starts ~0.5 s after the shot; end the play by shot+0.45 s or it cuts to black (ONE TAKE rule).
- Knife streak candidates 2955990978 3321 / 2956337061 1184 / 2957874938 5615 all REJECTED. 6 unchecked left.
- Source paths rebuilt from artifacts in /home/claude/dl/x/<name> with symlinks under /home/claude/work (yt/raw, oneshot_test/raw = os2 artifact, k53/raw, vault/clips, ks, d26). The vault artifact (1.1 GB, run 51495528619) and the Dec 23 sniper artifacts expire Dec 30-31: after that, refetch with the original fetchjobs.

## FULL GAME LONG VIDEO = THE APPROVED LONG-FORM STYLE (Colton, Dec 27 2026: "Love this so much! ... let's save this editing style of the long videos")
Example: gamehype/dec27_full_game_30kill/ (VOD 2959549470, 30-kill MW4 Domination win, 4:00, "MrHype420 30 Kills MW4 Domination Full Game.mp4").
1. Base = the FULL GAME KILL REEL (reel30.py = killreel/reel.py with pre/post window params): 3-moment hook (3 DIFFERENT best plays, title on the first),
   then the whole game in order, every kill (4 s before, 2.5 s after, merge gaps < 4 s), his real lines LOUD (voice boosted, music ducked) with 3D
   captions, swears bleeped, cartoon, KILLS counter 1..N from kill cards + kill feed (must equal the scoreboard), N2 drop on the hook's best shot,
   VICTORY scoreboard, cta card.
2. Then hitfx.py on top: the K5 dopamine hit on EVERY shot (flash, roll, flare, punch-zoom, RGB split + bass hit + chime). Hits = every kill time
   mapped through timeline.json. Audio: his mix untouched + sfx, lookahead limiter, ~-16 LUFS, true peak under 0.
3. NEVER: the ytlong cold open that plays the same shot slow, then again, nor instant replays (Colton: "I don't need the first kill to happen three
   times... just need one"). Never drop his commentary for a montage mix (Colton: "I wanted to mix the two together, not delete it").
4. Kill truth: kill cards (720p crop y668-696 x560-720, red onsets) + kill feed template match of his tag; the end screen count is the target.
5. Title from claude/gaming/cod_youtube_long_keywords.md, e.g. "30 Kills in MW4 Domination (Full Game) | Sniper, Throwing Knives & a Collateral".
6. Old VODs: Twitch deletes them after ~7 days; fetchjob with the VOD id pulls the recorder's Drive copy (fetch-windows.yml).
7. NEXT (Colton Dec 27): a custom song for each video that matches the kills. Not built yet.
- COUNTDOWN (Colton Dec 27: "add the count down for when the game starts and then start running the cut to the first kill... I don't know when the intro stops and the real game starts"):
  after the 3-play hook, play the game's team intro + spawn (drop = intro start .. spawn + 2 s, cartoon/counter off there), with
  "THE GAME STARTS IN" + 3, 2, 1 (one per second, beeps) ending exactly on the spawn (HUD appears), then "GO!" for 1.4 s, then cut to the
  first kill. Example: dec27_full_game_20kill_song (spawn 219.9). If the stream started mid-match (no intro), skip the countdown and say so.
- CUSTOM SONG (Dec 27, first test): ElevenLabs eleven_music_v2_5, 210 s instrumental dubstep/trap prompt. Find its drops (low-band energy jump
  after a near-silent gap), then mkbed.py cuts the song so drop 1 lands on the hook's best shot and drops 2..5 on the biggest kills / his best
  line, 3 s lead-in each; reel21.py "bed": true mixes it with his voice ducking. Song saved in clipper/music/custom/.
- HIS TALK = TOP PRIORITY (Colton Dec 28 2026, after the 14 and 13 kill Rebirth videos: "add camaraderie, or me talking to the teams, or just sound bites in general of me talking out loud... the more of that that we add in here, the better... make it a priority... something that you look for continuously for all clips"). Every full-game video and every clip:
  1. Go through ALL his voice-tag-lit stretches for the whole game, not only the ones next to kills. Keep every clean line that gives the game life: callouts to the squad, hype, banter with teammates, trash talk, laughs, frustration, reactions. Add "extra" windows for good talk even when no kill is near.
  2. Each line must match what is on screen around it (Colton: "I say we were bickering a lot, but we still won. I didn't hear any bickering. I didn't see any dying... didn't see any frustration"). If a line refers to something (bickering, dying, missing shots, a teammate), SHOW that moment too: include the real bickering lines, the death, the miss. If it can't be shown, cut the line.
  3. Teammate lines that set up his line can be used as team captions (cyan + gamertag) when clear and clean, never credited to him.
  4. Still: his tag must be lit for his lines, swears bleeped, private/phone/family talk never used, no names given to whisper.
- EVERY TIME (Colton Dec 28: "Yes!! Let's do this every time"): every full-game video has the countdown before the game. With a team intro:
  3, 2, 1 over the intro ending on the spawn. Stream started mid-match: "THE FULL GAME STARTS IN" 3, 2, 1 over the first frame (frozen,
  darkened, 3 s, beeps), then GO! as the game plays. Example: dec27_full_game_30kill (drop piece = q/cd.mp4 + q/go.mp4).

## NIGHTLY NOTES Dec 28
- Still no stream newer than Dec 16 (Twitch lists 0 VODs; no new MrHype420-*.mp4 in Drive since Dec 17). GHL: only 2 @mrhype4208 posts scheduled for Dec 28-Jan 1, both old "N-day-XXk" repeats (1-mon-613k Dec 28 14:00Z, 2-tue-241k Dec 29 14:00Z): 0 real clips queued.
- New source of fresh moments: the full-game windows fetched for long videos (artifacts "windows", 7 days) are whole games on disk. Run voicetag.py over the whole window, then medium.en on every lit span: it found 2 clips in VOD 2958577219 that earlier transcript passes had skipped or missed (asked_for_slowmo_quickscope, called_b_then_got_three).
- Local test render without Drive access: copy clipper/ to a scratch dir and swap twitch_fetch.py for a shim that cuts "window VOD a b out" from the local file (offset = window start). Both plans rendered locally before the push.
- render_plan.py got per-piece slow-mo ([a, b, speed]).

## WARZONE FULL GAME (Dec 28 2026, example dec28_full_game_wz20, reel_wz.py)
- Kill truth in Warzone = the HUD kill counter (skull number top right, 720p crop y34-64 x1225-1262); read it at 1 fps on contact sheets, then 0.1 s strips around each tick. Total = end screen (VICTORY 20 kills).
- Shot times for hitfx: blood burst in a center-crop strip; skip a hit when no shot is on screen (bleed-out or finish off screen).
- Countdown in Warzone ends on the frame the squad jumps from the plane (here 60.9). reel_wz.py has "countdown" (3, 2, 1, GO with beeps) and "freeze" (hold the VICTORY stats frame under his post-game lines instead of dark helicopter or the squad scoreboard) built in.
- TITLES (Colton Dec 28, top rule): lead with a real YouTube search suggestion (suggestqueries ds=yt). "mw4 domination" and "best quickscope gameplay" return nothing; "mw4 warzone resurgence gameplay", "warzone 20 kills", "warzone zodiac resurgence", "warzone gameplay with commentary", "mw4 sniper gameplay" are real.

## DAILY RUN Dec 28 (scheduled task, evening)
- No new stream (Twitch lists 0 VODs). Built + queued in Daily Clips/2026-12-28 (drivejobs/2026-12-28_daily_run.json): sniper rotation r8 (canyon then Stay Frosty, hook = e canyon triple third quickscope 13.31, ammo 5>4, first time as hook), Throwing Knife Short k6 (hook = 3435 second knife 13.32 "2 KNIVES. ONE LIFE."; finale 2548 three knives), Knife Rank It 6 (rankit_knife_6.json: 15765 long throw 1 VS 2 / 2618 two knives / 2548 three in 6 s).
- Not built: Rank It (any kill) and style test day 4 (no 3 clean unused one-shots; only 2958962421 ~1017.6 Mosin down). Needs new streams.
- Two full-game long videos (Warzone, Rebirth Island, reel_wz.py + hitfx.py, builds in gamehype/2026-12-28_long_wz14_rebirth and gamehype/2026-12-28_long_wz13_casual):
  - VOD 2945683422 window 2500-3830 (local = VOD-2500): Resurgence Quads Rebirth, VICTORY 14 kills, 5.33 K/D, 5559 damage. Jump 448.0 local. Kill ticks (HUD counter, checked on 0.25 s strips): 539.5 564.8 590.0 661.2 674.2 699.2 711.8 928.2 935.0 938.8 1094.8 1198.5 1223.2 (two at once). His mic is on (tag lit) the whole game.
  - VOD 2944595531 window 0-1330: Casual Resurgence Rebirth, VICTORY 13 kills, 8.00 E/D, 6555 damage. Jump ~503.5. Ticks: 611.5 634.0 733.5 752.0 (while redeploying, no shot on screen) 774.8 806.5 936.0 947.0 1043.8 1045.2 1072.2 1183.8 1262.5. Most of his talk is lobby/party chat, few kill lines.
- While dead in Warzone the HUD counter shows the SPECTATED teammate's kills (e.g. 989-1001 showed 10 while his own was 8): read ticks only while he is alive.
- reel_wz gotcha: a piece is "clean" (no counter/cartoon) only if its START is inside a clean range. When VICTORY falls inside a merged window, split the window with a tiny cutout at the VICTORY time ([t, t+0.02]) and start the clean range at the piece start.
- Title search check: WebFetch to suggestqueries was blocked this run (permission prompt unanswered in an unattended run), so titles lead with phrases already verified Dec 28 ("warzone gameplay rebirth island", "warzone resurgence casual", "warzone gameplay with commentary").
- Fetch artifacts are ~1 GB per 22 min window here; decoding whole windows with cv2 seeks is slow: use ffmpeg -ss per range (strips.py / kstrip.py idea in the build folders).

## NIGHTLY NOTES Dec 29
- Still no stream newer than Dec 16 (Twitch lists 0 VODs). GHL: 1 @mrhype4208 post scheduled Dec 29-Jan 2 (old "2-tue-241k" repeat): 0 real clips queued.
- Source tonight: the Dec 28 long-video windows (artifact "windows" of run 52360819492: wz13_2944595531.mp4 = VOD 0-1330, wz14_2945683422.mp4 = VOD 2500-3830). The long-video cfg files (gamehype/2026-12-28_long_*/cfg_*.json "ticks" + "lines", vt.txt = voice-tag spans) point straight at kills and lit lines: 3 clips in ~1 h.
- Hugging Face 429 on the medium.en download again: wait ~150 s and retry.
- Pieces of one plan should not hold 10 s of walking between two kills: split the piece (lock-in clip v1 had it; caught on a local test render).

## DAILY RUN Dec 29 (scheduled task, evening)
- No new stream (Twitch lists 0 VODs). Queued in Daily Clips/2026-12-29 (drivejobs/2026-12-29_daily_run.json): sniper rotation r9 (Domination only, hook = p4 Paris third snipe 15.115, first time as hook), Throwing Knife Short k7 (hook = 2678 second knife "2 KNIVES. 2 SECONDS.", finale 3936 three in 4 s), Knife Rank It 7 (16316 / 3152 / 5543). Not built: Rank It (any kill) and style test day 4 (still no 3 clean unused one-shots).
- Two full-game long videos queued for the helper: Kill Block Domination 33-kill win (VOD 2958577219, the Dec 14 hype-edit game; never had a kill reel) and Zodiac Casual Resurgence 22-kill win (VOD 2956703804, the Dec 12 hype-edit game). Builds gamehype/2026-12-29_long_kb33_domination and _wz22_zodiac.
- MP kill truth that worked fast: sample the kill-card crop (720p y668-696 x560-720) every 0.4 s only where it is red, tile them, and read "1ST KILL".."8TH KILL" by eye; the card sequence summed to exactly the scoreboard (33). The red-onset list alone was noisy (57 onsets for 33 kills).
- Warzone counter sheets: kstrip.py labels sit UNDER each tile; at 1 fps it is easy to read a row off by one (16 s). Confirm every tick on 4 fps strips.
- reel_wz.py (Dec 29 copies) adds "mute" ranges (game+mic at 0.12, no tone) for off-topic talk inside a kill window, and a cutout case for a cut that starts at the window start. freeze entries can name their own image ([a, b, "plane.png"]): used for a clean countdown when he sat in a menu in the plane.
- Delivered-file sizes: a 4:23 video at 3500k is ~122 MB. Use ~2500k video for anything over ~3:15 (enc720 copy enc2500.sh) to stay under 90 MB.
- Short audio: ytlong/rankit outputs peaked at 0 dBFS (true peak up to +1.9 after AAC). gamehype/2026-12-29_long_kb33_domination/limit.py (lookahead gain, lowpass 16.5k, AAC 256k, ceiling 0.78) brings them to about -1 dBTP.
- Helper Results Dec 29: both Dec 28 post jobs ok (14-kill Dec 30 01:05Z, 13-kill Dec 30 20:05Z), 20-kill posted slot Dec 29 20:05Z; the two Dec 28 SAVE jobs failed with network errors (closed connection, TLS) -> retry save jobs queued as 2026-12-29-save-retry-*.json.
- Knife streak candidates 2931992210 1414 / 3099 (Warzone finishes/gunfights) and 2958577219 2183 (two lives) REJECTED. 3 unchecked left (single feed-hit leftovers).

## NIGHTLY NOTES Dec 30
- Still no stream newer than Dec 16 (Twitch lists 0 VODs). GHL: 1 @mrhype4208 post scheduled Dec 30-Jan 3 (2026-12-29-somehow-i-got-ten, Dec 30 16:00Z), so up to 5 clips; 4 passed.
- Source: the Dec 29 long-video windows (artifact run 52588669063: kb33_2958577219.mp4 = VOD 950-1760, wz22_2956703804.mp4 = VOD 880-1770) + the Dec 28 ones (run 52360819492, wz14 = VOD 2500-3830). Both artifacts expire ~Jan 4-5.
- Kill Block (kb33) kill cards: the Dec 14 hype edit's best-play life was really 8 kills (1-6 used there); 7TH/8TH + his death line made tonight's clip. Unused: 6-kill life 1603-1660 (triple 1622-1630 inside; 6th = hype-edit headshot), no line of his. Most of his talk in that game is business talk with his AI (1534-1548 etc.): never use.
- wz22 (Zodiac 22-kill) has almost no clean lines of his and its two triples were in the Dec 12 hype edit: not used.
- 'Even with all the trash talk we still pulled it together' (wz14 3736.6) stays OUT of clips: it is the line Colton flagged Dec 28 (bickering not on screen).
- Local test render via the twitch_fetch shim (Dec 28 note) caught nothing; the 8-kill clip has a ~1 s black respawn frame under his last line (real, left in).

## DAILY RUN Dec 30 (scheduled task, evening)
- No new stream (Twitch lists 0 VODs). Queued in Daily Clips/2026-12-30 (drivejobs/2026-12-30_daily_run.json, confirmed in Drive): sniper rotation r10 (triples slowest to fastest, then the h_frosty triple collateral; hook = p1 shipment third snipe 13.2 "3 KILLS. 2 SECONDS.", first time as hook), Throwing Knife Short k8 (hook = 3152 second hatchet "2 HATCHETS. ONE LIFE.", finale 2663 three knives), Knife Rank It 8 (3153 / 2618 / 2663). Not built: Rank It (any kill) and style test day 4 (still no 3 clean unused one-shots).
- Source artifacts: the Dec 23 sniper windows had expired; refetched all three Dec 23 jobs in one job (fetchjobs/2026-12-30_refetch_sniper_sources.json, run 52815950657, expires ~Jan 6). Symlink /home/claude/work/{yt,oneshot_test,k53}/raw -> that artifact. vault (run 51495528619) / ks / d26 artifacts expire Dec 31-Jan 2: refetch after that.
- 4705 long knife (vault LONG_MP_2955990978_4705): the XP popup is at 7.36 in the vault window (knife_impact_xp.py misses it under the red damage overlay; a lower yellow threshold found it). 6.98 is the throw.
- Memory: 8 GB here. ytlong + rankit + reel_wz at once got OOM-killed. Run renders one at a time (queue script), and start background jobs with setsid nohup ... < /dev/null so a tool timeout does not kill them.
- Long videos: Nov 27 stream 2944595531 game at VOD ~1455-2141 = Rebirth Casual Resurgence VICTORY 31 kills (AAR at VOD ~2225, only in the next window). Built + queued (gamehype/2026-12-30_long_wz31_rebirth). Same stream's Zodiac game (VICTORY 10 kills, VOD ~2330-3124) is weak: last kill ~2840. Dec 10 stream 2954745284 game VOD ~2410-3180: Rebirth 2ND PLACE 15 kills 2.83 E/D 6742 damage (stats card at window local ~1030-1035 = VOD ~3180-3185), lots of snowball talk: second long video.
- reel_wz.py dropkill index is 1-based (h1..h3). [0, t] crashes at the very end (drop_at None) after every piece is rendered; pieces are cached, so fixing the cfg and rerunning is quick.
- Title search check blocked again (web fetch approval not answered in a scheduled run): titles use phrases verified Dec 28.

## NIGHTLY NOTES Dec 31
- Still no stream newer than Dec 16 (Twitch lists 0 VODs; no new MrHype420-*.mp4 in Drive). GHL: 2 @mrhype4208 posts scheduled Dec 31-Jan 4 (the Dec 30 nightly clips, Dec 31 16:00Z + 18:00Z), so up to 5 clips; 3 passed.
- Source: the Dec 30 long-video windows (artifact 18268288378, run 52815753543: wzA_2944595531.mp4 = VOD 1300-2180, wzB = 2170-3140, wzC_2954745284.mp4 = VOD 2150-3240; expires ~Jan 6). The long-video cfg files (gamehype/2026-12-30_long_*/cfg_*.json ticks + lines, vt.txt) point at kills and lit lines again.
- wzC (Dec 10 snowball game): the Dec 10 hype edit used VOD 2563-2731, so only kills after that are clip material. Snowball life 2739-2912 clipped (snowballs until he ran out).
- wzA (Nov 27 31-kill Rebirth win): the bottom-center kill cards show ONE LIFE from the 10TH KILL (MERCILESS from a throwing knife, VOD 1693.6) to the 30TH (2103.3). Read the card crop (720p crop 560x150 at 360,570, 0.3 s after each HUD tick) to prove a long life fast. 15TH-23RD still unused (no clean lines).
- wzB not checked tonight (Zodiac game, noted weak Dec 30). Kills 1-9 of the wzA life (before VOD 1693) not checked.
- Local test render with the twitch_fetch shim (Dec 28 note) on all 3 plans before pushing.
- LATER Dec 31 (Colton, live): the first push had 2 partial cuts of the wzA life (kills 10-14, 24-30): wrong (TOP RULE). Replaced by 2_31_kills_one_life (all 31 kills, cards 1ST-31ST, no deaths) and 3_eight_kills_one_life_full (whole-run fix of the Dec 30 Kill Block clip). The partial mp4/txt files were already in Daily Clips/2026-12-31 and the Drive connector can't trash them (not made by it): Colton deletes them by hand.
- render_plan.py crashes (NoneType format) when a boost/zoom range ends outside every piece: keep boost/zoom ranges inside one piece.

## DAILY RUN Dec 31 (scheduled task, evening)
- No new stream (Twitch lists 0 VODs). Queued in Daily Clips/2026-12-31 (drivejobs/2026-12-31_daily_run.json, confirmed in Drive): sniper rotation r11 (count up 1 kill to 3, collaterals last; hook = f_frosty third snipe 16.05 "3 SNIPES. 7 SECONDS.", first time as hook), Throwing Knife Short k9 (hook = 2618 second knife "2 KNIVES. 3 SECONDS.", finale 5543 four knives), Knife Rank It 9 (809 / 3152 / 2663). Not built: Rank It (any kill) and style test day 4 (still no 3 clean unused one-shots).
- Knife source artifact had expired: refetched the 8 knife windows with the same names/starts (fetchjobs/2026-12-31_refetch_knife_sources.json, run 53019565190, expires ~Jan 7) so old plan times still line up. Symlink /home/claude/work/ks and /home/claude/work/vault/clips -> that artifact.
- Long-video game finder that worked: grep transcripts for "clip that"/kill talk to pick dense streams, fetch whole candidate stretches (fetchjobs/2026-12-31_long_daily_candidates.json, run 53019374784, expires ~Jan 7: c1 = 2931992210 VOD 0-1750, c2 = 2937351364 VOD 1650-2550, c3 = 2936703038 VOD 500-1500 NOT checked yet), then a keyframe contact sheet (ffmpeg -skip_frame nokey, fps=1/10, tile 8x6) shows lobbies, drops and end screens in a minute.
- Built + queued: Zodiac Casual Resurgence VICTORY 29 kills (2937351364, gamehype/2026-12-31_long_wz29_zodiac) and Zodiac Casual Resurgence 5TH PLACE 24 kills (2931992210 game 2, gamehype/2026-12-31_long_wz24_zodiac). Still unused in c1: game 3 (VOD ~1010-1750+, Zodiac, not finished in the window).
- Before landing the HUD kill slot shows players left (person icon, 40s); the skull counter starts at the first kill. A 5TH PLACE card fades in ~2 s before it is fully up: start stats/cutout/clean at the first card frame or the counter and cartoon sit over it.
- 4:45 videos: 2200k video in the 2-pass 720p copy keeps them under 90 MB (enc2200.sh, 85.7 MB).
- Title search check WORKED this run (web-fetch agent; 4 of 8 seeds fetched, 4 blocked). New real suggestions: "warzone resurgence casual gameplay", "warzone resurgence gameplay rebirth island", "warzone gameplay mw4", "warzone gameplay no commentary", "warzone kills compilation", "warzone most kills".

## NIGHTLY NOTES Jan 1 2027
- Still no stream newer than Dec 16 (Twitch lists 0 VODs). GHL: 0 @mrhype4208 posts scheduled Jan 1-5 (the Dec 30 + Dec 31 Daily Clips videos were never scheduled: the Mac poster has not run), so up to 5 clips; 3 passed.
- Source: the Dec 31 long-video candidate windows (artifact 18353412227, run 53019374784, expires ~Jan 7: c1 = 2931992210 VOD 0-1750, c2 = 2937351364 VOD 1650-2550, c3 = 2936703038 VOD 500-1500) + fetchjobs/2027-01-01_nightly_g3_end.json (VOD 2931992210 1740-2070).
- WARZONE KILL CARDS COUNT THE WHOLE GAME, NOT ONE LIFE: in VOD 2931992210 game 3 he died at ~1677 (killcam, squad scoreboard, redeploy) and the next card read 25TH KILL. So "1ST..NTH" cards prove kill order and count, not "no deaths". To claim ONE LIFE, also check for killcams / redeploys (black screen + parachute) between the first and last kill. Tonight's titles say "one game" / "win" instead. The Dec 31 "31 kills, ONE LIFE" clip relied on cards: recheck it for deaths before it posts.
- Tonight = 3 whole-game count-up clips (TOP RULE): 29-kill Zodiac win (2937351364), 24-kill game (2931992210 game 2), 27-kill game (2931992210 game 3). Long-video cfg files (gamehype/2026-12-31_long_*/cfg_*.json ticks + lines) gave ticks and lit lines for the first two; game 3 ticks came from the HUD counter (2 fps crop 56x36 at 1212,28 on 720p, tiled with timestamps) + kill-card red-label onsets.
- medium.en with vad_filter on a 9-minute file drifted word times by up to 70 s; run it per short window (10-30 s) without VAD for caption timings.
- c3 (2936703038 game, max 11 kills, several deaths) checked on a HUD sheet only: weak, not used.

## DAILY RUN Jan 1 2027 (scheduled task, evening)
- No new stream (Twitch lists 0 VODs). Queued in Daily Clips/2027-01-01 (drivejobs/2027-01-01_daily_run.json): sniper rotation r12 (Stay Frosty snowman mode only; first use of g_frosty_triple4_4535 in a rotation: XP popups at 8.7 / 10.1 / 12.1 / 17.4 in that window, four scoped kills in one life, TRIPLE KILL + BLOODTHIRSTY medals; hook = fourth snipe "4 SNIPES. ONE LIFE."), Throwing Knife Short k10 (hook = 2548 second knife 10.88 "2 KNIVES. 4 SECONDS."), Knife Rank It 10 (605 / 2618 / 3936). Not built: Rank It (any kill) and style test day 4 (still no 3 clean unused one-shots).
- Long videos: VOD 2958328566 G1 (Domination bus map, DEFEAT 97-200, 31 kills / 32 elims / 27 deaths; fetchjobs/2027-01-01_long_daily_g1_g3.json, local = VOD) and VOD 2931992210 game 3 (Zodiac Casual Resurgence 6TH PLACE 27 kills; fetchjobs/2027-01-01_long_daily_z27.json, local = VOD-1090, ticks from the Jan 1 nightly ledger note). Builds gamehype/2027-01-01_long_g1_dom31 and _z27_zodiac.
- MP kill truth that worked on G1: feedtrack-style gold-name template (his gold name in the LEFT feed column, goldmask, template from a frame where he is the killer, threshold 0.30, >= 8 hits) gave 38 candidates; tiles of feed crop + center XP crop at candidate+0.3 s read by eye removed 7 duplicates (the same line after it scrolled, usually right before a death line) -> exactly 31 = scoreboard.
- G3 of the same VOD (snow Domination DEFEAT 170-200, 32 kills, 20 deaths, VOD ~1455-2075, gamehype-local window g3_2958328566 = VOD 1400-2130, artifact of run 53182876384, expires ~Jan 8) NOT built: on snow the feed names wash out and 44 candidates could not all be read by eye in time. Still owed. Private talk with his partner at VOD 1434-1460 (before the round starts at ~1457): never use; start its countdown after 1455.
- reel_wz.py "clean" ranges test the PIECE START (x <= a < y): when a cutout splits a piece at t, the clean range must start before t (G1: cutout 499.9, clean from 499.5), or the counter and cartoon sit on the end screen.
- z27 copy of reel_wz.py adds "silence" ranges (game + mic at 0, music only): used for his business talk over the killcam / 6TH PLACE card (VOD 1766-1790), killcam cut out.
- enc2200.sh run with setsid from a wrapper: the wrapper returns at once; never start a second encode to the same output name (two pass-2 runs wrote one file).
- Helper Results Jan 1: Dec 30 jobs all ok (31-kill posted Jan 1 01:05Z, 15-kill scheduled Jan 1 20:05Z, both saves ok). The two Dec 31 jobs (Jan 2 01:05Z / 20:05Z) had no answer ~24 h after they were queued.

## NIGHTLY NOTES Jan 2 2027
- Still no stream newer than Dec 16 (Twitch lists 0 VODs). GHL get-posts returned 401 "route not yet supported by the IAM Service" twice: the queue could not be read, so 3 clips (the base count).
- Tonight = 3 whole-game count-ups (TOP RULE) from the long-video windows still on disk: 14-kill Rebirth win (2945683422, wz14), 15-kill 2ND PLACE snowball game (2954745284, wzC), 13-kill Casual Rebirth win (2944595531, wz13). Ticks from the long-video cfg files, each checked on a pre/post HUD sheet (0 -> N = end screen).
- clipper/mkplan_wholegame.py builds these plans from a small json (ticks + cfg lines + extras + covers); kill windows tick-3.5 .. tick+1.8, lines -0.5/+0.7, merge gaps < 2.5 s, callouts "N!" on each tick, boost + bleep from the lines.
- Lines said over black / killcams after a win go over the end card with "covers" (picture from the end-card time, his audio kept).
- The vertical crop cuts off the KILLS box on the VICTORY / placement card (only E/D and damage show). The N! callouts carry the count; a "zooms" box for the end-card KILLS number would fix it (renderer upgrade).
- All long-video windows with cfg ticks are now used for whole-game clips except kb33 (Kill Block 33 kills, mostly business talk) and wz22 (Zodiac, almost no lines). wz14/wz13 artifact (run 52360819492) expires Jan 4, wzC (run 52815753543) Jan 6.
