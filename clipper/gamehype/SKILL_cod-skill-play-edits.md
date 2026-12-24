---
name: cod-skill-play-edits
description: Build MrHype420 Call of Duty SKILL PLAY edits from a stream - the Streak Run (one life, the big kill streak from spawn to the payoff killstreak) and the Multi-Kill Only cut (only double/triple+ kills, match-cut). Also the filter that keeps "just streaming" moments out of every clip. Use for streak videos, "just the 10 kill streak", "only the triples/doubles", skill play edits, or any time clips feel like filler.
---

# MrHype420 Skill Play Edits

Colton's rule (Dec 23 2026): "We need more stuff that shows my skill play."
A clip earns its spot because of what he DID in the game, not because he was talking on stream.
Repo: coltonhavens/xbox-twitch-recorder, branch `clipper` (never `main`). Work notes go in clipper/RUNBOOK.md.

## 0. THE SKILL FILTER (applies to every clip, every style, every night)

Before a moment goes in ANY edit, it must have at least one of these on screen:
- 2+ kills inside ~4 s (game shows DOUBLE / TRIPLE / MULTI medal)
- a kill streak earned (UAV, Sentry, Gunship, etc. banner) or a streak getting kills
- a rare medal (MERCILESS, BLOODTHIRSTY, KINGSLAYER, COLLATERAL, LONGSHOT)
- a clutch (last alive, win the gunfight at low health, round/match-winning kill)
- a hard shot (quick-scope, no-scope, long sniper, throwing knife, mid-air)

CUT these, even if he is talking: looting, walking, menus, lobby talk, single routine kills,
deaths that end nothing, "why am I so slow" moments with no payoff.
Talking is a BONUS laid over skill play, never the reason for the clip.
A clip that fails the filter is not made. Fewer, better clips beat filler.

## 0b. CONTEXT: EVERY CLIP IS A STORY (Colton, Dec 23 2026)
- SETUP -> PAYOFF. A stranger gets why it's a video in the first 3 s and gets a payoff at the end.
- Show what the line claims. "That shotgun was working me" = every death to that shotgun first (death 1, 2, 3), then the revenge.
  "Looking for a clip" = him saying it 2-3 times + the misses, then the punchline.
- A single death is never a clip. Deaths only as setup (revenge), as a repeated-fail meme, or as a streak ending.
- Look minutes back in the same game for the setup: same enemy in the feed, same line in the transcript.
- No forced theme days (Montage Monday is gone). If only 1-2 clips pass, make 1-2.
- Write the story in one line before cutting. Can't write it = don't make it.

## 1. STYLE A: STREAK RUN (one life, spawn to payoff)

The whole video is ONE life: the life where he built the big streak.
Example: Dec 22 Shipment game, final life = 10 straight kills -> GUNSHIP -> 16 gunship kills -> VICTORY.

Finding it:
- Kill times = the game's own kill cards ("1ST KILL"..."10TH KILL") + feed ticks.
- Death times = "KILLED BY" OCR + reset before any "1ST KILL" card.
- A life = spawn after one death to the next death. Pick the life with the most kills or
  the biggest streak reward. 10+ kills or a Gunship/air streak = its own video.

Structure:
1. HOOK (2-3 s): the payoff moment in slow-mo (streak getting a multi-kill), darkened 35%,
   2 lines of massive text: line 1 white ~190 px ("10 IN A ROW"), line 2 neon green ~150 px
   ("THEN THE GUNSHIP"). Text says what he did, in his words, no hype words.
2. SPAWN: start on the spawn of that life, KILL STREAK counter showing 0.
3. EVERY kill of that life in order. Cut dead time between kills (keep ~2-3 s lead-in, ~1 s after).
4. Each streak: EARNED (spotlight box on the game's own banner + announcer "... ACQUIRED"),
   USED (tablet / placement / plane), WORKING (its kills, counter climbing).
5. Rare medals get the spotlight. Doubles/triples do NOT (max 1-2 triple slow-mos per video).
6. End on VICTORY + scoreboard if the match ended in that life, then the cta.py end card.

Counter: "KILL STREAK" big number, "ELIMS" under it. Resets to 0 on EVERY death.
Keep pace fast/slow: fast kills, one slow beat at each streak.

Fastest build: if a Journey edit of the game exists, cut the Streak Run out of it
(counters, spotlights and house mix are already baked in):
  python3 clipper/gamehype/streak_run.py <journey16.mp4> <life_start> <life_end> <hook_a> <hook_b> "LINE 1" "LINE 2" <outbase>
It writes <outbase>16.mp4 + V.mp4 and runs cta.py on both -> *_cta.mp4.
Use two -ss inputs of the mp4 (one trim graph over the same input runs out of memory).
From scratch: build the life with journey_full.py rules (G.mp4 single extraction, 30 fps CFR,
never separate -ss seeks into the .ts), then housemix.py.

## 2. STYLE B: MULTI-KILL ONLY (doubles, triples and better)

Only moments where the game shows a DOUBLE / TRIPLE / MULTI medal. Nothing else.
- Order: doubles build up, triples after, best one last (or best one as the hook too).
- Every triple MUST show the game's TRIPLE KILL medal on screen. No medal visible = not a triple clip.
- Match cuts between clips (mc2.py: scope-ring / crosshair alignment), cut on the shot.
- Slow-mo on the third kill of a triple and on weapon switches (minterpolate).
- No spotlight on doubles/triples. Short: 30-75 s.

## 3. AUDIO (always housemix.py, never by hand)

housemix.mix(vin, out, voice=[...], announcer=[...], music=...):
music bed 0.10 (fades in 1.5 s), drops to 0.02 and game to 0.45 under his voice/announcer.
His real lines only when they land on a skill moment.
Announcer: HeyGen "Wade" pitched -3 (ElevenLabs is blocked). Never imitate real people.

## 4. OUTPUT

- 16:9 for YouTube, 1080x1920 blur-fill vertical for TikTok/Reels/Shorts.
- Always run cta.py (PLAY WITH ME: MRHYPE420.COM tag + end card). Keep each file under 90 MB.
- Show Colton a short demo (a few cuts) before running a full video.

## 5. POSTING (only when Colton asks)

Gaming accounts only: TikTok @mrhype4208, Instagram @mrhype_420 (reel), YouTube MRHYPE 420.
Never Facebook, LinkedIn, coltonhavens6, @coltonhavens YouTube. See mrhype420-cod-poster.
The GHL connector cannot set a YouTube title; YouTube goes through the Mac command with
youtubePostDetails.title. Captions: plain, his voice, no em dashes, end with mrhype420.com.

## Dopamine look on every edit (Colton, Dec 24 2026)
Every edit made with this skill gets the Sniper Montage K5 hit stack on each kill (white flash, camera roll, anamorphic flare, punch zoom, colour split, bass hit + chime), a slow-mo one-shot hook with the music slam on the shot, slow-mo/replay only on the hook and collaterals, real speed everywhere else. See RUNBOOK DEC 10 STANDING RULES. Don't re-edit old videos.
