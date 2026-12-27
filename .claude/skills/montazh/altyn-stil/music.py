import numpy as np, sys, subprocess
SR=48000; DUR=float(sys.argv[1]); END=float(sys.argv[2]); out=sys.argv[3]   # END: when speech stops
N=int(DUR*SR); L=np.zeros(N+SR*4); R=np.zeros(N+SR*4); rng=np.random.default_rng(3)
hz=lambda m:440*2**((m-69)/12)
bars=round(DUR/2.858); bar=DUR/bars; beat=bar/4
def add(sig,t,g,pan=0):
    i=int(t*SR); 
    if i>=len(L): return
    s=sig[:len(L)-i]; L[i:i+len(s)]+=s*g*np.cos((pan+1)*np.pi/4); R[i:i+len(s)]+=s*g*np.sin((pan+1)*np.pi/4)
def key(m,d=2.2):   # soft felt-piano tone
    t=np.arange(int(d*SR))/SR; f=hz(m); s=sum(a*np.sin(2*np.pi*f*k*(1+.0004*k*k)*t)*np.exp(-t*(1.6+.9*k)) for k,a in((1,1),(2,.38),(3,.14),(4,.06)))
    return s*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.1)
def pad(m,d):
    t=np.arange(int(d*SR))/SR; f=hz(m); s=sum(np.sin(2*np.pi*f*x*t+p)+.25*np.sin(4*np.pi*f*x*t+p) for x,p in((.997,0),(1,1.3),(1.003,2.1)))/3
    return s*np.minimum(1,t/.9)*np.minimum(1,(d-t)/.9)
def bass(m,d):
    t=np.arange(int(d*SR))/SR; return np.sin(2*np.pi*hz(m)*t)*np.minimum(1,t/.02)*np.exp(-t*1.1)*np.minimum(1,(d-t)/.05)
def kick():
    t=np.arange(int(.3*SR))/SR; return np.sin(2*np.pi*(48*t+3.2*(1-np.exp(-28*t))))*np.exp(-13*t)
def shaker():
    t=np.arange(int(.07*SR))/SR; x=rng.standard_normal(len(t)); return np.diff(x,prepend=0)*np.exp(-60*t)*np.minimum(1,t/.008)
CH=[(48,[60,64,67,71]),(45,[60,64,67,69]),(41,[60,65,69,72]),(43,[59,62,67,74])]
for b in range(bars):
    root,ch=CH[b%4]; t0=b*bar
    if b==bars-1: root,ch=CH[0]
    for i,m in enumerate(ch): add(pad(m,bar+.9),max(0,t0-.45),.10,(-.6,.6,-.25,.25)[i])
    if b>=1:
        pat=[0,2,1,3,2,1,3,2] if b<bars-1 else [0]
        for i,p in enumerate(pat): add(key(ch[p]+12),t0+i*beat/2+rng.normal(0,.004),.17*(1 if i%4==0 else .7)*rng.uniform(.9,1.1),(-.35,.35)[i%2])
    if b==bars-1:
        for m in ch: add(key(m,2.8),t0,.2)
    if b>=2 and b<bars-1: add(bass(root-12+12*(root<41),beat*2),t0,.30); add(bass(root-12+12*(root<41),beat*1.4),t0+beat*2.5,.2)
    if 4<=b<bars-1:
        for q in(0,2): add(kick(),t0+q*beat,.30)
        for q in range(8): add(shaker(),t0+q*beat/2,.018*(1.4 if q%2 else .8),.3)
def fft_conv(x,h): n=1<<int(np.ceil(np.log2(len(x)+len(h)))); return np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(h,n),n)[:len(x)]
t=np.arange(int(1.8*SR))/SR
def ir():
    h=rng.standard_normal(len(t))*np.exp(-3.4*t); return np.convolve(h,np.ones(12)/12,"same")/60
L2=L+.5*fft_conv(L,ir()); R2=R+.5*fft_conv(R,ir()); x=np.stack([L2,R2],1)[:N]
tt=np.arange(N)/SR; x*=(np.minimum(1,tt/.6)*np.clip((DUR-tt)/1.3,0,1))[:,None]; x/=np.abs(x).max()/.7
x*=(1+1.0*np.clip((tt-END)/.6,0,1))[:,None]*.5
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-c:a","pcm_s16le",out],input=x.astype("<f4").tobytes(),check=True)
