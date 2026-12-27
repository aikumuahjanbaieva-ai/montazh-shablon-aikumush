import sys,subprocess,functools,math
sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__))); import render as LIB
from render import *
TOTAL=1237+75
LIB.card.__wrapped__.__defaults__=(26,((24,46,112),(8,17,52)),.94,(130,180,255,130))
BLUE=((190,226,255),(104,168,248)); MINT=((236,255,255),(170,240,250))
@functools.lru_cache(None)
def navy():
    im=Image.new("RGB",(W,H),(3,8,30));g=Image.new("L",(108,192));ImageDraw.Draw(g).ellipse((-14,-10,122,126),fill=225);g=g.filter(ImageFilter.GaussianBlur(26)).resize((W,H),Image.BICUBIC);im.paste((32,58,134),(0,0),g);return im.convert("RGBA")
def neonize(m,c=WHT,gl=(90,170,255)):
    P=60;o=Image.new("RGBA",(m.width+2*P,m.height+2*P),gl+(0,));a=Image.new("L",o.size);a.paste(m,(P,P))
    b=ImageChops.lighter(a.filter(ImageFilter.GaussianBlur(22)).point(lambda v:min(255,int(v*1.5))),a.filter(ImageFilter.GaussianBlur(8)).point(lambda v:int(v*.8)));o.putalpha(b)
    im=vgrad(a.width,a.height,c).convert("RGBA");im.putalpha(a);o.alpha_composite(im);return o
@functools.lru_cache(None)
def neon(w):
    P=30;a=uterus(w).getchannel("A").point(lambda v:255 if v>150 else 0);m=Image.new("L",(a.width+2*P,a.height+2*P));m.paste(a,(P,P))
    m=m.resize((m.width*2,m.height*2),Image.BICUBIC).filter(ImageFilter.GaussianBlur(5)).point(lambda v:255 if v>127 else 0)
    e=ImageChops.subtract(m.filter(ImageFilter.MaxFilter(13)),m.filter(ImageFilter.MinFilter(9))).filter(ImageFilter.GaussianBlur(1.5)).resize((m.width//2,m.height//2),Image.LANCZOS)
    return neonize(e)
@functools.lru_cache(None)
def quest(s):
    im,_=T("?","M",s,WHT,False); return neonize(im.getchannel("A"),MINT,(110,225,245))
R2=random.Random(9);DOT=[(R2.random()*W,R2.random()*H,R2.choice((7,8,10,14,18)),R2.random()*6,10+R2.random()*25) for _ in range(38)]
def space(fr,t,al):
    put(fr,navy(),W/2,H/2,al)
    for x,y,z,p,v in DOT: put(fr,shp("disc",z,((120,170,255),(80,130,230))),x+8*math.sin(t+p),(y-v*t)%H,al*(.35+.3*math.sin(t*2+p)))
@functools.lru_cache(None)
def uterus(w,c=GOLD,glow=False):
    S=4;n=w*S;h=int(n*.62);m=Image.new("L",(n,h));d=ImageDraw.Draw(m)
    # body: wide fundus tapering into the cervix
    pts=[]
    for i in range(41):
        t=i/40; y=.04+.90*t; half=.155*math.sqrt(1-(1-min(1,t/.22))**2)*(1-cl((t-.22)/.45)**1.2*.62)
        pts.append((.5+half,y))
    pts=pts+[(1-x,y) for x,y in reversed(pts)]
    d.polygon([(x*n,y*h) for x,y in pts],fill=255)
    for sgn in(-1,1):
        q=[]
        for i in range(41):
            t=i/40; q.append((n*(.5+sgn*(.12+.30*t)),h*(.22-.10*math.sin(t*math.pi)+.16*t*t)))
        for (x,y) in q: d.ellipse((x-n*.022,y-n*.022,x+n*.022,y+n*.022),fill=255)
        x,y=q[-1]
        for a in(-.5,0,.5): d.line([(x-sgn*n*.01,y),(x+sgn*n*.05*math.cos(a),y+n*.05*math.sin(a)+n*.02)],fill=255,width=int(n*.018))
        d.ellipse((n*(.5+sgn*.31)-n*.052,h*.42-n*.036,n*(.5+sgn*.31)+n*.052,h*.42+n*.036),fill=200)
    # cavity
    d.polygon([(n*.42,h*.2),(n*.58,h*.2),(n*.51,h*.62),(n*.49,h*.62)],fill=70)
    m=m.resize((w,h//S),Image.LANCZOS); im=vgrad(w,m.height,c).convert("RGBA"); im.putalpha(m)
    if not glow: return im
    P=40;o=Image.new("RGBA",(im.width+2*P,im.height+2*P),(255,214,140,0));a=Image.new("L",o.size);a.paste(m,(P,P));o.putalpha(a.filter(ImageFilter.GaussianBlur(16)).point(lambda v:int(v*.4)));o.alpha_composite(im,(P,P));return o
def ico_ut(fr,x,y,al,w=128): put(fr,uterus(w),x,y,al)
def hook2(fr,t,s,e):
    a=cl((e-t)/.3); space(fr,t,a)
    put(fr,neon(620),W/2,560,a*eo((t+.25)/.35),.7+.3*back((t+.2)/.5)); put(fr,quest(210),905,330,a*eo((t-.5)/.2),.4+.6*back((t-.5)/.4))
    tx(fr,t,-.2,"ВНЕМАТОЧНАЯ","M",104,W/2,960,al=a,sh=True); tx(fr,t,.45,"БЕРЕМЕННОСТЬ","M",96,W/2,1085,al=a,sh=True,pop=True)
    w=int(300*eo((t-.8)/.4))
    if w>14: put(fr,card(w,6,3,BLUE,1,(0,0,0,0)),W/2,1172,a)
    tx(fr,t,.9,"деген эмне?","B",62,W/2,1240,BLUE,al=a,sh=True)
def where(fr,t,s,e):
    y=400;a=base(fr,t,s,e,860,260,CX+10,y);on=t>5.2
    tx(fr,t,s+.05,"ТҮЙҮЛДҮК КАЙДА ЖАЙГАШАТ?","B",32,CX+10,y-84,al=a,track=2)
    for x,w1,ok in((225,"ИЧИНДЕ",0),(690,"СЫРТЫНДА",1)):
        c=(GOLD if ok else GREY) if on else WHT
        tx(fr,t,s+.15,"МАТКАНЫН","B",26,x+44,y-4,c if on else WHT,al=a,track=2); tx(fr,t,s+.2,w1,"O",70,x+44,y+60,c,al=a)
        put(fr,shp("ring",70,GOLD if ok and on else GREY),x-(170 if ok else 120),y+30,a*eo((t-s-.1)/.3))
        if on and ok: put(fr,shp("disc",70),x-(170 if ok else 120),y+30,a,back((t-5.2)/.3)); put(fr,shp("check",42,INK),x-(170 if ok else 120),y+30,a*cl((t-5.3)/.1))
        if on and not ok:
            put(fr,crossi(34),x-(170 if ok else 120),y+30,a)
    if on: sparks(fr,t,5.3,[(890,280,46),(60,520,34)],a)
@functools.lru_cache(None)
def crossi(s):
    m=Image.new("L",(s*4,s*4));d=ImageDraw.Draw(m);d.line((8,8,s*4-8,s*4-8),fill=255,width=20);d.line((s*4-8,8,8,s*4-8),fill=255,width=20);m=m.resize((s,s),Image.LANCZOS);im=vgrad(s,s,((200,222,250),(150,185,235))).convert("RGBA");im.putalpha(m);return im
def tubes(fr,t,s,e):
    y=1060;a=base(fr,t,s,e,820,350,CX,y)
    put(fr,uterus(480,GOLD,True),CX,y+26,a*eo((t-s-.1)/.3),.7+.3*back((t-s-.1)/.4))
    tx(fr,t,s+.1,"ТҮЙҮЛДҮК ТРУБАДА ЖАЙГАШСА","B",30,CX,y-138,al=a,track=2)
    # patient's right is on the viewer's left
    for x,w1,t0,sg in((145,"ОҢ",27.76,-1),(790,"СОЛ",28.16,1)):
        tx(fr,t,t0,w1,"O",76,x,y+110,GOLD,al=a)
    if t>29.6:
        g=.5+.5*math.sin((t-29.6)*7)
        for sg in(-1,1):
            X=CX+sg*480*.30;Y=y+26-149+298*.155
            put(fr,bokeh2(40),X,Y,a*(.4+.6*g)); put(fr,shp("disc",30,((236,255,255),(130,225,250))),X,Y,a,back((t-29.6)/.35))
    sparks(fr,t,s+.5,[(870,900,44),(70,1230,34)],a)
@functools.lru_cache(None)
def bokeh2(r):
    m=Image.new("L",(r*3,r*3));ImageDraw.Draw(m).ellipse((r*.7,r*.7,r*2.3,r*2.3),fill=210);im=Image.new("RGBA",m.size,(90,200,255,0));im.putalpha(m.filter(ImageFilter.GaussianBlur(r*.35)));return im
def danger(fr,t,s,e):
    checks("БУЛ БЕЛГИЛЕР",[("КАТУУ КЕСКИН ООРУ",33.2),("КАН КЕТҮҮ",35.3)],1060)(fr,t,s,e)
    a=cl((e-t)/.25); w=T("КООПТУУ!","M",40,WHT,False)[1]+56; c=card(w,78,16,((84,164,255),(28,92,226)),1).copy(); im=T("КООПТУУ!","M",40,WHT,False)[0]; c.alpha_composite(im,((w-im.width)//2,(78-im.height)//2))
    if t>s+.5: put(fr,c,700,910,a*eo((t-s-.5)/.15),1.5-.5*eo((t-s-.5)/.25),5)
def cta(fr,t,s,e):
    y=1080;a=base(fr,t,s,e,820,260,CX,y);k=eo((t-s-.1)/.3)*a
    put(fr,shp("disc",176,((40,70,150),(18,34,92))),175,y,k);put(fr,shp("ring",176),175,y,k);ico_ut(fr,175,y+4,k)
    tx(fr,t,s+.1,"ГИНЕКОЛОГДУН","B",32,300,y-68,al=a,an="l",track=2);tx(fr,t,s+.4,"КОНСУЛЬТАЦИЯСЫ","O",80,300,y+26,GOLD,al=a,an="l")
    sparks(fr,t,s+.6,[(860,960,46),(70,1200,34)],a)
LOGO=Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"asmed-logo.png")).convert("RGBA")
@functools.lru_cache(None)
def logo():
    P=60;o=Image.new("RGBA",(370,370),(90,170,255,0));a=Image.new("L",o.size);a.paste(LOGO.getchannel("A"),(P,P));o.putalpha(a.filter(ImageFilter.GaussianBlur(20)).point(lambda v:int(v*.75)));o.alpha_composite(LOGO,(P,P));return o
def end2(fr,t,s,e):
    space(fr,t,cl((t-s)/.3)); b=s+.1
    put(fr,logo(),W/2,440,eo((t-b)/.3),.5+.5*back((t-b)/.45))
    tx(fr,t,b+.05,"АСМЕД КЛИНИКАСЫ","B",46,W/2,635,sh=True,track=3)
    tx(fr,t,b+.1,"Кош бойлуулукту пландап жатасызбы?","B",44,W/2,775,BLUE,sh=True);tx(fr,t,b+.18,"ГИНЕКОЛОГГО","M",112,W/2,890,sh=True);tx(fr,t,b+.28,"ЖАЗЫЛЫҢЫЗ!","M",110,W/2,1020,GOLD,sh=True,pop=True)
    k=eo((t-b-.35)/.25);y=1215;put(fr,card(860,150,36),W/2,y,k);put(fr,shp("disc",98),W/2-355,y,k);put(fr,shp("phone",56,INK),W/2-355,y,k)
    tx(fr,t,b+.4,"+7 925 387 90 84","M",68,W/2+52,y,al=1);tx(fr,t,b+.5,"WhatsApp аркылуу жазылыңыз","B",40,W/2,1345,BLUE)
    sparks(fr,t,b+.4,[(110,1130,44),(965,1300,52)])
ITEMS=[(hook2,-1,1.95),(where,3.9,6.45),
 (checks("КАЙСЫ ЖЕРДЕ БОЛОТ?",[("ЖАТЫН ТҮТҮКЧӨСҮНДӨ",7.35),("ЖАТЫН МОЮНЧАДА",11.7),("ИЧ КӨҢДӨЙҮНДӨ",13.6)],320),6.8,15.25),
 (checks("БЕЛГИЛЕРИ",[("ТОКСИКОЗ",19.3),("ЭТЕК КИР КЕЧИГЕТ",21.5),("ХГЧ ОҢ ЧЫГАТ",24.0),("УЗИДЕН КӨРҮНБӨЙТ",26.1)],1090),18.6,27.0),
 (tubes,27.25,32.3),(danger,32.65,36.55),(cta,39.1,41.3),(end2,41.1,99)]
SUB="""1.40 Бул 2.06 түйүлдүктүн | 2.68 матканын 3.20 ичинде 3.48 эмес, @3.76 | 3.82 матканын 5.22 сыртына | 5.70 жайгашканы. @6.6
6.98 Жатын 7.32 түтүкчөсүнө 7.94 же | 8.40 трубасына. @9.2 | 9.82 Шеечная 10.34 беременность — | 11.32 жатын 11.68 моюнчасына. @12.5 | 13.28 Брюшная 13.66 полость 14.26 деп 14.4 коёт, | 14.84 бул 15.56 ич 15.72 көңдөйүндө | 16.36 беременность. @17.0
17.10 Внематочная 17.68 беременность | 18.76 кадимкидей 19.30 токсикоз 19.86 болуп, @20.3 | 20.56 задержка, | 21.30 этек 21.55 кирдин 22.04 кечигүүсү, @22.9 | 23.02 ХГЧ 23.48 анализиңиз | 24.00 положительный 24.68 чыгып, @25.35 | 25.46 жана 25.78 УЗИден 26.16 көрүнбөсө… @26.95
27.02 Эгер 27.22 сизде | 27.76 оң 27.96 же 28.16 сол 28.40 трубаңызда @29.5 | 29.64 түйүлдүк 30.00 кайсыл | 30.32 трубада 30.70 жайгашып 31.06 калса, | 31.48 ошол 31.74 учурда @32.4 | 32.80 катуу 33.20 резкий 34.10 боль 34.34 болот @34.9 | 34.98 же 35.26 каны 35.54 келип | 35.78 кетиши 36.12 мүмкүн. @36.6
36.64 Эгерде 36.98 сиз | 37.16 кош 37.32 бойлуулукту | 37.84 пландап 38.16 жаткан 38.46 болсоңуз, @39.1 | 39.18 гинекологдун | 39.88 консультациясына | 40.56 жазылыңыз. @41.15"""
BL=[]
for line in SUB.replace("\n"," | ").split("|"):
    q=line.split();ws=[];e=None;i=0
    while i<len(q):
        if q[i][0]=="@": e=float(q[i][1:]);i+=1
        elif q[i]=="—": ws[-1]=(ws[-1][0],ws[-1][1]+" —");i+=1
        else: ws.append((float(q[i]),q[i+1].upper()));i+=2
    BL.append([ws,e])
for i,b in enumerate(BL):
    nx=BL[i+1][0][0][0] if i+1<len(BL) else 1e9; b[1]=min(b[1] or nx,nx-.06)
BL[0][0][0]=(1.98,"БУЛ")
LIB.BL[:]=BL
@functools.lru_cache(None)
def grad():
    a=Image.new("L",(1,H))
    for y in range(H): a.putpixel((0,y),int(185*(cl((y-1250)/210)**1.3)*(1-.55*cl((y-1560)/300))))
    im=Image.new("RGBA",(W,H),(6,14,48,0)); im.putalpha(a.resize((W,H))); return im
def frame(t):
    fr=grad().copy() if t<41.5 else Image.new("RGBA",(W,H))
    if 1.8<t<41.1:
        for x,y,z,p,v in DUST: put(fr,shp("spark" if z>9 else "disc",z*2 if z>9 else z-1,((255,240,200),(240,205,130))),x+6*math.sin(t+p),(y-v*t)%H,.6*max(0,math.sin(t*1.6+p)))
    for f,s,e in ITEMS:
        if s<=t<e: f(fr,t,s,e)
    LIB.subs(fr,t); return fr
if sys.argv[1]=="still":
    for a in sys.argv[2:]:
        t=float(a);bg=subprocess.run(["ffmpeg","-v","error","-ss",str(min(t,41.1)),"-i","src.mp4","-frames:v","1","-vf",f"scale={W}:{H}:flags=lanczos","-f","rawvideo","-pix_fmt","rgba","-"],capture_output=True).stdout
        im=Image.frombytes("RGBA",(W,H),bg);im.alpha_composite(frame(t));im.convert("RGB").save(f"s_{a}.jpg",quality=90)
else:
    a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-ss",f"{max(0,a/FPS-.005):.4f}","-i","src.mp4","-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r","30","-i","-","-filter_complex",f"[0:v]setpts=N/30/TB,tpad=stop_mode=clone:stop_duration=6,scale={W}:{H}:flags=lanczos,unsharp=5:5:0.4[b];[b][1:v]overlay=format=auto:shortest=1,format=yuv420p[v]","-map","[v]","-frames:v",str(b-a),"-r","30","-c:v","libx264","-threads","1","-crf","20","-preset","veryfast","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",out],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close();sys.exit(p.wait())
