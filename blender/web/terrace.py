"""03 The Painter: Bethesda Terrace, warm afternoon:  bash run.sh web/terrace.py <test|final>"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import setlib as L; from setlib import *
start('far','mid','ground','fore',seed=21); rng=L.rng; L.HAZE.update(col=(.95,.80,.60),dist=1700,power=.85); AZ,EL=52,27
bk=M('bark'); n=bk.noise(9,8,(1,1,.18)); bk.set(col=bk.ramp(n,(.3,(.045,.035,.028)),(.7,(.17,.135,.105))),rough=.9); bk.bump(n,.7,.03); BARK=bk.done()
GOLD=leafmat('gold',[(.50,.13,.015),(.82,.33,.025),(.95,.56,.06),(.80,.62,.12)]); RED=leafmat('red',[(.27,.025,.012),(.62,.07,.018),(.85,.20,.025),(.92,.38,.04)]); GRN=leafmat('green',[(.10,.15,.025),(.24,.27,.04),(.50,.44,.06),(.75,.52,.07)]); FALL=leafmat('fallen',[(.20,.055,.018),(.52,.15,.022),(.78,.34,.035),(.80,.52,.09)],trans=.15)
# sandstone, block-jointed, stained
def sand(name,a,b,w=1.1,h=.42):
    s=M(name); c,f=s.brick(s.wallvec(),w,h,.010,a,b,(.17,.115,.065)); st=s.noise(.55,9,(1,1,.4)); s.set(col=s.mix(c,s.ramp(st,(.28,.55),(.7,1.12)),1.,'MULTIPLY'),rough=.86); s.bump(s.math('ADD',s.math('MULTIPLY',f,-1.),s.math('MULTIPLY',s.noise(22,6),.35)),.5,.012); return s.done()
SA=sand('sandstone',(.47,.335,.195),(.56,.42,.255)); SB=sand('sandplain',(.50,.37,.225),(.54,.40,.245),50,50); DK=plain('shade',(.10,.065,.04),.9,haze=0)
# red brick herringbone plaza with stone bands
b=M('plaza'); P2=b.map((1,1,.001),rot=(0,0,pi/4)); c1,f1=b.brick(P2,.21,.105,.006,(.27,.095,.052),(.38,.155,.085),(.17,.13,.095)); g=b.noise(.7,9); c=b.mix(c1,b.ramp(g,(.3,.6),(.7,1.15)),1.,'MULTIPLY'); x=b.new('SeparateXYZ'); b.L(b.pos,x.inputs[0]); bx=b.math('LESS_THAN',b.math('PINGPONG',x.outputs[0],2.4),.16); by=b.math('LESS_THAN',b.math('PINGPONG',b.math('ADD',x.outputs[1],.6),2.4),.16); k=b.math('MAXIMUM',bx,by); st=b.ramp(b.noise(5,8),(.3,(.33,.255,.17)),(.7,(.48,.38,.26))); b.set(col=b.mix(c,st,k),rough=.75); b.bump(b.math('MULTIPLY',f1,b.math('SUBTRACT',-1.,b.math('MULTIPLY',k,-1.))),.5,.008); mesh('plaza',[(-40,-9,0),(40,-9,0),(40,34,0),(-40,34,0)],[(0,1,2,3)],b.done(),'ground')
# ---- the fountain: three-tier basin and an invented winged bronze figure
FY=13.5; W_=M('water'); W_.set(col=(.030,.055,.050),rough=.06); W_.bump(W_.noise(9,4),.5,.03); WAT=W_.done(); br=M('bronze'); n=br.noise(5,8,(1,1,.35)); br.set(col=br.ramp(n,(.35,(.045,.060,.048)),(.6,(.10,.155,.125)),(.8,(.20,.27,.22))),rough=.6,metal=.45); BRZ=br.done()
lathe('pool',[(7.4,0),(7.4,.12),(7.2,.14),(7.15,.50),(7.3,.55),(7.3,.66),(6.8,.66),(6.8,.30),(0,.30)],SB,'mid',96,(0,FY,0)); lathe('poolwater',[(6.82,.52),(0,.52)],WAT,'mid',96,(0,FY,0))
lathe('pedestal',[(1.5,.3),(1.5,.9),(1.25,1.05),(.75,1.3),(.62,2.1),(.75,2.5),(1.3,2.78),(2.35,3.0),(2.42,3.1),(2.2,3.12),(1.7,3.03),(0,3.03)],SB,'mid',64,(0,FY,0)); lathe('upperwater',[(2.2,3.085),(0,3.085)],WAT,'mid',64,(0,FY,0)); lathe('upper',[(.55,3.0),(.45,3.5),(.42,4.0),(.62,4.22),(1.15,4.4),(1.18,4.47),(.9,4.47),(0,4.5)],BRZ,'mid',48,(0,FY,0))
for i in range(4):                                               # small cherub-like columns round the stem
    a=i*pi/2+pi/4; lathe('col',[(.10,3.05),(.13,3.12),(.085,3.2),(.075,3.75),(.13,3.95),(.13,4.05)],BRZ,'mid',16,(math.cos(a)*.75,FY+math.sin(a)*.75,0))
F=[ball('s',(0,0,.55),(.23,.20,.62),BRZ,'mid'),ball('s',(0,0,1.12),(.17,.13,.27),BRZ,'mid'),ball('s',(0,-.02,1.52),(.085,.10,.12),BRZ,'mid'),ball('s',(0,.03,1.56),(.10,.10,.10),BRZ,'mid')]
for a in np.linspace(0,2*pi,22,endpoint=False): t=np.linspace(0,1,9); F.append(rods('fold',[np.c_[np.cos(a+t*.35)*(.16+.24*t**1.4),np.sin(a+t*.35)*(.13+.24*t**1.4)+.10*t**2,1.0-1.0*t]],.036,BRZ,'mid',2))
F.append(rods('arm',[[(.15,0,1.28),(.33,-.10,1.12),(.42,-.32,1.18),(.44,-.40,1.24)],[(-.15,0,1.28),(-.27,-.02,1.05),(-.22,-.16,.86)]],.043,BRZ,'mid',3)); F.append(rods('neck',[[(0,0,1.3),(0,-.01,1.45)]],.05,BRZ,'mid',3))
for s in(-1,1):                                                  # wings: overlapping feathers
    for j in range(3):
        for i in range(11): t=i/10; p=np.array([s*(.08+.50*t),.14+.10*t,1.30+.38*math.sin(t*2.4)-.05*j]); ln=(.34+.42*t)*(1-.24*j); d=np.array([s*.22*t,.10,-1.]); d/=np.linalg.norm(d); q=[p,p+d*ln*.5+[0,.03,0],p+d*ln]; F.append(rods('fe',[q],1.,BRZ,'mid',1,taper=[[.040,.044,.008]]))
fig=join(F,'figure'); fig.scale=(1.42,)*3; fig.location=(0,FY,4.42)
dr=M('spray'); dr.set(col=(.9,.95,1.),rough=.3,alpha=dr.ramp(dr.noise(9,6,(9,9,.7)),(.45,0.),(.8,.17))); SP=dr.done(); lathe('fall',[(2.42,3.08),(2.55,2.6),(2.62,1.6),(2.66,.52)],SP,'mid',96,(0,FY,0)); lathe('fall2',[(1.18,4.45),(1.30,3.9),(1.34,3.1)],SP,'mid',64,(0,FY,0))
# ---- the terrace: arcade of seven round arches between two grand staircases
AY=27.; HT=6.6
def arch_wall(x0,x1,y0,y1,z1,cs,ow,spring,m):
    """solid wall with round-headed openings, front, back and soffits"""
    V=[];F=[];n=14
    def add(P,flip=False): k=len(V); V.extend(P); F.append(tuple(range(k,k+len(P)))[::-1 if flip else 1])
    xs=[x0]
    for c in cs:
        a=np.linspace(pi,0,n); X=np.r_[c-ow,c+ow*np.cos(a),c+ow]; Z=np.r_[0,spring+ow*np.sin(a),0]
        for y,fl in((y0,0),(y1,1)):
            add([(xs[-1],y,0),(c-ow,y,0),(c-ow,y,z1),(xs[-1],y,z1)],fl)
            for i in range(1,n): add([(X[i],y,Z[i]),(X[i+1],y,Z[i+1]),(X[i+1],y,z1),(X[i],y,z1)],fl)
        for i in range(len(X)-1): add([(X[i],y0,Z[i]),(X[i],y1,Z[i]),(X[i+1],y1,Z[i+1]),(X[i+1],y0,Z[i+1])])
        xs.append(c+ow)
    for y,fl in((y0,0),(y1,1)): add([(xs[-1],y,0),(x1,y,0),(x1,y,z1),(xs[-1],y,z1)],fl)
    add([(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]); add([(x0,y0,0),(x0,y0,z1),(x0,y1,z1),(x0,y1,0)]); add([(x1,y0,0),(x1,y1,0),(x1,y1,z1),(x1,y0,z1)]); return mesh('arcade',V,F,m,'mid')
CS=[-9.6,-6.4,-3.2,0,3.2,6.4,9.6]; arch_wall(-11.8,11.8,AY,AY+1.1,HT,CS,1.18,3.3,SA); box('hallback',(0,AY+9,3),(24,.4,6.5),DK,'mid'); boxes('hallside',[(-12,-11.7,AY+1,AY+9,0,HT),(11.7,12,AY+1,AY+9,0,HT)],DK,'mid'); box('hallroof',(0,AY+5,HT+.05),(24,10,.3),SA,'mid')
for c in CS:
    lathe_=[]; t=np.linspace(0,pi,24); rods('mould',[np.c_[c+1.34*np.cos(t),np.full(24,AY-.03),3.3+1.34*np.sin(t)]],.075,SB,'mid',2); box('key',(c,AY-.10,4.66),(.26,.26,.5),SB,'mid',.03); ball('medal',(c+1.6,AY-.01,4.75),(.30,.07,.30),SB,'mid') if c<9 else 0; point((c,AY+3.5,3.6),55,(1,.62,.28),.15)
for x in [c+1.6 for c in CS[:-1]]+[-11.4,11.4]:
    box('pier',(x,AY-.12,1.55),(.62,.34,3.1),SB,'mid',.03); box('cap',(x,AY-.14,3.2),(.80,.46,.24),SB,'mid',.05); box('base',(x,AY-.16,.2),(.80,.5,.4),SB,'mid',.04)
boxes('cornice',[(-12.2,12.2,AY-.35,AY+1.3,HT,HT+.22),(-12.4,12.4,AY-.55,AY+1.4,HT+.22,HT+.42)],SB,'mid')
def balus(p,q,h=.95,n=None):                                     # balustrade between two points
    p,q=np.array(p,float),np.array(q,float); l=np.linalg.norm((q-p)[:2]); n=n or int(l/.36); prof=[(.10,0),(.10,.08),(.06,.12),(.105,.30),(.05,.55),(.075,.62),(.10,.66),(.10,.72)]
    if not hasattr(balus,'o'): balus.o=lathe('balu',prof,SB,'mid',14); hide([balus.o])
    for i in range(n+1): o=copy(balus.o,tuple(p+(q-p)*i/n)); o.hide_render=False
    rods('rail',[[tuple(p+[0,0,h-.14]),tuple(q+[0,0,h-.14])]],.13,SB,'mid',1); rods('plinth',[[tuple(p),tuple(q)]],.10,SB,'mid',1)
balus((-12,AY-.2,HT+.45),(12,AY-.2,HT+.45))
for s in(-1,1):                                                  # broad side stairs, with carved piers
    st=[(s*13.2 if s>0 else -20.4,20.4 if s>0 else -13.2,AY-9+i*.40,AY+6,i*.165,(i+1)*.165) for i in range(40)]; boxes('stairs',st,SB,'mid',bevel=.012)
    for x in(12.75,20.8):
        bx=[(s*x-.38,s*x+.38,AY-9.4,AY+7,-.1,.5)]; n=26
        for i in range(n): y=AY-9.2+i*.62; bx.append((s*x-.36,s*x+.36,y,y+.64,0,.55+(i*.62)*.41)); 
        boxes('cheek',bx,SA,'mid'); balus((s*x,AY-8.6,.80),(s*x,AY+6.4,.80+15*.41),.95); box('newel',(s*x,AY-9.4,.95),(1.0,1.0,1.9),SA,'mid',.05); box('newelcap',(s*x,AY-9.4,1.98),(1.2,1.2,.2),SB,'mid',.05); ball('finial',(s*x,AY-9.4,2.42),.36,SB,'mid')
IR=plain('iron',(.018,.022,.020),.45,.6); G=glow('lampglass',(1,.86,.62),.8)
for x,y in((-4.9,9.2),(5.4,8.4),(-9.,17),(9.,17)): lathe('l',[(.0,0),(.20,0),(.20,.14),(.12,.24),(.095,.65),(.06,.72),(.05,3.1),(.07,3.15),(.12,3.24),(0,3.28)],IR,'mid',20,(x,y,0)); lathe('l',[(.09,3.26),(.17,3.45),(.17,3.58),(.12,3.70)],G,'mid',20,(x,y,0)); lathe('l',[(.19,3.68),(.10,3.82),(.03,3.90),(0,4.04)],IR,'mid',20,(x,y,0))
# trees on the upper level and round the plaza, towers beyond
T=[tree('t0',11.,.62,BARK,GOLD,'mid',1,46000,.10,.24),tree('t1',10,.75,BARK,RED,'mid',2,42000,.10,.20),tree('t2',12,.55,BARK,GRN,'mid',3,50000,.10,.27)]
for t,x,y,z in((0,-10.5,9,0),(1,11.5,10.5,0),(2,-15,15,0),(0,16,16.5,0)): put(T[t],(x,y,z-.05),rng.uniform(0,6.3),rng.uniform(.9,1.1))
for k in range(34): put(T[rng.integers(3)],(rng.uniform(-34,34),rng.uniform(AY+14,AY+34),HT-.5),rng.uniform(0,6.3),rng.uniform(.8,1.2),'far')
for s in(-1,1):
    for k in range(9): put(T[rng.integers(3)],(s*rng.uniform(22,34),rng.uniform(4,AY+4),0),rng.uniform(0,6.3),rng.uniform(.9,1.2),'far')
hide([o for t in T for o in t]); box('bank',(0,AY+24,2.9),(90,32,6.3),plain('bank',(.09,.095,.03),.95),'far')
bl=M('tower'); c,f=bl.brick(bl.wallvec(),3.2,3.9,.72,(.07,.08,.09),(.13,.14,.15),(.50,.46,.40),0); bl.set(col=bl.mix(c,bl.attr('tone'),1.,'MULTIPLY'),rough=bl.ramp(f,(0,.18),(1,.8))); BL=bl.done(1.3); B=[];TT=[]
for x,y,w,h in((-150,420,22,190),(-108,460,15,300),(-60,440,24,170),(75,430,18,270),(128,400,24,205),(30,520,26,180)): B+=[(x-w/2,x+w/2,y,y+w,0,h),(x-w*.3,x+w*.3,y+2,y+w*.7,h,h+16)]; TT+=[(1,.95,.88)]*2
boxes('towers',B,BL,'far',TT)
# leaves on the plaza
n=1500; x=rng.uniform(-12,12,n); y=rng.uniform(-4.8,20,n); k=(x**2+(y-FY)**2>7.6**2); leaves(np.c_[x,y,np.full(n,.012)][k],.08,FALL,'ground',flat=.93,seed=8)
# foreground: a drooping maple branch
r=np.random.default_rng(5); R=[];Tp=[];C=[]
for sx in(-1,1):
    for j in range(8 if sx>0 else 5):
        p=np.array([sx*rng.uniform(1.9,2.9),-3.3+rng.uniform(-.4,.5),3.2+rng.uniform(-.1,.4)]); d=np.array([-sx*rng.uniform(.5,1.),rng.normal(0,.3),-rng.uniform(.05,.35)]); d/=np.linalg.norm(d); q=[p.copy()]
        for i in range(8): d+=rng.normal(0,.12,3)-[0,0,.03]; d/=np.linalg.norm(d); p=p+d*rng.uniform(.10,.17); q.append(p.copy()); C+=[p+rng.normal(0,.055,3) for _ in range(6)]
        R.append(np.array(q)); Tp.append(np.linspace(.011,.002,9))
rods('forewood',R,1.,BARK,'fore',2,taper=Tp); leaves(C,.085,leafmat('foreleaf',[(.60,.10,.02),(.88,.26,.03),(.95,.50,.07)]),'fore',seed=31)
sky([(0,(1.,.84,.64)),(.10,(.86,.80,.72)),(.40,(.38,.55,.78)),(1,(.16,.32,.62))],cloud=(1.05,.92,.80),amount=.7,cover=(.48,.68),strength=1.0,glow_at=sunvec(AZ,EL)); sun(AZ,EL,5.2,(1,.78,.50),1.5); camera(); setup(200,exposure=.2)
shoot('terrace',[('all',('far','mid','ground','fore'),False),('far',('far',),False),('mid',('mid',),True),('ground',('ground',),True),('fore',('fore',),True)])
