"""Animation clips, written as code so both people share the acting but keep their own timing and body size.
Every clip is a function of time (seconds) that returns a pose description; rig.py turns that into bone rotations."""
import numpy as np, math
pi=math.pi; S=lambda x:math.sin(x); 
def K(t,*ks):
    """eased keyframes: K(t,(0,a),(1,b),..)  values may be numbers or tuples"""
    if t<=ks[0][0]: return np.array(ks[0][1],float) if np.ndim(ks[0][1]) else ks[0][1]
    for (t0,a),(t1,b) in zip(ks,ks[1:]):
        if t<=t1:
            u=(t-t0)/(t1-t0); u=u*u*(3-2*u); return np.array(a,float)*(1-u)+np.array(b,float)*u if np.ndim(a) else a*(1-u)+b*u
    return np.array(ks[-1][1],float) if np.ndim(ks[-1][1]) else ks[-1][1]
def rest(t,who,T=4.):
    """breathing + small weight shift; the base of every standing clip"""
    w=2*pi*t/T; s=1 if who=='shivank' else -1
    return dict(pelvis=(.006*s*S(w),0,-.006),spine=(1.2*S(w*2)+1,0,.8*s*S(w)),head=(-1-1.0*S(w*2+.5),2*S(w),-.6*S(w)),la=dict(sw=3+1.5*S(w),ab=-9,el=8),ra=dict(sw=3-1.5*S(w),ab=-9,el=8),lf=(0,0,0,0),rf=(0,0,0,0),fl=.12,fr=.12)
def mix(a,**k): a=dict(a); a.update(k); return a
H=lambda x,y,z,frame='chest',el=(0,.6,-.8),f=None,p=None,at='neck':dict(ik=(x,y,z),frame=frame,pole=el,fing=f,palm=p,at=at)   # hand target relative to a landmark, in body heights
PEACE=dict(index=-.15,middle=-.15,ring=1,pinky=1,thumb=.9); FIST=dict(index=1,middle=1,ring=1,pinky=1,thumb=.8); POINT=dict(index=-.15,middle=1,ring=1,pinky=1,thumb=.7); FLAT=dict(index=-.2,middle=-.2,ring=-.2,pinky=-.2,thumb=-.1); GRIP=dict(index=.55,middle=.6,ring=.65,pinky=.7,thumb=.4)
# x>0 = the person's own left, y<0 = forward, z up
def idle(t,w):
    a=rest(t,w)
    if w=='shivank':                                           # confident planner: one hand in motion, checks the view, rocks on his heels
        return mix(a,head=(-3+K(t,(0,0),(1.4,0),(2.0,5),(3.2,5),(4,0)),K(t,(0,0),(1,16),(2.3,16),(3.2,-6),(4,0)),0),spine=(-1+1.2*S(pi*t),K(t,(0,0),(1,4),(2.3,4),(4,0)),.8*S(pi*t/2)))
    b=.012*abs(S(pi*t)); return mix(a,pelvis=(.014*S(pi*t/2),0,-.012+b*.4),pelr=(0,3*S(pi*t/2),0),head=(-3+3*S(pi*t+.4),K(t,(0,0),(1,-14),(2,-14),(3,10),(4,0)),5*S(pi*t/2)),la=dict(sw=6+5*S(pi*t/2),ab=-7,el=16),ra=dict(sw=6-5*S(pi*t/2),ab=-7,el=16))
def gait(t,w,T,v,stance,lift,arm,lean,bob,width):
    u=(t/T)%1; ph=2*pi*u; L=dict(u=u); return dict(gait=(u,T,v,stance,lift,width),pelvis=(-.012*S(ph)*(1 if arm<30 else .4),0,-bob*(.5+.5*math.cos(2*ph))-.012),pelr=(lean*.3,-5*math.cos(ph),1.5*S(ph)),spine=(lean,9*math.cos(ph),-1.5*S(ph)),head=(-lean*.8-1,-4*math.cos(ph),0),
        la=dict(sw=4-arm*math.cos(ph),ab=-5,el=14+arm*.35*(1-math.cos(ph))*.5+(62 if arm>30 else 0)),ra=dict(sw=4+arm*math.cos(ph),ab=-5,el=14+arm*.35*(1+math.cos(ph))*.5+(62 if arm>30 else 0)),fl=.25 if arm<30 else .7,fr=.25 if arm<30 else .7)
SP=dict(walk=1.15,jog=2.3)
def walk(t,w): return gait(t,w,1.12 if w=='shivank' else 1.0,SP['walk'],.62,.055,20 if w=='shivank' else 25,2.5,.022,.095 if w=='shivank' else .062)
def jog(t,w): return gait(t,w,.72 if w=='shivank' else .64,SP['jog'],.40,.12,34,8,.035,.085 if w=='shivank' else .055)
def seated(t,w,**k):
    s=2*pi*t/4; hz=-.286 if w=='shivank' else -.300; return mix(dict(sit=1.,spine=(4+1.2*S(s*2),0,.6*S(s)),head=(-3-S(s*2),3*S(s),0),la=H(.085,-.20,hz,'pelvis',(.5,.3,-.5),(-.25,-1,-.25),(-.1,0,-1),'neck'),ra=H(-.085,-.20,hz,'pelvis',(-.5,.3,-.5),(.25,-1,-.25),(.1,0,-1),'neck'),fl=.15,fr=.15,lf=(0,0,0,0),rf=(0,0,0,0)),**k)
def sitDown(t,w):
    u=K(t,(0,0),(.25,0),(1.25,1)); a=seated(0,w); r=rest(0,w); return mix(a,sit=u,spine=(1+3*u+26*S(pi*min(1,u)),0,0),head=(-1-14*S(pi*u),0,0),blend=(r,u))
def sitIdle(t,w):
    a=seated(t,w)
    if w=='krishna': a.update(head=(-3,K(t,(0,0),(1,-20),(2.4,-20),(3.2,8),(4,0)),4*S(pi*t/2)),lf=(0,-.02*max(0,S(pi*t*2))*0,0,-10*max(0,S(pi*t))))
    else: a.update(head=(-2,K(t,(0,0),(.9,16),(2.6,16),(3.4,0),(4,0)),-2*S(pi*t/2)))
    return a
def talk(t,w):
    a=rest(t,w); g=S(2*pi*t/1.5); h=S(2*pi*t/3)
    return mix(a,spine=(2+2*g,5*h,0),head=(-2+4*S(2*pi*t/.75)*.6,10*h,3*g),ra=H(-.16,-.20+.02*g,-.155+.035*S(2*pi*t/1.5+.6),el=(-.5,.6,-.7),f=(-.25,-1,.35),p=(.55,0,.8)),la=H(.17,-.17-.02*h,-.20+.03*h,el=(.5,.6,-.7),f=(.25,-1,.2),p=(-.5,0,.85)) if w=='shivank' else a['la'],fr=.18,fl=.18)
def laugh(t,w):
    b=abs(S(2*pi*t*2.0)); e=K(t,(0,0),(.35,1),(1.6,1),(2.2,0)); return mix(rest(t,w),pelvis=(0,.02*e,-.02*e*b-.01),spine=((14 if w=='krishna' else -10)*e+4*b*e,4*e,3*e),head=((6 if w=='krishna' else -16)*e+3*b*e,0,5*e),clav=6*e*b,la=H(.045,-.115,-.235,el=(.6,.4,-.5),f=(-1,-.2,.1),p=(0,1,0)) if .2<t<1.9 else H(.045,-.115,-.235,el=(.6,.4,-.5),f=(-1,-.2,.1),p=(0,1,0)),law=e)
def point(t,w):
    e=K(t,(0,0),(.45,1),(2.0,1),(2.6,0)); return mix(rest(t,w),spine=(2*e,-14*e,-2*e),head=(-4*e,-10*e,0),ra=H(-.24,-.335,.045+.004*S(9*t),el=(-.6,.3,-.7),f=(-.45,-1,.12),p=(.2,0,-1)),raw=e,fr=POINT if e>.4 else .2)
def wave(t,w):
    e=K(t,(0,0),(.4,1),(1.9,1),(2.4,0)); q=S(2*pi*t*1.8)*e; return mix(rest(t,w),spine=(0,0,3*e),head=(-3*e,-4*e,-6*e),ra=H(-.205-.035*q,-.10,.10,el=(-.8,.2,-.6),f=(-.35*q,-.05,1),p=(0,-1,0)),raw=e,fr=FLAT)
def photo(t,w):
    e=K(t,(0,0),(.55,1),(2.3,1),(2.9,0)); c=K(t,(1.2,0),(1.3,1),(1.45,0)); lean=K(t,(0,0),(.7,1),(2.2,1),(2.9,0))
    return mix(rest(t,w),pelvis=(0,.02*lean,-.05*lean),spine=(10*lean,0,0),head=(-6*lean,0,-4*lean),ra=H(-.045,-.150,.005,'head',(-.7,.1,-.8),(.5,-.75,.45),(.8,.55,0),'eyes'),la=H(.045,-.150,-.040,'head',(.6,.1,-.9),(-.7,-.65,.2),(0,-.1,1),'eyes'),raw=e,law=e,fr=dict(index=.35+.4*c,middle=.7,ring=.75,pinky=.8,thumb=.4),fl=GRIP,atoff=(0,0,-.03))
def look(t,w):
    y=K(t,(0,0),(.7,38),(1.6,38),(2.6,-40),(3.4,-40),(4,0)); return mix(rest(t,w),spine=(0,y*.35,0),head=(K(t,(0,0),(.9,-10),(1.6,-4),(2.8,-14),(4,0)),y*.75,0),la=dict(sw=3,ab=-7+3*S(y/30),el=12))
def sip(t,w):
    e=K(t,(0,0),(.8,1),(1.7,1),(2.6,0)); a=seated(t,w); return mix(a,head=(-4-9*K(t,(.8,0),(1.2,1),(1.6,1),(2.0,0)),0,0),spine=(5-2*e,0,0),ra=H(*(np.array([-.085,-.19,-.33])*(1-e)+np.array([-.030,-.072,-.052])*e),'head',(-.8,.1,-.7),(.75,-.55,.25),(.5,.8,.1),'eyes'),fr=GRIP)
def shiver(t,w):
    n=S(2*pi*t*8)*.6; return mix(rest(t,w),pelvis=(.0025*n,0,-.02),spine=(9+n,n*.6,0),head=(4+n*.6,3*S(pi*t),0),clav=11,la=H(-.075,-.125,-.115+.012*S(2*pi*t*2.5),el=(.7,-.1,-.8),f=(-1,.15,.45),p=(0,1,-.1)),ra=H(.075,-.150,-.145+.012*S(2*pi*t*2.5+2),el=(-.7,-.1,-.8),f=(1,.15,.45),p=(0,1,-.1)),fl=.2,fr=.2)
def highfive(t,w):
    e=K(t,(0,0),(.35,.55),(.62,1),(.75,1.0),(1.3,0)); hz=.10 if w=='shivank' else .215; k=K(t,(0,0),(.35,-.07),(.62,.0),(.8,.03),(1.3,0)); a=H(.215,-.17-k*.6,hz-.02+k,el=(.7,.3,-.6),f=(0,-.12,1),p=(.55,-.85,0)); b=dict(spine=(-4*e+4*K(t,(.35,0),(.62,1),(1.2,0)),16*e,-3*e),head=(-8*e if w=='krishna' else 2*e,20*e,0),pelvis=(0,0,-.03*K(t,(0,0),(.3,1),(.55,0))-.006))
    if w=='shivank': return mix(rest(t,w),**b,la=a,law=min(1,e*1.3),fl=FLAT)
    m=lambda q:dict(q,ik=(-q['ik'][0],q['ik'][1],q['ik'][2]),pole=(-q['pole'][0],*q['pole'][1:]),palm=(-q['palm'][0],*q['palm'][1:])); b['spine']=(b['spine'][0],-16*e,3*e); b['head']=(b['head'][0],-20*e,0); z=.055*K(t,(.3,0),(.62,1),(.8,.4),(1.0,0)); b['pelvis']=(0,0,b['pelvis'][2]+z*.6); return mix(rest(t,w),**b,ra=m(a),raw=min(1,e*1.3),fr=FLAT,lf=(0,0,z*.5,22*z/.055),rf=(0,0,z*.5,22*z/.055))
def victory(t,w):
    e=K(t,(0,0),(.35,1),(2.0,1),(2.6,0)); b=abs(S(2*pi*t*1.25))*e; up=H(.175,-.03,.215+.03*b,el=(.9,.2,-.3),f=(0,0,1),p=(-.3,-1,0)); r=dict(up,ik=(-.175,-.03,.215+.03*b),pole=(-.9,.2,-.3),palm=(.3,-1,0)); return mix(rest(t,w),pelvis=(0,0,-.035*(1-b)*e),spine=(-7*e,6*S(2*pi*t*.6)*e,0),head=(-10*e,0,5*S(2*pi*t*.6)*e),la=up,ra=r,law=e,raw=e,fl=FIST,fr=FIST)
def photobomb(t,w):
    e=K(t,(0,0),(.5,0),(.8,1),(2.2,1),(2.8,0)); d=K(t,(0,0),(.4,1),(.8,0)); return mix(rest(t,w),pelvis=(.10*e,-.02*e,-.10*d-.05*e),spine=(8*d+6*e,10*e,24*e),head=(-4*e,6*e,16*e),la=H(.235,-.13,.12,el=(.9,.2,-.4),f=(.25,-.2,1),p=(0,-1,0)),law=e,fl=PEACE,ra=dict(sw=-20*e+3,ab=14*e-9,el=30*e+8))
def hairflip(t,w):
    e=K(t,(0,0),(.4,1),(1.0,1),(1.7,0)); f=K(t,(.4,0),(.85,1),(1.4,.6),(2.4,0)); return mix(rest(t,w),spine=(3*e-12*f,-12*e+26*f,-4*f),head=(12*e-28*f,-22*e+46*f,10*e-14*f),ra=H(-.075-.13*f,-.05-.03*f,.055+.02*f,'chest',(-.9,.1,-.2),(.4+-.9*f,.4,.8),(1,0,0)),raw=e if t<1 else K(t,(1.0,1),(1.9,0)),fr=FLAT,pelvis=(-.025*f,0,-.006),pelr=(0,-8*f,-3*f))
def still(t,w):
    n=S(2*pi*t*9)*K(t,(0,0),(1.2,.2),(2.6,1),(3.0,0)); a=seated(0,w); return mix(a,spine=(-2+.7*n,.5*n,0),head=(-3+.9*n,K(t,(1.2,0),(1.5,9),(1.7,9),(1.9,0)),.8*n),clav=5+3*n)
def sneeze(t,w):
    b=K(t,(0,0),(.5,.4),(.7,.35),(1.3,1),(1.75,1),(2.5,0)); return mix(rest(t,w),spine=(-9*b,0,0),head=(-20*b+3*S(20*t)*b*.3,0,0),clav=9*b,ra=H(-.035,-.052,-.047,'head',(-.8,.1,-.7),(1,-.15,.12),(0,1,-.2),'eyes'),raw=K(t,(.5,0),(1.1,1),(1.9,1),(2.6,0)),fr=dict(index=.05,middle=.8,ring=.9,pinky=.9,thumb=.6))
def startled(t,w):
    e=K(t,(0,0),(.14,1),(.6,.85),(1.6,0)); s=-1 if w=='shivank' else 1; return mix(rest(t,w),pelvis=(.05*s*e,.09*e,-.05*e+.03*K(t,(0,0),(.1,1),(.25,0))),spine=(-9*e,10*s*e,7*s*e),head=(5*e,-22*s*e,0),clav=16*e,la=H(.14,-.19,-.01,el=(.8,.2,-.6),f=(.1,-.1,1),p=(0,-1,0)),ra=H(-.14,-.19,.0,el=(-.8,.2,-.6),f=(-.1,-.1,1),p=(0,-1,0)),law=e,raw=e,fl=FLAT,fr=FLAT,lf=(.03*s*e,.10*e*(s<0),.0,0),rf=(.03*s*e,.10*e*(s>0),0,0))
def dance(t,w):
    T=4.; b=2*pi*t; q=S(b); h=S(b/2); up=abs(S(b)); f=1 if w=='shivank' else -1; e=1
    def arm(s):
        v=S(b/2+(0 if s*f>0 else pi)); return H(s*(.17+.02*v),-.13-.03*v,-.02+.15*v,el=(s*.9,.2,-.5),f=(s*.1,-.25,1),p=(-s*.5,-.8,0))
    if w=='shivank': return mix(rest(t,w),pelvis=(.045*h,0,-.045+.03*up),pelr=(0,12*h,7*h),spine=(5+4*q,-16*h,-9*h),head=(-3+5*q,10*h,10*h),la=arm(1),ra=arm(-1),fl=POINT,fr=POINT,lf=(0,0,.03*max(0,h),25*max(0,h)),rf=(0,0,.03*max(0,-h),25*max(0,-h)))
    return mix(rest(t,w),pelvis=(-.05*h,0,-.03+.02*up),pelr=(0,-16*h,-9*h),spine=(3,20*h,12*h),head=(-4+4*q,-8*h,-12*h),la=H(.13-.10*h,-.19,-.12+.05*q,el=(.8,.3,-.5),f=(-.6,-.8,.2),p=(0,0,-1)),ra=H(-.13-.10*h,-.19,-.12-.05*q,el=(-.8,.3,-.5),f=(.6,-.8,.2),p=(0,0,-1)),fl=FIST,fr=FIST,lf=(0,0,.02*max(0,-h),28*max(0,-h)),rf=(0,0,.02*max(0,h),28*max(0,h)))
# photo-booth poses (seated on the bench) and the painting pose; tiny sway keeps them alive
def booth(fn): return lambda t,w:fn(t,w,S(2*pi*t/2),1 if w=='shivank' else -1)
def _peace(t,w,b,s): return seated(t,w,spine=(2,0,-5*s+b),head=(-3,0,-9*s+b),**({'ra':H(-.115,-.17,.045+.003*b,el=(-.8,.1,-.7),f=(-.25,-.1,1),p=(0,-1,0)),'fr':PEACE} if s>0 else {'la':H(.115,-.17,.045+.003*b,el=(.8,.1,-.7),f=(.25,-.1,1),p=(0,-1,0)),'fl':PEACE}))
def _fold(t,w,b,s): return seated(t,w,pelr=(0,34*s,0),spine=(-3,10*s,0),head=(-5,-34*s,3*s+b*.5),la=H(-.055,-.135,-.150,el=(.8,-.05,-.6),f=(-1,.15,.05),p=(0,1,-.2)),ra=H(.050,-.160,-.125,el=(-.8,-.05,-.6),f=(1,.15,.1),p=(0,1,-.2)),fl=.25,fr=.25)
def _bunny(t,w,b,s):
    return seated(t,w,spine=(1,0,-4*s),head=(-3,0,-7*s+b),la=H(.215,-.02,.090+.004*b,el=(.8,.4,-.4),f=(.05,-.1,1),p=(0,-1,0)),fl=PEACE) if s>0 else seated(t,w,spine=(3,0,4+b),head=(-4,0,6))
def _star(t,w,b,s): return seated(t,w,pelr=(0,12*s,0),spine=(-4,8*s,-3*s),head=(-8,-14*s,4*s),**({'ra':H(-.028,-.050,-.098,'head',(-.6,-.2,-.8),(.45,-.1,.9),(.3,1,0),'eyes'),'fr':dict(index=.25,middle=.85,ring=.9,pinky=.95,thumb=.1)} if s>0 else {'la':H(.085,-.05,.075,el=(.9,-.2,-.4),f=(-.3,.4,.9),p=(-1,.1,0)),'fl':.1}))
def _shock(t,w,b,s): return seated(t,w,spine=(-7,0,2*s),head=(-3+b,0,3*s),clav=10,la=H(.050,-.014,-.082,'head',(.9,-.2,-.6),(-.05,.15,1),(-1,.25,0),'eyes'),ra=H(-.050,-.014,-.082,'head',(-.9,-.2,-.6),(.05,.15,1),(1,.25,0),'eyes'),fl=FLAT,fr=FLAT)
def _laughing(t,w,b,s): q=abs(S(2*pi*t*2)); return seated(t,w,spine=(12-8*(s>0)+3*q,0,-9*s),head=(-12*(s>0)+8*(s<0)+2*q,8*s,-10*s),clav=5*q)
def paint(t,w):
    b=S(2*pi*t/4); s=1 if w=='shivank' else -1; return seated(t,w,pelr=(0,9*s,0),spine=(0+.6*b,5*s,0),head=(-4,-12*s,-2*s))
CLIPS=dict(idle=(idle,4,1),walk=(walk,None,1),jog=(jog,None,1),sitDown=(sitDown,1.4,0),sitIdle=(sitIdle,4,1),talk=(talk,3,1),laugh=(laugh,2.2,0),point=(point,2.6,0),wave=(wave,2.4,0),takePhoto=(photo,2.9,0),lookAround=(look,4,0),sip=(sip,2.6,0),shiver=(shiver,2,1),highFive=(highfive,1.3,0),victory=(victory,2.6,0),
 photobomb=(photobomb,2.8,0),hairFlip=(hairflip,2.4,0),tryStill=(still,3,0),almostSneeze=(sneeze,2.6,0),startled=(startled,1.6,0),sillyDance=(dance,4,1),boothPeace=(booth(_peace),2,1),boothFolded=(booth(_fold),2,1),boothBunny=(booth(_bunny),2,1),boothStar=(booth(_star),2,1),boothShocked=(booth(_shock),2,1),boothLaugh=(booth(_laughing),2,1),painting=(paint,4,1))

# ---- extra acting for stops two to seven
def toss(t,w):
    d=K(t,(0,0),(.45,1),(.62,.8),(.85,0)); u=K(t,(.45,0),(.80,1),(1.25,1),(1.9,0)); e=K(t,(0,0),(.3,1),(1.35,1),(1.9,0)); y=-.29-.03*u; z=-.24-.10*d+.36*u
    return mix(rest(t,w),pelvis=(0,.05*d,-.10*d),spine=(24*d-7*u,0,0),head=(-10*d-3*u,0,0),la=H(.095+.05*u,y,z,el=(.7,.4,-.6),f=(-.1,-1,.2+.5*u),p=(-.15,.1,1)),ra=H(-.095-.05*u,y,z,el=(-.7,.4,-.6),f=(.1,-1,.2+.5*u),p=(.15,.1,1)),law=e,raw=e,fl=.05,fr=.05)
def cover(t,w):
    e=K(t,(0,0),(.22,1),(1.2,1),(1.9,0)); n=S(2*pi*t*3)*e; s=1 if w=='shivank' else -1; return mix(rest(t,w),pelvis=(0,.05*e,-.05*e),spine=(-5*e,16*s*e,5*s*e+n),head=(12*e,12*s*e,4*s*e),clav=8*e,la=H(.09,-.20,.10+.008*n,el=(.8,.1,-.6),f=(-.35,-.1,1),p=(.1,-1,0)),ra=H(-.09,-.22,.05-.008*n,el=(-.8,.1,-.6),f=(.35,-.1,1),p=(-.1,-1,0)),law=e,raw=e,fl=-.1,fr=-.1)
def sitTalk(t,w): g=S(2*pi*t/1.5); h=S(2*pi*t/3); s=1 if w=='shivank' else -1; q=H(-.15*s,-.23+.02*g,-.17+.03*S(2*pi*t/1.5+.6),el=(-.6*s,.5,-.7),f=(-.2*s,-1,.35),p=(.55*s,0,.8)); return seated(t,w,spine=(5+1.5*g,4*h,0),head=(-3+3*S(2*pi*t/.75)*.6,7*h,3*g),**({'ra':q,'fr':.18} if s>0 else {'la':q,'fl':.18}))
def sitLaugh(t,w): e=K(t,(0,0),(.3,1),(1.7,1),(2.3,0)); b=abs(S(2*pi*t*2))*e; return seated(t,w,spine=(4+(12 if w=='krishna' else -7)*e+4*b,4*e,3*e),head=(-3+(4 if w=='krishna' else -13)*e+3*b,0,5*e),clav=6*b)
def sitSneeze(t,w): b=K(t,(0,0),(.5,.4),(.7,.35),(1.3,1),(1.7,1),(1.85,-1.6),(2.2,-1.2),(3.,0)); return seated(t,w,spine=(4-8*b,0,0),head=(-3-17*b+2*S(20*t)*max(b,0)*.4,0,0),clav=8*max(b,0),ra=H(-.030,-.060,-.052,'head',(-.8,.1,-.7),(1,-.15,.12),(0,1,-.2),'eyes'),raw=K(t,(.5,0),(1.1,1),(1.7,1),(2.3,0)),fr=dict(index=.05,middle=.8,ring=.9,pinky=.9,thumb=.6))
def sitShock(t,w): e=K(t,(0,0),(.16,1),(1.1,.8),(1.8,0)); return seated(t,w,spine=(4-9*e,0,0),head=(-3+2*e,0,4*e),clav=13*e)
def peek(t,w): e=K(t,(0,0),(.5,1),(1.6,1),(2.2,0)); return seated(t,w,spine=(4+13*e,0,0),head=(-3-6*e,10*S(2*pi*t/2.2)*e,6*e))
def deckIdle(t,w): a=rest(t,w); s=1 if w=='shivank' else -1; return mix(a,spine=(1+S(pi*t/2),5*s,0),head=(-7+S(pi*t/2),8*s,2*S(pi*t/4)),la=dict(sw=4,ab=-7,el=14),ra=dict(sw=4,ab=-7,el=14))
CLIPS.update(toss=(toss,1.9,0),cover=(cover,1.9,0),sitTalk=(sitTalk,3,1),sitLaugh=(sitLaugh,2.3,0),sitSneeze=(sitSneeze,3,0),sitShock=(sitShock,1.8,0),peek=(peek,2.2,0),deckIdle=(deckIdle,8,1))

# ---- the painter: elderly, dramatic, never in doubt
BRUSH=dict(index=.55,middle=.62,ring=.75,pinky=.8,thumb=.55)
def _pal(b=0.): return H(.135,-.175,-.165+.006*b,el=(.8,.4,-.5),f=(-.45,-1,.12),p=(0,0,1))
def pwork(t,w):
    a=S(2*pi*t*1.0); c=S(2*pi*t/2); d=S(2*pi*t/6); lk=K(t,(0,0),(.4,0),(.8,1),(2.0,1),(2.5,0),(4.2,0),(4.5,1),(5.3,1),(5.8,0),(6,0))
    return mix(rest(t,w,6.),spine=(5+1.5*c,-6+4*d,0),head=(6-8*lk,-4+24*lk,-3+5*d),la=_pal(c),fl=dict(index=.1,middle=.1,ring=.1,pinky=.1,thumb=.5),ra=H(-.055+.035*c,-.315-.012*a,.012+.055*S(2*pi*t/3)+.018*a,el=(-.8,.3,-.6),f=(.18,-1,.22),p=(.9,.1,-.35)),fr=BRUSH)
def pthink(t,w):
    e=K(t,(0,0),(.6,1),(3.0,1),(3.8,0)); q=K(t,(.8,0),(1.4,1),(2.0,-1),(2.8,0)); return mix(rest(t,w),spine=(-6*e,14*e,6*q),head=(-5*e,8*e,12*q),la=_pal(),fl=.1,ra=H(-.02,-.36,.115,el=(-.7,.3,-.6),f=(0,-.25,1),p=(1,0,0)),raw=e,fr=dict(index=.9,middle=1,ring=1,pinky=1,thumb=-.3) if e>.5 else BRUSH)
def pflourish(t,w):
    e=K(t,(0,0),(.55,1),(1.7,1),(2.6,0)); r=S(2*pi*t*1.3)*e; return mix(rest(t,w),pelvis=(0,0,-.01-.02*e),spine=(-10*e,-14*e+5*r,-4*e),head=(-13*e,16*e,6*e),la=H(.27,-.11,.04+.02*r,el=(.8,.4,-.5),f=(.6,-.4,.6),p=(0,-.4,1)),law=e*.75+.0,ra=H(-.235-.03*r,-.12,.205,el=(-.9,.2,-.4),f=(-.35,-.25,1),p=(.4,-1,0)),raw=e,fl=.1,fr=BRUSH)
def pgasp(t,w):
    e=K(t,(0,0),(.22,1),(1.5,1),(2.3,0)); n=S(2*pi*t*6)*e; return mix(rest(t,w),pelvis=(0,.05*e,-.02*e),spine=(-9*e+.5*n,10*e,0),head=(-4*e+n*.8,14*e,-6*e),clav=10*e,la=H(.075,-.075,-.02,'head',(.9,.1,-.5),(-.5,.1,1),(-.8,.2,0),'eyes'),law=e,ra=H(-.055,-.125,-.13,el=(-.8,.2,-.6),f=(.9,.1,.35),p=(0,1,0)),raw=e,fl=.2,fr=BRUSH)
def pbow(t,w):
    e=K(t,(0,0),(.8,1),(1.7,1),(2.7,0)); return mix(rest(t,w),pelvis=(0,.06*e,-.03*e),spine=(38*e,8*e,0),head=(6*e,0,0),la=dict(sw=-30*e+3,ab=20*e-9,el=40*e+8),ra=H(-.05,-.125,-.10,el=(-.8,.3,-.5),f=(1,.15,.1),p=(0,1,0)),raw=e,fr=.3)
def ptalk(t,w): a=talk(t,'shivank'); return mix(a,la=_pal(),fl=.1,fr=BRUSH,spine=(1,12+4*S(2*pi*t/3),0),head=(-4+3*S(4*pi*t/3),16,3*S(2*pi*t/1.5)))
def pidle(t,w): a=rest(t,w); return mix(a,spine=(3+S(pi*t),8,0),head=(-3,10+6*S(pi*t/2),2*S(pi*t/2)),la=_pal(),fl=.1,ra=dict(sw=8,ab=-6,el=35),fr=BRUSH)
PAINTER=dict(idle=(pidle,4,1),work=(pwork,6,1),talk=(ptalk,3,1),measure=(pthink,3.8,0),flourish=(pflourish,2.6,0),gasp=(pgasp,2.3,0),bow=(pbow,2.7,0))
