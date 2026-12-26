"""Repaints a portrait render as an oil painting: layered strokes, big to small, following the form.  python web/oils.py classic dramatic silly"""
import json,sys,os,math,numpy as np; from PIL import Image,ImageFilter
OUT=os.path.dirname(os.path.abspath(__file__))+'/out/'
def blur(a,r): return np.asarray(Image.fromarray(np.clip(a*255,0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)/255
def box(a,r=9):
    for ax in(0,1): c=np.cumsum(np.pad(a,[(r+1,r) if i==ax else (0,0) for i in(0,1)],mode='edge'),ax); n=a.shape[ax]; a=(np.take(c,range(2*r+1,2*r+1+n),ax)-np.take(c,range(n),ax))/(2*r+1)
    return a
def brush(L,W,ang,rng):                                         # one bristly stroke mask and its height
    n=int(math.ceil(math.hypot(L,W)))+2; y,x=np.mgrid[-n:n+1,-n:n+1].astype(np.float32); c,s=math.cos(ang),math.sin(ang); u=(x*c+y*s)/L; v=(-x*s+y*c)/W; v=v+.18*u*u*rng.choice([-1,1]); a=np.clip((1-np.abs(u)**3.5)*4,0,1)*np.clip((1-np.abs(v)**2.6)*3,0,1); b=np.interp(v,np.linspace(-1.3,1.3,15),rng.uniform(.35,1.,15)); a=a*np.where(u>.55,b,1.); return a,b,n
for mood in sys.argv[1:]:
    rng=np.random.default_rng(3); src=np.asarray(Image.open(f'{OUT}portrait_{mood}.png').convert('RGB')).astype(np.float32)/255; m=src.mean(2,keepdims=True); src=np.clip(m+(src-m)*1.22,0,1); src=np.clip((src-.5)*1.05+.5,0,1); H,Wd,_=src.shape
    can=np.ones_like(src)*np.array([.50,.36,.24],'f'); hgt=np.zeros((H,Wd),'f'); g=blur(np.repeat(m,3,2),3)[...,0]; gy,gx=np.gradient(g); J=np.stack([gx*gx,gy*gy,gx*gy],-1); J=J/max(J.max(),1e-9); J=np.stack([box(J[...,i]) for i in range(3)],-1); th=.5*np.arctan2(2*J[...,2],J[...,0]-J[...,1])+math.pi/2
    det=blur(np.repeat(np.sqrt(gx*gx+gy*gy)[...,None]*14,3,2),7)[...,0]; yy,xx=np.mgrid[:H,:Wd]; FC=json.load(open(f'{OUT}portrait_{mood}.json')); faces=np.max([np.exp(-(((xx-Wd*a)/125)**2+((yy-H*b)/165)**2)**2) for a,b in FC],0)
    for L,W,step,br,thr in((74,24,20,12,-1),(42,13,11,6,.018),(24,7,6.5,3,.022),(13,3.8,4.2,1.6,.026),(8,2.3,3.0,.8,.026),(4.2,1.5,1.7,.3,.03)):
        ref=blur(src,br); err=np.abs(blur(can,br)-ref).mean(2); P=[(x+rng.uniform(-.5,.5)*step,y+rng.uniform(-.5,.5)*step) for y in np.arange(0,H,step) for x in np.arange(0,Wd,step)]; rng.shuffle(P); k=0
        for x,y in P:
            i,j=int(np.clip(y,0,H-1)),int(np.clip(x,0,Wd-1)); want=err[i,j]
            if want<thr*(1-.85*faces[i,j]) : continue
            if L<5 and faces[i,j]<.3: continue
            if L<20 and det[i,j]<.05 and faces[i,j]<.35: continue
            f=1-.35*faces[i,j]; a,b,n=brush(L*rng.uniform(.75,1.2)*f,W*rng.uniform(.8,1.15)*f,th[i,j]+rng.normal(0,.16),rng); y0,y1,x0,x1=i-n,i+n+1,j-n,j+n+1; cy0,cx0=max(0,-y0),max(0,-x0); Y=slice(max(0,y0),min(H,y1)); X=slice(max(0,x0),min(Wd,x1)); a=a[cy0:cy0+Y.stop-Y.start,cx0:cx0+X.stop-X.start]; b=b[cy0:cy0+Y.stop-Y.start,cx0:cx0+X.stop-X.start]
            col=ref[i,j]*(1+rng.normal(0,.028 if L>20 else .012))+rng.normal(0,.008,3); al=(a*(.94 if L>20 else .86))[...,None]; can[Y,X]=can[Y,X]*(1-al)+(col*(.965+.07*b[...,None]))*al; hgt[Y,X]=hgt[Y,X]*(1-a*.85)+a*.85*(b*.7+.3)*(W**.5)/5; k+=1
        print(mood,L,k)
    cloth=.5+.25*np.sin(xx*1.9)*np.sin(yy*1.9); h=box(hgt,1)+cloth*.10; hy,hx=np.gradient(h); lit=np.clip(1+(-hx*.8-hy*1.1)*.55,.78,1.28)[...,None]; out=np.clip(can*lit,0,1); out=np.clip(out,0,1)**.86; out=out*(1-.22*np.clip(((xx/Wd-.5)**2*2.2+(yy/H-.5)**2*2.0),0,1))[...,None]; Image.fromarray((out*255).astype('uint8')).save(f'{OUT}painting_{mood}.png')
