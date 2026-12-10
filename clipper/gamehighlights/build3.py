import json, subprocess
exec(open('build.py').read().split("T=[]; t=0")[0])   # reuse seg(), run(), magfc(), FONT, ENC
P=json.load(open('plan.json')); C={c[0]:c for c in P["C"]}
cut={}
for a,b,co,ci,sc in P["cuts"]: cut[(a,"out")]=co; cut[(b,"in")]=ci
cut[("db","out")]=1073.4; cut[("st","out")]=1027.6
T=[]; t=0
def add(f,d,tag,marks=()):
    global t; T.append({"f":f,"t":round(t,3),"d":round(d,3),"tag":tag,"marks":[(round(t+m,3),lab) for m,lab in marks]}); t+=d
add("o.mp4",seg("o.mp4",1265.3,1269.6,fin=0.2),"OPEN Best Play banner",[(0.0,"IMPACT")])
order=["st","s1","s2","db","d1","lu","d2","l2"]
for nm in order:
    _,s0,e0,K,labs,lim=C[nm]
    a=cut.get((nm,"in"),s0); b=cut.get((nm,"out"),e0)
    extra=""
    if nm=="st":
        for i,k in enumerate(K):
            nxt=K[i+1]-a if i+1<len(K) else 999
            extra+=f",drawtext=fontfile={FONT}:text='STREAK {i+1}':x=w-tw-60:y=56:fontsize=84:fontcolor=0xFFCD00:borderw=8:bordercolor=black:enable='between(t,{k-a:.2f},{nxt:.2f})'"
    m0=K[-1]-a+0.1; m1=min(b-a-0.05,K[-1]-a+2.4)
    mag=(m0,m1) if m1-m0>0.6 else None
    d=seg(nm+".mp4",a,b,extra=extra,mag=mag)
    mk=[(k-a,"KILL:"+l) for k,l in zip(K,labs)]
    if nm in ("d1","d2"): mk.append((d-0.4,"DEATH"))
    if nm=="db": mk.append((d-0.2,"DEATH"))
    add(nm+".mp4",d,nm,mk)
a=cut[("t1","in")]; sl0=1245.96-0.30
add("t1.mp4",seg("t1.mp4",a,sl0),"triple: shots 1,2",[(1242.15-a,"KILL:ONE"),(1244.10-a,"KILL:TWO")])
add("t2.mp4",seg("t2.mp4",sl0,sl0+0.98,speed=0.35,mag=(1.6,2.75)),"slow-mo third shot + pop-ups",[(0.857,"BIG:THREE")])
add("r.mp4",seg("r.mp4",1272.1,1284.4),"BEST PLAY replay (game's own)",[(0.0,"IMPACT")])
from PIL import Image, ImageDraw, ImageFont
W,H=1920,1080; im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
x0,y0,w,h=1140,120,700,840
d.rounded_rectangle((x0,y0,x0+w,y0+h),28,fill=(8,10,14,225),outline=(41,182,216,255),width=5)
tf=ImageFont.truetype(FONT,58); f=ImageFont.truetype(FONT,50); s=ImageFont.truetype(FONT,34)
d.text((x0+40,y0+30),"MY GAME",font=tf,fill=(255,255,255,255))
rows=[("BEST PLAY","YES",(57,255,20)),("KILLS","17",(255,255,255)),("BEST STREAK","5",(255,205,0)),("TRIPLE KILL","1",(255,205,0)),("DOUBLE KILL","1",(255,205,0)),
      ("QUICK SCOPES","3",(41,182,216)),("KINGSLAYER","1",(230,32,40)),("KILLED LUNA (39 KILLS)","2X",(230,32,40)),("RESULT","LOST 105-150",(230,32,40))]
y=y0+125
for k,v,c in rows:
    d.text((x0+40,y),k,font=s,fill=(190,190,190,255)); vw=d.textlength(v,font=f)
    d.text((x0+w-40-vw,y-10),v,font=f,fill=c+(255,),stroke_width=3,stroke_fill=(0,0,0,255)); y+=76
im.save("stats.png")
run(["-ss","1290.0","-i",TS,"-loop","1","-i","stats.png","-f","lavfi","-t","5","-i","anullsrc=r=48000:cl=stereo","-filter_complex",
     "[0:v]trim=end_frame=1,scale=3840:2160,loop=loop=150:size=1:start=0,zoompan=z='1+0.05*on/150':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=30,trim=end_frame=150[b];[1:v]format=rgba,fade=t=in:st=0.6:d=0.4:alpha=1[o];[b][o]overlay=0:0:shortest=1,fade=t=out:st=4.2:d=0.8[v]",
     "-map","[v]","-map","2:a","-frames:v","150",*ENC,"a.mp4"])
add("a.mp4",5.0,"After Action Report + MY GAME stats")
json.dump(T,open("timeline.json","w"),indent=1)
open("list.txt","w").write("".join(f"file '{x['f']}'\n" for x in T))
for x in T: print(f"{x['t']:7.2f} {x['d']:5.2f} {x['tag']}  {[l for _,l in x['marks']]}")
print("total",round(t,2))
