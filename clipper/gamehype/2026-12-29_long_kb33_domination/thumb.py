import sys
from PIL import Image,ImageDraw,ImageFont,ImageEnhance
src,out,l1,l2,cx,cy=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4],float(sys.argv[5]),float(sys.argv[6])
F="/home/claude/xbox-twitch-recorder/clipper/fonts/Inter-ExtraBold.otf"
im=Image.open(src).convert('RGB'); W,H=im.size; cw,ch=int(W*0.72),int(H*0.72)
x=int(min(max(cx*W-cw/2,0),W-cw)); y=int(min(max(cy*H-ch/2,0),H-ch))
im=im.crop((x,y,x+cw,y+ch)).resize((1280,720),Image.LANCZOS)
im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.35)).enhance(1.15)
ov=Image.new('RGBA',(1280,720),(0,0,0,0));d=ImageDraw.Draw(ov)
for i in range(300): d.line([(0,720-300+i),(1280,720-300+i)],fill=(0,0,0,int(200*i/300)))
im=Image.alpha_composite(im.convert('RGBA'),ov); d=ImageDraw.Draw(im)
def txt(t,size,yy,fill):
    f=ImageFont.truetype(F,size)
    while d.textlength(t,font=f)>1220: size-=6; f=ImageFont.truetype(F,size)
    w=d.textlength(t,font=f); d.text(((1280-w)/2,yy),t,font=f,fill=fill,stroke_width=max(6,size//14),stroke_fill='black')
txt(l1,190,400,(255,205,0)); txt(l2,92,600,'white')
im.convert('RGB').save(out,quality=92)
