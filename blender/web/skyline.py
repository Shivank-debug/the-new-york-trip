"""07 Top of the tower: an open deck over the city at sunset, dusk and night.   bash run.sh web/skyline.py <test|final> <sunset|dusk|night>"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import setlib as L; from setlib import *
T=ARGV[1]; ti=('sunset','dusk','night').index(T); start('far','mid','ground',seed=12); rng=L.rng; H0=205.   # deck height above the streets
L.HAZE.update(col=[(1.,.50,.24),(.30,.22,.38),(.030,.042,.085)][ti],dist=[5200,5600,6500][ti],power=[1.,.62,1.][ti]); LIT=[.08,.38,.50][ti]; EP=[.35,.5,.62][ti]
def tower(name,wall,w,h,mort):
    m=M(name); g=m.new('Geometry') if False else None; c,f=m.brick(m.wallvec(),w,h,mort,(1,1,1),(0,0,0),(0,0,0),0); s=m.new('SeparateColor'); m.L(c,s.inputs[0]); fl=m.new('SeparateXYZ'); m.L(m.pos,fl.inputs[0]); r=m.new('TexWhiteNoise',noise_dimensions='3D'); v=m.new('VectorMath',operation='SNAP'); m.L(m.pos,v.inputs[0]); v.inputs[1].default_value=(w,w,h); m.L(v.outputs[0],r.inputs[0]); on=m.math('GREATER_THAN',r.outputs['Value'],1-LIT); nz=m.new('SeparateXYZ'); m.L(m.geo.outputs['Normal'],nz.inputs[0]); side=m.math('LESS_THAN',m.math('ABSOLUTE',nz.outputs[2]),.5); pane=m.math('MULTIPLY',m.math('SUBTRACT',1.,f),side)
    m.set(col=m.mix((.03,.04,.055),m.mix(wall,m.attr('tone'),1.,'MULTIPLY'),f),rough=m.ramp(f,(0,.14),(1,.8)),emit=m.mix((1.,.52,.20),(1.,.78,.48),r.outputs['Value']),power=m.math('MULTIPLY',m.math('MULTIPLY',on,pane),EP)); return m.done()
TM=[tower('stone',(.42,.36,.29),4.2,4.0,1.5),tower('brick',(.30,.17,.12),3.6,3.8,1.4),tower('glass',(.10,.13,.17),3.0,4.0,.5),tower('pale',(.55,.51,.45),5.,4.2,1.7)]
B=[[],[],[],[]]; C=[[],[],[],[]]
def add(k,x0,x1,y0,y1,z1,t): B[k].append((x0,x1,y0,y1,-H0,z1-H0)); C[k].append(t)
for gx in range(-34,35):                                        # Manhattan-like blocks, lower at the rivers and taller in two clusters
    for gy in range(1,64):
        x=gx*44.+rng.normal(0,3); y=gy*62.+rng.normal(0,4)-10; hw=560+.0*y
        if abs(x)>hw*(1-.18*(y>2600)) or y>3500 or abs(gx)<1 and gy%1: continue
        core=math.exp(-((y-420)/520)**2)*math.exp(-(x/420)**2); dt=math.exp(-((y-3050)/330)**2)*math.exp(-(x/330)**2); h=rng.gamma(3,9)+16+core*rng.gamma(3.4,46)+18*math.exp(-(x/420)**2)*rng.random()+dt*rng.gamma(4,34); h=min(h,rng.uniform(190,300) if y<900 else 330)
        if y<190: h=min(h,150)
        if y<600 and abs(x+105*y/560)<62: h=min(h,165)
        if y<1500 and abs(x-.53*y)<48+.05*y: h=min(h,178)
        k=int(rng.integers(4)); t=tuple(np.clip(rng.normal(1,.2)*np.array([1,.97,.92]),.4,1.5)); w=rng.uniform(13,19); d=rng.uniform(17,26); add(k,x-w,x+w,y-d,y+d,h,t)
        if h>70: add(k,x-w*.72,x+w*.72,y-d*.7,y+d*.7,h*1.14,t)
        if h>120: add(k,x-w*.42,x+w*.42,y-d*.4,y+d*.4,h*1.28,t)
def deco(x,y,s,k=0):                                           # the invented centrepiece tower
    for w,z in((34,70),(27,150),(22,265),(17,300),(12,322),(8,338)): add(k,x-w*s,x+w*s,y-w*s*.8,y+w*s*.8,z*s,(1.15,1.05,.92))
    rods('sp',[[(x,y,338*s-H0),(x,y,412*s-H0)]],1.6*s,plain('spire',(.5,.45,.4),.3,.8),'far',2)
    if ti: boxes('crown',[(x-w*s-.3,x+w*s+.3,y-w*s*.8-.3,y+w*s*.8+.3,a*s-H0,b*s-H0) for w,a,b in((17,268,299),(12,302,321),(8,324,337))],glow('crown',(1.,.66,.34),[0,.42,.55][ti]),'far')
deco(-105,560,.92); deco(230,900,.80,3); add(2,300,330,700,735,372,(1,1,1)); add(2,-330,-296,980,1020,350,(1,1,1)); add(2,60,102,3010,3052,470,(1,1.05,1.1)); add(2,70,92,3020,3042,500,(1,1.05,1.1))
for i in range(4): (boxes('city%d'%i,B[i],TM[i],'far',C[i]) if B[i] else None)
wt=M('water'); n=wt.noise(.02,5); wt.set(col=(.02,.035,.05),rough=.12); wt.bump(n,.4,3.); mesh('w',[(-9000,-200,-H0),(9000,-200,-H0),(9000,16000,-H0),(-9000,16000,-H0)],[(0,1,2,3)],wt.done(),'far')
st=glow('street',(1.,.50,.18),[.12,.5,.8][ti]); G=[(gx*44.+22-1.3,gx*44.+22+1.3,30,3500,-H0,-H0+1.2) for gx in range(-13,13)]+[(-560,560,gy*62.+21-1.3,gy*62.+21+1.3,-H0,-H0+1.2) for gy in range(1,56)]; boxes('streets',G,st,'far')
SHR=tower('shore',(.25,.21,.18),9,6,2.5); SB_=[];SC_=[]
for s in(-1,1):
    boxes('land',[(min(s*1150,s*7000),max(s*1150,s*7000),0,15000,-H0,-H0+3)],plain('land',(.06,.055,.05),.9),'far')
    for k in range(700): x=s*(1190+rng.exponential(700)); y=rng.uniform(100,8000); w=rng.uniform(12,34); SB_.append((x-w,x+w,y-w,y+w,-H0,-H0+rng.gamma(2,11)+8)); SC_.append((1,.95,.9))
boxes('shore',SB_,SHR,'far',SC_)
for s,y in((-1,1500),(1,2300)):                                 # far bridges
    X=np.linspace(560,1180,40); u=(X-560)/620; z=26+78*np.minimum(1,np.abs(((u*1.0-.5)*2))**2*1.0); IRB=plain('fb',(.18,.13,.11),.6); rods('br',[np.c_[s*X,np.full(40,y),z-H0],np.c_[s*X,np.full(40,y),np.full(40,24-H0)]],1.8,IRB,'far',1); rods('bh',[[(s*a,y,b-H0),(s*a,y,24-H0)] for a,b in zip(X[::2],z[::2])],.6,IRB,'far',1)
# ---- the deck: limestone parapet, glass screens, brass rail, coin telescope
sn=M('lime'); c,f=sn.brick(sn.wallvec(),1.5,.62,.010,(.42,.36,.28),(.50,.43,.34),(.18,.15,.12)); n=sn.noise(1.2,9); sn.set(col=sn.mix(c,sn.ramp(n,(.3,.6),(.7,1.1)),1.,'MULTIPLY'),rough=.8); sn.bump(sn.math('MULTIPLY',f,-1.),.4,.01); LIM=sn.done(0); BRS=plain('brass',(.65,.42,.15),.25,1.,0); IR=plain('iron',(.03,.03,.032),.4,.6,0); Y=2.1
boxes('par',[(-9,9,Y,Y+.55,0,.62),(-9,9,Y-.06,Y+.61,.62,.72)],LIM,'mid',bevel=.015); boxes('pier',[(x-.28,x+.28,Y-.08,Y+.62,0,1.02) for x in(-5.55,-1.85,1.85,5.55)]+[(x-.33,x+.33,Y-.13,Y+.67,1.02,1.12) for x in(-5.55,-1.85,1.85,5.55)],LIM,'mid',bevel=.02)
for x in(-5.55,-1.85,1.85,5.55): lathe('ur',[(0,1.12),(.10,1.12),(.10,1.16),(.045,1.20),(.06,1.26),(.15,1.36),(.17,1.44),(.15,1.46),(0,1.46)],BRS,'mid',28,(x,Y+.27,0)); ball('gl',(x,Y+.27,1.56),.12,glow('dg',(1,.76,.46),[.9,3,4][ti]),'mid',24); point((x,Y-.1,1.62),[2,34,44][ti],(1,.66,.36),.12)
rods('rail',[[(-9,Y+.02,1.02),(9,Y+.02,1.02)]],.030,BRS,'mid',3); rods('rail2',[[(-9,Y+.02,.86),(9,Y+.02,.86)]],.012,BRS,'mid',2); rods('post',[[(x,Y+.02,.7),(x,Y+.02,1.02)] for x in np.arange(-8.8,8.9,.62)],.013,BRS,'mid',2)
lathe('tel',[(0,0),(.17,0),(.17,.03),(.05,.08),(.045,1.10),(.07,1.14),(0,1.16)],IR,'mid',24,(3.15,1.45,0)); box('tb',(3.15,1.45,1.30),(.26,.40,.24),plain('telb',(.42,.44,.46),.25,.8,0),'mid',.09,(-6,0,10)); [rods('te',[[(3.15+q,1.62,1.32),(3.13+q,1.85,1.335)]],.062,IR,'mid',3) for q in(-.07,.07)]
f_=M('deck'); c,f=f_.brick(f_.map((1,1,.001)),.95,.95,.010,(.17,.15,.13),(.23,.205,.175),(.05,.045,.04),0); n=f_.noise(.6,8); wet=f_.ramp(n,(.40,0.),(.58,1.)); f_.set(col=f_.mix(f_.mix(c,(.42,.42,.44),1.,'MULTIPLY'),c,wet),rough=f_.ramp(wet,(0,.05),(1,.45)),spec=.6); f_.bump(f_.math('MULTIPLY',f,-1.),.35,.006); mesh('floor',[(-9,-9,0),(9,-9,0),(9,Y+.1,0),(-9,Y+.1,0)],[(0,1,2,3)],f_.done(0),'ground')
if ti==0: SV=sunvec(28,4.5); sky([(0,(1.,.42,.14)),(.05,(1.,.55,.26)),(.16,(.86,.58,.46)),(.34,(.42,.40,.55)),(1,(.10,.16,.36))],cloud=(1.1,.50,.30),amount=.85,cover=(.46,.66),strength=1.05,glow_at=SV,glow_col=(1,.50,.16),scale=(1.2,1.2,7)); sun(28,4.5,3.4,(1,.50,.20),1.5); area((-3,-7,5),(0,0,1),190,5,(.95,.80,.78))
if ti==1: sky([(0,(.80,.32,.20)),(.05,(.58,.29,.32)),(.16,(.28,.21,.40)),(.40,(.085,.10,.25)),(1,(.03,.045,.13))],cloud=(.50,.24,.32),amount=.7,cover=(.48,.68),strength=.95,scale=(1.2,1.2,7)); area((-3,-7,5),(0,0,1),75,5,(.62,.62,.95))
if ti==2:
    w=sky([(0,(.060,.062,.115)),(.10,(.022,.030,.070)),(.45,(.009,.013,.036)),(1,(.005,.007,.020))],cloud=(.045,.05,.085),amount=.6,cover=(.5,.7),strength=1.,scale=(1.2,1.2,7)); area((-3,-7,5),(0,0,1),42,5,(.45,.58,1.))
    v=rng.normal(0,1,(420,3)); v[:,1]=np.abs(v[:,1]); v[:,2]=np.abs(v[:,2])*.7+.12; v/=np.linalg.norm(v,axis=1,keepdims=True); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1); s0=bpy.context.object; s0.data.materials.append(glow('star',(1,.95,.85),2.5)); L_(s0,'far'); [copy(s0,tuple(p*14000),0,float(rng.gamma(3,2.6))) for p in v]; s0.hide_render=True
camera(); setup(200,exposure=[.0,.35,.35][ti]); shoot('skyline-'+T,[('all',('far','mid','ground'),False)])
