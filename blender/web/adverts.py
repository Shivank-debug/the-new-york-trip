"""Invented adverts for Times Square, drawn in code: python web/adverts.py"""
import os,math,numpy as np; from PIL import Image,ImageDraw,ImageFont,ImageFilter
OUT=os.path.dirname(os.path.abspath(__file__))+'/out/ads/'; os.makedirs(OUT,exist_ok=True); F=lambda n,s:ImageFont.truetype('C:/Windows/Fonts/'+n+'.ttf',s); rng=np.random.default_rng(6)
def fit(d,txt,font,w,h):
    s=10
    while True:
        f=F(font,s+4); b=d.multiline_textbbox((0,0),txt,font=f,spacing=s*.12,align='center')
        if b[2]-b[0]>w or b[3]-b[1]>h: return F(font,s)
        s+=4
def put(d,txt,font,box,col,shadow=None):
    x0,y0,x1,y1=box; f=fit(d,txt,font,x1-x0,y1-y0); c=((x0+x1)/2,(y0+y1)/2)
    if shadow: d.multiline_text((c[0]+6,c[1]+7),txt,font=f,fill=shadow,anchor='mm',align='center',spacing=f.size*.12)
    d.multiline_text(c,txt,font=f,fill=col,anchor='mm',align='center',spacing=f.size*.12)
def base(w,h,a,b,ang=0):
    y,x=np.mgrid[:h,:w]; t=np.clip((x/w*math.sin(ang)+y/h*math.cos(ang)),0,1)[...,None]; return Image.fromarray((np.array(a)*(1-t)+np.array(b)*t).astype('uint8'))
def pigeon(d,cx,cy,s,c=(88,98,120),neck=(46,120,104)):
    d.ellipse((cx-1.1*s,cy-.55*s,cx+.9*s,cy+.65*s),fill=c); d.polygon([(cx-.9*s,cy),(cx-1.9*s,cy+.35*s),(cx-1.7*s,cy+.65*s),(cx-.6*s,cy+.5*s)],fill=c); d.ellipse((cx+.25*s,cy-1.15*s,cx+1.05*s,cy+.25*s),fill=neck); d.ellipse((cx+.42*s,cy-1.45*s,cx+1.12*s,cy-.75*s),fill=c); d.polygon([(cx+1.08*s,cy-1.18*s),(cx+1.45*s,cy-1.05*s),(cx+1.06*s,cy-.98*s)],fill=(40,36,34)); d.ellipse((cx+.76*s,cy-1.25*s,cx+.94*s,cy-1.07*s),fill=(240,120,30)); d.ellipse((cx+.81*s,cy-1.20*s,cx+.89*s,cy-1.12*s),fill=(10,10,10)); d.ellipse((cx-.9*s,cy-.35*s,cx+.35*s,cy+.4*s),fill=tuple(int(v*.78) for v in c))
    for q in(-.1,.2): d.line((cx+q*s,cy+.6*s,cx+q*s,cy+1.0*s),fill=(210,90,60),width=max(2,int(.08*s)))
def ad(n,w,h,fn):
    im=fn(w,h); im.save(OUT+n+'.png')
def a1(w,h): im=base(w,h,(16,60,130),(90,170,220)); d=ImageDraw.Draw(im); [d.ellipse((x,y,x+r*2.6,y+r),fill=(235,244,250)) for x,y,r in((w*.05,h*.72,h*.16),(w*.55,h*.82,h*.2),(w*.7,h*.12,h*.1))]; pigeon(d,w*.30,h*.56,h*.24); put(d,'PIGEON\nAIR','impact',(w*.53,h*.12,w*.96,h*.66),(255,236,190),(10,30,80)); put(d,'No refunds. Only crumbs.','georgiab',(w*.5,h*.70,w*.97,h*.82),(255,255,255)); return im
def a2(w,h): im=base(w,h,(150,16,40),(70,6,24)); d=ImageDraw.Draw(im); [d.ellipse((w/2-r,h*.42-r,w/2+r,h*.42+r),outline=(255,200,90),width=5) for r in range(int(w*.1),int(w*.9),int(w*.09))]; d.ellipse((w*.16,h*.42-w*.34,w*.84,h*.42+w*.34),fill=(245,190,60)); put(d,'HONK!','impact',(w*.2,h*.34,w*.8,h*.50),(130,12,34)); put(d,'THE MUSICAL','georgiab',(w*.08,h*.74,w*.92,h*.84),(255,235,200)); put(d,'Now in its 9th loud year','georgiab',(w*.1,h*.87,w*.9,h*.92),(255,205,130)); return im
def a3(w,h):
    im=base(w,h,(250,196,60),(240,130,40)); d=ImageDraw.Draw(im); r=min(w,h)*.30; c=(w*.5,h*.36); d.ellipse((c[0]-r,c[1]-r,c[0]+r,c[1]+r),fill=(188,112,48)); d.ellipse((c[0]-r*.86,c[1]-r*.92,c[0]+r*.8,c[1]+r*.72),fill=(214,146,72)); d.ellipse((c[0]-r*.34,c[1]-r*.34,c[0]+r*.34,c[1]+r*.34),fill=(246,170,52))
    for i in range(60): a=rng.uniform(0,6.3); q=rng.uniform(.45,.85)*r; x,y=c[0]+math.cos(a)*q,c[1]+math.sin(a)*q; d.ellipse((x-6,y-4,x+6,y+4),fill=(250,236,200))
    put(d,'BAGEL\nOPERA','impact',(w*.08,h*.66,w*.92,h*.90),(110,30,20)); return im
def a4(w,h): im=base(w,h,(10,14,40),(44,20,80)); d=ImageDraw.Draw(im); [d.ellipse((x,y,x+3,y+3),fill=(255,250,220)) for x,y in rng.uniform(0,1,(90,2))*[w,h]]; d.pieslice((w*.62,h*.08,w*.94,h*.08+w*.32),0,360,fill=(255,226,150)); d.ellipse((w*.56,h*.03,w*.86,h*.03+w*.30),fill=(18,16,48)); put(d,'NAP\nHOTEL','impact',(w*.06,h*.36,w*.94,h*.76),(255,228,170)); put(d,'Check in. Pass out.','georgiab',(w*.08,h*.82,w*.92,h*.91),(200,200,255)); return im
def a5(w,h): im=base(w,h,(12,110,104),(6,60,72)); d=ImageDraw.Draw(im); put(d,'UMBRELLAS','impact',(w*.05,h*.12,w*.95,h*.46),(255,255,255)); put(d,'(you should have\nbought one yesterday)','georgiab',(w*.08,h*.54,w*.92,h*.88),(255,214,110)); return im
def a6(w,h): im=base(w,h,(240,234,220),(214,196,166)); d=ImageDraw.Draw(im); put(d,'MOSTLY\nCOFFEE','impact',(w*.08,h*.08,w*.92,h*.50),(72,36,20)); x,y=w*.5,h*.74; r=w*.2; d.pieslice((x-r,y-r,x+r,y+r),0,180,fill=(150,26,40)); d.arc((x+r*.7,y-r*.1,x+r*1.45,y+r*.6),-90,120,fill=(150,26,40),width=int(r*.17)); d.ellipse((x-r,y-r*.16,x+r,y+r*.16),fill=(60,28,14)); return im
def a7(w,h): im=base(w,h,(230,50,110),(250,140,60),.8); d=ImageDraw.Draw(im); put(d,'EXTRA\nPICKLES','impact',(w*.06,h*.10,w*.94,h*.72),(255,255,240),(120,20,60)); put(d,'You know you want to','georgiab',(w*.1,h*.78,w*.9,h*.89),(255,245,210)); return im
def a8(w,h): im=base(w,h,(20,20,24),(50,46,60)); d=ImageDraw.Draw(im); put(d,'TAXI!\nTHE BALLET','impact',(w*.06,h*.08,w*.94,h*.70),(250,190,30)); [d.rectangle((i*w/16,h*.80+(i%2)*h*.05,(i+1)*w/16,h*.85+(i%2)*h*.05),fill=(250,190,30)) for i in range(16)]; return im
def a9(w,h): im=base(w,h,(30,70,60),(14,34,40)); d=ImageDraw.Draw(im); put(d,'LOST?','impact',(w*.06,h*.1,w*.94,h*.52),(255,240,210)); put(d,'Same. — The Map Shop','georgiab',(w*.06,h*.60,w*.94,h*.78),(240,190,100)); return im
def a10(w,h): im=base(w,h,(250,240,225),(250,210,190)); d=ImageDraw.Draw(im); [d.rectangle((0,y,w,y+h*.05),fill=(200,40,60)) for y in np.arange(0,h,h*.1)]; d.rectangle((w*.1,h*.22,w*.9,h*.78),fill=(250,244,232)); put(d,'SOCKS\nON ICE','impact',(w*.16,h*.27,w*.84,h*.73),(24,40,90)); return im
def tick(w,h): im=Image.new('RGB',(w,h),(8,6,8)); d=ImageDraw.Draw(im); f=F('bahnschrift',int(h*.72)); d.text((h*.3,h*.5),'  RAIN EXPECTED IN FOUR MINUTES   +++   PIGEON DENIES EVERYTHING   +++   TWO TOURISTS SEEN HAVING A GREAT TIME   +++   ',font=f,fill=(255,150,40),anchor='lm'); return im
for n,w,h,f in(('air',1200,700,a1),('honk',700,1300,a2),('bagel',800,1000,a3),('nap',800,1000,a4),('umbrella',1200,600,a5),('coffee',800,1100,a6),('pickles',1000,800,a7),('taxi',1000,800,a8),('lost',1200,600,a9),('socks',900,900,a10),('tick',4000,120,tick)): ad(n,w,h,f)
