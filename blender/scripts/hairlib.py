import numpy as np
from charlib import *
from scipy_free import knn
def frame(k): cy=(k['ear'][:,1].min()+k['ear'][:,1].max())/2+.004; return np.array([0,cy,k['eyez']]),k['top']-k['eyez']
def hairline(p,k,H):
    C,U=frame(k); q=p-C; phi=np.degrees(np.arctan2(np.abs(q[:,0]),-q[:,1])); return (q[:,2]/U)-np.interp(phi,H[0],H[1]),phi,q[:,2]/U
def roots(b,k,n,H,rng,soft=.05):
    P=coords(b,False); C,U=frame(k); w=(P[:,2]>k['lip'][2]-.06).astype(float); ear=group(b,'ears'); w[ear]=0
    p,nn=scatter(b,w,int(n*4),rng); m,phi,t=hairline(p,k,H); jit=rng.normal(0,1,len(p))*.012; keep=(rng.random(len(p))<np.clip((m+jit)/soft,0,1))
    E=k['ear']; keep&=~((np.abs(p[:,0])>np.abs(E[:,0]).min()+.004)&(p[:,1]<E[:,1].max()+.003)&(p[:,1]>E[:,1].min())&(p[:,2]<E[:,2].max()-.002))
    p,nn,phi,t,m=p[keep][:n],nn[keep][:n],phi[keep][:n],t[keep][:n],m[keep][:n]; return p,nn,phi,t,m
def children(G,g0,p,rng,K=3,clump=.55,rough=.0012,side=None,gside=None):
    """children follow the nearest guides, gather towards the first one near the tips"""
    n,k=len(p),G.shape[1]; idx,ds=knn(p,g0,K,side,gside); w=1/(ds+.002)**2; w/=w.sum(1,keepdims=True); T=np.linspace(0,1,k)[None,:,None]
    off=G-G[:,:1]; S=p[:,None]+(off[idx]*w[:,:,None,None]).sum(1); main=G[idx[:,0]]; c=clump*T**1.3*rng.uniform(.3,1,(n,1,1)); S=S*(1-c)+main*c
    nz=rng.normal(0,1,(n,3))[:,None]*T**1.1*rough+np.cumsum(rng.normal(0,rough*.14,(n,k,3)),1)*T; return S+nz
def shivank(b,k,rng,n=46000):
    H=([0,18,34,48,60,70,78,84,100,112,126,150,180],[.60,.61,.67,.60,.42,.16,-.22,.12,.18,.10,-.30,-.62,-.68]); sc=Scalp(b); C,U=frame(k); part=.033
    def grow(p,nn,phi,t):
        m=len(p); K=13; s=np.where(p[:,0]>part,1.,-1.); top=np.clip((t-.56)/.30,0,1); top=top*top*(3-2*top)*np.where(s>0,.5,1.); front=np.clip(-(p[:,1]-C[1])/.075,-1,1)
        L=(.020+rng.uniform(-.003,.004,m))*(1-top)+top*(.098+.018*np.clip(front,0,1)+rng.uniform(-.020,.010,m)); L=np.where((s>0)&(top>0),L*.78,L)
        fall=rng.random(m)<.22; side=norm(np.stack([p[:,0]*0,np.full(m,.35),np.full(m,-1.)],1)); swee=norm(np.stack([s*1.,np.where(fall,-.55,.12)*np.clip(front,0,1)+.45*np.clip(-front,0,1),np.zeros(m)],1)); X=p.copy(); out=[p.copy()]; ds=(L/(K-1))[:,None]
        near=np.clip(np.abs(p[:,0]-part)/.035,0,1); lift=np.where(front>.25,1.0,.55)*top*np.where(s>0,.15+.85*near,.45+.55*near); lay=rng.uniform(.25,1,m)*top; wob=rng.normal(0,.24,(m,3))*top[:,None]
        for j in range(1,K):
            u=j/(K-1); d=nn*(lift*max(0,1-u*1.65)+.10+.12*(1-top)*(u<.4))[:,None]+swee*(top*(.55+.6*u))[:,None]+side*(1-top)[:,None]+np.array([0,0,-1])*(top*max(0,u-.25)*1.9)[:,None]+wob*u
            X=X+norm(d)*ds; tt=(X[:,2]-C[2])/U; mx=np.interp(tt,[-.6,0,.45,.75,1.0,1.4],[.004,.005,.007,.014,.030,.036])*(.72+.33*lay)+.006*np.clip(front,0,1)*top; mx=mx*np.interp(np.abs(X[:,0]-part),[0,.05],[.62,1]); X=sc.pull(X,mx,k['eyez']-.02); X=sc.push(X,.0016+.0035*(1-top)*u+lay*.014*min(1,u*2.2)*np.clip((X[:,2]-C[2])/U,.12,1)); out.append(X.copy())
        return np.stack(out,1),s
    g,gn,gp,gt,_=roots(b,k,2300,H,rng,.02); G,gs=grow(g,gn,gp,gt); p,nn,ph,t,_=roots(b,k,n,H,rng,.09); ps=np.where(p[:,0]>part,1.,-1.)
    S=children(G,g,p,rng,3,.62,.0014,ps,gs); f=rng.random(len(p))<.03; S[f]+=(rng.normal(0,1,(f.sum(),1,3))*np.linspace(0,1,S.shape[1])[None,:,None]**2*.006)
    return curves('hair',S,.00006,hairmat('hair_s',1.0,.0,.17,.30))
def krishna(b,k,rng,clumps=640,per=52):
    H=([0,18,34,48,60,70,78,86,100,112,126,150,180],[.60,.61,.64,.58,.42,.20,.0,.12,.16,.08,-.25,-.55,-.6]); sc=Scalp(b); C,U=frame(k); part=-.016
    g,nn,ph,t,_=roots(b,k,clumps,H,rng,.02); m=len(g); K=46; s=np.where(g[:,0]>part,1.,-1.); shoulder=k['lip'][2]-(k['eyez']-k['lip'][2])*2.35; end=shoulder-rng.uniform(.005,.075,m)
    fr=np.clip(-(g[:,1]-C[1])/.075,-1,1); L=np.maximum(.16,(g[:,2]-end)*1.10+.035*np.clip(t,0,1)); ds=(L/(K-1))[:,None]; lay=rng.random(m); X=g.copy(); out=[g.copy()]
    vol=.006+lay*.028; az=norm(np.stack([g[:,0]-0,(g[:,1]-C[1])*1.0+.055*np.clip(fr,0,1)+.01,np.zeros(m)],1)); wob=rng.normal(0,.30,(m,3)); wob[:,2]*=.3
    for j in range(1,K):
        u=j/(K-1); a=max(0,1-u*4.2); d=nn*(1.05*a)[None] if False else nn*1.05*a+norm(np.stack([s*(1.),.55*np.clip(fr,0,1)+.25*(1-np.clip(fr,0,1)),np.zeros(m)],1))*(1.0*max(0,1-u*2.6))*np.clip(t,0,1)[:,None]+np.array([0,0,-1.])*min(1.,.25+u*3.2)+az*(.24*max(0,1-abs(u-.35)*2.2))+wob*np.sin(u*7+lay*6)[:,None]
        X=X+norm(d)*ds; X=sc.pull(X,(vol*1.25+.013)*np.interp(np.abs(X[:,0]-part),[0,.055],[.35,1]),k['lip'][2]-.03); X=sc.push(X,vol*min(1,u*4)*np.interp(np.abs(X[:,0]-part),[0,.055],[.25,1])*np.where(X[:,2]<k['lip'][2]-.09,.55,1)+.002)
        # keep the face open
        fz=(X[:,2]>k['lip'][2]-.075)&(X[:,1]<C[1]-.012); lim=np.interp(X[:,2],[k['lip'][2]-.075,k['lip'][2],k['eyez'],k['eyez']+U*.55],[.052,.064,.073,.0]); bad=fz&(np.abs(X[:,0])<lim)&(u>.12); X[bad,0]=np.where(s[bad]>0,1,-1)*lim[bad]; low=(X[:,2]<k['eyez']+U*.35)&(X[:,2]>k['lip'][2]-.085); X[low,1]=np.maximum(X[low,1],C[1]-.047+.012*lay[low])
        out.append(X.copy())
    G=np.stack(out,1); 
    for _ in range(3): G[:,1:-1]=(G[:,:-2]+2*G[:,1:-1]+G[:,2:])/4
    Q=132; ui=np.linspace(0,K-1,Q); i0=np.minimum(ui.astype(int),K-2); f=(ui-i0)[None,:,None]; F=G[:,i0]*(1-f)+G[:,i0+1]*f; Tn=norm(np.gradient(F,axis=1)); ref=np.array([.3,.2,1.]); A=norm(np.cross(Tn,np.array([.0,1.,.15]))); B=np.cross(Tn,A)
    U_=np.linspace(0,1,Q)[None,:,None]; pitch=rng.uniform(.024,.036,m); R=rng.uniform(.0075,.0118,m); turn=2*np.pi*L/pitch*np.where(rng.random(m)<.5,1,-1); ph0=rng.uniform(0,6.28,m)
    ii=np.repeat(np.arange(m),per); n=len(ii); dph=rng.normal(0,.27,n); rr=R[ii]*rng.normal(1,.11,n); sl=rng.normal(0,.0028,n); ramp=np.clip((U_-.03)/.22,0,1); an=ph0[ii][:,None]+dph[:,None]+turn[ii][:,None]*np.linspace(0,1,Q)[None]**1.0
    fz=rng.normal(0,1,(n,3))[:,None]*.0016*U_; wd=np.cumsum(rng.normal(0,.00016,(n,Q,3)),1)
    S=F[ii]+(A[ii]*np.cos(an)[...,None]+B[ii]*np.sin(an)[...,None])*rr[:,None,None]*ramp*(1-.25*U_)+Tn[ii]*sl[:,None,None]*ramp+fz+wd
    spread=norm(rng.normal(0,1,(n,3)))*rng.uniform(0,.0050,n)[:,None]; S+=spread[:,None]*(1-ramp*.72)
    dn=sc.t; o=curves('hair',S,.000048,hairmat('hair_k',.94,.32,.22,.34))
    # short scalp fill so no skin shows between clumps, plus loose fly-aways
    p,pn,_,pt,_=roots(b,k,30000,H,rng,.10); idx,_=knn(p,g,1); d=G[idx[:,0]][:,:9]-G[idx[:,0]][:,:1]; curves('hairfill',p[:,None]+d*rng.uniform(.5,1,(len(p),1,1)),.00004,o.data.materials[0]); return o
