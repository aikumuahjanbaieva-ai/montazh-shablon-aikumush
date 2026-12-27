import subprocess
R={"whoosh":("anoisesrc=d=0.6:c=pink:a=0.9","highpass=f=300,lowpass=f=5000,afade=t=in:d=0.35:curve=exp,afade=t=out:st=0.35:d=0.25"),
"pop":("aevalsrc='0.9*sin(2*PI*t*(500+900*exp(-40*t)))*exp(-28*t)':d=0.18:s=48000","anull"),
"thud":("aevalsrc='0.95*sin(2*PI*t*(70+90*exp(-25*t)))*exp(-9*t)':d=0.45:s=48000","lowpass=f=3000"),
"ding":("aevalsrc='0.5*sin(2*PI*1320*t)*exp(-9*t)+0.35*sin(2*PI*1980*t)*exp(-11*t)':d=0.7:s=48000","anull")}
E=[(0, 'thud', 0.28), (0.45, 'whoosh', 0.2), (2.05, 'whoosh', 0.18), (5.7, 'pop', 0.18), (8, 'pop', 0.18), (9.7, 'pop', 0.18), (10.65, 'whoosh', 0.16), (13.05, 'whoosh', 0.18), (17.1, 'whoosh', 0.14), (19.45, 'pop', 0.18), (20.75, 'pop', 0.18), (21.8, 'pop', 0.18), (24.15, 'pop', 0.18), (25, 'whoosh', 0.18), (26.85, 'whoosh', 0.14), (30.4, 'whoosh', 0.14), (32.5, 'whoosh', 0.14), (37.4, 'whoosh', 0.14), (43.9, 'whoosh', 0.16), (44.9, 'pop', 0.2), (46.9, 'whoosh', 0.12), (51.3, 'pop', 0.2), (51.6, 'ding', 0.14), (56.7, 'whoosh', 0.22), (57.3, 'ding', 0.18)]
c=["ffmpeg","-v","error","-y","-i","src.mp4"];f=["[0:a]highpass=f=80,afftdn=nr=12:nf=-52,volume=15dB,acompressor=threshold=-20dB:ratio=3:attack=8:release=150,loudnorm=I=-14:TP=-1.5,apad=whole_dur=61.367,aresample=48000,aformat=channel_layouts=stereo[a0]"]
for i,(t,n,v) in enumerate(E):
    s,a=R[n];f.append(f"{s},aresample=48000,{a},aformat=channel_layouts=stereo,volume={v},adelay={int(t*1000)}:all=1[s{i}]")
f.append("[a0]"+"".join(f"[s{i}]" for i in range(len(E)))+f"amix=inputs={len(E)+1}:normalize=0:duration=first,alimiter=limit=0.9:level=0[a]")
subprocess.run(c+["-filter_complex",";".join(f),"-map","[a]","-c:a","aac","-b:a","192k","a.m4a"],check=True)
