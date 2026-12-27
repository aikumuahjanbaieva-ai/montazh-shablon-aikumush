# -*- coding: utf-8 -*-
# grafika.py — монтаждын бардык графикасы бир файлда (1080x1920).
# Колдонуу:  python3 grafika.py plan.json
#   → subs.ass (бардык графика) + vf.txt (видео эффекттер: zoom / bw / blur / scene)
# Рендер:   ffmpeg -i cut.mp4 -filter_complex_script vf.txt -map "[v]" -map "[a]" -c:v libx264 -crf 19 -pix_fmt yuv420p -c:a aac out.mp4
# plan.json үлгүсү — qadam-3.md. Шрифттер жок болсо өзү жүктөйт (баары акысыз, OFL).
import json, os, sys, subprocess, math

P = json.load(open(sys.argv[1], encoding="utf-8"))
NEONSTYLE = P.get("style") == "neon"
# неон түстөрү: "palette":"teal" — клиника түстөрү (бирюза/деңиз-көк/жалбыз), демейки — көк + сары
NPAL = {"c1": "3C8CFF", "c2": "62DCFF", "c3": "E6FAFF", "sub": "5EC8FF", "y1": "FF9F1A", "y2": P.get("accent", "FFD23F"), "y3": "FFF6CC",
        "line": "E3B865", "bg": (4, 22, 14, 52, 42, 120), "star": (170, 215, 255)}
if P.get("palette") == "teal":
    NPAL.update({"c1": "1FA3A8", "c2": "5FE0D2", "c3": "E8FFFB", "sub": "7FE3D6", "y1": "2F7FD0", "y2": "6FB6FF", "y3": "E6F3FF",
                 "line": "6FD9C8", "bg": (2, 8, 24, 92, 34, 96), "star": (170, 240, 230)})
NPAL.update(P.get("neon_colors", {}))   # көк неон стили: толук экран иконкалар + жумшак субтитр
OUT = os.path.dirname(os.path.abspath(sys.argv[1]))   # subs.ass, vf.txt — plan.json жанында
def here(f): return f if os.path.isabs(f) else os.path.join(OUT, f)
FD = os.path.expanduser(P.get("fonts", "~/.fonts"))
FONTS = {
    "Montserrat-Black.ttf": "https://raw.githubusercontent.com/JulietaUla/Montserrat/master/fonts/ttf/Montserrat-Black.ttf",
    "FiraSansExtraCondensed-Black.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/firasansextracondensed/FiraSansExtraCondensed-Black.ttf",
    "FiraSans-ExtraBold.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/firasans/FiraSans-ExtraBold.ttf",
    "FiraSans-Medium.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/firasans/FiraSans-Medium.ttf",
}
os.makedirs(FD, exist_ok=True)
for f, u in FONTS.items():
    if not os.path.exists(os.path.join(FD, f)):
        subprocess.run(["curl", "-sfL", "-o", os.path.join(FD, f), u])
try:
    from PIL import ImageFont
    _FC = {}
    def tw(text, fn, size):  # тексттин туурасы, px
        k = (fn, size)
        if k not in _FC:
            f = ImageFont.truetype(os.path.join(FD, fn), size); a, d = f.getmetrics()
            _FC[k] = (f, size / (a + d))  # libass өлчөмү ascent+descent боюнча
        f, r = _FC[k]; return f.getlength(text) * r
except Exception:
    def tw(text, fn, size): return len(text) * size * (0.45 if "Condensed" in fn else 0.62)

# ---- Үн эффекттери: ffmpeg өзү жасайт (чет файл, лицензия керек эмес) ----
SFXD = os.path.expanduser("~/.cache/montazh-sfx"); os.makedirs(SFXD, exist_ok=True)
FF = P.get("ffmpeg", "ffmpeg")
SFX_RECIPE = {
    "whoosh": ("anoisesrc=d=0.6:c=pink:a=0.9", "highpass=f=300,lowpass=f=5000,afade=t=in:d=0.35:curve=exp,afade=t=out:st=0.35:d=0.25,volume=1.2"),
    "pop":    ("aevalsrc='0.9*sin(2*PI*t*(500+900*exp(-40*t)))*exp(-28*t)':d=0.18:s=48000", "anull"),
    "click":  ("aevalsrc='0.8*(random(0)*2-1)*exp(-260*t)+0.5*sin(2*PI*2400*t)*exp(-180*t)':d=0.05:s=48000", "highpass=f=1500"),
    "thud":   ("aevalsrc='0.95*sin(2*PI*t*(70+90*exp(-25*t)))*exp(-9*t)+0.35*(random(0)*2-1)*exp(-40*t)':d=0.45:s=48000", "lowpass=f=3000"),
    "ding":   ("aevalsrc='0.5*sin(2*PI*1320*t)*exp(-12*t)+0.35*sin(2*PI*1980*t)*exp(-14*t)':d=0.5:s=48000", "anull"),
    "tick":   ("aevalsrc='0.5*sin(2*PI*t*1800)*exp(-120*t)':d=0.04:s=48000", "anull"),
}
for nm, (src, af) in SFX_RECIPE.items():
    f = os.path.join(SFXD, nm + ".wav")
    if not os.path.exists(f):
        subprocess.run([FF, "-y", "-loglevel", "error", "-f", "lavfi", "-i", src, "-af", af, "-ar", "48000", "-ac", "2", f])
SFX = []   # (убакыт, үн, катуулук, топ)
def sfx(at, nm, vol=0.25, grp=False): SFX.append((max(0, at), nm, vol, grp))

FB, FC, FX, FM = "Montserrat Black", "Fira Sans Extra Condensed Black", "Fira Sans ExtraBold", "Fira Sans Medium"
FILE = {FB: "Montserrat-Black.ttf", FC: "FiraSansExtraCondensed-Black.ttf", FX: "FiraSans-ExtraBold.ttf", FM: "FiraSans-Medium.ttf"}
def col(h):
    h = h.lstrip("#"); return f"&H{h[4:6]}{h[2:4]}{h[0:2]}&".upper()
AC = col(P.get("accent", "FFD23F")); WH = "&HFFFFFF&"; DK = "&H0D0C0C&"; GL = "&H141414&"; GR = "&H9A9A9A&"
_h = P.get("accent", "FFD23F").lstrip("#"); _lum = (0.299*int(_h[0:2],16) + 0.587*int(_h[2:4],16) + 0.114*int(_h[4:6],16)) / 255
ON = DK if _lum > 0.6 else WH   # акцент плашкасындагы тексттин түсү (ачык акцентте — кара, күңүрттө — ак)
# Коопсуз зона (Instagram): x 48–1032, y 116–1545; y>1095 болсо оң жакта иконкалар → x ≤ 887
CX = P.get("cx", 540 if P.get("style") == "neon" else 468)  # neon: экрандын так ортосу
ZY = 1250         # плашкалар зонасынын ортосу (бет менен субтитрдин ортосу)
SUBY = 1500       # субтитр
def t(x): x = max(0, x); return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
L = []
def ev(s, e, tx, ly=1):
    L.append(f"Dialogue: {ly},{t(s)},{t(e)},D,,0,0,0,,{tx}")
def rr(w, h, r):  # скругленный тик бурчтук (саат жебеси боюнча)
    r = min(r, w / 2, h / 2); k = r * 0.45; w, h = round(w), round(h)
    return (f"m {r:.0f} 0 l {w-r:.0f} 0 b {w-k:.0f} 0 {w} {k:.0f} {w} {r:.0f} l {w} {h-r:.0f} b {w} {h-k:.0f} {w-k:.0f} {h} {w-r:.0f} {h} "
            f"l {r:.0f} {h} b {k:.0f} {h} 0 {h-k:.0f} 0 {h-r:.0f} l 0 {r:.0f} b 0 {k:.0f} {k:.0f} 0 {r:.0f} 0")
def rr_rev(x, y, w, h, r):  # тешик үчүн — тескери багытта
    k = r * 0.45
    return (f"m {x+r} {y} b {x+k} {y} {x} {y+k} {x} {y+r} l {x} {y+h-r} b {x} {y+h-k} {x+k} {y+h} {x+r} {y+h} "
            f"l {x+w-r} {y+h} b {x+w-k} {y+h} {x+w} {y+h-k} {x+w} {y+h-r} l {x+w} {y+r} b {x+w} {y+k} {x+w-k} {y} {x+w-r} {y} l {x+r} {y}")
def circ(r):
    k = r * 0.552; d = 2 * r
    return f"m {r} 0 b {r+k:.0f} 0 {d} {r-k:.0f} {d} {r} b {d} {r+k:.0f} {r+k:.0f} {d} {r} {d} b {r-k:.0f} {d} 0 {r+k:.0f} 0 {r} b 0 {r-k:.0f} {r-k:.0f} 0 {r} 0"
CHECK = "m 0 22 l 10 12 l 22 24 l 46 0 l 56 10 l 22 44"
ARROW = "m 0 0 l 0 70 l 18 54 l 30 82 l 42 76 l 30 50 l 54 50"   # курсор
SEND = "m 0 0 l 44 22 l 0 44 l 6 22"
def shape(cx, cy, path, c, extra="", a="00"):  # \an5 — борборунан
    return r"{\an5\p1\bord0\shad0\pos(" + f"{cx:.0f},{cy:.0f}" + r")\1c" + c + r"\1a&H" + a + "&" + extra + "}" + path
def text(cx, cy, s, font, size, c=WH, extra="", an=5):
    sh = r"\shad0" if c in (DK, ON) and c != WH else r"\shad3\4c&H000000&\4a&H40&"
    return r"{\an" + str(an) + r"\fn" + font + r"\fs" + str(size) + r"\bord0" + sh + r"\pos(" + f"{cx:.0f},{cy:.0f}" + r")\1c" + c + extra + "}" + s
POP = r"\fscx90\fscy90\t(0,420,0.5,\fscx100\fscy100)"   # жумшак (резкий эмес) пайда болуу
IN = r"\fad(320,320)"
def up(d=40): return ""  # орун үчүн (move колдонулат)
def mv(cx, cy, dy=50, dur=220): return r"\move(" + f"{cx:.0f},{cy+dy:.0f},{cx:.0f},{cy:.0f},0,{dur}" + ")"
def glass(s, e, cx, cy, w, h, r=30, ly=2, extra=IN, c=GL, a="30"):
    ev(s, e, r"{\an5\p1\bord0\shad0" + mv(cx, cy) + r"\1c" + c + r"\1a&H" + a + "&" + extra + "}" + rr(w, h, r), ly)

words = json.load(open(here(P.get("words", "words.json")), encoding="utf-8"))
for w in words:
    w["k"] = "*" in w["w"]; w["w"] = w["w"].replace("*", "").strip(); w["w"] = w["w"] if NEONSTYLE else w["w"].upper()
END = words[-1]["e"] + 0.4 if words else P.get("duration", 10)
busy_sub = []  # субтитр жок убакыттар

# ---------------- 1. ЗАСТАВКА (бүт экран жабылат, эшик сыяктуу ачылат) ----------------
it = P.get("intro")
T0 = 0
if it:
    T = min(it.get("dur", 2.8), END); T0 = T; o0, o1 = int((T - .4) * 1000), int(T * 1000)
    def U(x, y, st=0, d=-1): return r"\move(" + f"{x:.0f},{y:.0f},{x:.0f},{y + d*1000:.0f},{o0-int(st*1000)},{o1-int(st*1000)}" + ")"
    ev(0, T, r"{\an7\p1\bord0\shad0\1c" + DK + U(0, 0) + "}m 0 0 l 1080 0 1080 961 0 961", 20)
    ev(0, T, r"{\an7\p1\bord0\shad0\1c" + DK + U(0, 960, 0, 1) + "}m 0 0 l 1080 0 1080 960 0 960", 20)
    ev(0, T, r"{\an7\p1\bord0\shad0\1c" + AC + U(0, 949) + "}m 0 0 l 1080 0 1080 12 0 12", 21)
    ev(0, T, r"{\an7\p1\bord0\shad0\1c" + AC + U(0, 960, 0, 1) + "}m 0 0 l 1080 0 1080 12 0 12", 21)
    lines = [x.upper() for x in it["lines"]]
    bigs = lines[:-1] if len(lines) > 1 else lines
    hs = [min(300, int(900 / max(tw(x, FILE[FC], 100) / 100, .1))) for x in bigs]
    y = 925 - sum(hs)
    if it.get("tag"):
        tg = it["tag"].upper(); w = tw(tg, FILE[FX], 40) + 60
        ev(.05, T, r"{\an7\p1\bord0\shad0\1c" + AC + r"\fad(150,0)" + U(120, y - 110, .05) + "}" + rr(w, 70, 35), 22)
        ev(.05, T, r"{\an4\fn" + FX + r"\fs40\bord0\shad0\1c" + ON + r"\fad(150,0)" + U(150, y - 74, .05) + "}" + tg, 23)
    d = .15
    for i, ln in enumerate(lines):
        big = i < len(lines) - 1 or len(lines) == 1
        fn = FC if big else FB
        fs = min(300 if big else 90, int((900 if big else 820) / max(tw(ln, FILE[fn], 100) / 100, .1)))
        last = i == len(lines) - 1 and len(lines) > 1
        if last:  # акыркы сап — ак плашкада (жиктен ылдый)
            y = 1000; fs = min(110, int(820 / max(tw(ln, FILE[fn], 100) / 100, .1)))
            w = tw(ln, FILE[fn], fs) + 70; h = fs * 1.35
            ev(d, T, r"{\an7\p1\bord0\shad0\1c" + WH + r"\fscx0\t(0,200,\fscx100)" + U(120, y, d, 1 if y > 960 else -1) + "}" + rr(w, h, 22), 22)
            ev(d + .1, T, r"{\an4\fn" + fn + r"\fs" + str(fs) + r"\bord0\shad0\1c" + DK + r"\alpha&HFF&\t(0,100,\alpha&H00&)" + U(155, y + h / 2, d + .1, 1 if y > 960 else -1) + "}" + ln, 23)
        else:
            num = it.get("count") and ln.split()[0].isdigit() and i == 0
            c = AC if i % 2 == 0 else WH
            if num:  # сан 0дон санап чыгат
                n = int(ln.split()[0]); rest = ln[len(ln.split()[0]):]
                for k in range(11):
                    a = d + k * .05; b = a + .05 if k < 10 else T
                    ev(a, b, r"{\an4\fn" + fn + r"\fs" + str(fs) + r"\bord0\shad0" + U(120, y + fs * .5, a, 1 if y > 960 else -1) + "}" + r"{\1c" + AC + "}" + str(round(n * k / 10)) + r"{\1c" + WH + "}" + rest, 23)
                d += .55
            else:
                ev(d, T, r"{\an4\fn" + fn + r"\fs" + str(fs) + r"\bord0\shad0\1c" + c + r"\alpha&HFF&\t(0,90,\alpha&H00&)\fscx120\fscy120\t(0,160,\fscx100\fscy100)" + U(120, y + fs * .5, d, 1 if y > 960 else -1) + "}" + ln, 23)
            y += fs * 1.0
        d += .35
    sfx(0.02, "thud", .3); sfx(T - .45, "whoosh", .3)
    busy_sub.append((0, T))

# ---------------- 2. ПРОГРЕСС-ЛИНИЯ ----------------
if P.get("progress", True):
    py, pw, ph, pc = (200, 960, 4, col(NPAL["line"])) if NEONSTYLE else (1562, 820, 8, AC)
    ev(T0, END, r"{\an7\p1\bord0\shad0\pos(60," + str(py) + r")\1c" + WH + r"\1a&HB0&}" + rr(pw, ph, ph / 2), 3)
    ev(T0, END, r"{\an7\p1\bord0\shad0\pos(60," + str(py) + r")\1c" + pc + r"\fscx0\t(0," + str(int((END - T0) * 1000)) + r",\fscx100)}" + rr(pw, ph, ph / 2), 4)

# ---------------- 3. ЭЛЕМЕНТТЕР ----------------
SCN = []  # толук экран сценалары (видео терезеге кирет)
def el_title(e):  # кичине / ЧОҢ / кичине
    s, z = e["s"], e["e"]; sfx(s + .1, "whoosh", .2); cy = e.get("y", ZY)
    big = e["big"].upper(); fs = min(150, int(780 / max(tw(big, FILE[FC], 100) / 100, .1)))
    if e.get("small"):
        ev(s, z, text(CX, cy - fs * .66, e["small"].upper(), FX, 46, WH, IN + mv(CX, cy - fs * .62, 30)), 6)
    ev(s + .12, z, text(CX, cy, big, FC, fs, AC if e.get("accent", True) else WH, r"\shad3\4a&H80&" + IN + POP + r"\pos(" + f"{CX},{cy}" + ")"), 6)
    if e.get("under"):
        ev(s + .3, z, text(CX, cy + fs * .62, e["under"].upper(), FX, 40, WH, IN + mv(CX, cy + fs * .62, 30)), 6)
def el_counter(e):  # «01/05» + жазуу
    s, z = e["s"], e["e"]; sfx(s, "pop", .25); cy = e.get("y", ZY)
    lab = f'{e["n"]:02d} / {e["of"]:02d}'; w = tw(lab, FILE[FX], 36) + 44
    ev(s, z, shape(CX, cy - 85, rr(w, 54, 27), AC, IN + POP), 6)
    ev(s, z, text(CX, cy - 85, lab, FX, 36, ON, IN + POP + r"\pos(" + f"{CX},{cy-85}" + ")"), 7)
    tx = e["text"].upper(); fs = min(110, int(800 / max(tw(tx, FILE[FC], 100) / 100, .1)))
    ev(s + .15, z, text(CX, cy + 10, tx, FC, fs, WH, r"\shad4\4a&H70&" + IN + mv(CX, cy + 10, 40)), 6)
def el_chips(e):  # плашкалар бирден чыгат (2 тилке)
    s, z = e["s"], e["e"]; sfx(s, "pop", .22); items = [x.upper() for x in e["items"]][:6]
    rows = math.ceil(len(items) / 2); cy0 = e.get("y", ZY) - (rows - 1) * 45
    for i, x in enumerate(items):
        r, c = divmod(i, 2); single = len(items) % 2 == 1 and i == len(items) - 1
        cx = CX if single else CX + (-200 if c == 0 else 200); cy = cy0 + r * 90
        w = min(390, tw(x, FILE[FX], 34) + 90); a = s + i * .28
        glass(a, z, cx, cy, w, 72, 36, 6, IN + POP)
        ev(a, z, shape(cx - w / 2 + 34, cy, circ(9), AC, IN + POP), 7)
        ev(a, z, text(cx - w / 2 + 56, cy, x, FX, 34, WH, IN + r"\pos(" + f"{cx - w/2 + 56:.0f},{cy}" + ")", 4), 7)
def el_checklist(e):  # карточка + ✓ белгилер
    s, z = e["s"], e["e"]; sfx(s, "whoosh", .18); items = [x.upper() for x in e["items"]][:5]
    h = 110 + len(items) * 76; cy = e.get("y", ZY - 20); top = cy - h / 2; x0 = CX - 360
    glass(s, z, CX, cy, 760, h, 34, 5)
    ev(s, z, text(x0 + 10, top + 50, e.get("title", "").upper(), FX, 40, AC, IN + r"\pos(" + f"{x0+10},{top+50:.0f}" + ")", 4), 6)
    for i, x in enumerate(items):
        a = s + .35 + i * .4; y = top + 120 + i * 76
        ev(a, z, shape(x0 + 34, y, circ(24), AC, IN + POP), 6)
        sfx(a + .1, "tick", .3, True)
        ev(a + .1, z, shape(x0 + 34, y + 1, CHECK, ON, r"\fscx50\fscy50" + IN), 7)
        ev(a, z, text(x0 + 84, y, x, FX, 42, WH, IN + r"\pos(" + f"{x0+80},{y:.0f}" + ")", 4), 6)
def el_comment(e):  # «КОММЕНТАРИЙГЕ ЖАЗЫҢЫЗ» + сөз басылат + жөнөтүү
    s, z = e["s"], e["e"]; cy = e.get("y", ZY + 30); wd = e["word"].upper(); x0 = CX - 400
    ev(s, z, r"{\an5\p1\bord0\shad0" + mv(CX, cy, 90) + r"\1c" + WH + IN + "}" + rr(820, 170, 85), 6)
    ev(s, z, text(x0 + 60, cy - 42, e.get("label", "Комментарийге жазыңыз").upper(), FX, 32, GR, IN + mv(x0 + 60, cy - 42, 90), 4), 7)
    n = len(wd); step = min(.18, 1.2 / max(n, 1))
    for i in range(1, n + 1):
        a = s + .45 + (i - 1) * step; b = s + .45 + i * step if i < n else z
        sfx(a, "click", .18, True)
        ev(a, b, text(x0 + 60, cy + 25, wd[:i], FC, 96, DK, r"\fad(0,150)\pos(" + f"{x0+60},{cy+25}" + ")", 4), 7)
    cx_cur = x0 + 60 + tw(wd, FILE[FC], 96) + 14; a0 = s + .45 + n * step
    for k in range(6):
        a = a0 + k * .4
        if a + .2 < z: ev(a, a + .2, shape(cx_cur, cy + 25, "m 0 0 l 7 0 7 80 0 80", DK), 7)
    sfx(s, "whoosh", .18); sfx(a0 + .85, "click", .35, True); sfx(a0 + .9, "ding", .2)
    ev(a0 + .2, z, shape(CX + 320, cy, circ(55), AC, POP + r"\fad(0,150)"), 7)
    ev(a0 + .3, z, shape(CX + 324, cy, SEND, ON, r"\fad(0,150)"), 8)
    ev(a0 + .6, a0 + 1.0, shape(CX + 340, cy + 40, ARROW, WH, r"\bord3\3c" + DK + r"\move(" + f"{CX+430},{cy+140},{CX+340},{cy+40}" + ",0,300)"), 9)
def el_stat(e):  # чоң сан 0дон санайт + чекит шакек
    s, z = e["s"], e["e"]; sfx(s + .82, "pop", .28); cy = e.get("y", ZY); v = str(e["value"]); pre = e.get("prefix", ""); suf = e.get("suffix", "")
    R = 150
    for i in range(24):
        ang = i / 24 * 2 * math.pi - math.pi / 2; x = CX + R * math.cos(ang); y = cy + R * math.sin(ang)
        ev(s + i * .03, z, shape(x, y, circ(6), AC if i % 6 == 0 else WH, r"\fad(80,150)", "00" if i % 6 == 0 else "40"), 6)
    glass(s, z, CX, cy, 250, 250, 125, 5)
    num = v.replace(" ", "").replace("%", "").lstrip("-+")
    fs = min(130, int(220 / max(tw(pre + v + suf, FILE[FC], 100) / 100, .1)))
    if num.isdigit():
        n = int(num)
        for k in range(13):
            a = s + .1 + k * .06; b = a + .06 if k < 12 else z
            val = round(n * k / 12); sv = f"{val:,}".replace(",", " ") if " " in v else str(val)
            if "%" in v: sv += "%"
            if v.startswith("-"): sv = "-" + sv
            ev(a, b, text(CX, cy - 8, pre + sv + suf, FC, fs, WH, r"\pos(" + f"{CX},{cy-8}" + ")" + (POP if k == 12 else "")), 7)
    else:
        ev(s, z, text(CX, cy - 8, v, FC, fs, WH, IN + POP + r"\pos(" + f"{CX},{cy-8}" + ")"), 7)
    if e.get("label"):
        ev(s + .3, z, text(CX, cy + 62, e["label"].upper(), FX, 30, AC, IN + r"\pos(" + f"{CX},{cy+62}" + ")"), 7)
def el_dots(e):  # N чекит — k даанасы толот
    s, z = e["s"], e["e"]; sfx(s, "pop", .22); n = min(e.get("n", 50), 60); k = e.get("fill", n); cols = 10
    rows = math.ceil(n / cols); cy = e.get("y", ZY); top = cy - rows * 26 + 60
    if e.get("label"):
        lb = e["label"].upper(); fs = min(110, int(760 / max(tw(lb, FILE[FC], 100) / 100, .1)))
        ev(s, z, text(CX, top - fs * .75, lb, FC, fs, WH, r"\shad4\4a&H70&" + IN + POP + r"\pos(" + f"{CX},{top-70:.0f}" + ")"), 7)
    for i in range(n):
        r, c = divmod(i, cols); x = CX - (cols - 1) * 26 + c * 52; y = top + r * 52
        ev(s + .2, z, shape(x, y, circ(17), GL, r"\fad(150,150)", "50"), 6)
        if i < k: ev(s + .4 + i * (1.2 / max(k, 1)), z, shape(x, y, circ(17), AC, POP + r"\fad(0,150)"), 7)
def el_calendar(e):  # жума + күн белгиленет + курсор басат
    s, z = e["s"], e["e"]; days = e.get("days", [21, 22, 23, 24, 25, 26, 27]); pick = e.get("pick", days[len(days)//2])
    cy = e.get("y", ZY); w = 800; h = 230; x0 = CX - w / 2
    glass(s, z, CX, cy, w, h, 34, 5)
    ev(s, z, text(x0 + 40, cy - 70, e.get("title", "").upper(), FX, 36, WH, IN + mv(x0 + 40, cy - 70), 4), 6)
    btn = e.get("button", "ЖАЗЫЛУУ").upper(); bw = tw(btn, FILE[FX], 28) + 40
    ev(s, z, shape(x0 + w - 40 - bw / 2, cy - 70, rr(bw, 50, 25), "&H3A3A3A&", IN), 6)
    ev(s, z, text(x0 + w - 40 - bw / 2, cy - 70, btn, FX, 28, WH, IN + r"\pos(" + f"{x0 + w - 40 - bw/2:.0f},{cy-70}" + ")"), 7)
    for i, d in enumerate(days[:7]):
        x = x0 + 80 + i * 106; y = cy + 40
        ev(s + .05 * i, z, text(x, y, str(d), FX, 44, WH if d != pick else WH, IN + r"\1a&H30&\pos(" + f"{x:.0f},{y:.0f}" + ")"), 7)
        if d == pick:
            tc = s + 1.1; sfx(tc, "click", .35); sfx(tc + .2, "ding", .2, True)
            ev(tc, z, shape(x, y, rr(84, 96, 22), AC, POP), 6)
            ev(tc, z, text(x, y, str(d), FX, 44, ON, r"\pos(" + f"{x:.0f},{y:.0f}" + ")"), 8)
            ev(s + .5, tc + .5, shape(x + 30, y + 40, ARROW, WH, r"\bord3\3c" + DK + r"\move(" + f"{x+200},{y+160},{x+30},{y+40}" + ",0,550)" + r"\fad(100,200)"), 9)
            ev(tc + .2, z, shape(x0 + w - 40 - bw / 2, cy - 70, rr(bw, 50, 25), AC, POP), 7)
            ev(tc + .2, z, text(x0 + w - 40 - bw / 2, cy - 70, e.get("done", "ДАЯР ✓").replace("✓", "").upper().strip(), FX, 28, ON, r"\pos(" + f"{x0 + w - 40 - bw/2:.0f},{cy-70}" + ")"), 8)
def el_stamp(e):  # кыйшык сары тамга
    s, z = e["s"], e["e"]; sfx(s + .1, "thud", .35); tx = e["text"].upper(); cy = e.get("y", ZY + 20)
    fs = min(170, int(560 / max(tw(tx, FILE[FC], 100) / 100, .1))); w = tw(tx, FILE[FC], fs) + 90; h = fs * 1.25
    ev(s, z, shape(CX, cy, rr(w, h, 24), AC, r"\fscx170\fscy170\t(0,150,\fscx100\fscy100)\frz5\fad(60,150)"), 6)
    ev(s, z, text(CX, cy, tx, FC, fs, ON, r"\fscx170\fscy170\t(0,150,\fscx100\fscy100)\frz5\fad(60,150)\pos(" + f"{CX},{cy}" + ")"), 7)
def el_card(e):  # даталуу карточка (чоң сан плиткасы + аталыш)
    s, z = e["s"], e["e"]; sfx(s, "pop", .25); cy = e.get("y", ZY); w = 800; h = 190; x0 = CX - w / 2
    glass(s, z, CX, cy, w, h, 34, 5)
    ev(s, z, shape(x0 + 95, cy, rr(130, 140, 24), WH, IN + POP), 6)
    ev(s, z, shape(x0 + 95, cy - 50, rr(130, 40, 12), AC, IN + POP), 7)
    ev(s, z, text(x0 + 95, cy - 50, e.get("top", "").upper(), FX, 22, DK, IN + r"\pos(" + f"{x0+95:.0f},{cy-50}" + ")"), 8)
    ev(s, z, text(x0 + 95, cy + 18, str(e.get("num", "")), FC, 84, DK, IN + POP + r"\pos(" + f"{x0+95:.0f},{cy+18}" + ")"), 8)
    t1 = e.get("title", "").upper(); fs = min(84, int(520 / max(tw(t1, FILE[FC], 100) / 100, .1)))
    ev(s + .15, z, text(x0 + 190, cy - 22, e.get("small", "").upper(), FM, 30, GR, IN + r"\pos(" + f"{x0+190:.0f},{cy-48}" + ")", 4), 7)
    ev(s + .2, z, text(x0 + 190, cy + 22, t1, FC, fs, AC, IN + mv(x0 + 190, cy + 22, 30), 4), 7)
def el_scene(e):  # толук экран: караңгы фон, видео тегерек терезеде, үстүндө чоң текст
    s, z = e["s"], e["e"]; sfx(s, "whoosh", .25); ww, wh = 560, 700; wx = (1080 - ww) // 2; wy = 1545 - wh - 40
    SCN.append((s, z, wx, wy, ww, wh))
    ev(s, z, r"{\an7\p1\bord0\shad0\pos(0,0)\1c" + DK + r"\fad(180,180)}m 0 0 l 1080 0 l 1080 1920 l 0 1920 " + rr_rev(wx, wy, ww, wh, 40), 4)
    ev(s, z, r"{\an7\p1\bord6\shad0\pos(0,0)\1a&HFF&\3c" + AC + r"\fad(180,180)}" + rr_rev(wx, wy, ww, wh, 40), 5)
    big = e["big"].upper(); fs = min(190, int(900 / max(tw(big, FILE[FC], 100) / 100, .1)))
    if e.get("small"): ev(s + .1, z, text(540, 330, e["small"].upper(), FX, 46, WH, IN + mv(540, 330, 30)), 6)
    ev(s + .2, z, text(540, 330 + fs * .7, big, FC, fs, AC, IN + POP + r"\pos(" + f"540,{330 + fs*.7:.0f}" + ")"), 6)
    if e.get("under"): ev(s + .4, z, text(540, 330 + fs * 1.35, e["under"].upper(), FM, 40, GR, IN + mv(540, 330 + fs * 1.35, 30)), 6)
    busy_sub.append((s, z))
def el_hook(e):  # видеонун үстүндөгү хук (кара фонсуз): ар сап өз плашкасында солдон чыгат
    s, z = e["s"], e["e"]; sfx(s + .02, "whoosh", .25); x0 = e.get("x", 80); y = e.get("y", 1020); d = 0.0
    ev(s, z, r"{\an7\p1\bord0\shad0\pos(0,880)\1c&H000000&\1a&HFF&\t(0,300,\1a&H70&)\fad(0,200)}m 0 0 l 1080 0 l 1080 1040 l 0 1040", 3)
    if e.get("tag"):
        tg = e["tag"].upper(); w = tw(tg, FILE[FX], 36) + 50
        ev(s, z, r"{\an7\p1\bord0\shad0\1c" + AC + r"\fad(120,150)\move(" + f"{x0-300},{y},{x0},{y}" + r",0,220)}" + rr(w, 60, 30), 6)
        ev(s, z, r"{\an4\fn" + FX + r"\fs36\bord0\shad0\1c" + ON + r"\fad(120,150)\move(" + f"{x0+25-300},{y+30},{x0+25},{y+30}" + r",0,220)}" + tg, 7)
        y += 90; d += .12
    for i, ln in enumerate(e["lines"]):
        ln = ln.upper(); last = i == len(e["lines"]) - 1
        if i == 0:   # ЧОҢ сөз — сары плашкада, кара текст
            fs = min(170, int(820 / max(tw(ln, FILE[FC], 100) / 100, .1))); bg, fg, fn = AC, ON, FC
        elif last:   # суроо — ак плашкада
            fs = min(80, int(800 / max(tw(ln, FILE[FB], 100) / 100, .1))); bg, fg, fn = WH, DK, FB
        else:        # ак текст, көлөкөлүү
            fs = min(120, int(820 / max(tw(ln, FILE[FC], 100) / 100, .1))); bg, fg, fn = None, WH, FC
        w = tw(ln, FILE[fn], fs) + 60; h = fs * 1.18; t0 = int(d * 1000); mo = r"\move(" + f"{x0-1100},{y},{x0},{y},{t0},{t0+260}" + ")"
        if bg: ev(s, z, r"{\an7\p1\bord0\shad0\1c" + bg + (r"\frz-2" if i == 0 else "") + r"\fad(0,150)" + mo + "}" + rr(w, h, 18), 6)
        sh = r"\shad0" if bg else r"\shad5\4c&H000000&\4a&H40&"
        ev(s, z, r"{\an4\fn" + fn + r"\fs" + str(fs) + r"\bord0" + sh + r"\1c" + fg + (r"\frz-2" if i == 0 else "") + r"\fad(0,150)\move(" + f"{x0+30-1100},{y+h/2:.0f},{x0+30},{y+h/2:.0f},{t0},{t0+260}" + ")}" + ln, 7)
        if i: sfx(s + d, "pop", .2, True)
        y += h + 18; d += .3
    busy_sub.append((s, z))

# ---- НЕОН сценалар: көк фон + жаркыраган сызык иконка + ак аталыш ----
NEON = []
def _c(cx, cy, r):
    k = r * 0.552
    return (f"m {cx+r:.0f} {cy:.0f} b {cx+r:.0f} {cy+k:.0f} {cx+k:.0f} {cy+r:.0f} {cx:.0f} {cy+r:.0f} b {cx-k:.0f} {cy+r:.0f} {cx-r:.0f} {cy+k:.0f} {cx-r:.0f} {cy:.0f} "
            f"b {cx-r:.0f} {cy-k:.0f} {cx-k:.0f} {cy-r:.0f} {cx:.0f} {cy-r:.0f} b {cx+k:.0f} {cy-r:.0f} {cx+r:.0f} {cy-k:.0f} {cx+r:.0f} {cy:.0f} ")
def _l(*pts):  # ачык сызык: алдыга + артка (жабылып калбасын)
    q = list(pts) + list(reversed(pts[:-1]))
    return "m " + " l ".join(f"{x:.0f} {y:.0f}" for x, y in q) + " "
def _b(*segs):  # ачык ийри: m x y, анан (x1 y1 x2 y2 x3 y3)... — артка кайтат
    x0, y0 = segs[0]; out = f"m {x0} {y0} "; pts = [(x0, y0)]
    for sg in segs[1:]: out += "b " + " ".join(map(str, sg)) + " "; pts.append(sg)
    for i in range(len(pts) - 1, 0, -1):
        x1, y1, x2, y2, x3, y3 = pts[i]; px, py = (pts[i-1][-2], pts[i-1][-1]) if len(pts[i-1]) == 6 else pts[i-1]
        out += f"b {x2} {y2} {x1} {y1} {px} {py} "
    return out
def _heart(cx, cy, s):
    f = lambda x, y: f"{cx + x*s:.0f} {cy + y*s:.0f}"
    return (f"m {f(0,-40)} b {f(0,-100)} {f(-100,-120)} {f(-120,-50)} b {f(-130,10)} {f(-50,70)} {f(0,120)} "
            f"b {f(50,70)} {f(130,10)} {f(120,-50)} b {f(100,-120)} {f(0,-100)} {f(0,-40)} ")
def _rect(x, y, w, h): return _l((x, y), (x+w, y), (x+w, y+h), (x, y+h), (x, y))  # ичи бош (ичиндеги сызыктар көрүнсүн)
def _woman(cx, top, s=1):
    return _c(cx, top + 60*s, 55*s) + _c(cx + 42*s, top + 4*s, 17*s) + _b((cx - 115*s, top + 260*s), (cx - 115*s, top + 150*s, cx + 115*s, top + 150*s, cx + 115*s, top + 260*s))
ICONS = {  # ар бири: [(жол, кечигүү, жоголуу)] — 400x400 кутуда
 "question": lambda: [(_c(170, 170, 120) + _l((256, 256), (370, 370)), 0, None),
                      (_b((128, 140), (128, 80, 212, 80, 212, 138), (212, 180, 170, 175, 170, 215)) + _c(170, 250, 7), .35, None)],
 "woman_heart": lambda: [(_woman(200, 20), 0, None), (_heart(200, 300, .75), .45, None)],
 "molecule": lambda: [(_l((200, 120), (269, 160), (269, 240), (200, 280), (131, 240), (131, 160), (200, 120)) + _c(200, 200, 38), 0, None),
                      (_l((269, 160), (330, 110)) + _c(345, 98, 20) + _l((131, 240), (70, 290)) + _c(55, 302, 20) + _l((200, 280), (200, 345)) + _c(200, 365, 20), .4, None)],
 "calendar": lambda: [(_rect(50, 80, 300, 270) + _l((50, 145), (350, 145)) + _l((125, 55), (125, 105)) + _l((275, 55), (275, 105))
                       + "".join(_c(110 + 60*i, 200 + 60*j, 9) for i in range(4) for j in range(3) if not (i == 2 and j == 1)), 0, None),
                      (_c(230, 260, 30) + _c(230, 260, 9), .6, None)],
 "follicles": lambda: [("".join(_c(80 + 80*i, 90 + 80*j, 28) for i, j in [(0,0),(2,1),(1,2),(3,3),(0,3)]), 0, None),
                       ("".join(_c(80 + 80*i, 90 + 80*j, 28) for i, j in [(1,0),(2,0),(3,0),(0,1),(1,1),(3,1),(0,2),(2,2),(3,2),(1,3),(2,3)]), 0, 1.4)],
 "chartdown": lambda: [(_l((50, 40), (50, 350), (360, 350)), 0, None),
                       (_l((80, 90), (150, 150), (210, 130), (320, 300)) + _l((270, 300), (320, 300), (320, 250)), .35, None)],
 "neuron": lambda: [(_c(200, 200, 48), 0, None),
                    ("".join(_l((200 + 50*math.cos(a), 200 + 50*math.sin(a)), (200 + 150*math.cos(a + .25), 200 + 150*math.sin(a + .25))) + _c(200 + 168*math.cos(a + .25), 200 + 168*math.sin(a + .25), 16)
                             for a in [k * math.pi / 3 + .3 for k in range(6)]), .3, None)],
 "heartpulse": lambda: [(_heart(200, 190, 1.25), 0, None),
                        (_l((0, 210), (110, 210), (145, 140), (190, 290), (230, 170), (260, 210), (400, 210)), .45, None)],
 "uterus": lambda: [(_l((95, 110), (305, 110), (300, 160), (255, 250), (230, 290), (230, 360), (170, 360), (170, 290), (145, 250), (100, 160), (95, 110)), 0, None),
                    (_b((100, 125), (60, 70, 20, 80, 25, 150)) + _b((300, 125), (340, 70, 380, 80, 375, 150)), .3, None),
                    (_c(40, 195, 26) + _c(360, 195, 26), .55, None, "y")],
 "drop": lambda: [("m 200 40 b 260 130 320 190 320 260 b 320 330 265 380 200 380 b 135 380 80 330 80 260 b 80 190 140 130 200 40 ", 0, None),
                  (_b((130, 270), (130, 310, 160, 335, 195, 340)), .4, None, "y")],
 "moon": lambda: [("m 250 60 b 160 70 110 150 120 230 b 130 320 220 370 300 340 b 220 330 170 270 175 200 b 180 130 210 90 250 60 ", 0, None),
                  (_l((300, 120), (300, 160)) + _l((280, 140), (320, 140)) + _l((330, 220), (330, 246)) + _l((317, 233), (343, 233)), .4, None, "y")],
 "battery": lambda: [(_rect(50, 130, 270, 150) + _rect(320, 175, 30, 60), 0, None),
                     (_rect(75, 155, 50, 100), .35, None, "y"), (_l((170, 70), (205, 70), (170, 105), (205, 105)) + _l((225, 30), (250, 30), (225, 55), (250, 55)), .6, None)],
 "bandage": lambda: [(_l((40, 270), (270, 40), (360, 130), (130, 360), (40, 270)), 0, None),
                     (_l((200, 125), (275, 200), (200, 275), (125, 200), (200, 125)), .3, None, "y"),
                     (_c(95, 270, 6) + _c(130, 235, 6) + _c(270, 95, 6) + _c(305, 130, 6), .55, None)],
 "itch": lambda: [(_b((30, 330), (130, 290, 270, 370, 370, 320)) + _b((30, 380), (130, 340, 270, 420, 370, 370)), 0, None),
                  (_l((150, 80), (110, 250)) + _l((210, 70), (175, 240)) + _l((270, 80), (240, 250)), .35, None, "y")],
 "woman": lambda: [(_woman(170, 40, 1.1), 0, None),
                   (_b((300, 250), (360, 250, 370, 330, 320, 350)) + _l((300, 230), (300, 270), (330, 255)), .45, None, "y")],
 "glucometer": lambda: [(_l((120, 60), (280, 60), (280, 330), (120, 330), (120, 60)) + _c(200, 285, 22), 0, None),
                        (_rect(145, 90, 110, 90) + _l((165, 135), (185, 135)) + _l((200, 115), (200, 155)) + _l((215, 135), (235, 135)), .3, None, "y"),
                        ("m 330 160 b 345 185 360 200 360 220 b 360 238 346 250 330 250 b 314 250 300 238 300 220 b 300 200 315 185 330 160 ", .6, None, "y")],
 "pin": lambda: [("m 200 380 b 140 290 90 230 90 170 b 90 100 145 50 200 50 b 255 50 310 100 310 170 b 310 230 260 290 200 380 ", 0, None),
                 (_l((200, 135), (200, 205)) + _l((165, 170), (235, 170)), .35, None, "y")],
 "iv": lambda: [(_l((140, 30), (260, 30), (260, 190), (140, 190), (140, 30)) + _l((160, 70), (200, 70)) + _l((160, 100), (220, 100)), 0, None),
                (_l((185, 190), (185, 215), (215, 215), (215, 190)) + _l((185, 215), (180, 260), (220, 260), (215, 215)), .3, None),
                (_b((200, 260), (200, 330, 300, 300, 310, 370)) + _l((295, 365), (330, 390)), .5, None),
                ("m 200 225 b 206 235 210 240 210 246 b 210 252 205 255 200 255 b 195 255 190 252 190 246 b 190 240 194 235 200 225 ", .8, None, "y")],
 "virus": lambda: [(_c(200, 200, 85), 0, None),
                   ("".join(_l((200 + 85*math.cos(a), 200 + 85*math.sin(a)), (200 + 135*math.cos(a), 200 + 135*math.sin(a))) + _c(200 + 150*math.cos(a), 200 + 150*math.sin(a), 15) for a in [k * math.pi / 4 for k in range(8)]), .3, None),
                   (_c(175, 180, 14) + _c(225, 225, 10) + _c(220, 165, 7), .55, None, "y")],
 "gauge": lambda: [(_b((60, 280), (60, 120, 340, 120, 340, 280)) + _l((60, 280), (340, 280)), 0, None),
                   ("".join(_l((200 + 120*math.cos(a), 270 - 120*math.sin(a)), (200 + 100*math.cos(a), 270 - 100*math.sin(a))) for a in [k * math.pi / 6 for k in range(1, 6)]), .25, None),
                   (_l((200, 270), (290, 180)) + _c(200, 270, 14), .45, None, "y"), (_l((120, 330), (280, 330)), .6, None)],
 "heartkidney": lambda: [(_heart(125, 185, .8), 0, None),
                         ("m 300 90 b 370 90 390 200 365 260 b 340 320 270 310 268 255 b 266 225 290 215 290 190 b 290 165 262 155 268 125 b 272 100 285 90 300 90 ", .3, None),
                         (_l((272, 195), (240, 215), (230, 330)), .55, None, "y")],
 "phone": lambda: [(_l((120, 40), (280, 40), (280, 360), (120, 360), (120, 40)) + _l((180, 70), (220, 70)) + _c(200, 325, 14), 0, None),
                   (_b((310, 140), (335, 170, 335, 230, 310, 260)) + _b((340, 110), (380, 160, 380, 240, 340, 290)), .35, None, "y")],
 "probe": lambda: [(_l((170, 50), (230, 50), (230, 200), (170, 200), (170, 50)), 0, None),
                   (_l((135, 200), (265, 200), (265, 245), (135, 245), (135, 200)), .2, None, "y"),
                   (_b((140, 290), (170, 320, 230, 320, 260, 290)) + _b((110, 320), (160, 370, 240, 370, 290, 320)) + _b((80, 350), (150, 420, 250, 420, 320, 350)), .45, None)],
 "ring": lambda: [(_c(200, 175, 125), 0, None), (_c(200, 175, 62), .25, None, "y"),
                  (_l((30, 340), (370, 340)) + _l((90, 340), (90, 380)) + _l((310, 340), (310, 380)), .45, None)],
 "scope": lambda: [(_l((60, 30), (130, 30), (130, 110), (60, 110), (60, 30)), 0, None, "y"),
                   (_b((95, 110), (95, 220, 220, 150, 230, 250), (240, 330, 340, 290, 330, 355)), .2, None),
                   (_c(330, 378, 20), .7, None, "y")],
 "xray": lambda: [(_l((80, 30), (320, 30), (320, 370), (80, 370), (80, 30)), 0, None),
                  (_l((200, 60), (200, 340)), .25, None, "y"),
                  ("".join(_b((185, 90 + 60*k), (140, 80 + 60*k, 110, 110 + 60*k, 115, 140 + 60*k)) + _b((215, 90 + 60*k), (260, 80 + 60*k, 290, 110 + 60*k, 285, 140 + 60*k)) for k in range(4)), .45, None)],
 "kidney": lambda: [("m 130 60 b 50 60 30 200 60 280 b 90 360 175 350 180 280 b 183 240 155 230 155 200 b 155 170 185 160 180 120 b 175 80 160 60 130 60 m 270 60 b 350 60 370 200 340 280 b 310 360 225 350 220 280 b 217 240 245 230 245 200 b 245 170 215 160 220 120 b 225 80 240 60 270 60 ", 0, None),
                    (_l((158, 205), (170, 300), (185, 390)) + _l((242, 205), (230, 300), (215, 390)), .4, None, "y")],
 "vessel": lambda: [(_l((200, 390), (200, 250), (120, 160), (90, 60)), 0, None),
                    (_l((200, 250), (285, 150), (320, 50)) + _l((120, 160), (170, 70)) + _l((285, 150), (360, 170)) + _l((200, 250), (110, 300)), .3, None),
                    (_c(200, 250, 18), .6, None, "y")],
 "methods3": lambda: [(_l((35, 120), (75, 120), (75, 220), (35, 220), (35, 120)) + _l((20, 220), (90, 220), (90, 245), (20, 245), (20, 220)) + _b((25, 280), (45, 300, 65, 300, 85, 280)), 0, None),
                      (_c(200, 185, 65), .36, None), (_c(200, 185, 28), .5, None, "y"),
                      (_l((300, 110), (340, 110), (340, 150), (300, 150), (300, 110)) + _b((320, 150), (320, 220, 380, 190, 375, 250)), 1.08, None), (_c(375, 270, 13), 1.3, None, "y")],
 "bookmark": lambda: [(_l((120, 40), (280, 40), (280, 350), (200, 285), (120, 350), (120, 40)), 0, None),
                      (_l((165, 150), (190, 180), (240, 115)), .4, None, "y")],
 "doctor": lambda: [(_c(140, 140, 55) + _l((140, 40), (140, 70)) + _l((125, 55), (155, 55)) + _b((25, 360), (25, 245, 255, 245, 255, 360))
                     + _b((95, 250), (95, 330, 185, 330, 185, 270)) + _c(185, 262, 9), 0, None),
                    (_rect(300, 120, 80, 150) + _b((405, 165), (425, 185, 425, 205, 405, 225)) + _b((425, 145), (460, 180, 460, 210, 425, 245)), .5, None)],
}
NC1, NC2, NC3, NSUB = col(NPAL["c1"]), col(NPAL["c2"]), col(NPAL["c3"]), col(NPAL["sub"])
NY1, NY2, NY3 = col(NPAL["y1"]), col(NPAL["y2"]), col(NPAL["y3"])   # сары неон (колдонуучунун акценти) — иконканын «y» бөлүктөрү
def el_neon(e):
    s, z = e["s"], e["e"]; NEON.append((s, z)); sfx(s + .02, "whoosh", .22)
    SC = e.get("scale", 1.3); ox, oy = 540 - 200 * SC, e.get("iy", 300); cy = oy + 200 * SC; ZS = r"\fscx" + str(int(SC*100)) + r"\fscy" + str(int(SC*100))
    ev(s, z, r"{\an7\p1\bord3\shad0\blur2\1a&HFF&\3c" + NC1 + r"\3a&HC0&\fad(300,150)\pos(0,0)}" + _c(540, cy, 330), 2)
    ev(s, z, r"{\an7\p1\bord0\shad0\blur60\1c" + NC1 + r"\1a&HD8&\fad(300,150)\pos(0,0)}" + _c(540, cy, 300), 2)
    for k, itm in enumerate(ICONS[e["icon"]]()):
        path, d, out = itm[:3]; yel = len(itm) > 3 and itm[3] == "y" and P.get("neon_yellow", True)
        a = s + d; b = z if out is None else s + out
        PAL = [(16, 14, NY1, "60"), (7, 3, NY2, "10"), (2.5, .6, NY3, "00")] if yel else [(16, 14, NC1, "60"), (7, 3, NC2, "10"), (2.5, .6, NC3, "00")]
        clip = r"\clip(0," + str(oy - 40) + ",1080," + str(oy - 60) + r")\t(0,650,\clip(0," + str(oy - 60) + ",1080," + str(int(oy + 640)) + "))"
        fo = r"\fad(120,150)" if out is None else r"\fad(120,500)"
        for ly, (bd, bl, c, al) in enumerate(PAL):
            ev(a, b, r"{\an7\p1\shad0\1a&HFF&\bord" + str(bd) + r"\blur" + str(bl) + r"\3c" + c + r"\3a&H" + al + "&" + fo + clip + ZS + r"\pos(" + f"{ox:.0f},{oy:.0f}" + ")}" + path, 3 + ly)
        if k: sfx(a, "pop", .18, True)
    if e.get("cross"):  # тегерек + кыйгач сызык (жок / тыюу)
        a = s + e.get("cross_at", .9); pth = _c(200, 200, 190) + _l((66, 334), (334, 66))
        for ly, (bd, bl, c, al) in enumerate([(16, 14, NC1, "60"), (7, 3, NC2, "10"), (2.5, .6, NC3, "00")]):
            ev(a, z, r"{\an7\p1\shad0\1a&HFF&\bord" + str(bd) + r"\blur" + str(bl) + r"\3c" + c + r"\3a&H" + al + r"&\fad(100,150)\fscx115\fscy115\t(0,180," + ZS + r")\pos(" + f"{ox:.0f},{oy:.0f}" + ")}" + pth, 6 + ly)
        sfx(a, "thud", .3)
    big = e["big"].upper().split("\\N"); fs = min(92, min(int(940 / max(tw(x, FILE[FB], 100) / 100, .1)) for x in big)); ty = oy + 400 * SC + 110
    for i, ln in enumerate(big):
        yy = ty + i * fs * 1.12
        ev(s + .25, z, r"{\an5\fn" + FB + r"\fs" + str(fs) + r"\bord0\shad0\blur10\1c" + NC1 + r"\1a&H90&\fad(200,150)" + mv(540, yy, 25, 300) + "}" + ln, 7)
        ev(s + .25, z, r"{\an5\fn" + FB + r"\fs" + str(fs) + r"\bord0\shad0\1c" + WH + r"\fad(200,150)" + mv(540, yy, 25, 300) + "}" + ln, 8)
    if e.get("small"):
        yy = ty + (len(big) - 1) * fs * 1.12 + fs * .85
        ev(s + .5, z, r"{\an5\fn" + FX + r"\fs40\bord0\shad0\1c" + NSUB + r"\fad(200,150)" + mv(540, yy, 20, 300) + "}" + e["small"], 8)
    NEON_SUBY.append((s, z, ty + (len(big) - 1) * fs * 1.12 + fs * .85 + 190))
NEON_SUBY = []
def el_methodbar(e):  # үстүнкү катар: методдор тизмеси, айтылганда ошол плашка жанат («тандоо»)
    s, z = e["s"], e["e"]; fs = e.get("fs", 30); cy = e.get("y", 140); h = int(fs * 1.75); pad = int(fs * e.get("pad", .5)); gap = e.get("gap", 10)
    its = e["items"]; ws = [tw(x["name"].upper(), FILE[FC], fs) + 2 * pad for x in its]
    x = 540 - (sum(ws) + gap * (len(ws) - 1)) / 2
    acc = col(e.get("color", P.get("accent", "5FD3C4"))); dark = col(e.get("dark", "0D3B46"))
    allt = sorted(t for it in its for t in it["at"])
    for it, w in zip(its, ws):
        cx = x + w / 2; nm = it["name"].upper()
        ev(s, z, shape(cx, cy, rr(w, h, h / 2), dark, IN, "50"), 20)                                     # өчүк плашка
        ev(s, z, text(cx, cy, nm, FC, fs, WH, IN + r"\1a&H70&\shad0"), 22)
        ats = sorted(it["at"])
        if ats: ev(ats[0], z, r"{\an5\p1\shad0\bord2.5\1a&HFF&\3c" + acc + r"\pos(" + f"{cx:.0f},{cy}" + r")\fad(150,160)}" + rr(w, h, h / 2), 21)   # айтылган — контур калат
        for t0 in ats:
            nx = [t for t in allt if t > t0 + .05]; t1 = min(t0 + e.get("hold", 2.0), nx[0] if nx else z, z)
            ev(t0, t1, shape(cx, cy, rr(w, h, h / 2), acc, r"\fad(60,180)" + POP + r"\blur1"), 23)       # жанган плашка
            ev(t0, t1, text(cx, cy, nm, FC, fs, dark, r"\fad(60,180)" + POP + r"\shad0"), 24)
            sfx(t0, "pop", .16, True)
        x += w + gap
EL = {"methodbar": el_methodbar, "neon": el_neon, "hook": el_hook, "title": el_title, "counter": el_counter, "chips": el_chips, "checklist": el_checklist, "comment": el_comment,
      "stat": el_stat, "dots": el_dots, "calendar": el_calendar, "stamp": el_stamp, "card": el_card, "scene": el_scene}
for e in P.get("items", []):
    EL[e["type"]](e)
    if e["type"] in ("comment", "stamp", "checklist", "calendar") or (P.get("no_dup", True) and e["type"] in ("title", "neon")): busy_sub.append((e["s"], e["e"]))   # бир сөз эки жолу жазылбасын

# ---------------- 4. СУБТИТР: айтылган сөз ак, айтыла элек — күңүрт, ачкыч сөз сары плашкада ----------------
ws = [w for w in words if w["s"] >= T0 - .05]
blocks, cur = [], []
for i, w in enumerate(ws):
    if cur and len(" ".join(x["w"] for x in cur + [w])) > 20: blocks.append(cur); cur = []
    cur.append(w)
    gap = ws[i + 1]["s"] - w["e"] if i + 1 < len(ws) else 9
    if len(cur) == 4 or gap > .45 or w["w"][-1:] in ".,!?:;": blocks.append(cur); cur = []
if cur: blocks.append(cur)
SF = 76
CAPS = P.get("sub_style") == "caps"; FSK = P.get("fsk", 1.0)
if NEONSTYLE:  # жумшак субтитр: кичине тамга, айтылган — ак, айтыла элек — күңүрт, ачкыч сөз — алтын
    GOLD = col(NPAL["line"])
    for b in blocks:
        s0 = b[0]["s"]; nb = [y for a, z, y in NEON_SUBY if a <= s0 < z]; yy = nb[0] if nb else P.get("sub_y", 1340)
        full = " ".join(x["w"] for x in b); fs = min(58, int(58 * 820 / max(tw(full, FILE[FX], 58), 1)))
        cfs = min(96, int(96 * 900 / max(tw(full.upper(), FILE[FB], 96) * .64, 1)))   # libass Montserrat'ты ~0.64 кичине чийет
        for j, w in enumerate(b):
            s = w["s"]; nxt = ws.index(w) + 1
            e = b[j + 1]["s"] if j + 1 < len(b) else min(w["e"] + .25, ws[nxt]["s"] if nxt < len(ws) else 1e9)
            if any(a <= s < z for a, z in busy_sub): continue
            tx = ""
            for k, x_ in enumerate(b):
                c = (GOLD if x_["k"] else WH); a = "00" if k <= j else "A0"
                tx += r"{\1c" + c + r"\1a&H" + a + "&}" + x_["w"] + " "
            if CAPS:  # ЧОҢ ак тамга, 3D көлөкө, айтылып жаткан/ачкыч сөз — акцент түстө (колдонуучунун түсү)
                tx = ""
                for k, x_ in enumerate(b):
                    c = AC if (x_["k"] or k == j) else WH; al = "00" if k <= j else "70"
                    tx += r"{\1c" + c + r"\1a&H" + al + "&}" + x_["w"].upper() + " "
                ev(s, e, r"{\an5\fn" + FB + r"\fs" + str(cfs) + r"\bord0\shad5\4c" + col(P.get("shadow", "0D3B46")) + r"\4a&H30&\pos(540," + f"{yy:.0f}" + ")}" + tx.strip(), 10)
                continue
            ev(s, e, r"{\an5\fn" + FX + r"\fs" + str(fs) + r"\bord0\shad3\4c&H000000&\4a&H60&\pos(540," + f"{yy:.0f}" + ")}" + tx.strip(), 10)
    blocks = []
for b in blocks:
    full = " ".join(x["w"] for x in b); fs = min(SF, int(SF * 780 / max(tw(full, FILE[FC], SF), 1)))
    tot = sum(tw(x_["w"], FILE[FC], fs) for x_ in b) + fs * 0.32 * (len(b) - 1); x = CX - tot / 2; pos = []
    for x_ in b:
        wd = tw(x_["w"], FILE[FC], fs); pos.append((x, wd)); x += wd + fs * 0.32
    for j, w in enumerate(b):
        s = w["s"]; nxt = ws.index(w) + 1
        e = b[j + 1]["s"] if j + 1 < len(b) else min(w["e"] + .2, ws[nxt]["s"] if nxt < len(ws) else 1e9)
        if any(a <= s < z for a, z in busy_sub): continue
        for k, x_ in enumerate(b):  # ар бир сөз өз ордунда (an4) — плашка так келет
            if k < j: c, a = (ON if x_["k"] else WH), "00"
            elif k == j: c, a = (ON if x_["k"] else AC), "00"
            else: c, a = WH, "50"
            sh = r"\shad0" if (x_["k"] and k <= j) else r"\shad4\4c&H000000&\4a&H50&"
            pop = r"\fscx110\fscy110\t(0,90,\fscx100\fscy100)" if k == j else ""
            ev(s, e, r"{\an4\fn" + FC + r"\fs" + str(fs) + r"\bord0" + sh + r"\1c" + c + r"\1a&H" + a + r"&\pos(" + f"{pos[k][0]:.0f},{SUBY}" + ")" + pop + "}" + x_["w"], 10)
            if x_["k"] and k <= j:  # ачкыч сөздүн сары плашкасы
                ev(s, e, shape(pos[k][0] + pos[k][1] / 2, SUBY, rr(pos[k][1] + 28, fs * 1.08, 14), AC, (POP if k == j else "")), 9)

# ---------------- 5. ВИДЕО ЭФФЕКТТЕР (vf.txt) ----------------
chain = ["[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1[v0]"]; cur = "v0"; n = 0
for f in P.get("fx", []):
    s, z = f["s"], f["e"]; en = f"between(t\\,{s}\\,{z})"; n += 1
    if f["type"] == "zoom":   # кескин жакындатуу (punch-in)
        k = f.get("k", 1.15)
        k = f.get("k", 1.07); D = z - s; r = f"max(0\\,min(1\\,min((on/30)/0.6\\,({D:.2f}-on/30)/0.6)))"; zz = f"1+{k-1:.3f}*{r}*{r}*(3-2*{r})"
        chain.append(f"[{cur}]split[a{n}][b{n}];[b{n}]trim={s}:{z},setpts=PTS-STARTPTS,scale=2160:3840,zoompan=z='{zz}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,setpts=PTS+{s}/TB[z{n}];[a{n}][z{n}]overlay=0:0:eof_action=pass[v{n}]")  # жумшак жакындатуу
    elif f["type"] == "bw":
        chain.append(f"[{cur}]hue=s=0:enable='{en}'[v{n}]")
    elif f["type"] == "blur":
        chain.append(f"[{cur}]boxblur=24:2:enable='{en}'[v{n}]")
    cur = f"v{n}"
for (s, z, wx, wy, ww, wh) in SCN:
    n += 1; en = f"between(t\\,{s}\\,{z})"
    chain.append(f"[{cur}]split[a{n}][b{n}];[b{n}]crop=1080:{int(1080*wh/ww)}:0:{int(P.get('face_y', 200))},scale={ww}:{wh}[w{n}];[a{n}][w{n}]overlay={wx}:{wy}:enable='{en}'[v{n}]")
    cur = f"v{n}"
if NEON:  # көк фон (жылдыздар менен) — PIL менен бир жолу тартылат
    from PIL import Image, ImageDraw, ImageFilter
    import random; random.seed(7)
    bg = Image.new("RGB", (1080, 1920)); px = bg.load()
    for y in range(1920):
        for x in range(0, 1080):
            d = math.hypot((x - 540) / 1.1, y - 620) / 1300; k = max(0, 1 - d) ** 1.6; v = y / 1920
            r0, rk, g0, gk, b0, bk = NPAL["bg"]; px[x, y] = (int(r0 + rk*k), int(g0 + gk*k - 6*v), int(b0 + bk*k - 18*v))
    st = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); dr = ImageDraw.Draw(st)
    for _ in range(140):
        x, y, r = random.randint(0, 1079), random.randint(0, 1919), random.choice([1, 1, 1.5, 2, 2.5])
        dr.ellipse([x - r, y - r, x + r, y + r], fill=tuple(NPAL["star"]) + (random.randint(60, 200),))
    bg = Image.alpha_composite(bg.convert("RGBA"), st.filter(ImageFilter.GaussianBlur(.6))).convert("RGB")
    bgp = here("neon_bg.png"); bg.save(bgp); n += 1
    en = "+".join(f"between(t\\,{a}\\,{b})" for a, b in NEON)
    chain.append(f"movie={bgp}:loop=0,setpts=N/30/TB,format=yuv420p[bg{n}];[{cur}][bg{n}]overlay=0:0:shortest=1:enable='{en}'[v{n}]"); cur = f"v{n}"
chain.append(f"[{cur}]subtitles={here('subs.ass')}:fontsdir={FD}[v]")
# үндөр: негизги үн ар бир 2 сек ичинде бирден ашпайт; топтук (басуу, ✓) — жеңил. Жалпы саны ≈ 8–10 / 40 сек
if P.get("sfx", True):
    keep, last = [], -9
    for (a, nm, vol, grp) in sorted(SFX):
        if grp or a - last >= 2.0:
            keep.append((a, nm, vol))
            if not grp: last = a
    au = ["[0:a]loudnorm=I=-14:TP=-1.5,apad=whole_dur=" + f"{END + 5:.2f}" + "[a0]"]   # apad: loudnorm 3 сек буферин жоготпосун
    for i, (a, nm, vol) in enumerate(keep):
        ms = int(a * 1000); au.append(f"amovie={SFXD}/{nm}.wav,adelay={ms}|{ms},volume={vol}[s{i}]")
    ins = "[a0]" + "".join(f"[s{i}]" for i in range(len(keep)))
    au.append(f"{ins}amix=inputs={len(keep)+1}:normalize=0:duration=first,alimiter=limit=0.95[a]")
    chain += au
else:
    chain.append("[0:a]loudnorm=I=-14:TP=-1.5[a]")
open(here("vf.txt"), "w").write(";\n".join(chain) + "\n")

H = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
     "[V4+ Styles]", "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
     f"Style: D,{FX},60,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1", "",
     "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
open(here("subs.ass"), "w", encoding="utf-8").write("\n".join(H + L) + "\n")
print("ok:", here("subs.ass"), "+", here("vf.txt"), "|", len(L), "элемент,", len(SFX), "үн")
