import json
T=[183.9,219.3,284.8,294.2,296.8,312.5,337.8,354.8,389.8,464.8,467.2,487.0,524.8,537.8,537.85,537.9,672.9,672.95,673.0,737.0,833.5,852.0]
assert len(T)==22
calls=[]
for t in T:
    if t in (537.85,537.9,672.95,673.0): continue
    if t in (537.8,672.9): calls.append([t-0.15,"3 KILLS!",6,"SMOKED"])
    elif t==852.0: calls.append([t-0.15,"HEADSHOT!",6,"SMOKED"])
    else: calls.append([t-0.15,"KILL!",4])
lines=["NICE.@859.46-860.30 THERE@861.70-862.10 YOU@862.10-862.26 GO!@862.26-862.54"]
g=dict(title=["22 KILL WIN","WARZONE ZODIAC"],hook=[[532.8,540.0],[668.2,675.2],[847.6,854.2]],dropkill=[1,537.65],
 drop=[102.6,109.0],end=864.6,stats=[858.75,22],calls=calls,ticks=T,lines=lines,bleep=[],laugh=[],
 death=[[396.6,401.5],[588.6,592.5]],mags=[],slow=[[851.6,852.1]],
 extra=[[394.5,402.0],[586.5,592.5],[855.0,864.6]],cutout=[[481.0,485.4],[858.7,858.72]],mute=[],
 gap=4.0,pre=4.0,post=2.5,clean=[[102.0,109.1],[858.7,865.0]],
 music="/home/claude/xbox-twitch-recorder/clipper/music/phonk_1.mp3",music_drop=13.77,bed=False,
 countdown={"piece":"drop","n3":103.6,"go":106.6,"go_len":1.4,"text":"THE GAME STARTS IN"},
 freeze=[[859.6,865.0],[102.6,105.95,"plane.png"]],freeze_img="vic.png")
json.dump(g,open('/home/claude/w/cfg_wz22.json','w'))
