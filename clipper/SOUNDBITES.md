# Soundbite library (verified speaker via voice-chat list)
Colton's own voice is NOT shown in the in-game voice list; if nobody else is listed while a line is spoken, it's him.

| VOD | time (s) | line | speaker | used |
|---|---|---|---|---|
| 2952625718 | 23.88-25.0 | "I'm crying now." | Colton (no one else listed) | Sniper Montage v4 hook |
| 2952625718 | 142.6-146.0 | "I'm literally running around shotgunning these [bleep] in the back with this pistol and they gettin' mad. Get mad!" | teammate KxWavey23 | hook |
| 2952625718 | 106.97-108.05 | "Finally, I did it." (one kill now) | TEAMMATE Mr Yom (game 1 scoreboard: Shadow Company, his team) | v4 body |
| 2952625718 | 229.85-230.85 | "You're on fire, man!" | TEAMMATE Mr Yom (was mislabeled ENEMY in Sniper Montage v4-v6, never posted) | v4 body |
| 2952625718 | 183.30-184.64 | "You can feel that drop." | Colton (no one else listed) | Collateral Montage v1 hook, right before the slam |
| 2952625718 | 187.75-189.86 | "I got 38 tags on me." | teammate [Touch]ShaquilleOatmeal | Collateral Montage v1 |
| 2952625718 | 827.85-829.62 | "I thought it was hilarious." | teammate No skill campers (cyan) | Collateral Montage v1 |
| 2952625718 | 790.96-793.92 | "How am I going to kill all of you?" | unclear (jstogryn + No skill campers listed) | - |
| 2952625718 | 100.6-102.5 | "Hey, hey, hey, hey!" | unclear (ShaquilleOatmeal or Mr Yom) | - |
| 2952625718 | 674.6-678.3 | "Wow, there's a guy just laying down, [bleep] [bleep]" | unclear (Colton dead on killcam, jstogryn listed) | - |
| 2952625718 | 756.7-758.0 | "Oh, yeah!" | unclear ("No skill campers" listed) | - |

Stream 2954152641: almost no player talk on the stream audio, mostly the game announcer.
Pipeline: audiofetch.py VOD out.wav (Audio_Only rendition) -> base.en 20s-chunk pass to spot talk -> filter announcer phrases -> medium.en on candidates -> check voice list frames for speaker.
