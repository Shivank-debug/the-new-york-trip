"""The last evening: a brick rooftop, a bench, a pizza and the moon.   bash run.sh web/roof.py <test|final>"""
import os,sys; H_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H_)
q=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'test'
sys.argv=sys.argv[:sys.argv.index('--')+1]+[q,'night']
src=open(H_+'/skyline.py',encoding='utf8').read().split('# ---- the deck')[0].replace('H0=205.','H0=184.').replace('(__file__)',"('"+H_.replace('\\','/')+"/x')")
exec(compile(src,'city','exec'))                                 # the same invented city, seen from a lower roof
import bmesh; Y=2.7; pi=math.pi
def bricks(n,vec,a,b,c,s=(.215,.075)): m=M(n); k,f=m.brick(vec(m),s[0],s[1],.010,a,b,c); w=m.noise(1.3,7); m.set(col=m.mix(k,m.ramp(w,(.35,(.55,.5,.5)),(.7,(1.1,1.05,1.))),1.,'MULTIPLY'),rough=.82); m.bump(m.math('MULTIPLY',f,-1.),.6,.008); return m.done(0)
BRK=bricks('par',lambda m:m.wallvec(),(.30,.105,.065),(.22,.075,.05),(.30,.26,.22)); STN=plain('cap',(.42,.38,.32),.7,0,0); IR=plain('iron',(.03,.03,.032),.4,.6,0)
f_=M('roof'); c,f=f_.brick(f_.map((1,1,.001)),.62,.62,.012,(.21,.15,.115),(.165,.12,.10),(.05,.045,.04),0); n=f_.noise(.8,8); wet=f_.ramp(n,(.44,0.),(.62,1.)); f_.set(col=f_.mix(f_.mix(c,(.5,.5,.52),1.,'MULTIPLY'),c,wet),rough=f_.ramp(wet,(0,.10),(1,.6)),spec=.5); f_.bump(f_.math('MULTIPLY',f,-1.),.4,.006)
mesh('floor',[(-9,-9,0),(9,-9,0),(9,Y+.1,0),(-9,Y+.1,0)],[(0,1,2,3)],f_.done(0),'ground')
boxes('par',[(-9,9,Y,Y+.32,0,.86)],BRK,'mid'); boxes('cap',[(-9,9,Y-.05,Y+.37,.86,.94)],STN,'mid',bevel=.012)
# bench: warm slats on iron legs, room for two and a pigeon
W=M('wood'); g=W.noise(3,8,(1,14,14)); W.set(col=W.ramp(g,(.3,(.16,.075,.032)),(.7,(.34,.17,.075))),rough=.5); W.bump(g,.2,.003); WD=W.done(0); by=.13
boxes('seat',[(-1.12,1.12,by-.24+i*.115,by-.24+i*.115+.095,.405,.435) for i in range(4)],WD,'mid',bevel=.008); boxes('back',[(-1.12,1.12,by+.265,by+.295,.60+i*.125,.60+i*.125+.10) for i in range(3)],WD,'mid',bevel=.008)
for x in(-.98,0,.98): rods('leg',[[(x,by-.22,0),(x,by-.20,.40),(x,by+.20,.40),(x,by+.25,.62),(x,by+.32,.96)],[(x,by+.26,0),(x,by+.20,.40)]],.018,IR,'mid',3)
# the pizza, open between them, two slices down
CB=M('card'); CB.set(col=(.46,.30,.17),rough=.85); CARD=CB.done(0); px,py,pz=0,.10,.437; s=.155
box('pb',(px,py,pz+.004),(2*s,2*s,.006),CARD,'mid'); boxes('ps',[(px-s,px+s,py-s,py-s+.005,pz,pz+.035),(px-s,px-s+.005,py-s,py+s,pz,pz+.035),(px+s-.005,px+s,py-s,py+s,pz,pz+.035),(px-s,px+s,py+s-.005,py+s,pz,pz+.035)],CARD,'mid'); box('plid',(px,py+s+.045,pz+s+.02),(2*s,.006,2*s),CARD,'mid',0,(-14,0,0))
CZ=M('cheese'); a=CZ.noise(26,6); CZ.set(col=CZ.ramp(a,(.40,(.62,.13,.03)),(.55,(.86,.50,.14)),(.7,(.92,.66,.28))),rough=.35); CZ.bump(a,.4,.004); CH=CZ.done(0); CR=plain('crust',(.50,.25,.085),.8,0,0); PP=plain('pep',(.40,.045,.02),.45,0,0)
for i in range(8):
    if i in(5,6): continue
    A=np.linspace(i*pi/4+.02,(i+1)*pi/4-.02,8); r=.128; V=[(px,py,pz+.016)]+[(px+r*math.cos(t),py+r*math.sin(t),pz+.016) for t in A]; mesh('sl%d'%i,V,[(0,k,k+1) for k in range(1,8)],CH,'mid'); rods('cr%d'%i,[[(px+(r+.006)*math.cos(t),py+(r+.006)*math.sin(t),pz+.018) for t in A]],.010,CR,'mid',3)
    for rr,o in((.085,.25),(.055,.62),(.105,.75)): t=(i+o)*pi/4; lathe('pp',[(0,0),(.013,0),(.013,.003),(0,.003)],PP,'mid',14,(px+rr*math.cos(t),py+rr*math.sin(t),pz+.017))
# string lights on two poles, slack like real ones
BU=glow('bulb',(1,.66,.32),9); PO=[(-3.5,1.9),(3.5,1.9)]
for x,y in PO: rods('pole',[[(x,y,0),(x,y,3.05)]],.028,IR,'mid',3); lathe('pot',[(0,0),(.17,0),(.21,.34),(.19,.34),(.17,.30),(0,.30)],plain('terra',(.33,.12,.06),.8,0,0),'mid',28,(x,y,0))
def garland(a,b,sag,n):
    a,b=np.array(a),np.array(b); T=np.linspace(0,1,30); P=[tuple(a+(b-a)*t-np.array([0,0,sag*4*t*(1-t)])) for t in T]; rods('wire',[P],.005,IR,'mid',1)
    for k in range(n): t=(k+.5)/n; p=a+(b-a)*t-np.array([0,0,sag*4*t*(1-t)+.06]); ball('bu',tuple(p),.030,BU,'mid',14); (point(tuple(p-np.array([0,0,.06])),7.,(1,.62,.32),.05) if k%2==0 else 0)
garland((-3.5,1.9,3.03),(3.5,1.9,3.03),.42,13); garland((-3.5,1.9,3.03),(-4.6,-3.2,3.2),.35,8); garland((3.5,1.9,3.03),(4.6,-3.2,3.2),.35,8)
# planters with autumn grasses, a lantern, chimney pots and a wooden water tower on the next roof
GR=leafmat('grass',[(.36,.16,.03),(.45,.22,.05),(.20,.17,.04)],0)
for x in(-2.35,2.45): box('pl',(x,2.32,.22),(1.0,.36,.44),WD,'mid',.012); C=np.c_[rng.uniform(x-.44,x+.44,900),rng.normal(2.32,.09,900),.46+rng.gamma(3,.06,900)]; leaves(C,.055,GR,'mid','lv',seed=4)
WT=plain('wtw',(.115,.066,.038),.8,0,.2)
def tank(x,y,z,k): lathe('tk',[(0,0),(1.5*k,0),(1.5*k,3.1*k),(1.58*k,3.1*k),(.0,4.2*k)],WT,'far',36,(x,y,z)); rods('tl',[[(x+a*k,y+b*k,z-6*k),(x+a*k,y+b*k,z)] for a in(-1.1,1.1) for b in(-1.1,1.1)],.11*k,IR,'far',2); [rods('tb',[[(x+1.52*k*math.cos(t),y+1.52*k*math.sin(t),z+h*k) for t in np.linspace(0,2*pi,40)]],.03*k,IR,'far',1) for h in(.4,1.2,2.,2.7)]
tank(-15.5,26,2.0,1.15); tank(17.5,38,2.4,1.2); boxes('nr',[(-20,-8,20,30,-60,-3.9),(9,24,33,46,-60,-3.2)],BRK,'far')
# moon, sky, soft lamplight from our side
MV=sunvec(9,18); mo=M('moon'); mm=mo.noise(.0045,6); mo.set(col=(0,0,0),emit=mo.ramp(mm,(.40,(.50,.50,.52)),(.60,(1.,.95,.85))),power=3.2); ball('moon',tuple(MV*9000),165,mo.done(0),'far',64)
sky([(0,(.075,.066,.105)),(.10,(.026,.034,.078)),(.45,(.010,.015,.042)),(1,(.005,.007,.020))],cloud=(.05,.055,.095),amount=.6,cover=(.5,.7),strength=1.,glow_at=MV,glow_col=(.05,.06,.09),scale=(1.2,1.2,7))
glowstar=glow('star',(1,.95,.85),2.5); v=rng.normal(0,1,(380,3)); v[:,1]=np.abs(v[:,1]); v[:,2]=np.abs(v[:,2])*.7+.14; v/=np.linalg.norm(v,axis=1,keepdims=True); v=v[(v@np.array(MV))<.995]; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1); s0=bpy.context.object; s0.data.materials.append(glowstar); L_(s0,'far'); [copy(s0,tuple(p*14000),0,float(rng.gamma(3,2.6))) for p in v]; s0.hide_render=True
area((-2.5,-5.5,4.2),(0,.4,.5),230,3,(1,.74,.48)); area((4,-6,5),(0,0,1),80,4,(.5,.62,1.))
camera(); setup(240,exposure=.3); shoot('roof',[('all',('far','mid','ground'),False)])
