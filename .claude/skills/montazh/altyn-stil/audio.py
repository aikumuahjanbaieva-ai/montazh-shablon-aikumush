import subprocess
R={"whoosh":("anoisesrc=d=0.6:c=pink:a=0.9","highpass=f=300,lowpass=f=5000,afade=t=in:d=0.35:curve=exp,afade=t=out:st=0.35:d=0.25"),
"pop":("aevalsrc='0.9*sin(2*PI*t*(500+900*exp(-40*t)))*exp(-28*t)':d=0.18:s=48000","anull"),
"thud":("aevalsrc='0.95*sin(2*PI*t*(70+90*exp(-25*t)))*exp(-9*t)':d=0.45:s=48000","lowpass=f=3000"),
"ding":("aevalsrc='0.5*sin(2*PI*1320*t)*exp(-9*t)+0.35*sin(2*PI*1980*t)*exp(-11*t)':d=0.7:s=48000","anull")}
E=[(0,"thud",.3),(.4,"whoosh",.22),(2.6,"whoosh",.2),(4.45,"pop",.2),(11.0,"pop",.22),(17.6,"whoosh",.2),(19.0,"ding",.14),(24.65,"whoosh",.18),(28.3,"pop",.2),(28.7,"ding",.14),(35.0,"whoosh",.2),(39.4,"pop",.22),(46.8,"whoosh",.18),(59.35,"thud",.35),(59.7,"ding",.2),(64.8,"whoosh",.2),(70.1,"pop",.18),(75.4,"whoosh",.18),(78.75,"ding",.18),(80.6,"pop",.2),(83.55,"whoosh",.25),(84.3,"ding",.2)]
c=["ffmpeg","-v","error","-y","-i","src.mp4"];f=["[0:a]loudnorm=I=-14:TP=-1.5,aresample=48000,aformat=channel_layouts=stereo[a0]"]
for i,(t,n,v) in enumerate(E):
    s,a=R[n];f.append(f"{s},aresample=48000,{a},aformat=channel_layouts=stereo,volume={v},adelay={int(t*1000)}:all=1[s{i}]")
f.append("[a0]"+"".join(f"[s{i}]" for i in range(len(E)))+f"amix=inputs={len(E)+1}:normalize=0:duration=first,alimiter=limit=0.9:level=0[a]")
subprocess.run(c+["-filter_complex",";".join(f),"-map","[a]","-c:a","aac","-b:a","192k","work/a.m4a"],check=True)
