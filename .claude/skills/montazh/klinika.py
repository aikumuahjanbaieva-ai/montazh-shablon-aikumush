# -*- coding: utf-8 -*-
# klinika.py — «клиника» стили: ак-көгүлтүр фон, жалпак көк иконкалар, 01/02/03 бөлүмдөр,
# видео карточкада + тизме, субтитрде ачкыч сөз көк плашкада.
# Колдонуу:  python3 klinika.py work/plan.json   → work/subs.ass + work/vf.txt (+ фон/маска png)
# Рендер:    ffmpeg -i cut.mp4 -filter_complex_script vf.txt -map "[v]" -map "[a]" ...
import json, os, sys, subprocess, math, random

P = json.load(open(sys.argv[1], encoding="utf-8"))
OUT = os.path.dirname(os.path.abspath(sys.argv[1]))
def here(f): return f if os.path.isabs(f) else os.path.join(OUT, f)
FD = os.path.expanduser(P.get("fonts", "~/.fonts")); os.makedirs(FD, exist_ok=True)
GH = "https://raw.githubusercontent.com/JulietaUla/Montserrat/master/fonts/ttf/"
for f in ["Montserrat-ExtraBold.ttf", "Montserrat-Bold.ttf", "Montserrat-Black.ttf"]:
    if not os.path.exists(os.path.join(FD, f)): subprocess.run(["curl", "-sfL", "-o", os.path.join(FD, f), GH + f])
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FSK = 1.25   # Montserrat libass'те майда чыгат — бардык өлчөмдөр ушунча чоңоет
FE, FBD, FBK = "Montserrat ExtraBold", "Montserrat Bold", "Montserrat Black"
FILE = {FE: "Montserrat-ExtraBold.ttf", FBD: "Montserrat-Bold.ttf", FBK: "Montserrat-Black.ttf"}
_FC = {}
def tw(text, fn, size):
    k = (fn, size)
    if k not in _FC:
        f = ImageFont.truetype(os.path.join(FD, FILE[fn]), size); _FC[k] = (f, 0.637 * FSK)  # libass Montserrat'ти ушундай кичирейтет (текшерилген)
    f, r = _FC[k]; return f.getlength(text) * r

def col(h): h = h.lstrip("#"); return f"&H{h[4:6]}{h[2:4]}{h[0:2]}&".upper()
BLUE, NAVY, WH, LB, GRY = col(P.get("blue", "2563EB")), col("0F2A5F"), "&HFFFFFF&", col("D8E5F8"), col("9DB3D6")
AKM = P.get("theme", "akm") == "akm"   # akm: өз стиль — кочкул көк + сары (FFD23F), жылуу ак фон; "blue": көк клиника
ACC, ON = BLUE, WH                     # акцент плашка / анын үстүндөгү текст
if AKM:
    BLUE, NAVY, LB, GRY = col("1B3A6B"), col("13294B"), col("ECE6D6"), col("A39E90")
    ACC, ON = col(P.get("accent", "FFD23F")), col("13294B")
words = json.load(open(here(P.get("words", "words.json")), encoding="utf-8"))
for w in words: w["k"] = "*" in w["w"]; w["w"] = w["w"].replace("*", "").strip()
END = words[-1]["e"] + 0.4

# ---------------- үн эффекттери (ffmpeg өзү жасайт) ----------------
SFXD = os.path.expanduser("~/.cache/montazh-sfx"); os.makedirs(SFXD, exist_ok=True)
REC = {"whoosh": ("anoisesrc=d=0.6:c=pink:a=0.9", "highpass=f=300,lowpass=f=5000,afade=t=in:d=0.35:curve=exp,afade=t=out:st=0.35:d=0.25,volume=1.2"),
       "pop": ("aevalsrc='0.9*sin(2*PI*t*(500+900*exp(-40*t)))*exp(-28*t)':d=0.18:s=48000", "anull"),
       "click": ("aevalsrc='0.8*(random(0)*2-1)*exp(-260*t)+0.5*sin(2*PI*2400*t)*exp(-180*t)':d=0.05:s=48000", "highpass=f=1500"),
       "ding": ("aevalsrc='0.5*sin(2*PI*1320*t)*exp(-12*t)+0.35*sin(2*PI*1980*t)*exp(-14*t)':d=0.5:s=48000", "anull")}
for nm, (src, af) in REC.items():
    f = os.path.join(SFXD, nm + ".wav")
    if not os.path.exists(f): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", src, "-af", af, "-ar", "48000", "-ac", "2", f])
SFX = []
def sfx(at, nm, vol=.22, grp=False): SFX.append((max(0, at), nm, vol, grp))

# ---------------- ASS жардамчылары ----------------
def t(x): x = max(0, x); return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
L = []
def ev(s, e, tx, ly=1): L.append(f"Dialogue: {ly},{t(s)},{t(e)},D,,0,0,0,,{tx}")
def rr(x, y, w, h, r):
    r = min(r, w / 2, h / 2); k = r * .45
    return (f"m {x+r:.0f} {y:.0f} l {x+w-r:.0f} {y:.0f} b {x+w-k:.0f} {y:.0f} {x+w:.0f} {y+k:.0f} {x+w:.0f} {y+r:.0f} l {x+w:.0f} {y+h-r:.0f} "
            f"b {x+w:.0f} {y+h-k:.0f} {x+w-k:.0f} {y+h:.0f} {x+w-r:.0f} {y+h:.0f} l {x+r:.0f} {y+h:.0f} b {x+k:.0f} {y+h:.0f} {x:.0f} {y+h-k:.0f} {x:.0f} {y+h-r:.0f} "
            f"l {x:.0f} {y+r:.0f} b {x:.0f} {y+k:.0f} {x+k:.0f} {y:.0f} {x+r:.0f} {y:.0f} ")
def circ(cx, cy, r):
    k = r * .552
    return (f"m {cx+r:.0f} {cy:.0f} b {cx+r:.0f} {cy+k:.0f} {cx+k:.0f} {cy+r:.0f} {cx:.0f} {cy+r:.0f} b {cx-k:.0f} {cy+r:.0f} {cx-r:.0f} {cy+k:.0f} {cx-r:.0f} {cy:.0f} "
            f"b {cx-r:.0f} {cy-k:.0f} {cx-k:.0f} {cy-r:.0f} {cx:.0f} {cy-r:.0f} b {cx+k:.0f} {cy-r:.0f} {cx+r:.0f} {cy-k:.0f} {cx+r:.0f} {cy:.0f} ")
def line(*p): q = list(p) + list(reversed(p[:-1])); return "m " + " l ".join(f"{x:.0f} {y:.0f}" for x, y in q) + " "
def fill(s, e, path, c, extra="", ly=3, a="00"):
    ev(s, e, r"{\an7\p1\bord0\shad0\pos(0,0)\1c" + c + r"\1a&H" + a + "&" + extra + "}" + path, ly)
def stroke(s, e, path, c, w=8, extra="", ly=4):
    ev(s, e, r"{\an7\p1\bord" + str(w) + r"\shad0\blur.6\1a&HFF&\pos(0,0)\3c" + c + extra + "}" + path, ly)
def card(s, e, x, y, w, h, r=36, extra=r"\fad(200,150)", ly=3):  # ак карточка + жумшак көлөкө
    fill(s, e, rr(x, y + 14, w, h, r), NAVY, r"\blur22" + extra, ly, "D8")
    fill(s, e, rr(x, y, w, h, r), WH, extra, ly + 1)
def txt(s, e, x, y, tx, fn, fs, c, an=5, extra="", ly=8):
    ev(s, e, r"{\an" + str(an) + r"\fn" + fn + r"\fs" + str(int(fs * FSK)) + r"\bord0\shad0\1c" + c + r"\pos(" + f"{x:.0f},{y:.0f}" + ")" + extra + "}" + tx, ly)
POP = r"\fscx60\fscy60\t(0,180,\fscx108\fscy108)\t(180,280,\fscx100\fscy100)"
FIN = r"\fad(200,150)"
def mv(x, y, dx=0, dy=40, d=300): return r"\move(" + f"{x+dx:.0f},{y+dy:.0f},{x:.0f},{y:.0f},0,{d}" + ")"

SCENES = []      # (s, e, kind) — жарык фон сценалары
NOSUB = []       # субтитр жок убакыттар
PIPS = []        # (s, e) видео карточкада
SECTIONS = []    # (s, n, title)
SUBY_LIGHT = 1250

# ---------------- ЭЛЕМЕНТТЕР ----------------
def el_hook(e):  # видеонун үстүндө: ылдыйда көк градиент + 2–3 чоң сап, бири көк плашкада
    s, z = e["s"], e["e"]; NOSUB.append((s, z)); sfx(s + .05, "whoosh", .2)
    if AKM: return hook_akm(e)
    for i in range(14):  # градиент
        y = 820 + i * 78; fill(s, z, f"m 0 {y} l 1080 {y} l 1080 1920 l 0 1920 ", NAVY, r"\fad(250,200)", 2, f"{max(0x40, 0xF6 - i*13):02X}")
    lines = [x.upper() for x in e["lines"]]; box = e.get("box", 1); fs = e.get("fs", 84)
    fs = min(fs, min(int(fs * 940 / max(tw(x, FE, fs), 1)) for x in lines)); y = e.get("y", 1180)
    for i, ln in enumerate(lines):
        d = int(i * 280); w = tw(ln, FE, fs)
        if i == box:
            fill(s, z, rr(540 - w/2 - 22, y - fs*.62, w + 44, fs * 1.18, 12), BLUE, r"\fad(0,200)\clip(0,0,0,1920)\t(" + f"{d},{d+260}" + r",\clip(0,0,1080,1920))", 6)
        txt(s + i * .28, z, 540, y, ln, FE, fs, WH, 5, r"\fad(180,200)" + mv(540, y, 0, 30, 260))
        y += fs * 1.25
    a = s + len(lines) * .28
    fill(a, z, rr(470, y - fs * .45, 140, 8, 4), BLUE, r"\fad(0,200)\fscx0\t(0,300,\fscx100)", 6)

def hook_akm(e):  # ак карточка ылдыйда, солго тегизделген саптар, бири сары маркер менен
    s, z = e["s"], e["e"]; lines = [x.upper() for x in e["lines"]]; box = e.get("box", 1); fs = e.get("fs", 76)
    fs = min(fs, min(int(fs * 800 / max(tw(x, FE, fs), 1)) for x in lines)); lh = fs * 1.32
    H = len(lines) * lh + 110; y0 = e.get("y", 1560) - H; x0 = 80
    card(s, z, 60, y0, 960, H, 40, r"\fad(200,200)" + mv(0, 0, 0, 60, 300), 3)
    fill(s, z, rr(60, y0, 14, H, 7), ACC, r"\fad(200,200)" + mv(0, 0, 0, 60, 300), 5)
    y = y0 + 55 + lh / 2
    for i, ln in enumerate(lines):
        d = int(250 + i * 260); w = tw(ln, FE, fs)
        if i == box:
            fill(s, z, rr(x0 + 10, y - fs * .55, w + 36, fs * 1.1, 8), ACC, r"\frz1.5\fad(0,200)\clip(0,0,0,1920)\t(" + f"{d},{d+300}" + r",\clip(0,0,1080,1920))", 6)
        txt(s + d / 1000 - .1, z, x0 + 28, y, ln, FE, fs, NAVY, 4, r"\fad(180,200)" + mv(x0 + 28, y, -40, 0, 260))
        y += lh

def section_header(s, z, n, title):
    if AKM:  # ЧОҢ сары сан + «бөлүм» + аталыш
        sfx(s + .25, "pop", .22); num = f"{n:02d}"; nw = tw(num, FBK, 150)
        txt(s + .15, z, 74, 262, num, FBK, 150, NAVY, 4, r"\1a&HE0&\fad(0,150)", 5)
        txt(s + .15, z, 66, 254, num, FBK, 150, ACC, 4, r"\fad(0,150)" + POP, 6)
        tx = 66 + nw + 30
        txt(s + .3, z, tx, 222, "БӨЛҮМ", FE, 26, GRY, 4, r"\fad(150,150)" + mv(tx, 222, -30, 0, 300))
        txt(s + .35, z, tx, 272, title.replace("\\N", " "), FE, 56, NAVY, 4, r"\fad(150,150)" + mv(tx, 272, -30, 0, 300))
        fill(s + .55, z, rr(tx, 312, 90, 10, 5), ACC, r"\fad(0,150)\fscx0\t(0,350,\fscx100)", 6)
        return
    sfx(s + .25, "pop", .22)
    fill(s + .2, z, rr(80, 210, 112, 112, 26), BLUE, r"\fad(0,150)" + POP, 6)
    txt(s + .2, z, 136, 266, f"{n:02d}", FE, 52, WH, 5, r"\fad(0,150)" + POP)
    tl = title.split("\\N"); fs = 54
    for i, x in enumerate(tl): txt(s + .35, z, 218, 266 - (len(tl) - 1) * 30 + i * 60, x, FE, fs, NAVY, 4, r"\fad(150,150)" + mv(218, 266 - (len(tl)-1)*30 + i*60, -30, 0, 300))
    w = max(tw(x, FE, fs) for x in tl)
    fill(s + .55, z, rr(218, 266 + (len(tl) - 1) * 30 + 44, w, 6, 3), BLUE, r"\fad(0,150)\fscx0\t(0,350,\fscx100)", 6)

# --- иконкалар (жарык сценанын ортосунда, ~ y 480–960) ---
def ic_uterus(s, z, cy=700):
    o = lambda p: p
    body = "m 395 560 l 685 560 b 700 650 640 760 590 830 l 590 905 l 490 905 l 490 830 b 440 760 380 650 395 560 "
    fill(s, z, body, WH, FIN, 4); stroke(s, z, body, BLUE, 9, FIN, 5)
    fill(s + .3, z, "m 450 600 l 630 600 l 560 790 l 520 790 l 450 600 ", LB, FIN, 5)
    for sg in (1, -1):
        cx = 540 + sg * 0
        tube = f"m {540+sg*145} 575 b {540+sg*200} 520 {540+sg*260} 500 {540+sg*300} 540 b {540+sg*330} 570 {540+sg*330} 610 {540+sg*315} 640 "
        tube_back = f"b {540+sg*330} 610 {540+sg*330} 570 {540+sg*300} 540 b {540+sg*260} 500 {540+sg*200} 520 {540+sg*145} 575 "
        stroke(s + .2, z, tube + tube_back, BLUE, 9, FIN, 5)
        ov = circ(540 + sg * 285, 690, 42)
        fill(s + .45, z, ov, WH, FIN + POP, 4); stroke(s + .45, z, ov, BLUE, 9, FIN + POP, 5)
        if P.get("_ovum", True): fill(s + .9, z, circ(540 + sg * 285, 690, 16), ACC, FIN + POP, 6)

def ic_follicles(s, z, cy=700):
    card(s, z, 190, 470, 700, 460)
    k = 0
    for j in range(3):
        for i in range(4):
            cx, cyy = 300 + i * 160, 560 + j * 140; k += 1
            gone = k in (2, 3, 5, 7, 8, 10, 12)
            ex = FIN + r"\fscx0\fscy0\t(" + f"{150+k*40},{330+k*40}" + r",\fscx100\fscy100)"
            if gone: ex += r"\t(" + f"{FOL[0]},{FOL[0]+400}" + r",\1c" + LB + ")"
            ev(s, z, r"{\an5\p1\bord0\shad0\pos(" + f"{cx},{cyy}" + r")\1c" + ACC + ex + "}" + circ(44, 44, 44), 6)
    sfx(s + FOL[0] / 1000, "click", .25)
FOL = [1500]

def ic_bars(s, z, cy=700):
    card(s, z, 170, 450, 740, 500)
    txt(s + .2, z, 220, 510, e_title_bars, FE, 40, NAVY, 4, FIN)
    for i, (lab, h) in enumerate([("35", 260), ("38", 200), ("42", 130), ("45", 70)]):
        x = 260 + i * 160
        cb = ((ACC if i == 0 else col("FFE07A") if i == 1 else col("FFEDB3") if i == 2 else LB) if AKM else (BLUE if i == 0 else col("5B8DEF") if i == 1 else col("9AB8F2") if i == 2 else LB)); a0 = 250 + i * 150
        ev(s, z, r"{\an7\p1\bord0\shad0\pos(0,0)\1c" + cb + r"\clip(0,870,1080,870)\t(" + f"{a0},{a0+350}" + r",\clip(0," + str(870 - h) + r",1080,870))\fad(200,150)}" + rr(x, 870 - h, 100, h, 14), 6)
        txt(s, z, x + 50, 900, lab + " жаш", FBD, 28, GRY, 5, FIN)
e_title_bars = "Прогестерон"

def ic_months(s, z, cy=700):
    card(s, z, 100, 560, 880, 260)
    for i in range(6):
        x = 175 + i * 146
        txt(s, z, x, 625, f"{i+1}-ай", FE, 30, NAVY, 5, FIN)
        a = int(350 + i * 380)
        ev(s, z, r"{\an5\p1\bord5\shad0\1a&HFF&\3c" + LB + r"\pos(" + f"{x},{720}" + r")\fad(200,150)}" + circ(40, 40, 40), 5)
        ev(s, z, r"{\an5\p1\bord0\shad0\1c" + ACC + r"\pos(" + f"{x},{720}" + r")\fscx0\fscy0\t(" + f"{a},{a+180}" + r",\fscx110\fscy110)\t(" + f"{a+180},{a+260}" + r",\fscx100\fscy100)\fad(0,150)}" + circ(40, 40, 40), 6)
        ev(s, z, r"{\an5\p1\bord0\shad0\1c" + ON + r"\pos(" + f"{x},{722}" + r")\fscx0\fscy0\t(" + f"{a+100},{a+260}" + r",\fscx100\fscy100)\fad(0,150)}" + "m 0 20 l 10 10 l 20 21 l 42 0 l 52 10 l 20 42 ", 7)
        sfx(s + a / 1000, "click", .18, True)

def ic_doc(s, z, cy=700):
    x, y, w, h = 360, 470, 360, 470
    card(s, z, x, y, w, h, 28); stroke(s, z, rr(x, y, w, h, 28), BLUE, 7, FIN, 5)
    fill(s + .2, z, rr(x + 45, y + 55, 150, 22, 11), ACC, FIN, 6)
    fill(s + .2, z, rr(x + 280, y + 40, 14, 50, 6) + rr(x + 262, y + 58, 50, 14, 6), BLUE, FIN, 6)
    for i in range(5): fill(s + .3 + i * .08, z, rr(x + 45, y + 130 + i * 62, 270 - (i % 2) * 70, 16, 8), LB, FIN, 6)
    mx = r"\move(" + f"{-60},{-40},{60},{80},300,1600" + ")"
    ev(s + .3, z, r"{\an7\p1\bord11\shad0\1c" + WH + r"\1a&H60&\3c" + BLUE + mx + r"\fad(200,150)}" + circ(560, 690, 80) + line((617, 747), (680, 812)), 8)

def ic_heart(s, z, cy=700):
    hp = "m 540 600 b 540 520 410 480 380 590 b 360 680 470 760 540 840 b 610 760 720 680 700 590 b 670 480 540 520 540 600 "
    ev(s, z, r"{\an7\p1\bord0\shad0\pos(0,0)\1c" + WH + r"\fad(200,150)" + POP + "}" + hp, 4)
    ev(s, z, r"{\an7\p1\bord9\shad0\1a&HFF&\3c" + BLUE + r"\pos(0,0)\fad(200,150)" + POP + "}" + hp, 5)
    stroke(s + .4, z, line((300, 690), (430, 690), (470, 610), (520, 780), (565, 650), (600, 690), (780, 690)), BLUE, 8, r"\fad(200,150)\clip(0,0,300,1920)\t(0,700,\clip(0,0,1080,1920))", 6)

ICONS = {"uterus": ic_uterus, "follicles": ic_follicles, "bars": ic_bars, "months": ic_months, "doc": ic_doc, "heart": ic_heart}

def el_section(e):  # жарык сцена: 01 + аталыш + иконка
    s, z = e["s"], e["e"]; SCENES.append((s, z)); SECTIONS.append((s, e["n"], e["title"])); sfx(s, "whoosh", .2)
    section_header(s, z, e["n"], e["title"])
    if e.get("icon"):
        global e_title_bars; e_title_bars = e.get("icon_title", e_title_bars); FOL[0] = int(e.get("fade_ms", 1500)); ICONS[e["icon"]](s + .3, z)

def el_scene(e):  # жарык сцена: аталышсыз, иконка гана (бөлүм белгиси жогоруда кичине)
    s, z = e["s"], e["e"]; SCENES.append((s, z)); sfx(s, "whoosh", .18)
    global e_title_bars; e_title_bars = e.get("icon_title", e_title_bars); ICONS[e["icon"]](s + .2, z)

PIPR = (120, 190, 840, 600)
def el_list(e):  # видео карточкада + ылдыйда тизме бирден чыгат (акыркысы көк)
    s, z = e["s"], e["e"]; SCENES.append((s, z)); PIPS.append((s, z)); NOSUB.append((s, z)); sfx(s, "whoosh", .2)
    x, y, w, h = PIPR
    fill(s, z, rr(x, y + 16, w, h, 40), NAVY, r"\blur24\fad(200,150)\iclip(" + f"{x},{y},{x+w},{y+h}" + ")", 2, "D0")
    ev(s, z, r"{\an7\p1\bord" + ("7" if AKM else "8") + r"\shad0\1a&HFF&\3c" + (ACC if AKM else WH) + r"\pos(0,0)\fad(200,150)}" + rr(x, y, w, h, 40), 7)
    items = e["items"]; y0 = y + h + 50
    for i, it in enumerate(items):
        a = it["t"]; b = items[i + 1]["t"] if i + 1 < len(items) else z; yy = y0 + i * 112
        sfx(a, "pop", .22, True)
        bd = it.get("badge", f"{i+1:02d}"); fs = 44 if len(it["text"]) < 24 else 36
        if it.get("right"): fs = min(fs, 38)
        sh = r"\blur16"
        fill(a, z, rr(x, yy + 10, w, 92, 24), NAVY, sh + r"\fad(150,150)" + mv(0, 0, 0, 20, 220), 3, "E0")
        if AKM:  # активдүү — кочкул көк + сары номер; кийин — ак + сары сол тилке
            fill(a, b, rr(x, yy, w, 92, 24), NAVY, r"\fad(150,0)" + mv(0, 0, 0, 20, 220), 4)
            fill(b, z, rr(x, yy, w, 92, 24), WH, r"\fad(0,150)", 4)
            fill(b, z, rr(x, yy, 14, 92, 7), ACC, r"\fad(0,150)", 5)
            fill(a, b, rr(x + 20, yy + 18, 56, 56, 14), ACC, r"\fad(150,0)" + mv(0, 0, 0, 20, 220), 5)
            fill(b, z, rr(x + 20, yy + 18, 56, 56, 14), LB, r"\fad(0,150)", 5)
            txt(a, b, x + 48, yy + 46, bd, FE, 28, ON, 5, r"\fad(150,0)" + mv(x + 48, yy + 46, 0, 20, 220))
            txt(b, z, x + 48, yy + 46, bd, FE, 28, NAVY, 5, r"\fad(0,150)")
            txt(a, b, x + 100, yy + 46, it["text"], FE, fs, WH, 4, r"\fad(150,0)" + mv(x + 100, yy + 46, 0, 20, 220))
            txt(b, z, x + 100, yy + 46, it["text"], FE, fs, NAVY, 4, r"\fad(0,150)")
            if it.get("right"):  # оң жакта сары плашка (мисалы, текшерүү ыкмасы)
                rt = it["right"]; pw = tw(rt, FE, 28) + 44; ra = a + it.get("right_dt", .35)
                fill(ra, z, rr(x + w - 22 - pw, yy + 21, pw, 50, 25), ACC, r"\fad(150,150)" + mv(0, 0, 30, 0, 200), 6)
                txt(ra, z, x + w - 22 - pw / 2, yy + 46, rt, FE, 28, ON, 5, r"\fad(150,150)" + mv(x + w - 22 - pw / 2, yy + 46, 30, 0, 200), 7)
                sfx(ra, "click", .18, True)
            continue
        # көк (активдүү) → ак
        fill(a, b, rr(x, yy, w, 92, 24), BLUE, r"\fad(150,0)" + mv(0, 0, 0, 20, 220), 4)
        fill(b, z, rr(x, yy, w, 92, 24), WH, r"\fad(0,150)", 4)
        fill(a, b, rr(x + 20, yy + 18, 56, 56, 14), WH, r"\fad(150,0)" + mv(0, 0, 0, 20, 220), 5)
        fill(b, z, rr(x + 20, yy + 18, 56, 56, 14), BLUE, r"\fad(0,150)", 5)
        txt(a, b, x + 48, yy + 46, bd, FE, 28, BLUE, 5, r"\fad(150,0)" + mv(x + 48, yy + 46, 0, 20, 220))
        txt(b, z, x + 48, yy + 46, bd, FE, 28, WH, 5, r"\fad(0,150)")
        txt(a, b, x + 100, yy + 46, it["text"], FE, fs, WH, 4, r"\fad(150,0)" + mv(x + 100, yy + 46, 0, 20, 220))
        txt(b, z, x + 100, yy + 46, it["text"], FE, fs, NAVY, 4, r"\fad(0,150)")

def el_chips(e):  # видеонун үстүндө ылдыйда плашкалар (тигинен же "row": true — бир катарда)
    s, z = e["s"], e["e"]; items = e["items"]; y = e.get("y", 1400); row = e.get("row")
    ws_ = [tw(it["text"], FE, 42) + 130 for it in items]; xx = 540 - (sum(ws_) + 20 * (len(ws_) - 1)) / 2
    for i, it in enumerate(items):
        a = it["t"]; tx = it["text"]; w = ws_[i]; cx = (xx + w / 2) if row else 540; yy = y if row else y + i * 108
        if row: xx += w + 20
        sfx(a, "pop", .2, True)
        fill(a, z, rr(cx - w/2, yy + 10, w, 88, 44), NAVY, r"\blur14\fad(150,150)", 3, "C0")
        fill(a, z, rr(cx - w/2, yy, w, 88, 44), NAVY if AKM else WH, r"\fad(150,150)" + mv(0, 0, 0, 24, 220), 4)
        if AKM: ev(a, z, r"{\an5\p1\bord0\shad0\1c" + ACC + r"\fad(150,150)" + mv(cx - w/2 + 50, yy + 44, 0, 24, 220) + POP + "}" + circ(15, 15, 15), 5)
        else: ev(a, z, r"{\an5\p1\bord5\shad0\1a&HFF&\3c" + BLUE + r"\pos(" + f"{cx - w/2 + 50:.0f},{yy+44}" + r")\fad(150,150)}" + circ(18, 18, 18), 5)
        txt(a, z, cx - w/2 + 92, yy + 45, tx, FE, 42, WH if AKM else NAVY, 4, r"\fad(150,150)" + mv(cx - w/2 + 92, yy + 45, 0, 24, 220))

# --- ыкма иконкалары (cx, cy борбору, ~130px) ---
def _arc(cx, cy, r, a0, a1, n=4):  # жаа (артка кайтуучу ачык сызык)
    pts = [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    return line(*pts)
def mi_probe(s, z, cx, cy):   # УЗИ датчиги + толкундар
    stroke(s, z, rr(cx - 28, cy - 80, 56, 90, 22), NAVY, 8, FIN, 6)
    fill(s, z, rr(cx - 46, cy + 4, 92, 30, 12), ACC, FIN, 6); stroke(s, z, rr(cx - 46, cy + 4, 92, 30, 12), NAVY, 8, FIN, 7)
    for k, r in enumerate([34, 56, 78]):
        stroke(s + .2 + k * .15, z, _arc(cx, cy + 20, r, 55, 125, 6), NAVY, 7, FIN, 6)
def mi_ring(s, z, cx, cy):    # томография (шакек + стол)
    stroke(s, z, circ(cx, cy - 15, 68), NAVY, 9, FIN, 6); fill(s, z, circ(cx, cy - 15, 40), ACC, FIN, 6); stroke(s, z, circ(cx, cy - 15, 40), NAVY, 8, FIN, 7)
    stroke(s + .2, z, line((cx - 95, cy + 72), (cx + 95, cy + 72)), NAVY, 9, FIN, 6); stroke(s + .2, z, line((cx - 60, cy + 72), (cx - 60, cy + 95)) + line((cx + 60, cy + 72), (cx + 60, cy + 95)), NAVY, 7, FIN, 6)
def mi_xray(s, z, cx, cy):    # рентген (алкак + кабыргалар)
    stroke(s, z, rr(cx - 62, cy - 80, 124, 160, 16), NAVY, 8, FIN, 6)
    fill(s + .15, z, rr(cx - 5, cy - 62, 10, 124, 5), ACC, FIN, 6)
    for k in range(4):
        yy = cy - 45 + k * 30
        stroke(s + .2 + k * .08, z, _arc(cx - 8, yy + 26, 42, 200, 255, 3) + _arc(cx + 8, yy + 26, 42, 285, 340, 3), NAVY, 7, FIN, 6)
def mi_scope(s, z, cx, cy):   # эндоскоп/гастроскоп (ийри түтүк + линза)
    p = [(cx - 70, cy - 70), (cx - 70, cy - 10), (cx - 20, cy + 10), (cx + 20, cy - 20), (cx + 60, cy - 10), (cx + 60, cy + 40)]
    stroke(s, z, line(*p), NAVY, 10, r"\fad(200,150)\clip(0,0,0,1920)\t(0,600,\clip(0,0,1080,1920))", 6)
    fill(s, z, rr(cx - 90, cy - 105, 40, 44, 10), ACC, FIN, 6); stroke(s, z, rr(cx - 90, cy - 105, 40, 44, 10), NAVY, 7, FIN, 7)
    fill(s + .5, z, circ(cx + 60, cy + 58, 20), ACC, FIN, 7); stroke(s + .5, z, circ(cx + 60, cy + 58, 20), NAVY, 7, FIN, 8)
def mi_vessel(s, z, cx, cy):  # ангиография (бутактуу тамыр)
    stroke(s, z, line((cx, cy + 90), (cx, cy + 10), (cx - 55, cy - 50), (cx - 70, cy - 90)), NAVY, 9, r"\fad(200,150)\clip(0,0,1080,1920)", 6)
    stroke(s + .2, z, line((cx, cy + 10), (cx + 45, cy - 40), (cx + 70, cy - 85)) + line((cx - 55, cy - 50), (cx - 20, cy - 90)) + line((cx + 45, cy - 40), (cx + 85, cy - 30)), NAVY, 7, FIN, 6)
    fill(s + .45, z, circ(cx, cy + 10, 14), ACC, FIN, 7)
MICON = {"probe": mi_probe, "ring": mi_ring, "xray": mi_xray, "scope": mi_scope, "vessel": mi_vessel}

def el_method(e):  # жарык сцена: ОРГАН (чоң) + ыкмалардын карточкалары бирден чыгат
    s, z = e["s"], e["e"]; SCENES.append((s, z)); sfx(s, "whoosh", .18)
    txt(s + .15, z, 540, 330, e.get("label", "ОРГАН"), FE, 30, GRY, 5, FIN + mv(540, 330, 0, 20, 300))
    org = e["organ"]; fs = min(86, int(86 * 900 / max(tw(org, FBK, 86), 1)))
    txt(s + .2, z, 540, 420, org, FBK, fs, NAVY, 5, FIN + mv(540, 420, 0, 30, 300))
    fill(s + .45, z, rr(490, 420 + fs * .62, 100, 10, 5), ACC, r"\fad(0,150)\fscx0\t(0,300,\fscx100)", 6)
    ms = e["methods"]; n = len(ms); cw, ch, gap = (300 if n < 3 else 280), 330, 26
    x0 = 540 - (n * cw + (n - 1) * gap) / 2; y0 = 600
    for i, m in enumerate(ms):
        a = m["t"]; b = ms[i + 1]["t"] if i + 1 < n else z; x = x0 + i * (cw + gap)
        sfx(a, "pop", .22, True)
        card(a, z, x, y0, cw, ch, 32, r"\fad(150,150)" + mv(0, 0, 0, 30, 250), 3)
        ev(a, b, r"{\an7\p1\bord6\shad0\1a&HFF&\3c" + ACC + r"\pos(0,0)\fad(150,0)}" + rr(x, y0, cw, ch, 32), 5)
        MICON[m["icon"]](a + .1, z, x + cw / 2, y0 + 140)
        lb = m["text"]; lf = min(36, int(36 * (cw - 30) / max(tw(lb, FE, 36), 1)))
        txt(a + .15, z, x + cw / 2, y0 + ch - 48, lb, FE, lf, NAVY, 5, FIN)

EL = {"method": el_method, "hook": el_hook, "section": el_section, "scene": el_scene, "list": el_list, "chips": el_chips}
for e in P["items"]: EL[e["type"]](e)

def inany(x, rngs): return any(a <= x < b for a, b in rngs)

# --- бөлүм белгиси (видеонун үстүндө, сол жакта жогоруда) ---
secs = sorted(SECTIONS)
for i, (s, n, title) in enumerate(secs):
    a = s; b = secs[i + 1][0] if i + 1 < len(secs) else END
    ttl = title.replace("\\N", " "); w = tw(ttl, FE, 26) + 150
    # көрүнүүчү аралыктар: сценалардан тышкары
    cuts = sorted([(x, y) for x, y in SCENES if y > a and x < b]); cur = a; parts = []
    for x, y in cuts:
        if x > cur: parts.append((cur, x))
        cur = max(cur, y)
    if cur < b: parts.append((cur, b))
    for p, q in parts:
        if q - p < .3: continue
        fill(p, q, rr(40, 192, w, 56, 28), NAVY, r"\blur12\fad(200,150)", 3, "D0")
        fill(p, q, rr(40, 186, w, 56, 28), NAVY if AKM else WH, r"\fad(200,150)", 4)
        fill(p, q, circ(72, 214, 18), ACC, r"\fad(200,150)", 5)
        txt(p, q, 72, 215, f"{n:02d}", FE, 18, ON, 5, r"\fad(200,150)", 6)
        txt(p, q, 102, 215, ttl, FE, 26, WH if AKM else NAVY, 4, r"\fad(200,150)", 6)
        for k in range(3): fill(p, q, rr(40 + w - 66 + k * 16, 210, 10 if k else 18, 8, 4), ACC if k == 0 else (col("5A6B88") if AKM else LB), r"\fad(200,150)", 5)

# ---------------- СУБТИТР: 2 сап, айтылган — толук, айтыла элек — тунук, ачкыч сөз көк плашкада ----------------
ws = words; blocks, cur = [], []
for i, w in enumerate(ws):
    if cur and len(" ".join(x["w"] for x in cur + [w])) > 26: blocks.append(cur); cur = []
    cur.append(w)
    gap = ws[i + 1]["s"] - w["e"] if i + 1 < len(ws) else 9
    if gap > .45 or w["w"][-1:] in ".!?": blocks.append(cur); cur = []
if cur: blocks.append(cur)
FS = 60
for b in blocks:
    s0 = b[0]["s"]
    if inany(s0, NOSUB): continue
    light = inany(s0, SCENES); yb = SUBY_LIGHT if light else P.get("sub_y", 1250)
    full = " ".join(x["w"] for x in b)
    if len(full) > 15 and len(b) > 1:  # 2 сапка бөл (тең)
        best = min(range(1, len(b)), key=lambda k: abs(len(" ".join(x["w"] for x in b[:k])) - len(" ".join(x["w"] for x in b[k:]))))
        rows = [b[:best], b[best:]]
    else: rows = [b]
    fs = min(FS, min(int(FS * 900 / max(tw(" ".join(x["w"] for x in r), FE, FS), 1)) for r in rows))
    sp = fs * .3; pos = {}
    for ri, r in enumerate(rows):
        tot = sum(tw(x["w"], FE, fs) for x in r) + sp * (len(r) - 1); x = 540 - tot / 2
        yy = yb + (ri - (len(rows) - 1) / 2) * fs * 1.2
        for w in r: wd = tw(w["w"], FE, fs); pos[id(w)] = (x, wd, yy); x += wd + sp
    base = WH if not light else NAVY
    for j, w in enumerate(b):
        s = w["s"]; nxt = ws.index(w) + 1
        e = b[j + 1]["s"] if j + 1 < len(b) else min(w["e"] + .3, ws[nxt]["s"] if nxt < len(ws) else 1e9)
        if e - s < .02: continue
        for k, x_ in enumerate(b):
            x, wd, yy = pos[id(x_)]; said = k <= j
            if x_["k"] and said:
                fill(s, e, rr(x - 12, yy - fs * .6, wd + 24, fs * 1.16, 10), ACC, (r"\fscx0\t(0,120,\fscx100)" if k == j else ""), 9)
                c, a = ON, "00"
            else:
                c, a = base, ("00" if said else ("80" if not light else "A8"))
            sh = r"\shad0" if light or (x_["k"] and said) else r"\shad2\4c&H1A1A1A&\4a&HA0&"
            ev(s, e, r"{\an4\fn" + FE + r"\fs" + str(int(fs * FSK)) + r"\bord0" + sh + r"\1c" + c + r"\1a&H" + a + r"&\pos(" + f"{x:.0f},{yy:.0f}" + ")}" + x_["w"], 10)

# ---------------- ФОН PNG + МАСКА ----------------
def make_bg(p):
    W, H = 1080, 1920; im = Image.new("RGB", (W, H)); px = im.load()
    for y in range(H):
        v = y / H; c = (int(252 - 8 * v), int(249 - 10 * v), int(242 - 16 * v)) if AKM else (int(250 - 18 * v), int(252 - 12 * v), 255)
        for x in range(W): px[x, y] = c
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for cx, cy, r in [(980, 260, 260), (80, 1250, 330), (900, 1700, 220)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 226, 120, 55) if AKM else (205, 222, 248, 110))
    im = Image.alpha_composite(im.convert("RGBA"), ov.filter(ImageFilter.GaussianBlur(4)))
    d = ImageDraw.Draw(im); random.seed(3)
    for x, y in [(900, 420), (150, 520), (960, 1050), (120, 1500), (860, 1420), (600, 1780), (330, 1150), (720, 330)]:
        if AKM: d.ellipse([x - 9, y - 9, x + 9, y + 9], outline=(27, 58, 107), width=3)
        else: d.line([x - 12, y, x + 12, y], fill=(190, 208, 238), width=3); d.line([x, y - 12, x, y + 12], fill=(190, 208, 238), width=3)
    im.convert("RGB").save(p)
def make_mask(p, w, h, r):
    m = Image.new("L", (w * 2, h * 2), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w * 2 - 1, h * 2 - 1], r * 2, fill=255)
    m.resize((w, h), Image.LANCZOS).save(p)
bgp = here("klinika_bg.png"); make_bg(bgp)
x, y, w, h = PIPR; mkp = here("klinika_mask.png"); make_mask(mkp, w, h, 40)

# ---------------- vf.txt ----------------
ch = []; cur = "v0"; n = 0
ch.append("[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,split=2[v0][pipsrc]")
for f in P.get("fx", []):
    n += 1; en = f"between(t\\,{f['s']}\\,{f['e']})"; k = f.get("k", 1.12)
    ch.append(f"[{cur}]split[a{n}][b{n}];[b{n}]crop=iw/{k}:ih/{k},scale=1080:1920[z{n}];[a{n}][z{n}]overlay=0:0:enable='{en}'[v{n}]"); cur = f"v{n}"
sc = sorted(SCENES)
if sc:
    ch.append(f"movie={bgp}:loop=0,setpts=N/30/TB,format=yuv420p,split={len(sc)}" + "".join(f"[bg{i}]" for i in range(len(sc))))
    for i, (a, b) in enumerate(sc):
        n += 1
        prev_light = any(abs(b2 - a) < .05 for a2, b2 in sc)   # мурунку да жарык сцена болсо — жылбайт
        xe = "0" if prev_light else f"if(lt(t\\,{a+0.3:.2f})\\,1080*pow(1-(t-{a:.2f})/0.3\\,2)\\,0)"
        xy = f"x=0:y='{xe.replace('1080', '1920')}'" if AKM else f"x='{xe}':y=0"
        ch.append(f"[{cur}][bg{i}]overlay={xy}:shortest=1:enable='between(t\\,{a}\\,{b})'[v{n}]"); cur = f"v{n}"
if PIPS:
    fy = P.get("face_y", 120); ch_h = int(1080 * h / w)
    ch.append(f"[pipsrc]crop=1080:{ch_h}:0:{fy},scale={w}:{h},format=yuva420p[pc0];movie={mkp}:loop=0,setpts=N/30/TB,format=gray,scale={w}:{h}[mk];[pc0][mk]alphamerge,split={len(PIPS)}" + "".join(f"[pc{i+1}]" for i in range(len(PIPS))))
    for i, (a, b) in enumerate(PIPS):
        n += 1; ch.append(f"[{cur}][pc{i+1}]overlay={x}:{y}:shortest=1:enable='between(t\\,{a}\\,{b})'[v{n}]"); cur = f"v{n}"
else:
    ch.append("[pipsrc]nullsink")
ch.append(f"[{cur}]subtitles={here('subs.ass')}:fontsdir={FD}[v]")
keep, last = [], -9
for (a, nm, vol, grp) in sorted(SFX):
    if grp or a - last >= 1.5:
        keep.append((a, nm, vol))
        if not grp: last = a
au = ["[0:a]loudnorm=I=-14:TP=-1.5[a0]"]
for i, (a, nm, vol) in enumerate(keep):
    ms = int(a * 1000); au.append(f"amovie={SFXD}/{nm}.wav,adelay={ms}|{ms},volume={vol}[s{i}]")
au.append("[a0]" + "".join(f"[s{i}]" for i in range(len(keep))) + f"amix=inputs={len(keep)+1}:normalize=0:duration=first,alimiter=limit=0.95[a]")
open(here("vf.txt"), "w").write(";\n".join(ch + au) + "\n")
H = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
     "[V4+ Styles]", "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
     f"Style: D,{FE},60,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1", "",
     "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
open(here("subs.ass"), "w", encoding="utf-8").write("\n".join(H + L) + "\n")
print("ok:", here("subs.ass"), "+", here("vf.txt"), "|", len(L), "элемент,", len(keep), "үн")
