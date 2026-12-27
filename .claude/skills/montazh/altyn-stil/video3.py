import sys,subprocess,functools,math
sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__))); import render as LIB
from render import *
TOTAL=1841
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
LOGO=Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"asmed-logo.png")).convert("RGBA")
@functools.lru_cache(None)
def logo():
    P=60;o=Image.new("RGBA",(370,370),(90,170,255,0));a=Image.new("L",o.size);a.paste(LOGO.getchannel("A"),(P,P));o.putalpha(a.filter(ImageFilter.GaussianBlur(20)).point(lambda v:int(v*.75)));o.alpha_composite(LOGO,(P,P));return o

def spline(P,n=14):
    out=[];Q=[P[0]]+P+[P[-1]]
    for i in range(1,len(Q)-2):
        for k in range(n):
            t=k/n;out.append(tuple(.5*(2*Q[i][j]+(Q[i+1][j]-Q[i-1][j])*t+(2*Q[i-1][j]-5*Q[i][j]+4*Q[i+1][j]-Q[i+2][j])*t*t+(3*Q[i][j]-Q[i-1][j]-3*Q[i+1][j]+Q[i+2][j])*t**3) for j in(0,1)))
    return out+[P[-1]]
def strokes(w,h,lines,k):
    S=3;m=Image.new("L",(w*S,h*S));d=ImageDraw.Draw(m);r=k*S/2
    for l in lines:
        q=[(x*w*S,y*h*S) for x,y in l]
        for a,b in zip(q,q[1:]):
            n=max(1,int(math.hypot(b[0]-a[0],b[1]-a[1])/3))
            for i in range(n+1): x=a[0]+(b[0]-a[0])*i/n;y=a[1]+(b[1]-a[1])*i/n;d.ellipse((x-r,y-r,x+r,y+r),fill=255)
    return m.resize((w,h),Image.LANCZOS)
FOOT=[(.36,.03),(.34,.25),(.33,.45),(.27,.60),(.20,.70),(.16,.82),(.22,.93),(.45,.94),(.70,.95),(.88,.94),(.94,.87),(.88,.79),(.74,.73),(.66,.64),(.64,.52),(.63,.35),(.65,.15),(.66,.03)]
def leglines(sw=True):
    L=[spline(FOOT)]
    L+= [spline([(.36,.60),(.46,.63),(.57,.60)])]
    for x in(.80,.86): L.append([(x,.80),(x+.004,.85)])
    if sw:
        L+=[spline([(.80,.42),(.84,.52),(.92,.60)]),spline([(.89,.34),(.93,.46),(1-.01,.53)]),spline([(.20,.44),(.17,.53),(.08,.62)]),spline([(.11,.38),(.08,.48),(.02,.54)])]
    return L
@functools.lru_cache(None)
def nleg(h): return neonize(strokes(int(h*.92),h,leglines(),int(h*.021)))
@functools.lru_cache(None)
def gleg(h,c=GOLD):
    m=strokes(int(h*.92),h,leglines(False),max(3,int(h*.05)));im=vgrad(m.width,h,c).convert("RGBA");im.putalpha(m);return im
def hook3(fr,t,s,e):
    a=cl((e-t)/.3); space(fr,t,a)
    put(fr,nleg(600),W/2-20,520,a*eo((t+.25)/.35),.7+.3*back((t+.2)/.5)); put(fr,quest(210),905,300,a*eo((t-.35)/.2),.4+.6*back((t-.35)/.4))
    tx(fr,t,-.2,"БУТ ЭМНЕДЕН","M",116,W/2,965,al=a,sh=True); tx(fr,t,.45,"ШИШИЙТ?","M",142,W/2,1105,al=a,sh=True,pop=True)
    w=int(300*eo((t-.7)/.4))
    if w>14: put(fr,card(w,6,3,BLUE,1,(0,0,0,0)),W/2,1207,a)
    tx(fr,t,.8,"3 негизги себеби","B",60,W/2,1275,BLUE,al=a,sh=True)
def cause(n,big,small=None,y=1080,size=None):
    def f(fr,t,s,e):
        a=base(fr,t,s,e,820,260,CX,y);k=eo((t-s-.1)/.3)*a
        put(fr,shp("disc",176,((40,70,150),(18,34,92))),175,y,k);put(fr,shp("ring",176),175,y,k);put(fr,T(str(n),"M",112,GOLD,False)[0],175,y,k,.4+.6*back((t-s-.1)/.45))
        tx(fr,t,s+.12,f"{n}-СЕБЕП","B",32,300,y-(84 if small else 68),al=a,an="l",track=3)
        z=size or min(100,int(520/ (T(big,"O",100,GOLD,False)[1]/100)));tx(fr,t,s+.28,big,"O",z,300,y+(4 if small else 26),GOLD,al=a,an="l")
        if small: tx(fr,t,small[1],small[0],"B",31,300,y+84,BLUE,al=a,an="l")
        sparks(fr,t,s+.5,[(870,y-116,46),(64,y+112,34)],a)
    return f
def vein(fr,t,s,e):
    y=1080;a=base(fr,t,s,e,820,330,CX,y);tx(fr,t,s+.1,"ВЕНАДА КАНДЫН ТРОМБУ","B",32,CX,y-118,al=a,track=2)
    yy=y+12;hh=126;x0,x1=90,850;tc=29.36
    put(fr,card(x1-x0,hh,hh//2,((44,84,176),(20,44,112)),1,(150,200,255,190)),CX,yy,a)
    R3=random.Random(5);cx=560
    for i in range(34):
        p=R3.random();oy=(R3.random()-.5)*76;v=230+R3.random()*60;r=R3.choice((16,20,24))
        def X(q): return x0+30+((p*(x1-x0-60)+v*(q-s))%(x1-x0-60))
        if t<tc: x=X(t);al=1
        else:
            xb=X(tc);x=xb+v*(t-tc);al=1
            if xb<cx: x=min(x,cx-52-(i%6)*26-R3.random()*10)
            elif x>x1-40: al=0
        ed=min(1,(x-x0-14)/30,(x1-14-x)/30)
        put(fr,shp("disc",r,((214,236,255),(120,180,250))),x,yy+oy,a*al*max(0,ed)*.95)
    if t>tc-.05:
        k=back((t-tc+.05)/.4)
        for dx,dy,r in((0,0,96),(-24,-26,66),(26,24,70),(20,-30,58),(-22,30,62)): put(fr,shp("disc",r,((255,232,170),(204,152,62))),cx+dx,yy+dy*.8,a,k)
        tx(fr,t,tc+.15,"ТРОМБ","O",60,cx,y+122,GOLD,al=a)
        tx(fr,t,30.0,"КАН ТОКТОЙТ","O",60,270,y+122,WHT,al=a)
    sparks(fr,t,s+.5,[(872,y-150,46),(64,y+150,34)],a)
@functools.lru_cache(None)
def cross(s):
    m=Image.new("L",(s*4,s*4));d=ImageDraw.Draw(m);n=s*4
    d.rounded_rectangle((n*.34,n*.06,n*.66,n*.94),n*.08,fill=255);d.rounded_rectangle((n*.06,n*.34,n*.94,n*.66),n*.08,fill=255);m=m.resize((s,s),Image.LANCZOS);im=vgrad(s,s,GOLD).convert("RGBA");im.putalpha(m);return im
def doc(fr,t,s,e):
    y=1080;a=base(fr,t,s,e,820,260,CX,y);k=eo((t-s-.1)/.3)*a
    put(fr,shp("disc",176,((40,70,150),(18,34,92))),175,y,k);put(fr,shp("ring",176),175,y,k);put(fr,cross(92),175,y,k,.5+.5*back((t-s-.1)/.4))
    tx(fr,t,45.2,"ДАРЫГЕРГЕ","O",96,300,y-44,al=a,an="l");tx(fr,t,46.1,"КАЙРЫЛЫҢЫЗ!","O",96,300,y+64,GOLD,al=a,an="l")
    w=T("СӨЗСҮЗ","M",40,WHT,False)[1]+56;c=card(w,78,16,((84,164,255),(28,92,226)),1).copy();im=T("СӨЗСҮЗ","M",40,WHT,False)[0];c.alpha_composite(im,((w-im.width)//2,(78-im.height)//2))
    if t>44.9: put(fr,c,730,y-136,a*eo((t-44.9)/.15),1.5-.5*eo((t-44.9)/.25),5)
def phonecard(fr,x,y,k,t,s):
    put(fr,card(860,150,36),x,y,k);put(fr,shp("disc",98),x-355,y,k,1+.05*math.sin(t*9));put(fr,shp("phone",56,INK),x-355,y,k)
    put(fr,T("+7 925 387 90 84","M",68,WHT,False)[0],x+52,y,k)
def call(fr,t,s,e):
    a=io(t,s,e);dy=40*(1-eo((t-s)/.35))
    put(fr,card(860,250,36),W/2,1070+dy,a);put(fr,logo(),W/2-330,1005+dy,a,.36)
    put(fr,T("АСМЕД КЛИНИКАСЫ","B",40,WHT,False,2)[0],W/2+40,1005+dy,a)
    put(fr,shp("disc",92),W/2-330,1122+dy,a,1+.06*math.sin(t*9));put(fr,shp("phone",54,INK),W/2-330,1122+dy,a)
    put(fr,T("+7 925 387 90 84","M",66,GOLD,False)[0],W/2+60,1122+dy,a)
    sparks(fr,t,s+.4,[(962,948,48),(112,1192,36)],a)
def end3(fr,t,s,e):
    space(fr,t,cl((t-s)/.3)); b=s+.1
    put(fr,logo(),W/2,440,eo((t-b)/.3),.5+.5*back((t-b)/.45));tx(fr,t,b+.05,"АСМЕД КЛИНИКАСЫ","B",46,W/2,635,sh=True,track=3)
    tx(fr,t,b+.1,"Бутуңуз шишип жатабы?","B",54,W/2,775,BLUE,sh=True);tx(fr,t,b+.18,"ДАРЫГЕРГЕ","M",122,W/2,895,sh=True);tx(fr,t,b+.28,"КӨРҮНҮҢҮЗ!","M",116,W/2,1030,GOLD,sh=True,pop=True)
    phonecard(fr,W/2,1220,eo((t-b-.35)/.25),t,s);tx(fr,t,b+.5,"WhatsApp аркылуу жазылыңыз","B",40,W/2,1350,BLUE)
    sparks(fr,t,b+.4,[(110,1135,44),(965,1305,52)])
PH={i:Image.open(f"p{i}.png").convert("RGB").resize((1188,2112),Image.LANCZOS) for i in(1,2)}
_p=Image.open("p3.jpg").convert("RGB"); PH[3]=_p.crop((156,0,1020,1536)).resize((1188,2112),Image.LANCZOS)
CLIP=(26.95,30.75)   # the viewer's animation, 0-3.6 s, its own logo left visible
PHOTOS=[(1,10.72,13.0),(3,30.45,32.85),(2,32.55,36.45),(3,37.45,39.35),(1,46.95,50.5)]
def lay(fr,im,t,s,e):
    a=eo((t-s)/.25) if e in(30.75,32.85) else min(eo((t-s)/.25),cl((e-t)/.2)); im=im.convert("RGBA"); im.putalpha(int(255*a)); fr.alpha_composite(im)
def photos(fr,t):
    if CLIP[0]<=t<CLIP[1]: lay(fr,Image.open(f"clip/{min(111,1+int(round((t-CLIP[0])*30))):03d}.jpg"),t,*CLIP)
    for n,s,e in PHOTOS:
        if s<=t<e:
            k=(t-s)/(e-s); z=1+.08*(k if n==1 else 1-k) if n!=3 else 1+.045*(1-k)
            w=1188/z;h=2112/z; x=(1188-w) if n==3 else (1188-w)/2; y=(2112-h)/2
            lay(fr,PH[n].resize((W,H),Image.BILINEAR,box=(x,y,x+w,y+h)),t,s,e)
ITEMS=[(hook3,-1,1.95),(cause(1,"ВЕНОЗНЫЙ ЗАСТОЙ"),2.1,4.7),
 (checks("КИМДЕ КӨП БОЛОТ?",[("ТУРУП ИШТЕГЕНДЕ",5.7),("МАШИНА АЙДАГАНДА",8.0),("АЗ КЫЙМЫЛДАГАНДА",9.7)],1080),4.85,10.65),
 (cause(2,"ИНФЕКЦИЯ",("Мочевыводящие пути",14.6)),13.1,17.0),
 (checks("ТАМАК ДА ТААСИР ЭТЕТ",[("КУУРУЛГАН",19.45),("ТУЗДУУ",20.75),("КОПЧЁНЫЙ",21.8),("ӨТӨ АЧУУ",24.15)],1075),17.2,24.95),
 (cause(3,"ТРОМБОФЛЕБИТ"),25.05,26.95),(doc,43.95,46.85),(call,51.35,56.95),(end3,56.8,99)]
SUB="""2.04 Биринчиси 2.60 венозный 3.06 застой. @3.7 | 3.88 Эгерде 4.22 сиз | 4.60 көпкө 5.18 бутуңузда | 5.66 туруп 5.90 иштесеңиз, @6.7 | 6.84 же 7.0 болбосо | 7.82 машина 8.14 айдасаңыз, | 8.62 постоянно 9.30 бутуңуз | 9.66 кыймылдабай 10.16 жүрсө, | 10.78 венозный 11.20 застой 11.60 болуп, | 11.96 ошол 12.16 убакта 12.48 шишийт. @13.0
13.08 Экинчиси 13.64 бул 14.18 инфекция. | 14.62 Мочевыводящие 15.42 пути 16.18 болсо, @17.0 | 17.22 тамакты 17.68 туура 17.86 эмес 18.04 дегенден… | 18.84 постоянно 19.40 куурулган | 19.88 тамак 20.24 жесек, | 20.70 солёныйларды 21.38 жесек, | 21.74 копчёный, 22.40 солёный, @23.1 | 23.24 же 23.38 болбосо | 23.75 өтө 24.14 ачууларды 24.64 жесек. @25.0
25.04 Үчүнчүсү 25.54 бул 25.72 тромбофлебит. @26.8 | 26.86 Тромбофлебит 27.72 бул | 28.22 венада 28.98 кандын | 29.36 тромбу 30.00 болуп | 30.64 токтоп 30.98 калышы. @31.6 | 31.72 Ошол 32.00 моментте | 32.55 эки 33.02 бут 33.2 бирдей 33.5 шишпей, | 33.94 балким 34.46 бир 34.64 эле 34.80 бутта | 35.14 болуп 35.38 калышы 35.70 мүмкүн. @36.4
36.50 Ещё 36.80 тромбофлебит 37.52 болгондо | 38.02 бут 38.14 аябай 38.60 ооруйт. @39.2 | 41.72 Эч 41.86 нерсеге 42.22 карабай | 42.56 бут 42.78 ооруй 43.00 баштайт. @43.7 | 43.90 Ушул 44.14 моменттерде | 44.92 сөзсүз 45.30 докторго, | 45.78 дарыгерге | 46.24 кайрылышы 46.64 керек. @46.88
46.95 Эгерде 47.10 бут 47.30 шишип, | 47.90 кандайдыр 48.28 бир 48.42 көйгөйлөр | 48.84 болуп 49.02 аткан 49.26 болсо | 49.56 силерде, @50.4 | 50.52 анда 51.24 ушу 51.40 экранда | 51.72 жазылган | 52.10 номерге 52.46 кайрылып, | 52.88 келип, @53.6 | 53.80 анализдер 54.28 тапшырып, | 55.10 обследование 55.5 өтүп, | 56.08 дарылангыла. @56.9"""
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
LIB.BL[:]=BL
@functools.lru_cache(None)
def grad():
    a=Image.new("L",(1,H))
    for y in range(H): a.putpixel((0,y),int(185*(cl((y-1250)/210)**1.3)*(1-.55*cl((y-1560)/300))))
    im=Image.new("RGBA",(W,H),(6,14,48,0)); im.putalpha(a.resize((W,H))); return im
def frame(t):
    fr=Image.new("RGBA",(W,H)); photos(fr,t)
    if t<57.2: fr.alpha_composite(grad())
    if 1.8<t<56.9:
        for x,y,z,p,v in DUST: put(fr,shp("spark" if z>9 else "disc",z*2 if z>9 else z-1,((255,240,200),(240,205,130))),x+6*math.sin(t+p),(y-v*t)%H,.6*max(0,math.sin(t*1.6+p)))
    for f,s,e in ITEMS:
        if s<=t<e: f(fr,t,s,e)
    LIB.subs(fr,t); return fr
if sys.argv[1]=="still":
    for a in sys.argv[2:]:
        t=float(a);bg=subprocess.run(["ffmpeg","-v","error","-ss",str(min(t,56.9)),"-i","src.mp4","-frames:v","1","-vf",f"scale={W}:{H}:flags=lanczos","-f","rawvideo","-pix_fmt","rgba","-"],capture_output=True).stdout
        im=Image.frombytes("RGBA",(W,H),bg);im.alpha_composite(frame(t));im.convert("RGB").save(f"s_{a}.jpg",quality=90)
else:
    a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-ss",f"{max(0,min(a,1700)/FPS-.005):.4f}","-i","src.mp4","-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r","30","-i","-","-filter_complex",f"[0:v]setpts=N/30/TB,tpad=stop_mode=clone:stop_duration=6,scale={W}:{H}:flags=lanczos,unsharp=5:5:0.4[b];[b][1:v]overlay=format=auto:shortest=1,format=yuv420p[v]","-map","[v]","-frames:v",str(b-a),"-r","30","-c:v","libx264","-threads","1","-crf","20","-preset","veryfast","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",out],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close();sys.exit(p.wait())
