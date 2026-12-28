import numpy as np,onnxruntime as ort,subprocess,time,cv2
W,H=720,1280
raw=subprocess.run(["ffmpeg","-loglevel","error","-ss","7.7","-t","6.1","-i","../../Чийки/video3.mov","-r","30","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
F=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3);np.save("src/f.npy",F);o=ort.SessionOptions();o.intra_op_num_threads=4
s=ort.InferenceSession("rvm_resnet50_fp32.onnx",o,providers=["CPUExecutionProvider"])
r=[np.zeros((1,1,1,1),np.float32)]*4;d=np.array([.4],np.float32);A=[];t=time.time()
for pas in(0,1):
  for i,f in enumerate(F if pas else F[:12][::-1]):
    fg,a,*r=s.run(None,dict(src=f.transpose(2,0,1)[None].astype(np.float32)/255,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=d))
    if pas:A.append((a[0,0]*255).astype(np.uint8))
np.save("src/a.npy",np.array(A));print(len(A),time.time()-t)
v=[np.hstack([(F[i]*(A[i][...,None]/255.)+np.array([40,90,60])*(1-A[i][...,None]/255.)).astype(np.uint8) for i in(0,40,80,120,160,182)])]
cv2.imwrite("m.jpg",cv2.resize(v[0][:,:,::-1],None,fx=.45,fy=.45))
