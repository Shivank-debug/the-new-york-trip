"""02 Central Park, soft midday in autumn:  bash run.sh web/park.py <test|final>"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import setlib as L; from setlib import *
start('far','mid','ground','fore',seed=4); L.HAZE.update(col=(.84,.79,.70),dist=1300,power=.9); rng=L.rng; AZ,EL=-52,41
bk=M('bark'); n=bk.noise(9,8,(1,1,.18)); bk.set(col=bk.ramp(n,(.3,(.045,.035,.028)),(.7,(.17,.135,.105))),rough=.9); bk.bump(n,.7,.03); BARK=bk.done()
GOLD=leafmat('gold',[(.50,.13,.015),(.82,.33,.025),(.95,.56,.06),(.80,.62,.12)]); RED=leafmat('red',[(.27,.025,.012),(.62,.07,.018),(.85,.20,.025),(.92,.38,.04)]); GRN=leafmat('green',[(.10,.15,.025),(.24,.27,.04),(.50,.44,.06),(.75,.52,.07)]); FALL=leafmat('fallen',[(.20,.055,.018),(.52,.15,.022),(.78,.34,.035),(.80,.52,.09)],trans=.15)
# path: a gently winding walk of hexagonal pavers with a stone edge
cx=lambda y:0 if y<4 else -.018*(y-4)**2 if y<22 else -5.83-.65*(y-22)
Y=np.r_[np.linspace(-9,60,150)]; W=2.15; V=[];F=[]
for i,y in enumerate(Y): V+=[(cx(y)-W,y,.012),(cx(y)+W,y,.012)]; F+=[(2*i,2*i+1,2*i+3,2*i+2)] if i<len(Y)-1 else []
pv=M('path'); sc=1/.21; hx=pv.map((sc,sc*1.1547,1)); v1=pv.voro(1.,'DISTANCE_TO_EDGE',src=pv.map((6.2,6.2,.01))); vc=pv.voro(6.2,'F1',1,src=pv.map((1,1,.01))); g=pv.noise(1.1,8); sp=pv.new('SeparateColor'); pv.L(vc,sp.inputs[0]); col=pv.mix(pv.ramp(sp.outputs[0],(0,(.21,.170,.125)),(1,(.30,.245,.185))),pv.ramp(g,(.3,.62),(.7,1.12)),1.,'MULTIPLY'); col=pv.mix((.105,.085,.062),col,pv.ramp(v1,(.02,0.),(.06,1.))); pv.set(col=col,rough=.82); pv.bump(pv.ramp(v1,(.0,0.),(.10,1.)),.5,.012); mesh('path',V,F,pv.done(),'ground')
st=M('stone'); n=st.noise(3,9); st.set(col=st.ramp(n,(.3,(.16,.15,.135)),(.7,(.36,.34,.31))),rough=.9); st.bump(n,.6,.03); STONE=st.done()
E_=[]
for sg in(-1,1):
    y=-9
    while y<45: l=rng.uniform(.8,1.2); x=cx(y+l/2)+sg*(W+.09); o=box('kerb',(x,y+l/2,.02),(.17,l-.025,.17),STONE,'ground',.02,(0,0,-math.degrees(math.atan((cx(y+l)-cx(y))/l)))); E_.append(o); y+=l
# rolling lawn with real blades close up
H=lambda x,y:(lambda d:np.clip(d,0,30)**1.25*.045+.10*np.sin(x*.35+1)*np.sin(y*.22)*np.clip(d/4,0,1)-.01)(np.abs(x-np.vectorize(cx)(y))-W-.15)
gx,gy=np.meshgrid(np.r_[np.linspace(-70,-12,30),np.linspace(-11.5,11.5,93),np.linspace(12,70,30)],np.r_[np.linspace(-9,30,150),np.linspace(31,130,50)]); n0,n1=gx.shape; gz=H(gx,gy); i=np.arange(n0*n1).reshape(n0,n1); F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
gr=M('lawn'); a=gr.noise(.5,8); b=gr.noise(26,6); gr.set(col=gr.mix(gr.ramp(a,(.3,(.045,.070,.014)),(.7,(.135,.140,.028))),gr.ramp(b,(.2,.5),(.8,1.35)),1.,'MULTIPLY'),rough=.95); gr.bump(b,.8,.05); mesh('lawn',np.c_[gx.ravel(),gy.ravel(),gz.ravel()],F,gr.done(),'ground',smooth=True)
def off(n,y0,y1,far):                                            # random points on the grass
    y=rng.uniform(y0,y1,n); s=rng.choice([-1,1],n); x=np.vectorize(cx)(y)+s*(W+.2+rng.exponential(far,n)); return x,y,H(x,y)
n=230000; x,y,z=off(n,-4.4,17,3.2); h=rng.uniform(.045,.115,n); a=rng.uniform(0,2*pi,n); w=.0035*(1+(y+5)*.12); d=rng.normal(0,.035,(n,2)); V=np.stack([np.c_[x-np.cos(a)*w,y-np.sin(a)*w,z],np.c_[x+np.cos(a)*w,y+np.sin(a)*w,z],np.c_[x+d[:,0],y+d[:,1],z+h]],1).reshape(-1,3); me=bpy.data.meshes.new('blades'); me.from_pydata(V.tolist(),[],np.arange(n*3).reshape(-1,3).tolist()); t=rng.uniform(0,1,n); at=me.attributes.new('tone','FLOAT_COLOR','FACE'); at.data.foreach_set('color',np.c_[t,t,t,np.ones(n)].astype('f').ravel()); me.materials.append(leafmat('blade',[(.07,.12,.016),(.17,.21,.03),(.36,.33,.07)],trans=.4)); COL['ground'].objects.link(bpy.data.objects.new('blades',me))
# fallen leaves: drifts along the kerb, a sprinkle on the path
x,y,z=off(30000,-4.8,45,2.6); leaves(np.c_[x,y,z+.03+rng.uniform(0,.05,len(x))],.085,FALL,'ground',flat=.72,seed=7)
y=rng.uniform(-4.8,30,2300); e=rng.beta(.55,.55,len(y))*2-1; leaves(np.c_[np.vectorize(cx)(y)+e*(W-.05),y,np.full(len(y),.022)],.08,FALL,'ground',flat=.93,seed=8)
# benches and lamps
IR=plain('iron',(.018,.022,.020),.45,.6); sl=M('slat'); n=sl.noise(6,6,(1.,12,12)); sl.set(col=sl.ramp(n,(.3,(.075,.10,.055)),(.7,(.13,.16,.085))),rough=.6); sl.bump(n,.3,.006); SL=sl.done()
def bench():
    P=[box('b',(0,-.02-.085*i,.445-.004*i),(1.95,.068,.032),SL,'mid',.006) for i in range(5)]+[box('b',(0,.055+.028*i,.56+.095*i),(1.95,.03,.07),SL,'mid',.006,(-16,0,0)) for i in range(4)]
    R=[]; 
    for x in(-.96,-.33,.33,.96): t=np.linspace(-.25,1.25,26)*pi; R.append(np.c_[np.full(26,x),-.17+.185*np.cos(t),.585+.185*np.sin(t)]); R+=[[(x,-.36,0),(x,-.34,.43),(x,.03,.44),(x,.17,.95)],[(x,.17,0),(x,.03,.44)]]
    P.append(rods('b',R,.016,IR,'mid')); return join(P,'bench')
B=bench(); B.location=(3.15,2.6,.05); B.rotation_euler=(0,0,-pi/2)
for x,y,r in((3.15,5.1,-pi/2),(cx(9)+3.2,9.2,-pi/2+.2),(cx(4)-3.15,6.6,pi/2+.1),(cx(12)-3.1,12.,pi/2+.4),(cx(16)+3.1,16.,-pi/2+.5)): copy(B,(x,y,.05),r)
def lamp():
    G=glow('lampglass',(1,.90,.70),.55); P=[lathe('l',[(.0,0),(.16,0),(.16,.12),(.10,.2),(.085,.55),(.055,.62),(.045,2.7),(.06,2.75),(.10,2.82),(.10,2.86),(0,2.86)],IR,'mid',20),lathe('l',[(.085,2.86),(.15,3.02),(.155,3.12),(.12,3.24)],G,'mid',20),lathe('l',[(.17,3.22),(.10,3.34),(.03,3.40),(.02,3.5),(0,3.52)],IR,'mid',20)]; return join(P,'lamp')
la=lamp(); la.location=(-2.95,3.3,0)
for x,y in((cx(12)+3.,12.4),(cx(19)-2.9,19),(cx(27)+3,27)): copy(la,(x,y,0))
# boulders
def rock(seed,s,loc,layer='mid'):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,location=loc); o=bpy.context.object; X=np.array([v.co[:] for v in o.data.vertices]); r=np.random.default_rng(seed); d=np.ones(len(X))
    for k in range(18): v=r.normal(0,1,3); v/=np.linalg.norm(v); h=r.uniform(.55,.95); q=X@v; X=X-np.clip(q-h,0,None)[:,None]*v*.85
    for f in(3,7,15): X*=1+(.09/f*3)*np.sin(X@r.normal(0,f,3)+r.uniform(0,6))[:,None]*.5
    o.data.vertices.foreach_set('co',(X*np.array(s)).astype('f').ravel()); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.materials.append(SCH); return L_(o,layer)
sc=M('schist'); n=sc.noise(1.3,10,(1,1,2.5)); sc.set(col=sc.ramp(n,(.3,(.075,.072,.070)),(.55,(.20,.19,.18)),(.75,(.30,.27,.22))),rough=.85); sc.bump(sc.noise(4,10),.9,.08); SCH=sc.done(); rock(3,(2.6,1.7,1.1),(-6.6,8.4,.25)); rock(8,(1.5,1.2,.7),(-4.7,6.9,.15)); rock(5,(3.2,2,1.5),(8.4,13,.4))
# trees: five characters, many copies
T=[tree('t0',10.5,.62,BARK,GOLD,'mid',1,46000,.10,.24),tree('t1',9.,.75,BARK,RED,'mid',2,42000,.10,.20),tree('t2',12,.55,BARK,GRN,'mid',3,50000,.10,.27),tree('t3',8.,.8,BARK,GOLD,'mid',9,36000,.095,.17),tree('t4',11,.7,BARK,RED,'mid',12,44000,.10,.24)]
P=[(0,-5.3,4.2),(1,5.6,6.6),(2,-7.5,11),(3,5.0,11.2),(4,-3.9,17.5),(0,7.4,18),(1,-9.5,19),(3,2.8,20),(2,10.5,9),(0,-12,14),(4,12,16),(1,1.2,27),(0,-6,27),(2,6.5,28),(3,-12,30),(4,-1.5,34)]
for t,x,y in P: put(T[t],(x,y,float(H(np.array(x),np.array(y)))-.05),rng.uniform(0,6.3),rng.uniform(.85,1.12))
for k in range(64): x=rng.uniform(-60,60); y=rng.uniform(38,95); put(T[rng.integers(5)],(x,y,1.2),rng.uniform(0,6.3),rng.uniform(.9,1.35),'far')
hide([o for t in T for o in t])
# branches hanging into the top of the frame
FB=leafmat('foreleaf',[(.62,.18,.02),(.90,.42,.04),(.96,.66,.10)]); r=np.random.default_rng(5); R=[];Tp=[];C=[]
for sx in(-1,1):
    for j in range(9):
        p=np.array([sx*rng.uniform(1.9,2.9),-3.3+rng.uniform(-.4,.5),3.25+rng.uniform(-.1,.4)]); d=np.array([-sx*rng.uniform(.5,1.),rng.normal(0,.3),-rng.uniform(.1,.45)]); d/=np.linalg.norm(d); q=[p.copy()]
        for k in range(8): d+=rng.normal(0,.12,3)-[0,0,.03]; d/=np.linalg.norm(d); p=p+d*rng.uniform(.10,.17); q.append(p.copy()); C+=[p+rng.normal(0,.055,3) for _ in range(6)]
        R.append(np.array(q)); Tp.append(np.linspace(.011,.002,9))
rods('forewood',R,1.,BARK,'fore',2,taper=Tp); leaves(C,.085,FB,'fore',seed=31)
# towers over the treeline
bl=M('tower'); c,f=bl.brick(bl.wallvec(),3.2,3.9,.72,(.07,.08,.09),(.13,.14,.15),(.50,.46,.40),0); bl.set(col=bl.mix(c,bl.attr('tone'),1.,'MULTIPLY'),rough=bl.ramp(f,(0,.18),(1,.8))); BL=bl.done(1.5); B=[];TT=[]
def tw(x,y,w,h,t): B.append((x-w/2,x+w/2,y-w*.4,y+w*.4,0,h)); TT.append(t)
for k in range(90): x=rng.uniform(-420,420); y=rng.uniform(330,620); tw(x,y,rng.uniform(22,44),rng.gamma(4,17)+25,tuple(np.clip(rng.normal(.95,.18)*np.array([1,.95,.87]),.4,1.4)))
for x,y,w,h in((-62,420,15,330),(58,460,19,300),(120,400,22,235),(-128,430,24,215),(12,520,26,260)): tw(x,y,w,h,(.95,.95,.98)); tw(x,y,w*.6,h+16,(.8,.78,.74))
for x in(-215,-185): tw(x,380,17,128,(1.15,1.0,.78)); tw(x,380,9,146,(1.0,.88,.7))
boxes('towers',B,BL,'far',TT)
sky([(0,(.80,.84,.86)),(.12,(.60,.74,.88)),(.45,(.26,.47,.80)),(1,(.12,.28,.62))],cloud=(1.,.98,.95),amount=.75,cover=(.48,.66),strength=1.05); sun(AZ,EL,5.4,(1,.86,.66)); camera(); setup(200,exposure=.35)
shoot('park',[('all',('far','mid','ground','fore'),False),('far',('far',),False),('mid',('mid',),True),('ground',('ground',),True),('fore',('fore',),True)])
