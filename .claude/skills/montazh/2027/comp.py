import cv2,numpy as np,sys,glob,re
k,NP=int(sys.argv[1]),int(sys.argv[2]);ONLY=[int(x) for x in sys.argv[3:]]
F=np.load("src/f.npy",mmap_mode="r");A=np.load("src/a.npy",mmap_mode="r");N=len(F);W,H=1080,1920
C={}
for p in glob.glob("c/*.raw"):
    i,h=map(int,re.findall(r"/(\d+)_(\d+)",p)[0]);C[i]=np.fromfile(p,np.uint8).reshape(-1,h,360,3)
def rmask(w,h,r=26):
    m=np.zeros((h,w),np.uint8);cv2.rectangle(m,(r,1),(w-r,h-2),255,-1);cv2.rectangle(m,(1,r),(w-2,h-r),255,-1)
    for x,y in((r,r),(w-r-1,r),(r,h-r-1),(w-r-1,h-r-1)):cv2.circle(m,(x,y),r-1,255,-1,cv2.LINE_AA)
    return m
M={i:rmask(360,c.shape[1]) for i,c in C.items()}
rng=np.random.default_rng(5);n=len(C)
# багыт: сол/оң кезектешип, бийиктиги ар башка — бет жана жазуу ачык калсын
S=[]
for i in range(n):
    sd=-1 if i%2 else 1;row=(i//2)%4
    S.append(dict(x=sd*(215+[60,0,95,30][(i//2*3+i%2)%4]),y=[-330,40,-150,250][(row+i%2*2)%4]+rng.uniform(-30,30),z0=.72+i*.185,ry=-sd*rng.uniform(.10,.30),rz=rng.uniform(-.07,.07)))
ss=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x)))
t_=cv2.imread("txt.png",0).astype(np.float32)/255;g1=cv2.GaussianBlur(t_,(0,0),9);g2=cv2.GaussianBlur(t_,(0,0),34)
CXs,CYs=375,560   # булактагы борбор
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);vg=1-.45*np.clip(((xx-540)/760)**2+((yy-850)/1250)**2,0,1);vg=vg[...,None]
bot=(1-.72*np.clip((yy-1300)/560,0,1))[...,None]
for n_ in range(k,N,NP):
    if ONLY and n_ not in ONLY:continue
    t=n_/30;z=1.0+.10*t/6.1;K=1.5*z;Ma=np.float32([[K,0,540-CXs*K],[0,K,905-CYs*K]])
    f=cv2.warpAffine(F[n_][:,:,::-1],Ma,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)
    a=cv2.warpAffine(A[n_],Ma,(W,H),flags=cv2.INTER_LINEAR).astype(np.float32)/255;a=np.clip((a-.06)/.9,0,1)[...,None]
    bl=cv2.GaussianBlur(f,(0,0),5);gr=bl.mean(2,keepdims=True);im=(bl*.65+gr*.35)*np.array([.30,.31,.35],np.float32)
    adv=t*.42+.22*ss(t/1.2)            # камера алдыга жылат
    for i in np.argsort([-s["z0"] for s in S]):
        s=S[i];Z=s["z0"]-adv
        if Z<.22 or Z>3.4:continue
        vis=np.clip((3.4-Z)/.7,0,1)
        c=C[i];q=int(t*15)%(2*len(c)-2);q=q if q<len(c) else 2*len(c)-2-q;im_=c[q];h=im_.shape[0]
        fl=np.sin(t*1.1+i*1.7);ry,rz=s["ry"]+.05*fl,s["rz"]+.02*fl;cw,ch=95.,95.*h/360*1.0
        pts=[]
        for px,py in((-cw,-ch),(cw,-ch),(cw,ch),(-cw,ch)):
            X=px*np.cos(ry);dz=px*np.sin(ry)/520;Y=py;X,Y=X*np.cos(rz)-Y*np.sin(rz),X*np.sin(rz)+Y*np.cos(rz)
            sc=1.0/(Z+dz);pts.append((540+(s["x"]*1.0+X)*sc,800+(s["y"]*.95+Y+6*fl)*sc))
        pts=np.float32(pts)
        if pts[:,0].max()<0 or pts[:,0].min()>W or pts[:,1].max()<0 or pts[:,1].min()>H:continue
        x0,y0=np.maximum(np.floor(pts.min(0)).astype(int)-40,0);x1,y1=np.minimum(np.ceil(pts.max(0)).astype(int)+50,[W,H])
        if x1-x0<4 or y1-y0<4:continue
        sz=pts[:,0].max()-pts[:,0].min();src=im_;ms=M[i]
        if sz<200:src=cv2.GaussianBlur(src,(0,0),max(.3,180/sz*.8))
        P=cv2.getPerspectiveTransform(np.float32([[0,0],[360,0],[360,h],[0,h]]),pts-np.float32([x0,y0]))
        ds=(int(x1-x0),int(y1-y0));w_=cv2.warpPerspective(src,P,ds,flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        m=cv2.warpPerspective(ms,P,ds,flags=cv2.INTER_LINEAR).astype(np.float32)/255
        sh=cv2.GaussianBlur(np.roll(m,(12,8),(0,1)),(0,0),14)*.55*vis
        R=im[y0:y1,x0:x1];R*=1-sh[...,None]
        br=np.clip(1.12-.24*Z,.45,1.0);mm=(m*vis)[...,None];R[:]=R*(1-mm)+(w_*br+4)*mm
    im*=vg
    # адамдын артындагы жумшак көлөкө
    sh=cv2.GaussianBlur(cv2.resize(a[...,0],(270,480)),(0,0),7);im*=1-.45*cv2.resize(sh,(W,H))[...,None]
    pr=(f*.85+f.mean(2,keepdims=True)*.15)*np.array([.95,.94,.94],np.float32);pr=255*np.clip(pr/255,0,1)**1.12
    im=im*(1-a)+pr*a;im*=bot
    # жазуу
    ap=ss((t-.35)/.7);fk=.92+.08*np.sin(t*5);y=1235;R=im[y:y+460]
    gl=(np.clip(g1*.55,0,1)+g2*.7)*ap*fk;R+=gl[...,None]*np.array([255,246,236],np.float32)*.75
    R[:]=R*(1-(t_*ap)[...,None])+np.array([255,255,255],np.float32)*(t_*ap)[...,None]
    im=np.clip(im,0,255)
    if t<1.0: # башы: ак-кара тилке ачылат
        g=im@np.float32([.114,.587,.299]);u=ss((t-.35)/.6);im=im*u+g[...,None]*(1-u)
        o=int(H/2*(.10+.90*(1-(1-min(1,t/.85))**3)));im[:H//2-o]=0;im[H//2+o:]=0
    if t>5.75:im*=1-ss((t-5.75)/.33)*.0
    cv2.imwrite(f"out/{n_:04d}.jpg",im.astype(np.uint8),[1,96])
