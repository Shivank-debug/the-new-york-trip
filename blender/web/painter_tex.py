"""Paints the painter's texture sheet (run before painter.py):  python web/painter_tex.py"""
import os,math,numpy as np; HERE=os.path.dirname(os.path.abspath(__file__)); UD=os.path.join(HERE,'../userdir/extensions/.user/blender_org/mpfb/data'); OUT=HERE+'/out/'; rng=np.random.default_rng(4)
# ---- textures, painted onto one sheet
from PIL import Image,ImageDraw,ImageFilter
A=UD+'/clothes/'; im=lambda p,sz:Image.open(p).convert('RGB').resize(sz,Image.LANCZOS)
S=2048; at=Image.new('RGB',(S,S),(120,110,95)); nm_=Image.new('RGB',(S,S),(128,128,255)); ao=Image.new('RGB',(S,S),(255,)*3); box_=lambda b_:(int(b_[0]*S),int((1-b_[3])*S),int(b_[2]*S),int((1-b_[1])*S))
def paste(dst,img,b_): x0,y0,x1,y1=box_(b_); dst.paste(img.resize((x1-x0,y1-y0),Image.LANCZOS),(x0,y0))
s3=A+'male_casualsuit03/male_casualsuit03_'; t=np.asarray(im(s3+'diffuse.png',(1024,2048))).astype(float)/255; h=t.max(2)-t.min(2); blue=(t[...,2]>t[...,0]+.02); L=t.mean(2,keepdims=True); jean=np.clip(L*1.25,0,1)*np.array([.52,.40,.29])*1.3; red=np.clip((t[...,0]-t[...,1])/.18,0,1)[...,None]; shirt=np.array([.080,.215,.260])*(1.1+L*.9)*red+(1-red)*np.clip(L*1.1,0,1)*np.array([1.,.95,.84]); t=np.where(blue[...,None],jean,shirt); t=Image.fromarray((np.clip(t,0,1)*255).astype('uint8')); paste(at,t,(0,0,.5,1)); paste(nm_,im(s3+'normal.png',(1024,2048)),(0,0,.5,1)); paste(ao,im(s3+'ao.png',(1024,2048)),(0,0,.5,1))
sh=np.asarray(im(A+'shoes04/shoes04_diffuse.png',(512,512))).astype(float).mean(2,keepdims=True)/255; paste(at,Image.fromarray((np.clip(sh*np.array([.75,.45,.28])*1.2+.04,0,1)*255).astype('uint8')),(.5,.25,.75,.5))
def cloth(col,sz=(512,512),amp=.10): n=rng.normal(0,1,sz[::-1]); n=(n+np.roll(n,1,0)*.8+np.roll(n,1,1)*.8)/1.6; y,x=np.mgrid[:sz[1],:sz[0]]; v=1+amp*n*.5+.05*np.sin(x*1.6)*np.sin(y*1.6); return Image.fromarray((np.clip(np.array(col)*v[...,None],0,1)*255).astype('uint8'))
paste(at,cloth((.36,.055,.095)),(.5,0,.75,.25)); paste(at,cloth((.80,.52,.13)),(.75,.25,1,.5)); paste(at,cloth((.55,.46,.34)),(.75,0,1,.25))
ap_=cloth((.74,.66,.52),(1024,1024),.12); d=ImageDraw.Draw(ap_); cols=[(33,72,110),(176,44,36),(222,164,40),(60,104,66),(238,232,218),(120,52,96),(214,108,40),(20,34,56)]
d.rectangle((250,560,774,1010),outline=(150,128,96),width=6); d.line((250,600,774,600),fill=(150,128,96),width=4)
for i in range(150):
    x,y=rng.normal(520,230),rng.uniform(60,1010); r=rng.gamma(1.6,5)+2; q=cols[rng.integers(8)]; P_=[(x+math.cos(a_)*r*rng.uniform(.7,1.3),y+math.sin(a_)*r*rng.uniform(.7,1.3)) for a_ in np.linspace(0,6.28,12)[:-1]]; d.polygon(P_,fill=q); (d.line((x,y,x+rng.normal(0,3),y+rng.gamma(2,22)),fill=q,width=int(3+r*.25)) if i%5==0 else None)
for i in range(26):
    x,y=rng.uniform(160,860),rng.uniform(300,900); a_=rng.normal(.5,.7); q=cols[rng.integers(8)]; l=rng.uniform(40,130)
    for j in range(9): d.line((x+j*3,y+j*2,x+j*3+math.cos(a_)*l*rng.uniform(.6,1),y+j*2+math.sin(a_)*l*rng.uniform(.6,1)),fill=tuple(int(v*rng.uniform(.8,1.1)) if v*1.1<255 else v for v in q),width=2)
paste(at,ap_.filter(ImageFilter.GaussianBlur(.7)),(.5,.5,1,1)); at.save(OUT+'painter_clothes_c.png'); nm_.save(OUT+'painter_clothes_n.png'); ao.resize((1024,1024)).save(OUT+'painter_clothes_ao.png'); Image.new('RGB',(S,S),(220,)*3).save(OUT+'painter_clothes_r.png')
sk=Image.open(UD+'/skins/old_caucasian_male/old_lightskinned_male_diffuse.png').convert('RGB').resize((2048,2048),Image.LANCZOS); v=np.asarray(sk).astype(float)/255; l=v.mean(2); v=np.clip((v-.5)*1.06+.5,0,1)*np.array([.98,.90,.83]); Image.fromarray((np.clip(v,0,1)*255).astype('uint8')).save(OUT+'painter_skin_c.png')
hgt=np.asarray(Image.fromarray((l*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2))).astype(float)/255; gy,gx=np.gradient(hgt); N_=np.dstack([-gx*9,gy*9,np.ones_like(gx)]); N_/=np.linalg.norm(N_,axis=2,keepdims=True); Image.fromarray(((N_*.5+.5)*255).astype('uint8')).save(OUT+'painter_skin_n.png')
hr=Image.open(OUT+'shivank_hair.png').convert('RGBA'); v=np.asarray(hr).astype(float); q=v[...,:3].mean(2,keepdims=True)/24.; Image.fromarray(np.dstack([np.clip(np.array([196,190,180])*(.62+.38*np.clip(q,0,1.6)),0,255),v[...,3]]).astype('uint8'),'RGBA').save(OUT+'painter_hair.png')
