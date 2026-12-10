# Match reports (test on VOD 2952625718, Dec 9)
1. Download full VOD (rawfetch.py VOD 0 END full.ts, ~10 s).
2. Split games: keyframe crops of the score panel under the minimap (crop=200:140:0:160) -> tesseract -> mode (TEAM DEATHMATCH / DOMINATION / GRIND...), timer, scores; gaps + "SCORE LIMIT REACHED" + VICTORY/DEFEAT screens = boundaries.
3. Results + real stats: end-of-match scoreboard (crop 1180x300 at 40,300) has every player's kills/deaths; his row is gold. Rosters from it drive name matching.
4. Deaths: xpkills deaths() matches the scoreboard almost exactly. Killer: ATTACKERS panel shows 0.2-1.6 s BEFORE that death time (red names, red-mask + fuzzy match to enemy roster). Works well on bright red names, poorly on dark red ones.
5. Kills/medals: XP onsets; medal text OCR (crop 750,295 310x125, 4x lanczos, >170) with fuzzy match; victim = red name on the gold kill-feed row. TDM: XP events ~= kills+assists. Domination XP is mixed with captures.
6. "BEST PLAY" screen after the scoreboard names who got Play of the Game.
Story fields per game: result, his K/D, best one-life run, multi-kills, medals (REVENGE/KINGSLAYER...), rivals (who he killed most / who killed him), soundbites in that game (SOUNDBITES.md).
