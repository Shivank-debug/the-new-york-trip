"""STEP 2a  hair textures, drawn strand by strand (original artwork): python web/hairtex.py"""
import numpy as np; from PIL import Image,ImageDraw,ImageFilter; import os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out'); rng=np.random.default_rng(5); SS=3
def sheet(name,W,H,cols,maker,bg):
    im=Image.new('RGB',(W*SS,H*SS),bg); al=Image.new('L',(W*SS,H*SS),0); d=ImageDraw.Draw(im); a=ImageDraw.Draw(al); cw=W/cols
    for c in range(cols):
        seg=[]                                                 # (depth, x0,y0,x1,y1, colour, width)
        for X,Y,Z,col,wd in maker(c):
            for i in range(len(X)-1): seg.append((Z[i],(c+X[i])*cw*SS,Y[i]*H*SS,(c+X[i+1])*cw*SS,Y[i+1]*H*SS,tuple(int(v) for v in np.clip(col[i],0,255)),wd[i]*SS))
        for z,x0,y0,x1,y1,co,w in sorted(seg,key=lambda s:s[0]):
            lo,hi=c*cw*SS+3,(c+1)*cw*SS-3
            if min(x0,x1)<lo or max(x0,x1)>hi: continue
            d.line((x0,y0,x1,y1),fill=co,width=max(1,round(w))); a.line((x0,y0,x1,y1),fill=255,width=max(1,round(w)))
    a_=al.resize((W,H),Image.LANCZOS); base=im.resize((W,H),Image.LANCZOS); n=np.asarray(base).astype(float); m=np.asarray(a_)[...,None]/255.
    bl=np.asarray(base.filter(ImageFilter.GaussianBlur(6))).astype(float); rgb=n*m+bl*(1-m); Image.fromarray(np.dstack([rgb,np.asarray(a_)]).astype('uint8'),'RGBA').save(f'{OUT}/{name}.png'); print(name)
def straight(c):
    n=[170,150,110,60][c]; y=np.linspace(0,1,40)
    for i in range(n):
        x0=rng.normal(.5,.19); x1=.5+(x0-.5)*rng.uniform(.25,.95)+rng.normal(0,.05); L=rng.beta(5,1.4) if c<3 else rng.uniform(.4,1); ph=rng.uniform(0,6.28); X=x0+(x1-x0)*y**1.4+.018*np.sin(y*5+ph)*y; b=rng.uniform(.65,1.45); sh=.75+.5*np.exp(-((y-.35)/.16)**2)
        yield X,y*L,np.full(40,rng.random()),np.outer(b*sh,[27,23,23]),np.clip(2.1*(1.1-y**3),.8,2.1)
def curl(c):                                                       # three slim ringlets per card
    Q=620; y=np.linspace(0,1,Q)
    for g in range(3):
        cx=[.20,.50,.80][g]+rng.normal(0,.03); turns=rng.uniform(13,18); ph=rng.uniform(0,6.28); L0=rng.uniform(.80,1.); dr=.05*np.sin(y*rng.uniform(4,7)+ph); tone=rng.uniform(.8,1.2)
        for i in range(34):
            r=.135*rng.normal(1,.13)*np.clip(y/.06,.4,1)*(1-.18*y); dp=rng.normal(0,.40); L=L0*(rng.uniform(.93,1) if i%5 else rng.uniform(.7,.95)); an=ph+dp+turns*6.283*y+.5*np.sin(y*8+ph); off=rng.normal(0,.014)
            X=cx+dr+off+r*np.cos(an); Z=np.sin(an)+g*.05; Y=y*L*.985+.008*np.sin(an); b_=rng.uniform(.75,1.3)*tone; sh=(.16+.95*np.clip(np.sin(an)*.5+.5,0,1)**1.4)*(1+.7*np.clip(np.cos(an-1.1),0,1)**8)
            yield X,Y,Z,np.outer(b_*sh,[52,33,25]),np.full(Q,1.9)
sheet('shivank_hair',1024,1024,4,straight,(24,20,20)); sheet('krishna_hair',1024,2048,4,curl,(30,20,16))
