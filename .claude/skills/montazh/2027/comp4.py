import json
from PIL import Image,ImageDraw,ImageFont
import cv2,numpy as np,sys,glob,re
cv2.setNumThreads(1)
k,NP=int(sys.argv[1]),int(sys.argv[2]);ONLY=[int(x) for x in sys.argv[3:]]
W,H,N,CW=1080,1920,255,420
C={}
for p in glob.glob("c/*.raw"):
    i,h=map(int,re.findall(r"/(\d+)_(\d+)",p)[0]);C[i]=np.fromfile(p,np.uint8).reshape(-1,h,CW,3)
def seg(c): # ичинде кадр алмашса — биринчи бүтүн бөлүгүн гана калтыр
    d=[np.abs(c[i+1,::8,::8].astype(int)-c[i,::8,::8]).mean() for i in range(len(c)-1)]
    cut=[0]+[i+1 for i,x in enumerate(d) if x>26]+[len(c)];return c[:cut[1]] if cut[1]>=8 else max((c[a:b] for a,b in zip(cut,cut[1:])),key=len)
C={i:seg(c) for i,c in C.items()}
def rmask(w,h,r=30):
    m=np.zeros((h,w),np.uint8);cv2.rectangle(m,(r,1),(w-r,h-2),255,-1);cv2.rectangle(m,(1,r),(w-2,h-r),255,-1)
    for x,y in((r,r),(w-r-1,r),(r,h-r-1),(w-r-1,h-r-1)):cv2.circle(m,(x,y),r-1,255,-1,cv2.LINE_AA)
    return m
M={i:rmask(CW,c.shape[1]) for i,c in C.items()};rng=np.random.default_rng(5);n=len(C)
Ys=[-300,60,-120,250,-215,150];Xs=[225,275,320,230,290,250]
S=[]
for i in range(n):
    sd=-1 if i%2 else 1;j=(i//2+(3 if i%2 else 0))%6
    S.append(dict(x=sd*(Xs[j]+rng.uniform(-15,15)),y=Ys[j]+rng.uniform(-25,25),z0=.74+i*.130,ry=-sd*rng.uniform(.10,.30),rz=rng.uniform(-.07,.07)))
ss=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x)))
t_=cv2.imread("txt26.png",0).astype(np.float32)/255;g1=cv2.GaussianBlur(t_,(0,0),9);g2=cv2.GaussianBlur(t_,(0,0),34)
PF=np.load("src/F.npy",mmap_mode="r");AF=np.load("src/A.npy",mmap_mode="r");SB=[];FT=ImageFont.truetype("/root/.fonts/FiraSansExtraCondensed-Black.ttf",74)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
bg=np.exp(-(((xx-540)/620)**2+((yy-760)/900)**2))[...,None]*np.array([62,60,60],np.float32)+np.array([18,17,17],np.float32)
vg=1-.4*np.clip(((xx-540)/800)**2+((yy-850)/1300)**2,0,1);vg=vg[...,None];bot=(1-.8*np.clip((yy-1480)/380,0,1))[...,None]
for n_ in range(k,N,NP):
    if ONLY and n_ not in ONLY:continue
    t=n_/30;K=1.5*(1+.05*t/8.5);P0,A0=PF[n_],AF[n_];Ma=np.float32([[K,0,min(0,max(1080-720*K,540-378*K))],[0,K,400-205*K]])
    f=cv2.warpAffine(P0,Ma,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    a=np.clip((cv2.warpAffine(A0,Ma,(W,H)).astype(np.float32)/255-.05)/.9,0,1)[...,None]
    im=bg.copy();adv=t*.42+.24*ss(t/1.2)
    for i in np.argsort([-s["z0"] for s in S]):
        s=S[i];Z=s["z0"]-adv
        if Z<.2 or Z>2.9:continue
        vis=np.clip((2.9-Z)/.6,0,1);c=C[i];L=len(c)
        q=0 if L<3 else int(t*15+i*7)%(2*L-2);q=q if q<L else 2*L-2-q;src=c[q];h=src.shape[0]
        fl=np.sin(t*1.1+i*1.7);ry,rz=s["ry"]+.05*fl,s["rz"]+.02*fl;cw,ch=100.,100.*h/CW;pts=[]
        for px,py in((-cw,-ch),(cw,-ch),(cw,ch),(-cw,ch)):
            X=px*np.cos(ry);dz=px*np.sin(ry)/520;X,Y=X*np.cos(rz)-py*np.sin(rz),X*np.sin(rz)+py*np.cos(rz)
            sc=1/(Z+dz);pts.append((540+(s["x"]+X)*sc,810+(s["y"]+Y+6*fl)*sc))
        pts=np.float32(pts)
        if pts[:,0].max()<0 or pts[:,0].min()>W or pts[:,1].max()<0 or pts[:,1].min()>H:continue
        x0,y0=np.maximum(np.floor(pts.min(0)).astype(int)-90,0);x1,y1=np.minimum(np.ceil(pts.max(0)).astype(int)+90,[W,H])
        if x1-x0<4 or y1-y0<4:continue
        sz=pts[:,0].max()-pts[:,0].min()
        if sz<230:src=cv2.GaussianBlur(src,(0,0),max(.3,190/sz*.8))
        P=cv2.getPerspectiveTransform(np.float32([[0,0],[CW,0],[CW,h],[0,h]]),pts-np.float32([x0,y0]));ds=(int(x1-x0),int(y1-y0))
        w_=cv2.warpPerspective(src,P,ds,flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32);m=cv2.warpPerspective(M[i],P,ds).astype(np.float32)/255
        sh=cv2.GaussianBlur(cv2.warpAffine(m,np.float32([[1,0,8],[0,1,12]]),(m.shape[1],m.shape[0])),(0,0),12)*.6*vis;R=im[y0:y1,x0:x1];R*=1-sh[...,None]
        br=np.clip(1.10-.22*Z,.5,1.0);mm=(m*vis)[...,None];R[:]=R*(1-mm)+(w_*br+3)*mm
    im*=vg
    # кара костюм фондон бөлүнсүн: артынан жумшак жарык
    gl=cv2.resize(cv2.GaussianBlur(cv2.resize(a[...,0],(270,480)),(0,0),9),(W,H))[...,None];im=im*(1-.35*gl)+gl*np.array([52,50,50],np.float32)
    pr=255*np.clip(f/255*.97,0,1)**1.18
    im=im*(1-a)+pr*a;im*=bot
    ap=ss((t-.35)/.7);fk=.92+.08*np.sin(t*5);R=im[1205:1665];g=(np.clip(g1*.6,0,1)+g2*.75)*ap*fk
    R+=g[...,None]*np.array([255,246,236],np.float32)*.75;R[:]=R*(1-(t_*ap)[...,None])+255*(t_*ap)[...,None]
    for b in SB:
        if b["s"]-.05<=t<b["e"]:
            tx=" ".join(w["w"] for w in b["w"]).upper();tw=FT.getlength(tx);X=540-tw/2;ms=Image.new("L",(W,110),0);ImageDraw.Draw(ms).text((X,84),tx,255,FT,anchor="ls");m=np.asarray(ms).astype(np.float32)/255
            pos=X
            for w in b["w"]:
                l=FT.getlength(w["w"].upper()+" ");pos+=l*min(1,max(0,(t-w["s"])/max(.12,w["e"]-w["s"])))
            o=min(1,(t-b["s"]+.05)/.12);col=np.full((110,W,3),255,np.float32);gold=np.linspace(0,1,110)[:,None,None]*(np.array([70,150,205])-np.array([184,240,255]))+np.array([184,240,255]);col[:,:int(pos)]=gold
            R=im[1462:1572];R*=1-.6*o*cv2.GaussianBlur(m,(0,0),7)[...,None];R[:]=R*(1-(m*o)[...,None])+col*(m*o)[...,None]
    im=np.clip(im,0,255)
    if t<1.0:
        G=im@np.float32([.114,.587,.299]);u=ss((t-.35)/.6);im=im*u+G[...,None]*(1-u);o=int(H/2*(.10+.90*(1-(1-min(1,t/.85))**3)));im[:H//2-o]=0;im[H//2+o:]=0
    cv2.imwrite(f"out4/{n_:04d}.jpg",im.astype(np.uint8),[1,96])
