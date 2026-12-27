import subprocess
R={"whoosh":("anoisesrc=d=0.6:c=pink:a=0.9","highpass=f=300,lowpass=f=5000,afade=t=in:d=0.35:curve=exp,afade=t=out:st=0.35:d=0.25"),
"pop":("aevalsrc='0.9*sin(2*PI*t*(500+900*exp(-40*t)))*exp(-28*t)':d=0.18:s=48000","anull"),
"thud":("aevalsrc='0.95*sin(2*PI*t*(70+90*exp(-25*t)))*exp(-9*t)':d=0.45:s=48000","lowpass=f=3000"),
"ding":("aevalsrc='0.5*sin(2*PI*1320*t)*exp(-9*t)+0.35*sin(2*PI*1980*t)*exp(-11*t)':d=0.7:s=48000","anull")}
E=[(0, 'thud', 0.28), (0.5, 'whoosh', 0.2), (3.8, 'whoosh', 0.2), (5.2, 'ding', 0.13), (6.7, 'whoosh', 0.16), (7.35, 'pop', 0.2), (11.7, 'pop', 0.2), (13.6, 'pop', 0.2), (18.5, 'whoosh', 0.16), (19.3, 'pop', 0.18), (21.5, 'pop', 0.18), (24, 'pop', 0.18), (26.1, 'pop', 0.18), (27.2, 'whoosh', 0.18), (29.6, 'pop', 0.22), (32.6, 'whoosh', 0.18), (33.15, 'thud', 0.3), (35.3, 'pop', 0.2), (39, 'whoosh', 0.18), (41, 'whoosh', 0.22), (41.6, 'ding', 0.18)]
c=["ffmpeg","-v","error","-y","-i","src.mp4"];f=["[0:a]highpass=f=80,afftdn=nr=12:nf=-62,volume=26dB,acompressor=threshold=-20dB:ratio=3:attack=8:release=150,loudnorm=I=-14:TP=-1.5,apad=whole_dur=43.733,aresample=48000,aformat=channel_layouts=stereo[a0]"]
for i,(t,n,v) in enumerate(E):
    s,a=R[n];f.append(f"{s},aresample=48000,{a},aformat=channel_layouts=stereo,volume={v},adelay={int(t*1000)}:all=1[s{i}]")
f.append("[a0]"+"".join(f"[s{i}]" for i in range(len(E)))+f"amix=inputs={len(E)+1}:normalize=0:duration=first,alimiter=limit=0.9:level=0[a]")
subprocess.run(c+["-filter_complex",";".join(f),"-map","[a]","-c:a","aac","-b:a","192k","a.m4a"],check=True)
