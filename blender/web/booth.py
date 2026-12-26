"""05 Photo booth: a rainy side street, and the inside of the booth.   bash run.sh web/booth.py <test|final> [in]"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import setlib as L; from setlib import *
INS='in' in ARGV; start('far','mid','ground',seed=5); rng=L.rng; L.HAZE.update(col=(.16,.19,.25),dist=160,power=.8)
def fab(n,c,k=60.,sheen=.4): m=M(n); w=m.noise(k,3); m.set(col=m.mix(tuple(v*.65 for v in c),c,w),rough=.9,sheen=sheen); m.bump(w,.2,.003); return m.done(0)
def enamel(n,c): m=M(n); g=m.noise(3,8); m.set(col=m.mix(tuple(v*.75 for v in c),c,m.ramp(g,(.35,0.),(.6,1.))),rough=.22,coat=.6); return m.done(0)
CR=enamel('cream',(.62,.52,.36)); RED=enamel('red',(.36,.022,.03)); CHR=plain('chrome',(.72,.72,.74),.14,1.,0); BLK=plain('blk',(.015,.015,.017),.35,0,0); CUR=fab('curtain',(.33,.018,.04)); BU=glow('bulb',(1,.70,.34),7); WD=M('wood'); n=WD.noise(3,8,(12,1,1)); WD.set(col=WD.ramp(n,(.3,(.10,.045,.02)),(.7,(.26,.13,.06))),rough=.4,coat=.3); WOOD=WD.done(0)
def curtain(x0,x1,y,z0,z1,folds,amp,mt=CUR,layer='mid',ang=0):
    nx,nz=folds*12,24; X=np.linspace(0,1,nx); V=[(x0+(x1-x0)*u,y+amp*math.sin(u*folds*2*pi+.5*math.sin(v*3))*(.6+.6*(1-v))+amp*.3*math.sin(u*folds*4.7*pi),z0+(z1-z0)*v+.008*math.sin(u*folds*2*pi)*(1-v)) for v in np.linspace(0,1,nz) for u in X]; F=[(i*nx+j,i*nx+j+1,(i+1)*nx+j+1,(i+1)*nx+j) for i in range(nz-1) for j in range(nx-1)]; o=mesh('curtain',V,F,mt,layer,smooth=True); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.004; return o
if INS:                                                        # the lens looks at a small bench, a pleated curtain and two walls
    camera((0,-1.62,1.13),-1.,54.); W=.80
    PL=fab('pleats',(.045,.17,.20),50); curtain(-W,W,.50,.30,2.1,15,.026,PL); box('back',(0,.58,1.1),(2.2,.04,2.4),BLK,'mid')
    for s in(-1,1): box('w',(s*(W+.03),-.6,1.1),(.05,2.4,2.4),CR,'mid'); box('rail',(s*(W),-.6,.92),(.03,2.4,.05),CHR,'mid',.008); box('low',(s*W,-.6,.44),(.02,2.4,.90),WOOD,'mid')
    box('bench',(0,.18,.415),(1.58,.50,.05),fab('seat',(.36,.03,.04),30),'mid',.022); box('benchf',(0,.10,.20),(1.58,.40,.38),WOOD,'mid',.01); box('floor',(0,-.6,-.02),(2.2,2.6,.04),BLK,'ground'); box('ceil',(0,-.6,2.18),(2.2,2.6,.05),CR,'mid')
    area((0,-1.5,1.75),(0,.1,1.05),20,.9,(1,.91,.78),.25); area((-.62,-1.5,1.1),(0,.1,1.0),6,.25,(1,.86,.68),.9); area((.62,-1.5,1.1),(0,.1,1.0),6,.25,(1,.86,.68),.9); sky([(0,(.05,.045,.04)),(1,(.06,.055,.05))],amount=0,strength=1.); setup(220,exposure=.55); shoot('boothin',[('all',('far','mid','ground'),False)]); sys.exit(0)
def bw(n,a,b,mo): m=M(n); c,f=m.brick(m.wallvec(),.235,.078,.007,a,b,mo); g=m.noise(.8,9); wet=m.ramp(m.noise(.5,5,(1,1,.2)),(.4,.5),(.65,1.)); m.set(col=m.mix(m.mix(c,m.ramp(g,(.3,.5),(.7,1.15)),1.,'MULTIPLY'),wet,1.,'MULTIPLY'),rough=.55); m.bump(m.math('ADD',m.math('MULTIPLY',f,-1.),m.math('MULTIPLY',m.noise(40,5),.3)),.6,.012); return m.done()
B1=bw('brick1',(.20,.062,.040),(.30,.105,.065),(.13,.11,.09)); B2=bw('brick2',(.14,.075,.050),(.20,.11,.075),(.10,.09,.08)); ST=plain('stone',(.24,.215,.18),.7); IR=plain('iron',(.018,.02,.022),.4,.6)
Y=3.6; box('wall',(0,Y+.25,5),(26,.5,10),B1,'mid'); box('plinth',(0,Y-.06,.35),(26,.14,.70),ST,'mid',.02); box('band',(0,Y-.05,4.15),(26,.18,.22),ST,'mid',.03)
def WL(i):                                                    # lamplight behind drawn net curtains
    m=M('win%d'%i); z=m.new('SeparateXYZ'); m.L(m.pos,z.inputs[0]); f=m.math('ADD',m.math('MULTIPLY',m.math('SINE',m.math('MULTIPLY',z.outputs[0],38.)),.12),m.math('MULTIPLY',m.noise(1.1,3),1.1)); return m.set(col=(.02,.015,.01),emit=m.ramp(f,(.25,(.30,.11,.03)),(.75,(1.,.50,.18))),power=.55,rough=.1).done(0)
GD=M('glassd').set(col=(.012,.016,.022),rough=.06).done(0)
def window(x,z,w,h,lit,y=Y):
    box('g',(x,y-.01,z),(w,.04,h),WL(int(rng.integers(99))) if lit else GD,'mid'); box('sill',(x,y-.10,z-h/2-.05),(w+.30,.24,.10),ST,'mid',.015); box('lin',(x,y-.05,z+h/2+.09),(w+.30,.14,.18),ST,'mid',.015)
    for q in(-.5,0,.5): box('m',(x+q*w,y-.05,z),(.05,.05,h),IR,'mid')
    for q in(-.5,0,.5): box('m',(x,y-.05,z+q*h),(w,.05,.05),IR,'mid')
for i,x in enumerate((-8.5,-5.6,-2.7,.6,3.6,6.6,9.6)): window(x,5.9,1.25,1.9,i in(1,3,6)); window(x,8.9,1.25,1.9,i in(2,5))
# basement flat with a warm window, a green door, steps
window(-5.4,2.25,1.7,1.7,True); DG=enamel('door',(.03,.12,.09)); box('door',(-2.75,Y-.02,1.55),(1.05,.10,2.35),DG,'mid',.02); box('df',(-2.75,Y-.04,1.62),(1.35,.10,2.60),ST,'mid',.03); box('door2',(-2.75,Y-.08,1.55),(1.05,.10,2.35),DG,'mid',.02); [box('dp',(-2.75+sx*.25,Y-.135,zz),(.36,.03,hh),DG,'mid',.02) for sx in(-1,1) for zz,hh in((1.05,.75),(2.05,.95))]; ball('knob',(-2.35,Y-.18,1.45),.04,CHR,'mid',16); boxes('steps',[(-3.6,-1.9,Y-.9+.28*i,Y,0,.12*(i+1)) for i in range(3)],ST,'mid',bevel=.015)
box('lampbr',(-3.65,Y-.12,2.75),(.05,.22,.05),IR,'mid'); ball('lampg',(-3.65,Y-.25,2.68),.10,glow('lg',(1,.72,.38),12),'mid',20); point((-3.65,Y-.45,2.6),75,(1,.62,.30),.12)
# fire escape
for z in(4.55,7.5): 
    box('fe',(4.1,Y-.55,z),(5.2,1.1,.05),IR,'mid'); rods('fr',[[(1.5,Y-1.1,z+h),(6.7,Y-1.1,z+h)] for h in(.05,.5,.95)]+[[(x,Y-1.1,z),(x,Y-1.1,z+.95)] for x in np.linspace(1.5,6.7,22)]+[[(1.5,Y,z+.95),(1.5,Y-1.1,z+.95)],[(6.7,Y,z+.95),(6.7,Y-1.1,z+.95)],[(1.6,Y-1.05,z),(1.6,Y-.02,z-.8)],[(6.6,Y-1.05,z),(6.6,Y-.02,z-.8)]],.016,IR,'mid',1)
rods('lad',[[(5.9,Y-.9,4.6),(3.0,Y-.9,7.5)],[(5.9,Y-.45,4.6),(3.0,Y-.45,7.5)]]+[[(5.9-2.9*t,Y-.9,4.6+2.9*t),(5.9-2.9*t,Y-.45,4.6+2.9*t)] for t in np.linspace(0,1,12)],.02,IR,'mid',1)
# ---- the booth
X0=.75; BW,BD,BH=2.5,1.15,2.25; y0=Y-1.45; yc=y0+BD/2
box('body',(X0,yc+.10,.08),(BW+.06,BD-.1,.16),BLK,'mid',.03); box('bL',(X0-BW/2+.36,yc,1.2),(.72,BD,2.1),CR,'mid',.10); box('bR',(X0+BW/2-.09,yc,1.2),(.18,BD,2.1),CR,'mid',.07); box('bB',(X0,yc+BD/2-.06,1.2),(BW-.1,.10,2.1),CR,'mid'); box('bT',(X0,yc,2.36),(BW+.10,BD+.10,.34),RED,'mid',.12); box('bf',(X0,yc,.20),(BW-.05,BD-.04,.10),WOOD,'mid')
for z in(2.17,.32): box('trim',(X0-BW/2+.36,y0-.008,z),(.74,.03,.035),CHR,'mid',.01)
curtain(X0-.42,X0+.98,y0+.06,.62,2.14,9,.030); rods('rod',[[(X0-.52,y0+.06,2.15),(X0+1.08,y0+.06,2.15)]],.014,CHR,'mid'); lathe('st',[(0,.42),(.16,.42),(.17,.45),(.15,.48),(0,.48)],fab('seat',(.36,.03,.04)),'mid',28,(X0+.28,yc-.05,0)); rods('stp',[[(X0+.28,yc-.05,.1),(X0+.28,yc-.05,.43)]],.035,CHR,'mid')
bpy.ops.object.text_add(location=(X0,y0-.075,2.275),rotation=(pi/2,0,0)); t=bpy.context.object; t.data.body='PHOTOS'; t.data.font=bpy.data.fonts.load('C:/Windows/Fonts/rockb.ttf') if os.path.exists('C:/Windows/Fonts/rockb.ttf') else t.data.font; t.data.size=.30; t.data.align_x='CENTER'; t.data.extrude=.012; t.data.space_character=1.25; t.data.materials.append(glow('sign',(1,.80,.50),3.2)); L_(t,'mid')
for i in range(17): [ball('bu',(X0-BW/2+.02+i*(BW-.04)/16,y0-.075,z),.024,BU,'mid',12) for z in(2.495,2.215)]
for i in range(12): ball('bu',(X0-.47,y0-.03,.72+i*.125),.022,BU,'mid',12)
# sample strips, coin slot, print slot, mirror
sx=X0-BW/2+.36; box('fr',(sx-.13,y0-.012,1.62),(.24,.03,.70),CHR,'mid',.01); box('mir',(sx+.17,y0-.012,1.70),(.24,.03,.44),CHR,'mid',.02); box('mir2',(sx+.17,y0-.026,1.70),(.20,.01,.40),plain('mirr',(.55,.57,.6),.04,1.,0),'mid')
FC=[plain('ph%d'%i,(v,v*.93,v*.82),.4,0,0) for i,v in enumerate((.55,.42,.30))]; SKN=plain('sil',(.055,.045,.04),.5,0,0)
for c in(-.055,.055):
    box('str',(sx-.13+c,y0-.030,1.62),(.092,.006,.64),plain('pp',(.72,.68,.60),.4,0,0),'mid')
    for r in range(4): z=1.855-r*.155; box('p',(sx-.13+c,y0-.035,z),(.076,.004,.135),FC[r%3],'mid'); [(ball('h',(sx-.13+c+q,y0-.037,z+.010+(.008 if q>0 else 0)),(.015,.003,.019),SKN,'mid',12),ball('h',(sx-.13+c+q,y0-.037,z-.047),(.024,.003,.034),SKN,'mid',12)) for q in(-.018,.019)]
box('coin',(sx+.17,y0-.015,1.28),(.16,.03,.20),CHR,'mid',.012); box('slot',(sx+.17,y0-.034,1.31),(.012,.01,.055),BLK,'mid'); box('ret',(sx+.17,y0-.034,1.215),(.07,.012,.04),BLK,'mid',.005); box('prs',(sx-.13,y0-.015,1.02),(.13,.04,.30),CHR,'mid',.012); box('prs2',(sx-.13,y0-.038,1.03),(.075,.012,.24),BLK,'mid',.006)
point((X0,y0-.55,2.35),32,(1,.70,.40),.25); point((X0+.28,yc,1.95),16,(1,.80,.55),.1)
# awning, bins, crate, puddled cobbles
box('drain',(-1.35,Y-.08,5),(.12,.12,10),IR,'mid',.03); [lathe('bin',[(0,0),(.24,0),(.28,.72),(.30,.74),(.30,.79),(.05,.86),(0,.86)],plain('bin',(.16,.17,.18),.4,.7),'mid',28,(x,Y-.45,0)) for x in(3.1,3.75)]
for x in(-7.2,7.6): rods('lp',[[(x,.9,0),(x,.9,3.6)]],.05,IR,'mid'); ball('lpg',(x,.9,3.8),.20,glow('lpg',(1,.70,.38),5),'mid',24); point((x,.6,3.6),170,(1,.62,.32),.2)
c=M('cobble'); v=c.map((1,1,.001)); cc,f=c.brick(v,.24,.155,.014,(.050,.052,.058),(.105,.10,.10),(.018,.018,.018)); n=c.noise(.5,7); w=c.ramp(n,(.43,0.),(.57,1.)); c.set(col=c.mix(c.mix(cc,(.3,.3,.33),1.,'MULTIPLY'),cc,w),rough=c.ramp(w,(0,.03),(1,.30)),spec=.6); c.bump(c.math('MULTIPLY',c.math('MULTIPLY',f,-1.),w),.8,.02); mesh('cob',[(-30,-9,0),(30,-9,0),(30,Y,0),(-30,Y,0)],[(0,1,2,3)],c.done(.3),'ground'); boxes('pave',[(-30+i*1.25,-30+i*1.25+1.235,Y-1.75,Y,0,.03) for i in range(48)],plain('pave',(.13,.13,.135),.16),'ground',bevel=.008)
sky([(0,(.17,.20,.26)),(.3,(.10,.12,.17)),(1,(.05,.06,.09))],amount=.5,cloud=(.2,.22,.28),strength=.9); area((-3,-7,8),(0,1.5,1),330,6,(.74,.84,1.)); camera(); setup(220,exposure=.55); shoot('booth',[('all',('far','mid','ground'),False)])
