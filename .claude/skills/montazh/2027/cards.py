import subprocess,glob,json,cv2
from concurrent.futures import ThreadPoolExecutor
L=[("p3",0,0,.2,1,1.25),("m0",19.6,.1,.12,.85,1.45),("p1",0,0,.385,1,.95),("n07",.9,0,.15,1,1.3),("n14",4.6,0,.12,1,1.4),("n12",2.6,0,.1,1,1.02),("n13",7,.28,.3,.62,1.25),("n10",7,0,.17,1,.95),("n11",16.6,0,.14,1,1.3),("n04",4,0,.25,1,1.1),
("n01",7.6,0,.15,1,.9),("n08",54,0,.08,1,1.3),("n02",2.9,0,.1,1,1.35),("n00",8,0,.12,1,1.05),("m0",10.9,0,.05,1,1.4),("n06",0,0,.1,1,1.35),("n09",1.6,0,.25,1,1.2),("m2",.9,0,.02,1,1.4),("n03",3.2,.1,.2,.85,1.2),("n12",15.7,0,.2,1,.88),
("n14",7.8,.28,.06,.72,1.4),("n05",.1,0,.08,1,1.3),("m1",15.6,0,.05,1,1.2),("n01",29.6,0,.15,1,.9),("m0",2.6,0,.05,1,1.4),("n08",28.8,0,.2,1,1.2),("n09",8.8,0,.03,1,1.3),("n11",1,0,.1,1,1.25),("n12",42,0,.15,1,.95),("n04",7.6,0,.2,1,1.2),
("n10",11.6,0,.17,1,.95),("n07",1.9,0,.15,1,1.3),("m2",12,.1,.15,.8,1.3),("m0",22.6,0,.1,1,1.4)]
W=420
def go(a):
    i,(k,t,x,y,w,r)=a;p=glob.glob(f"in/{k}.*")[0];H=int(W*r)//2*2
    if k[0]=="p":
        m=cv2.imread(p);h,ww=m.shape[:2];cw=int(ww*w);m=m[int(y*h):int(y*h+cw*r),int(x*ww):int(x*ww)+cw];cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).tofile(f"c/{i}_{H}.raw");return
    subprocess.run(["ffmpeg","-loglevel","error","-y","-ss",str(t),"-t","2","-i",p,"-vf",f"fps=15,crop=iw*{w}:iw*{w}*{r}:iw*{x}:ih*{y},scale={W}:{H}","-frames:v","30","-f","rawvideo","-pix_fmt","bgr24",f"c/{i}_{H}.raw"])
list(ThreadPoolExecutor(4).map(go,enumerate(L)))
T=[];import numpy as np,re
for p in sorted(glob.glob("c/*.raw"),key=lambda p:int(re.findall(r"/(\d+)_",p)[0])):
    H=int(p.split("_")[1][:-4]);a=np.fromfile(p,np.uint8).reshape(-1,H,W,3);b=np.zeros((300,205,3),np.uint8);q=cv2.resize(a[0],(200,int(200*H/W)));b[:q.shape[0],:200]=q;T.append(b)
while len(T)%12:T.append(np.zeros_like(T[0]))
cv2.imwrite("cards.jpg",np.vstack([np.hstack(T[i:i+12]) for i in range(0,len(T),12)]))
