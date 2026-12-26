"""04 Times Square under storm clouds:  bash run.sh web/square.py <test|final>"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import setlib as L; from setlib import *
start('far','mid','ground',seed=8); rng=L.rng; L.HAZE.update(col=(.17,.20,.27),dist=420,power=1.); AD=OUT+'ads/'
def screen(name,file,power=2.2):
    m=M('ad_'+name); uv=m.new('UVMap').outputs[0]; t=m.image(AD+file+'.png',uv).outputs[0]; dots=m.noise(1,0); m.set(col=(.01,.01,.01),emit=t,power=power,rough=.25); return m.done(.25)
FR=plain('frame',(.02,.02,.024),.4,.6)
def board(file,c,w,h,yaw=0,power=2.2,layer='mid',depth=.5,bulbs=False):
    """advert facing the camera side; yaw turns it"""
    a=math.radians(yaw); u=np.array([math.cos(a),math.sin(a),0]); n=np.array([math.sin(a),-math.cos(a),0]); c=np.array(c,float); z=np.array([0,0,1.]); P=[c-u*w/2-z*h/2,c+u*w/2-z*h/2,c+u*w/2+z*h/2,c-u*w/2+z*h/2]; quad('ad',P,screen(file+str(rng.integers(1e6)),file,power),layer); box('fr',tuple(c-n*(depth/2+.03)),(w+.5,depth,h+.5),FR,layer,.05,(0,0,yaw))
    if bulbs:
        BU=glow('bulb',(1,.62,.25),4); 
        for i in range(int(2*(w+h)/.45)):
            s=i*.45; q=(-w/2-.12+s,-h/2-.12) if s<w else (w/2+.12,-h/2+s-w) if s<w+h else (w/2-(s-w-h),h/2+.12) if s<2*w+h else (-w/2-.12,h/2-(s-2*w-h)); ball('b',tuple(c+u*q[0]+z*q[1]+n*.06),.05,BU,layer,8)
# buildings: brick, stone and glass with lit windows
def facade(name,wall,lit,w=2.4,h=3.5,mort=.55):
    m=M(name); c,f=m.brick(m.wallvec(),w,h,mort,(1,1,1),(0,0,0),(0,0,0),0); s=m.new('SeparateColor'); m.L(c,s.inputs[0]); on=m.math('GREATER_THAN',s.outputs[0],1-lit); pane=m.math('SUBTRACT',1.,f); n=m.noise(.7,8); wl=m.mix(m.ramp(n,(.3,tuple(v*.55 for v in wall)),(.7,wall)),m.attr('tone'),1.,'MULTIPLY'); m.set(col=m.mix((.012,.016,.022),wl,f),rough=m.ramp(f,(0,.12),(1,.8))); m.set(emit=(1.,.66,.34),power=m.math('MULTIPLY',m.math('MULTIPLY',on,pane),.55)); m.bump(f,.6,.10); return m.done()
BA=facade('brickA',(.17,.075,.050),.30); BB=facade('stoneB',(.23,.20,.165),.34,3.,3.8,.7); BC=facade('glassC',(.05,.07,.09),.42,1.7,3.6,.16); BM=[BA,BB,BC]
def bld(x0,x1,y0,y1,h,k,layer='mid'):
    B=[(x0,x1,y0,y1,0,h)]
    if h>26: B+=[(x0-.25,x1+.25,y0-.25,y1+.25,h,h+.7),(x0+2,x1-2,y0+2,y1-2,h+.7,h+4)]
    boxes('b',B,BM[k],layer,[(1,1,1)]*len(B)); boxes('corn',[(x0-.2,x1+.2,y0-.2,y1+.2,z,z+.35) for z in(5.2,h-3)],BB,layer,[(.8,.8,.8)]*2)
# street walls: left, right
for s in(-1,1):
    y=-4.
    for i,(d,h,k) in enumerate(((11,24,0),(10,38,1),(13,52,2),(12,34,0),(15,70,1),(18,88,2),(20,64,1),(24,110,2))): X=sorted((s*(10.2+.6*(i%2)),s*(24+rng.uniform(0,5)))); bld(X[0],X[1],y,y+d-.3,h*(1.1 if s>0 else .95),(k+(s>0))%3,'mid' if i<6 else 'far'); y+=d
# the wedge building in the middle carries the big screens
bld(-4.6,4.6,17,40,27,1); bld(-3.6,3.6,20,38,44,2)
SC=dict(x=0,y=16.3,z=8.15,w=8.0,h=4.6)                          # live screen: the site draws the two friends here
box('livef',(0,16.72,8.15),(8.7,.7,5.3),FR,'mid',.06); quad('live',[(-4,16.32,5.85),(4,16.32,5.85),(4,16.32,10.45),(-4,16.32,10.45)],glow('livegl',(.06,.09,.16),1.),'mid')
board('air',(0,16.4,13.5),8.0,4.67,power=1.9); board('honk',(0,18.9,21.5),4.8,8.9,power=1.7,bulbs=True); quad('tick',[(-4.6,16.35,4.85),(4.6,16.35,4.85),(4.6,16.35,5.35),(-4.6,16.35,5.35)],screen('tick','tick',3.),'mid'); box('tickf',(0,16.7,5.1),(9.5,.6,.72),FR,'mid',.03)
# boards on both sides, turned a little towards the square
R=[('bagel',-9.1,12.5,10.6,4.6,5.75,38),('coffee',-9.4,7.2,7.6,3.6,4.95,52),('nap',-9.6,19.5,15.5,6.4,8.,40),('umbrella',-9.3,15.5,5.9,5.2,2.6,45),('taxi',-10,26,24,9,7.2,35),
   ('pickles',9.1,12.5,10.8,5.4,4.32,-38),('socks',9.4,7.2,7.4,3.8,3.8,-52),('lost',9.4,16,6.1,5.6,2.8,-42),('coffee',9.7,20.5,15.6,5.6,7.7,-40),('air',10.,27.5,24.5,10,5.8,-35),('nap',-10,35,34,9,11,30),('pickles',10,37,36,12,9.6,-30)]
for f,x,y,z,w,h,a in R: board(f,(x,y,z),w,h,a,2.0,'mid' if y<34 else 'far',bulbs=f in('bagel','socks'))
# shopfronts: glowing windows and awnings
def shopm(n,c,pw):                                              # shelves of blurry goods behind the glass
    m=M(n); v=m.map((3.2,3.2,2.1)); t=m.new('SeparateColor'); m.L(m.voro(1.,'F1',1,src=v),t.inputs[0]); col=m.ramp(t.outputs[0],(0,(.10,.05,.03)),(.3,c),(.6,tuple(q*.35 for q in c)),(.8,(.9,.35,.15)),(1,(.15,.35,.45))); z=m.new('SeparateXYZ'); m.L(m.pos,z.inputs[0]); sh=m.math('GREATER_THAN',m.math('FRACT',m.math('MULTIPLY',z.outputs[2],1.55)),.10); gl=m.ramp(z.outputs[2],(.15,.25),(.9,1.)); m.set(col=(.01,.01,.01),emit=m.mix(m.mix((.02,.012,.01),col,sh),m.ramp(m.math('MULTIPLY',z.outputs[2],.32),(.1,.35),(.9,1.5)),1.,'MULTIPLY'),power=pw,rough=.06); return m.done(.3)
SH=[shopm('shopw',(1,.66,.34),1.25),shopm('shopc',(.62,.78,1.),1.0),shopm('shopp',(1,.42,.40),1.0)]; AW=[plain('aw1',(.25,.02,.03),.7),plain('aw2',(.02,.09,.10),.7),plain('aw3',(.30,.17,.03),.7)]
for s in(-1,1):
    for i in range(11): y=-1.2+i*4.1; x=s*(10.08 if y<6.6 or 16<y<29 else 10.1); box('shop',(x,y,1.75),(.12,3.2,2.5),SH[int(rng.integers(3))],'mid'); box('sill',(x,y,.25),(.3,3.5,.5),FR,'mid',.03); box('mull',(x-s*.05,y,1.75),(.10,.09,2.5),FR,'mid'); box('awn',(x-s*.62,y,3.25),(1.35,3.5,.06),AW[int(rng.integers(3))],'mid',.01,(0,s*22,0))
# ground: wet asphalt street, paved island in front
box('front',(0,16.9,2.25),(8.2,.3,3.6),SH[0],'mid'); [box('fm',(x,16.72,2.25),(.12,.12,3.7),FR,'mid') for x in(-4.1,-2.05,0,2.05,4.1)]; box('fawn',(0,16.2,4.25),(8.8,1.5,.07),AW[0],'mid',.01,(18,0,0))
a=M('road'); n=a.noise(.42,7); pud=a.ramp(n,(.44,0.),(.56,1.)); g=a.noise(60,5); a.set(col=a.mix((.022,.023,.026),a.ramp(g,(.3,(.030,.031,.034)),(.7,(.085,.085,.09))),pud),rough=a.ramp(pud,(0,.035),(1,.32)),spec=.6); a.bump(a.math('MULTIPLY',g,pud),.5,.010); mesh('road',[(-60,-9,0),(60,-9,0),(60,200,0),(-60,200,0)],[(0,1,2,3)],a.done(.5),'ground')
p=M('plaza'); c,f=p.brick(p.map((1,1,.001)),.62,.62,.008,(.075,.078,.085),(.115,.115,.12),(.02,.02,.022)); n=p.noise(.55,7); w=p.ramp(n,(.42,0.),(.58,1.)); p.set(col=p.mix(p.mix(c,(.35,.35,.38),1.,'MULTIPLY'),c,w),rough=p.ramp(w,(0,.04),(1,.30)),spec=.6); p.bump(p.math('MULTIPLY',f,-1.),.35,.006); boxes('plaza',[(-5.4,5.4,-9,6.4,-.05,.004)],p.done(.5),'ground'); boxes('kerb',[(-5.6,5.6,6.4,6.65,-.05,.06),(-5.65,-5.4,-9,6.65,-.05,.06),(5.4,5.65,-9,6.65,-.05,.06)],plain('kerb',(.16,.16,.165),.35),'ground',bevel=.02)
WH=plain('paint',(.42,.42,.40),.35); boxes('zebra',[(-5+i*1.05,-4.45+i*1.05,7.4,10.6,.001,.006) for i in range(10)],WH,'ground'); boxes('lanes',[(s*7.7-.07,s*7.7+.07,y,y+2.2,.001,.006) for s in(-1,1) for y in np.arange(-8,90,5)],WH,'ground')
# cabs, lamps, signs, steam pipe
def cab(): 
    with bpy.data.libraries.load(OUT+'props2.blend') as (f,t): t.objects=['taxi']
    o=t.objects[0]; o.location=(0,0,0); o.scale=(1,1,1); o.rotation_euler=(0,0,0); COL['mid'].objects.link(o); return o
cb=cab()
for x,y,r in((-7.0,9.2,3),(-8.7,15.5,0),(-6.6,17.5,-3),(6.8,12.3,177),(8.7,8.4,180),(8.6,19.5,183),(6.7,23,180),(-8.6,25,0),(-6.8,31,2),(6.9,33,180)): copy(cb,(x,y,0),math.radians(r))
cb.hide_render=True; IR=plain('iron',(.02,.022,.024),.4,.6); LG=glow('lampg',(1,.80,.55),7)
for x,y in((-5.2,5.9),(5.2,5.9),(-5.1,14),(5.1,14)): rods('l',[[(x,y,0),(x,y,4.6)],[(x,y,4.4),(x-math.copysign(.5,x)*-1,y,4.75),(x+math.copysign(1.1,x),y,4.72)]],.055,IR,'mid'); box('lh',(x+math.copysign(1.15,x),y,4.68),(.5,.2,.09),LG,'mid',.02)
GN=plain('sgn',(.02,.16,.08),.4); box('s1',(-5.2,5.9,3.35),(1.5,.04,.30),GN,'mid',.01); box('s2',(5.2,5.9,3.35),(1.3,.04,.30),GN,'mid',.01)
for i,x in enumerate((-5.2,5.2)): box('tl',(x,5.78,2.5),(.30,.22,.80),plain('tl',(.30,.18,.02),.5),'mid',.03); [ball('tlb',(x,5.64,2.76-.26*j),.085,glow(f'tl{i}{j}',c,6 if j==(0 if i else 2) else .15),'mid',16) for j,c in enumerate(((1,.05,.03),(1,.6,.05),(.1,1,.35)))]
OR=plain('pipe',(.75,.16,.02),.5); WP=plain('pipew',(.7,.68,.64),.5)
for j in range(6): lathe('pipe',[(.17,j*.36),(.17,j*.36+.36)],(OR,WP)[j%2],'mid',24,(4.35,6.05,0))
sky([(0,(.17,.20,.27)),(.12,(.11,.135,.19)),(.45,(.055,.07,.11)),(1,(.03,.04,.07))],cloud=(.26,.28,.34),amount=.95,cover=(.36,.66),strength=1.15,scale=(1.7,1.7,4.)); area((0,-7,9),(0,2,1),260,7,(.80,.87,1.)); camera(); setup(260,exposure=.55)
json.dump(SC,open(OUT+'square_screen.json','w')); shoot('square',[('all',('far','mid','ground'),False),('far',('far',),False),('mid',('mid',),True),('ground',('ground',),True)])
