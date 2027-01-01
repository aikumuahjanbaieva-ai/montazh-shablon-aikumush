import numpy as np,onnxruntime as ort,subprocess,sys
a0,a1=int(sys.argv[1]),int(sys.argv[2]);W,H=720,1280
raw=subprocess.run(["ffmpeg","-loglevel","error","-i","in/main.mov","-r","30","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
F=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3);a1=min(a1,len(F));o=ort.SessionOptions();o.intra_op_num_threads=2
s=ort.InferenceSession("../ref2/rvm_resnet50_fp32.onnx",o,providers=["CPUExecutionProvider"]);r=[np.zeros((1,1,1,1),np.float32)]*4;d=np.array([.4],np.float32);A=[];G=[]
for i in list(range(max(0,a0-12),a0) if a0 else range(12,0,-1))+list(range(a0,a1)):
    fg,a,*r=s.run(None,dict(src=F[i].transpose(2,0,1)[None].astype(np.float32)/255,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=d));A.append((a[0,0]*255).astype(np.uint8));G.append((fg[0].transpose(1,2,0)[:,:,::-1]*255).clip(0,255).astype(np.uint8))
np.savez(f"src/m{a0}.npz",a=np.array(A[12:]),f=np.array(G[12:]));print(a0,a1,len(A)-12)
