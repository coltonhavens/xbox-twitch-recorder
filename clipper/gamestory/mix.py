import json, subprocess
N="/tmp/mus/N2.mp3"
L=[("L1.mp3",6.35),("L2.mp3",11.30),("L3.mp3",17.40),("L4.mp3",22.90),("L5.mp3",26.80),("L6.mp3",39.60)]
dur=lambda f: float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
W=[(a-0.1,a+dur(f)+0.15) for f,a in L]
duck="+".join(f"between(t,{a:.2f},{b:.2f})" for a,b in W)
fc=[f"[1:a]aresample=48000,atrim=start=12.92:duration=31.8,asetpts=PTS-STARTPTS,volume='if(lt(t,0.81),0.55,if(lt(t,2.5),0.9,0.58))':eval=frame[m1]",
    f"[1:a]aresample=48000,atrim=start=91.22:duration=12.12,asetpts=PTS-STARTPTS,volume='if(lt(t,4.83),0.55,if(lt(t,6.6),0.9,0.6))':eval=frame,afade=t=out:st=11.0:d=1.1[m2]",
    "[m1][m2]concat=n=2:v=0:a=1[mus0]",
    f"[mus0]volume='if(gt({duck},0),0.05,1)':eval=frame[mus]",
    f"[0:a]volume='if(gt({duck},0),0.08,0.68)':eval=frame[g]"]
ins=""
for i,(f,a) in enumerate(L):
    fc.append(f"[{i+2}:a]aresample=48000,pan=stereo|c0=c0|c1=c0,volume=1.7,adelay={int(a*1000)}|{int(a*1000)}[v{i}]"); ins+=f"[v{i}]"
fc.append(f"[g][mus]{ins}amix=inputs={2+len(L)}:duration=first:normalize=0,alimiter=limit=0.97[a]")
args=["ffmpeg","-nostdin","-v","error","-y","-i","game.mp4","-i",N]+sum([["-i",f] for f,_ in L],[])+["-filter_complex",";".join(fc),"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","mixed.mp4"]
subprocess.run(args,check=True)
# caption chunks from ElevenLabs word timings
words={
"L1":[("We",0,.255),("lost",.325,.522),("this",.557,.662),("game",.708,.882),("by",.906,.987),("FORTY-FIVE.",1.057,1.602),("And",1.625,1.707),("I",1.765,1.788),("still",1.858,2.043),("got",2.09,2.241),("BEST",2.287,2.496),("PLAY.",2.543,2.798),("Here's",2.821,3.019),("how",3.053,3.17),("it",3.228,3.297),("went.",3.344,3.808)],
"L2":[("To",0,.128),("start",.174,.43),("this",.464,.604),("game,",.662,.906),("I",.929,.952),("died",1.022,1.242),("FIVE",1.289,1.533),("times.",1.579,1.904),("Before",1.939,2.229),("I",2.264,2.287),("got",2.357,2.496),("a",2.531,2.566),("single",2.601,2.902),("kill.",2.949,3.483)],
"L3":[("Then",0,.197),("I",.244,.267),("finally",.348,.65),("hit",.708,.871),("one.",.94,1.161),("And",1.184,1.289),("right",1.347,1.533),("after,",1.567,1.834),("I",1.858,1.892),("take",1.962,2.125),("out",2.159,2.252),("their",2.287,2.426),("best",2.473,2.682),("player.",2.74,3.077),("KINGSLAYER.",3.123,3.901)],
"L4":[("Their",0,.232),("guy",.29,.406),("Luna",.476,.708),("went",.766,.882),("off.",.929,1.091),("THIRTY-NINE",1.115,1.567),("kills.",1.602,1.869),("But",1.904,2.02),("I",2.078,2.101),("got",2.218,2.357),("him",2.403,2.485),("too.",2.531,3.019)],
"L5":[("They're",0,.325),("FOUR",.36,.546),("kills",.615,.894),("from",.952,1.091),("winning.",1.149,1.533),("We're",1.707,1.881),("down",1.904,2.09),("FORTY-EIGHT.",2.159,2.763),("And",2.972,3.111),("then",3.158,3.309),("this",3.367,3.518),("happens.",3.587,4.319)],
"L6":[("THREE",0,.313),("shots.",.348,.755),("Under",.789,.964),("four",1.01,1.161),("seconds.",1.219,1.567),("BEST",1.602,1.8),("PLAY.",1.834,2.09),("Lost",2.125,2.392),("the",2.426,2.496),("game,",2.543,2.833),("won",2.856,2.995),("the",3.042,3.111),("replay.",3.17,3.947)]}
starts=dict(L1=6.35,L2=11.30,L3=17.40,L4=22.90,L5=26.80,L6=39.60)
chunks=[]
for k,ws in words.items():
    s=starts[k]; cur=[]
    for w,a,b in ws:
        cur.append([round(s+a,3),round(s+b,3),w.upper()])
        if w.endswith((".",",")) or len(cur)>=4:
            chunks.append({"t0":cur[0][0]-0.05,"t1":cur[-1][1]+0.15,"role":"me","words":cur}); cur=[]
    if cur: chunks.append({"t0":cur[0][0]-0.05,"t1":cur[-1][1]+0.15,"role":"me","words":cur})
json.dump(chunks,open("chunks.json","w"))
json.dump({k:[(starts[k]+a,starts[k]+b) for _,a,b in v] for k,v in words.items()},open("wordtimes.json","w"))
print(len(chunks),"caption chunks")
