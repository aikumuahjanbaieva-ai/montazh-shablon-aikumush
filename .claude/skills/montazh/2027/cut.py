import numpy as np,onnxruntime as ort,cv2
f=cv2.imread("in/58dd0415-image.jpg");print(f.shape)
o=ort.SessionOptions();o.intra_op_num_threads=2
s=ort.InferenceSession("../ref2/rvm_resnet50_fp32.onnx",o,providers=["CPUExecutionProvider"]);r=[np.zeros((1,1,1,1),np.float32)]*4
g=cv2.resize(f,(1088,1920))
for i in range(5):
    fg,a,*r=s.run(None,dict(src=g[:,:,::-1].transpose(2,0,1)[None].astype(np.float32)/255,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=np.array([.3],np.float32)))
a=a[0,0];fg=(fg[0].transpose(1,2,0)[:,:,::-1]*255)
np.savez("src/s.npz",f=g,a=(a*255).astype(np.uint8),fg=np.clip(fg,0,255).astype(np.uint8))
A=a[...,None];cv2.imwrite("cut.jpg",cv2.resize(np.hstack([g,(fg*A+np.array([60,70,90])*(1-A)).clip(0,255).astype(np.uint8)]),None,fx=.5,fy=.5))
