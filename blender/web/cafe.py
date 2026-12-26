"""06 Café: warm corner table by a rainy window (table, chairs and cups are drawn live):  bash run.sh web/cafe.py <test|final>"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import setlib as L; from setlib import *
start('far','mid','ground',seed=3); rng=L.rng; L.HAZE.update(dist=1e6)
w=M('wood'); n=w.noise(2.5,9,(1,1,14)); w.set(col=w.ramp(n,(.3,(.060,.026,.012)),(.7,(.17,.080,.036))),rough=.38,coat=.25); WOOD=w.done(0); w=M('woodz'); n=w.noise(2.5,9,(14,14,1)); w.set(col=w.ramp(n,(.3,(.060,.026,.012)),(.7,(.17,.080,.036))),rough=.38,coat=.25); WOODZ=w.done(0)
bk=M('brick'); c,f=bk.brick(bk.wallvec(),.235,.078,.008,(.26,.085,.050),(.38,.145,.085),(.30,.24,.18)); g=bk.noise(.9,9); bk.set(col=bk.mix(c,bk.ramp(g,(.3,.55),(.7,1.15)),1.,'MULTIPLY'),rough=.85); bk.bump(bk.math('ADD',bk.math('MULTIPLY',f,-1.),bk.math('MULTIPLY',bk.noise(45,5),.35)),.6,.012); BR=bk.done(0); PL=M('plaster'); n=PL.noise(1.2,8); PL.set(col=PL.ramp(n,(.3,(.045,.105,.095)),(.7,(.065,.14,.125))),rough=.8); PLA=PL.done(0)
BRS=plain('brass',(.65,.42,.14),.22,1.,0); IR=plain('iron',(.018,.018,.02),.4,.5,0); CER=plain('cer',(.72,.66,.55),.25,0,0); Y=1.55; Z0,Z1,XW=.86,2.72,1.62   # window opening
box('low',(0,Y+.15,Z0/2),(3.6,.30,Z0),WOODZ,'mid'); box('hi',(0,Y+.15,3.4),(3.6,.30,1.36),BR,'mid'); [box('side',(s*4.1,Y+.15,2.),(4.9+.06,.30,4.2),BR,'mid') for s in(-1,1)]; box('sill',(0,Y-.10,Z0),(3.6,.36,.06),WOOD,'mid',.015)
for x in(-XW-.05,XW+.05): box('jamb',(x,Y-.02,(Z0+Z1)/2),(.12,.20,Z1-Z0+.2),WOODZ,'mid',.012)
box('head',(0,Y-.02,Z1+.06),(3.5,.20,.14),WOOD,'mid',.012); box('mul',(0,Y+.03,Z1-.46),(3.24,.05,.05),WOOD,'mid',.006); [box('mv',(x,Y+.03,Z1-.22),(.045,.05,.46),WOODZ,'mid',.006) for x in(-.81,0,.81)]
bpy.ops.object.text_add(location=(0,Y-.11,3.13),rotation=(pi/2,0,0)); t=bpy.context.object; t.data.body='THE SLOW CUP'; t.data.font=bpy.data.fonts.load('C:/Windows/Fonts/georgiab.ttf'); t.data.size=.235; t.data.align_x='CENTER'; t.data.align_y='CENTER'; t.data.extrude=.010; t.data.space_character=1.2; t.data.materials.append(plain('letter',(.85,.62,.28),.4,.3,0,emit=(1,.62,.25),power=.35)); L_(t,'mid')
# outside: a rainy street, thrown far out of focus
st=M('street'); uv=st.pos; dk=st.noise(.20,3); sx=st.new('SeparateXYZ'); st.L(uv,sx.inputs[0]); base=st.ramp(st.math('MULTIPLY',sx.outputs[2],.12),(0,(.030,.036,.050)),(.35,(.075,.095,.13)),(1,(.13,.165,.23))); lights=None
for k,(sc,col,th) in enumerate(((.75,(1.,.50,.14),.30),(.62,(1.,.14,.07),.20),(.68,(.25,.55,1.),.20),(1.0,(1.,.74,.36),.24),(.85,(.2,.9,.45),.13))): v=st.voro(sc,'F1',0,src=st.map((1,.001,1),loc=(k*7.3,0,k*3.1))); q=st.ramp(v,(th*.72,1.),(th,0.)); base=st.mix(base,col,st.math('MULTIPLY',q,.62),'ADD')
st.set(col=(0,0,0),emit=base,power=.8,rough=1); quad('street',[(-9,Y+5,-3),(9,Y+5,-3),(9,Y+5,7),(-9,Y+5,7)],st.done(0),'mid')
gl=M('glass'); d=gl.voro(26,'F1',0,src=gl.map((1,.2,1))); e=gl.voro(60,'F1',0,src=gl.map((1,.2,.8))); streak=gl.noise(9,4,(4,1,.25)); h=gl.math('ADD',gl.ramp(d,(.10,1.),(.24,0.)),gl.math('MULTIPLY',gl.ramp(e,(.1,1.),(.28,0.)),.5)); gl.set(col=(1,1,1),rough=.0,trans=1.,ior=1.15,spec=.4); gl.bump(gl.math('ADD',h,gl.math('MULTIPLY',streak,.25)),.55,.02); quad('glass',[(-XW,Y+.10,Z0),(XW,Y+.10,Z0),(XW,Y+.10,Z1),(-XW,Y+.10,Z1)],gl.done(0),'mid')
# room: panelled lower walls, side walls, shelves, pictures, lamps
box('dado',(0,Y-.02,.42),(13,.05,.84),WOODZ,'mid'); [box('pn',(x,Y-.05,.46),(.62,.03,.52),WOODZ,'mid',.02) for x in np.arange(-6,6.1,.78)]; box('rail',(-4.1,Y-.06,.90),(4.7,.10,.06),WOOD,'mid',.015); box('rail',(4.1,Y-.06,.90),(4.7,.10,.06),WOOD,'mid',.015)
box('ceil',(0,-1.5,4.05),(14,8,.1),plain('ceil',(.12,.075,.045),.8,0,0),'mid'); [box('beam',(x,-1.5,3.93),(.16,8,.2),WOOD,'mid',.02) for x in(-3.2,-1.05,1.05,3.2)]
for s in(-1,1): box('sw',(s*4.6,-1.5,2),(.2,8,4.2),PLA if s<0 else BR,'mid')
def shelf(x,z,w):
    box('sh',(x,Y-.14,z),(w,.26,.035),WOOD,'mid',.006); [rods('br',[[(x+q*w*.4,Y-.02,z-.18),(x+q*w*.4,Y-.24,z-.02)]],.010,IR,'mid') for q in(-1,1)]; X=x-w/2+.10
    while X<x+w/2-.08:
        k=rng.integers(5); r=rng.uniform(.035,.06); hh=rng.uniform(.10,.24); m=[CER,plain('j1',(.05,.14,.12),.3,0,0),plain('j2',(.40,.12,.05),.4,0,0),plain('j3',(.55,.38,.12),.35,0,0),plain('j4',(.16,.06,.03),.2,0,0)][k]
        if k in(0,3): lathe('cup',[(0,0),(r*.75,0),(r,.02),(r*1.1,.085),(r,.085),(0,.02)],m,'mid',20,(X,Y-.15,z+.018))
        else: lathe('jar',[(0,0),(r,0),(r,hh*.7),(r*.65,hh*.82),(r*.7,hh*.84),(r*.7,hh),(0,hh)],m,'mid',20,(X,Y-.15,z+.018))
        X+=r*2+rng.uniform(.03,.07)
for z in(1.55,2.05,2.55): shelf(-2.95,z,1.75)
PA=plain('paper',(.62,.55,.43),.8,0,0)
for x,z,w_,h_,cc in((2.35,2.25,.50,.66,(.35,.10,.06)),(2.98,2.38,.44,.44,(.06,.19,.21)),(2.98,1.80,.44,.52,(.55,.32,.08)),(2.35,1.58,.50,.38,(.10,.13,.24)),(3.55,2.1,.42,.60,(.28,.24,.16))): box('fr',(x,Y-.03,z),(w_,.05,h_),WOOD,'mid',.01); box('pp',(x,Y-.058,z),(w_-.07,.01,h_-.07),PA,'mid'); ball('art',(x,Y-.066,z-.02),(w_*.26,.004,h_*.24),plain('a',cc,.8,0,0),'mid',24); box('art2',(x,Y-.066,z-h_*.30),(w_*.6,.006,.02),plain('a',cc,.8,0,0),'mid')
SG=glow('shade',(1,.56,.22),2.4)
for x,y,z in((-1.32,.35,2.70),(1.32,.35,2.70),(-3.1,.6,2.80),(3.1,.6,2.80)): rods('cd',[[(x,y,z+.2),(x,y,4.)]],.007,IR,'mid'); lathe('sh',[(.028,.24),(.05,.20),(.12,.12),(.20,.0),(.215,-.02),(.205,-.02),(.11,.10),(.03,.19)],BRS,'mid',36,(x,y,z)); ball('bl',(x,y,z+.02),.052,glow('bl',(1,.68,.34),16),'mid',20); point((x,y,z-.10),58,(1,.62,.32),.10)
# plants on the sill
LF=leafmat('fern',[(.02,.07,.02),(.05,.15,.04),(.10,.22,.05)],0.)
for x in(-1.42,1.40): lathe('pot',[(0,0),(.075,0),(.095,.13),(.10,.13),(.10,.15),(0,.14)],plain('terra',(.38,.13,.06),.7,0,0),'mid',24,(x,Y-.13,Z0+.03)); C=np.array([x,Y-.13,Z0+.30])+rng.normal(0,1,(260,3))*[.075,.05,.085]; leaves(C,.05,LF,'mid',seed=int(x*10+50))
fl=M('floor'); c,f=fl.brick(fl.map((1,1,.001),rot=(0,0,pi/2)),1.4,.13,.004,(.10,.048,.022),(.19,.095,.046),(.02,.01,.006)); n=fl.noise(3,8,(12,1,1)); fl.set(col=fl.mix(c,fl.ramp(n,(.3,.7),(.7,1.15)),1.,'MULTIPLY'),rough=.33,coat=.2); fl.bump(fl.math('MULTIPLY',f,-1.),.3,.004); mesh('floor',[(-7,-7,0),(7,-7,0),(7,Y,0),(-7,Y,0)],[(0,1,2,3)],fl.done(0),'ground')
area((0,Y-.3,1.8),(0,-2,.9),26,2.6,(.50,.66,1.),1.6).visible_glossy=False; area((-1.5,-6,3.4),(0,0,1),110,3,(1,.74,.48)).visible_glossy=False; sky([(0,(.05,.04,.035)),(1,(.05,.04,.035))],amount=0,strength=.8); camera((0,-3.9,1.30),1.,56.); setup(240,exposure=1.05); shoot('cafe',[('all',('far','mid','ground'),False)])
