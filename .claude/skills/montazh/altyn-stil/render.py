import sys,os,math,random,subprocess,functools
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
W,H,FPS=1080,1920,30
FD=os.path.expanduser("~/.fonts/")
CX=470
WHT=((255,255,255),(236,232,226)); GOLD=((255,236,176),(196,146,58)); GREY=((165,158,152),(130,124,120)); INK=((40,22,12),(40,22,12)); RED=((205,40,84),(150,14,52))
@functools.lru_cache(None)
def F(n,s):
    if n=="O":
        f=ImageFont.truetype(FD+"Oswald%5Bwght%5D.ttf",s); f.set_variation_by_axes([700]); return f
    return ImageFont.truetype({"M":FD+"Montserrat-Black.ttf","B":FD+"Montserrat-Bold.ttf"}[n],s)
def vgrad(w,h,c,y0=0,y1=None):
    y1=y1 or h; g=Image.new("RGB",(1,h))
    for y in range(h):
        k=min(1,max(0,(y-y0)/max(1,y1-y0))); g.putpixel((0,y),tuple(int(a+(b-a)*k) for a,b in zip(*c)))
    return g.resize((w,h))
def shadow(im,r=8,op=.6,dy=4):
    P=r*3; o=Image.new("RGBA",(im.width+2*P,im.height+2*P)); a=Image.new("L",o.size); a.paste(im.getchannel("A"),(P,P+dy))
    a=a.filter(ImageFilter.GaussianBlur(r)).point(lambda v:int(min(255,v*1.3)*op)); o.putalpha(a); o.alpha_composite(im,(P,P)); return o
@functools.lru_cache(None)
def T(s,n,size,c=WHT,sh=True,track=0):
    "text sprite; condensed for O. returns (img, textwidth)"
    f=F(n,size); a,d=f.getmetrics()
    if track:
        w=int(sum(f.getlength(ch)+track for ch in s)-track)
    else: w=int(f.getlength(s))
    m=Image.new("L",(w+8,a+d)); dr=ImageDraw.Draw(m); x=4
    if track:
        for ch in s: dr.text((x,0),ch,font=f,fill=255); x+=f.getlength(ch)+track
    else: dr.text((x,0),s,font=f,fill=255)
    if n=="O": w=int(w*.8); m=m.resize((w+8,a+d),Image.LANCZOS)
    cap=f.getbbox("Н"); im=vgrad(m.width,m.height,c,cap[1],cap[3]).convert("RGBA"); im.putalpha(m)
    # centre vertically on caps
    mid=(cap[1]+cap[3])/2; out=Image.new("RGBA",(m.width,int(2*max(mid,m.height-mid))+2)); out.alpha_composite(im,(0,int(out.height/2-mid)))
    return (shadow(out,7,.62,4) if sh else out),w
@functools.lru_cache(None)
def tooth(h,grey=False,glow=True):
    S=4;hh=h*S;w=int(hh*.86);m=Image.new("L",(w,hh));d=ImageDraw.Draw(m)
    segs=[((.5,.09),(.36,.02),(.22,-.03),(.10,.05)),((.10,.05),(-.04,.15),(.0,.36),(.08,.52)),((.08,.52),(.15,.68),(.15,.90),(.24,.98)),((.24,.98),(.36,1.04),(.36,.62),(.5,.62))]
    pts=[]
    for p in segs:
        for i in range(30):
            t=i/30; pts.append(tuple(sum(k*q[j] for k,q in zip(((1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3),p)) for j in(0,1)))
    pts+= [(1-x,y) for x,y in reversed(pts)]
    d.polygon([(x*w,y*hh) for x,y in pts],fill=255); m=m.resize((w//S,h),Image.LANCZOS)
    im=vgrad(m.width,h,((170,165,160),(105,100,98)) if grey else ((255,255,255),(222,214,206))).convert("RGBA")
    # inner shading
    e=ImageChops.subtract(m,m.filter(ImageFilter.GaussianBlur(h/14))); im.paste((198,186,176,255),(0,0),e.point(lambda v:0 if grey else int(v*.0)))
    inv=m.filter(ImageFilter.GaussianBlur(h/12)).point(lambda v:int((255-v)*.55)); im.paste((150,135,122,255),(0,0),inv); im.putalpha(m)
    if grey or not glow: return im
    P=h//3;o=Image.new("RGBA",(im.width+2*P,h+2*P),(255,232,190,0));a=Image.new("L",o.size);a.paste(m,(P,P));o.putalpha(a.filter(ImageFilter.GaussianBlur(h/9)).point(lambda v:int(v*.45)));o.alpha_composite(im,(P,P));return o
@functools.lru_cache(None)
def shp(kind,s,c=GOLD):
    S=4;n=s*S;m=Image.new("L",(n,n));d=ImageDraw.Draw(m);w=max(2,int(n*.09))
    if kind=="spark":
        d.polygon([(n/2+math.cos(i*math.pi/4)*(n/2 if i%2==0 else n*.1),n/2+math.sin(i*math.pi/4)*(n/2 if i%2==0 else n*.1)) for i in range(8)],fill=255)
    if kind=="check": d.line([(n*.14,n*.52),(n*.4,n*.78),(n*.88,n*.24)],fill=255,width=int(n*.13),joint="curve")
    if kind=="clock":
        d.ellipse((w,w,n-w,n-w),outline=255,width=w); d.line([(n/2,n*.25),(n/2,n/2),(n*.68,n*.62)],fill=255,width=w,joint="curve")
    if kind=="disc": d.ellipse((0,0,n-1,n-1),fill=255)
    if kind=="ring": d.ellipse((0,0,n-1,n-1),outline=255,width=int(n*.035))
    if kind=="phone":
        d.arc((n*.08,-n*.62,n*.92,n*.62),35,145,fill=255,width=int(n*.2)); d.rounded_rectangle((n*.02,n*.2,n*.32,n*.5),n*.07,fill=255); d.rounded_rectangle((n*.68,n*.2,n*.98,n*.5),n*.07,fill=255)
        m=ImageChops.offset(m,0,int(n*.06)).rotate(-45,Image.BICUBIC)
    if kind=="arrow": d.line([(n*.08,n/2),(n*.9,n/2)],fill=255,width=w); d.line([(n*.6,n*.22),(n*.9,n/2),(n*.6,n*.78)],fill=255,width=w,joint="curve")
    if kind=="syr":
        L=lambda a,b,k:d.line([a,b],fill=255,width=int(n*k))
        L((n*.5,n*.0),(n*.5,n*.25),.03); d.rounded_rectangle((n*.36,n*.24,n*.64,n*.74),n*.05,outline=255,width=int(n*.045)); d.rectangle((n*.42,n*.44,n*.58,n*.68),fill=255)
        L((n*.5,n*.74),(n*.5,n*.92),.05); L((n*.36,n*.94),(n*.64,n*.94),.06); L((n*.28,n*.74),(n*.72,n*.74),.05)
        m=m.rotate(-40,Image.BICUBIC)
    if kind=="elev":
        d.polygon([(n*.47,0),(n*.53,0),(n*.55,n*.5),(n*.45,n*.5)],fill=255); d.rounded_rectangle((n*.38,n*.48,n*.62,n*.98),n*.1,fill=255)
        for i in range(4): d.line([(n*.4,n*(.6+i*.09)),(n*.6,n*(.6+i*.09))],fill=90,width=int(n*.02))
        m=m.rotate(-35,Image.BICUBIC)
    m=m.resize((s,s),Image.LANCZOS); im=vgrad(s,s,c).convert("RGBA"); im.putalpha(m); return im
@functools.lru_cache(None)
def card(w,h,r=26,c=((52,33,24),(26,15,10)),op=.93,edge=(190,150,90,110)):
    S=2;m=Image.new("L",(w*S,h*S));ImageDraw.Draw(m).rounded_rectangle((0,0,w*S-1,h*S-1),r*S,fill=255);m=m.resize((w,h),Image.LANCZOS)
    im=vgrad(w,h,c).convert("RGBA");im.putalpha(m.point(lambda v:int(v*op)))
    e=Image.new("RGBA",(w*S,h*S));ImageDraw.Draw(e).rounded_rectangle((1,1,w*S-2,h*S-2),r*S,outline=edge,width=3);im.alpha_composite(e.resize((w,h),Image.LANCZOS));return im
def put(fr,im,cx,cy,al=1,sc=1,rot=0):
    if al<=.01 or sc<=.02: return
    if rot: im=im.rotate(rot,Image.BICUBIC,expand=True)
    if abs(sc-1)>.004: im=im.resize((max(1,int(im.width*sc)),max(1,int(im.height*sc))),Image.BILINEAR)
    if al<.99:
        im=im.copy(); im.putalpha(im.getchannel("A").point(lambda v,a=al:int(v*a)))
    x,y=int(round(cx-im.width/2)),int(round(cy-im.height/2)); sx,sy=max(0,-x),max(0,-y)
    if x>=W or y>=H or sx>=im.width or sy>=im.height: return
    im2=im.crop((sx,sy,min(im.width,W-x),min(im.height,H-y)))
    if im2.width>0 and im2.height>0: fr.alpha_composite(im2,(max(0,x),max(0,y)))
cl=lambda v:min(1,max(0,v)); eo=lambda v:1-(1-cl(v))**3
def back(v): v=cl(v); return 1+2.2*(v-1)**3+1.2*(v-1)**2 if v<1 else 1
def io(t,s,e,i=.3,o=.25): return eo((t-s)/i)*cl((e-t)/o)
def tx(fr,t,s0,s,n,size,x,y,c=WHT,al=1,an="c",sh=False,track=0,pop=False):
    im,w=T(s,n,size,c,sh,track); k=eo((t-s0)/.28); sc=.6+.4*back((t-s0)/.3) if pop else 1
    if an=="l": x=x+w/2
    if an=="r": x=x-w/2
    put(fr,im,x,y+(0 if pop else 14*(1-k)),al*k,sc)
def sparks(fr,t,s,pts,al=1):
    for i,(x,y,z) in enumerate(pts):
        q=((t-s)*.75+i*.37)%1.3; k=math.sin(cl(q/.9)*math.pi) if t>s+i*.15 else 0
        put(fr,shp("spark",z),x,y,al*k,.5+.5*k)
# ---------- items: f(fr,t,s,e)
def hook(fr,t,s,e):
    a=cl((e-t)/.3)
    tx(fr,t,s,"АКЫЛ АЗУУ","M",124,W/2,1140,al=a,sh=True); tx(fr,t,s+.45,"АЛУУ ООРУЙБУ?","O",136,W/2,1290,GOLD,al=a,sh=True,pop=True)
    sparks(fr,t,s+.8,[(930,1210,54),(150,1350,40),(850,1065,34)],a)
def base(fr,t,s,e,w,h,x,y):
    a=io(t,s,e); put(fr,card(w,h),x,y+40*(1-eo((t-s)/.35)),a); return cl((e-t)/.25)
def lang(fr,t,s,e):
    y=1245;a=base(fr,t,s,e,820,280,CX,y)
    put(fr,tooth(132),CX,y-8,a*eo((t-s-.1)/.3),.5+.5*back((t-s-.1)/.4))
    tx(fr,t,s+.2,"КЫРГЫЗЧА","B",27,205,y-84,al=a,track=2);tx(fr,t,s+.3,"АКЫЛ АЗУУ","O",66,205,y+24,GOLD,al=a)
    tx(fr,t,3.86,"ОРУСЧА","B",27,735,y-84,al=a,track=2);tx(fr,t,3.95,"ЗУБ","O",66,735,y-14,al=a);tx(fr,t,4.45,"МУДРОСТИ","O",66,735,y+64,GOLD,al=a)
    sparks(fr,t,s+.6,[(90,1130,40),(850,1360,34)],a)
def pill(word1,word2,icon="check",y=1330,ic=GOLD):
    def f(fr,t,s,e):
        w1=T(word1,"O",72,WHT,False)[1];w2=T(word2,"O",72,GOLD,False)[1] if word2 else 0
        w=w1+w2+(18 if w2 else 0)+170;a=base(fr,t,s,e,w,124,CX,y);x=CX-w/2
        put(fr,shp(icon,58,ic),x+68,y,a*eo((t-s-.25)/.2),.5+.5*back((t-s-.25)/.35))
        tx(fr,t,s+.12,word1,"O",72,x+122,y,al=a,an="l"); 
        if w2: tx(fr,t,s+.28,word2,"O",72,x+140+w1,y,GOLD,al=a,an="l")
        sparks(fr,t,s+.4,[(x-6,y-66,42),(x+w+8,y+58,34)],a)
    return f
def ico(icon,small1,small2,big1,big2,y=1250,tag=None,sz=104):
    def f(fr,t,s,e):
        a=base(fr,t,s,e,820,260,CX,y);k=eo((t-s-.1)/.3)*a
        put(fr,shp("disc",176,((78,50,34),(48,29,20))),175,y,k);put(fr,shp("ring",176),175,y,k)
        put(fr,tooth(104,False,False) if icon=="tooth" else shp(icon,118),175,y,k,.5+.5*back((t-s-.1)/.45))
        w=T(small1,"B",32,WHT,False,2)[1]
        tx(fr,t,s+.15,small1,"B",32,300,y-66,al=a,an="l",track=2)
        if small2: tx(fr,t,s+.2,small2,"B",32,300+w+14,y-66,GOLD,al=a,an="l",track=2)
        x=300
        if big1: tx(fr,t,s+.3,big1,"O",sz,x,y+30,al=a,an="l"); x+=T(big1,"O",sz,WHT,False)[1]+20
        tx(fr,t,s+.42,big2,"O",sz,x,y+30,GOLD,al=a,an="l")
        if tag:
            w=T(tag,"M",40,WHT,False)[1]+56; c=card(w,78,16,RED,1).copy(); im=T(tag,"M",40,WHT,False)[0]; c.alpha_composite(im,((w-im.width)//2,(78-im.height)//2))
            put(fr,c,720,y-140,a*eo((t-s-.9)/.15),1.5-.5*eo((t-s-.9)/.25) if t>s+.9 else 0,5)
        sparks(fr,t,s+.6,[(74,y+112,40),(860,y+90,46),(60,y-120,30)],a)
    return f
def hours(fr,t,s,e):
    y=1240;a=base(fr,t,s,e,820,280,CX,y); put(fr,shp("syr",150),165,y-20,a*eo((t-s-.1)/.3))
    tx(fr,t,s+.15,"УКОЛДУН ТААСИРИ","B",32,290,y-88,al=a,an="l",track=2)
    n=round(6*cl((t-18.55)/.5)); 
    if t>18.5: tx(fr,t,18.55,f"{n}","M",128,300,y+2,GOLD,al=a,an="l"); tx(fr,t,18.8,"СААТКА ЧЕЙИН","O",84,415,y+4,al=a,an="l")
    bar(fr,CX,y+100,740,cl((t-18.6)/2.6),a)
    sparks(fr,t,18.9,[(850,1130,46),(70,1350,36)],a)
def bar(fr,cx,y,w,p,a,c=GOLD):
    put(fr,card(w,14,7,((80,62,52),(80,62,52)),1,(0,0,0,0)),cx,y,a)
    ww=int(w*p)
    if ww>14: put(fr,card(ww,14,7,(c[0],c[1]),1,(0,0,0,0)),cx-w/2+ww/2,y,a)
def checks(title,items,y):
    def f(fr,t,s,e):
        h=120+len(items)*84;a=base(fr,t,s,e,700,h,CX,y);top=y-h/2;x=CX-350
        tx(fr,t,s+.1,title,"B",32,x+48,top+54,al=a,an="l",track=2)
        for i,(w,at) in enumerate(items):
            yy=top+134+i*84;on=t>=at
            put(fr,shp("ring",54,GOLD if on else GREY),x+76,yy,a*eo((t-s-.2)/.3))
            if on: put(fr,shp("disc",54),x+76,yy,a,back((t-at)/.3));put(fr,shp("check",32,INK),x+76,yy,a*cl((t-at-.1)/.1))
            tx(fr,t,s+.25+i*.1,w,"O",66,x+126,yy,GOLD if on else WHT,al=a,an="l")
        sparks(fr,t,s+.5,[(x+690,top+6,44),(x-4,top+h-20,34)],a)
    return f
def prog(fr,t,s,e):
    y=250;a=base(fr,t,s,e,760,150,W/2,y);x=W/2-380
    put(fr,shp("clock",50),x+60,y-26,a);tx(fr,t,s+.1,"ТИШ","O",64,x+104,y-26,al=a,an="l");tx(fr,t,s+.2,"АЛЫНЫП ЖАТАТ","O",64,x+104+T("ТИШ","O",64,WHT,False)[1]+16,y-26,GOLD,al=a,an="l")
    bar(fr,W/2,y+44,680,cl((t-s)/(e-s-.4)),a,((236,70,104),(236,190,100)))
def done(fr,t,s,e):
    a=cl((e-t)/.3);put(fr,tooth(170),W/2,930,a*eo((t-s)/.2),.4+.6*back((t-s)/.45))
    tx(fr,t,s+.1,"ТИШ","M",130,W/2,1150,al=a,sh=True,pop=True);tx(fr,t,s+.25,"АЛЫНДЫ!","O",190,W/2,1310,GOLD,al=a,sh=True,pop=True)
    sparks(fr,t,s+.3,[(310,1010,60),(800,1060,50),(250,1250,38),(850,1330,56),(690,860,36)],a)
def ab(fr,t,s,e):
    y=1290;a=base(fr,t,s,e,820,260,CX,y);on=t>78.75
    tx(fr,t,s+.1,"ТИШ АЛЫНГАНЫ…","B",32,CX,y-84,al=a,track=2)
    for x,w,c,ok in((265,"БИЛИНДИ",GREY if on else WHT,0),(675,"БИЛИНГЕН ЖОК",GOLD if on else WHT,1)):
        tx(fr,t,s+.25,w,"O",66,x,y+62,c,al=a)
        put(fr,shp("ring",66,GOLD if ok and on else GREY),x,y-18,a*eo((t-s-.2)/.3))
        if ok and on: put(fr,shp("disc",66),x,y-18,a,back((t-78.75)/.3));put(fr,shp("check",40,INK),x,y-18,a*cl((t-78.85)/.1))
    if on: sparks(fr,t,78.8,[(850,1130,46),(500,1380,34)],a)
    else: put(fr,T("же","B",36,GREY,False)[0],455,y+58,a)
@functools.lru_cache(None)
def endbg():
    im=Image.new("RGB",(W,H),(16,7,4));g=Image.new("L",(108,192));ImageDraw.Draw(g).ellipse((-10,20,118,150),fill=150);g=g.filter(ImageFilter.GaussianBlur(26)).resize((W,H),Image.BICUBIC);im.paste((92,42,22),(0,0),g);return im.convert("RGBA")
@functools.lru_cache(None)
def bokeh(r):
    m=Image.new("L",(r*3,r*3));ImageDraw.Draw(m).ellipse((r*.6,r*.6,r*2.4,r*2.4),fill=90);im=Image.new("RGBA",m.size,(222,176,100,0));im.putalpha(m.filter(ImageFilter.GaussianBlur(r*.22)));return im
def end(fr,t,s,e):
    put(fr,endbg(),W/2,H/2,cl((t-s)/.3))
    for i,(x,y,r) in enumerate([(180,310,70),(900,460,80),(70,860,60),(1000,1050,55),(250,1520,75),(940,1640,70),(560,170,50)]): put(fr,bokeh(r),x+10*math.sin(t+i),y-14*(t-s),cl((t-s-.1)/.4))
    b=s+.25
    put(fr,tooth(250),W/2,540,eo((t-b)/.3),.5+.5*back((t-b)/.45))
    tx(fr,t,b+.1,"АКЫЛ АЗУУ АЛДЫРУУ","B",38,W/2,785,track=3);tx(fr,t,b+.2,"КОРКПОЙ","O",150,W/2,905,sh=True);tx(fr,t,b+.32,"КЕЛЕ БЕРИҢИЗ!","O",150,W/2,1080,GOLD,sh=True,pop=True)
    w=800;k=eo((t-b-.35)/.25);put(fr,card(w,140,34),W/2,1275,k);put(fr,shp("disc",92),W/2-330,1275,k);put(fr,shp("phone",54,INK),W/2-330,1275,k)
    tx(fr,t,b+.4,"+7 (000) 000-00-00","M",54,W/2+48,1275,GOLD);tx(fr,t,b+.5,"ДОКТОР МАЛИКОВ","B",40,W/2,1400,track=3)
    sparks(fr,t,b+.4,[(300,450,60),(800,600,48),(150,1190,40),(945,1360,52)])
ITEMS=[(hook,.1,2.45),(lang,2.7,5.55),
 (pill("УКОЛ","ООРУТПАЙТ","check",1330),11.1,13.0),(hours,17.7,22.3),
 (checks("УКОЛ ИШТЕДИБИ?",[("ТИЛДИН УЧУ",28.3),("ЖАРЫМЫ ӨЧТҮ",28.7)],300),24.75,30.9),
 (ico("elev","ТИШ АЛУУЧУ","АСПАП","","ЭЛЕВАТОР",1250),35.1,38.7),
 (pill("БАШТАДЫК!","","clock",1330),39.5,41.2),(prog,46.9,58.6),(done,59.45,61.5),
 (ico("tooth","СТОМАТОЛОГ","","ДОКТОР","МАЛИКОВ",1270,None,82),64.9,68.0),
 (pill("БИР АЗ","КАЛДЫ…","clock",1330),70.2,73.6),(ab,75.5,80.0),
 (pill("КОРКПОЙ","КЕЛЕ БЕРСИН!","check",1330),80.7,83.75),(end,83.7,99)]
SUB="""0.64 Туугандар, 1.22 бүгүн | 2.04 кыргызча 2.74 "акыл 3.00 азуу" 3.35 деп 3.5 коёт, | 3.86 орусча 4.34 "зуб 4.60 мудрости" 4.95 деп 5.1 коёт. | 5.48 Ошону 5.80 алганын 6.42 азыр 6.74 көрсөтөм. @7.3
9.46 Көп 9.70 адам 10.00 уколдон 10.34 коркот 10.65 да, | 10.82 бирок 11.10 мындай | 11.42 негизи 11.84 оорутпайт. @12.6
17.62 Бул 17.80 укол 18.08 өзүнүн 18.36 негизи | 18.64 алты 18.90 саатка 19.15 чейин 19.48 өчүрөт. @19.95 | 20.90 Алып 21.05 жатканда | 21.30 вообще 21.64 оорутпайт. @22.2
22.40 Болду, 22.80 бердик. | 23.16 Азыр 23.38 пациенттин | 24.00 кандай 24.30 болуп 24.5 жатат? | 24.85 Тилдин 25.18 учтары | 25.44 өчүп 25.65 калдыбы, 25.95 кандай? @26.45
26.74 Мына 26.95 бул 27.1 жагың, | 27.32 жарымы 27.58 өчтүбү? @28.05 | 28.15 Да, 28.3 жарымы 28.65 өчтү. @29.2 | 30.00 Сезбейсиң 30.50 азыр | 30.66 алып 30.85 жатканда, 31.15 ок? @31.6
32.00 Пациенттерге 32.76 баягынысы | 33.24 коркунучтуу 33.78 көрүнүшү 34.20 мүмкүн, | 34.60 бирок 34.88 муну | 35.10 элеватор 35.54 деп 35.68 коёт. | 35.98 Мен 36.24 нижнийди 36.68 көбүнчө | 37.04 ушундай 37.50 прямо | 37.75 элеватор 38.12 менен 38.35 алам. @38.8
39.32 Биссимилла 39.66 деп 39.8 баштадык, | 40.12 туугандар. @40.8 | 42.80 Оорубайт. @43.4 | 44.10 Ооруса 44.45 айтасың, 44.75 укам. @45.3 | 45.92 Чоң 46.10 ач 46.25 оозуңду. @46.8
49.06 Тартың. @49.6 | 51.2 Давай, | 52.16 чыкканын 52.60 көрсөтөсүңөрбү? @53.3 | 53.58 Опа! @54.2
59.60 Алынды 60.0 мына 60.15 тишче. | 60.64 Оорудубу, 61.0 укам? @61.6
63.82 А 64.10 мына 64.38 бул 64.54 менин | 64.82 колум 64.98 эмес, | 65.22 доктор 65.56 Маликовдун | 65.95 колу 66.22 деп 66.36 коёт. @67.0
75.40 Укам, 75.70 алынганын | 76.38 билиндиби 76.82 же 76.98 билинбедиби? @77.8 | 78.72 Вообще 78.98 билинбеди. @79.7
80.24 Келе 80.48 берсин, 80.90 коркпой. @81.6 | 82.22 Келе 82.44 берсин, @83.3"""
BL=[]
for line in SUB.replace("\n"," | ").split("|"):
    q=line.split();ws=[];end_=None;i=0
    while i<len(q):
        if q[i][0]=="@": end_=float(q[i][1:]);i+=1
        else: ws.append((float(q[i]),q[i+1].upper().replace('"',"")));i+=2
    BL.append([ws,end_])
for i,b in enumerate(BL):
    nx=BL[i+1][0][0][0] if i+1<len(BL) else 1e9
    b[1]=min(b[1] or nx,nx-.06)
def subs(fr,t):
    for ws,e in BL:
        s=ws[0][0]-.06
        if not s<=t<e: continue
        size=88;sp=22;w=[T(x,"O",size)[1] for _,x in ws];tot=sum(w)+sp*(len(w)-1)
        if tot>800: size=int(size*800/tot);sp=sp*800/tot;w=[T(x,"O",size)[1] for _,x in ws];tot=sum(w)+sp*(len(w)-1)
        x=CX-tot/2;al=eo((t-s)/.15)
        for (ts,wd),ww in zip(ws,w):
            on=t>=ts-.03;k=(t-ts+.03)/.18
            put(fr,T(wd,"O",size,GOLD if on else WHT)[0],x+ww/2,1500,al,1+.09*math.sin(cl(k)*math.pi) if on else 1);x+=ww+sp
R=random.Random(4);DUST=[(R.random()*70 if R.random()<.7 else 1010+R.random()*70,R.random()*H,R.randint(5,11),R.random()*6,8+R.random()*22) for _ in range(34)]
def frame(t):
    fr=Image.new("RGBA",(W,H))
    if t<83.7:
        for x,y,z,p,v in DUST: put(fr,shp("spark" if z>9 else "disc",z*2 if z>9 else z-1,((255,240,200),(255,240,200))),x+6*math.sin(t+p),(y-v*t)%H,.5*max(0,math.sin(t*1.6+p)))
    for f,s,e in ITEMS:
        if s<=t<e: f(fr,t,s,e)
    subs(fr,t); return fr
if __name__=="__main__":
    if sys.argv[1]=="still":
        for a in sys.argv[2:]:
            t=float(a);bg=subprocess.run(["ffmpeg","-v","error","-ss",a,"-i","src.mp4","-frames:v","1","-vf",f"scale={W}:{H}:flags=lanczos","-f","rawvideo","-pix_fmt","rgba","-"],capture_output=True).stdout
            im=Image.frombytes("RGBA",(W,H),bg);im.alpha_composite(frame(t));im.convert("RGB").save(f"work/s_{a}.jpg",quality=90)
    else:
        a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
        p=subprocess.Popen(["ffmpeg","-v","error","-y","-ss",f"{max(0,a/FPS-.005):.4f}","-i","src.mp4","-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r","30","-i","-","-filter_complex",f"[0:v]setpts=N/30/TB,tpad=stop_mode=clone:stop_duration=3,scale={W}:{H}:flags=lanczos,unsharp=5:5:0.4[b];[b][1:v]overlay=format=auto:shortest=1,format=yuv420p[v]","-map","[v]","-frames:v",str(b-a),"-r","30","-c:v","libx264","-threads","1","-crf","20","-preset","veryfast","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",out],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close();sys.exit(p.wait())
