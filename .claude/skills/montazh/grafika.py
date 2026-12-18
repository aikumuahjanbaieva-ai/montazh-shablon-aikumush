# -*- coding: utf-8 -*-
# grafika.py — монтаждын бардык графикасы бир файлда (1080x1920).
# Колдонуу:  python3 grafika.py plan.json
#   → subs.ass (бардык графика) + vf.txt (видео эффекттер: zoom / bw / blur / scene)
# Рендер:   ffmpeg -i cut.mp4 -filter_complex_script vf.txt -map "[v]" -map "[a]" -c:v libx264 -crf 19 -pix_fmt yuv420p -c:a aac out.mp4
# plan.json үлгүсү — qadam-3.md. Шрифттер жок болсо өзү жүктөйт (баары акысыз, OFL).
import json, os, sys, subprocess, math

P = json.load(open(sys.argv[1], encoding="utf-8"))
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
CX = 468          # төмөнкү зонанын ортосу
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
POP = r"\fscx70\fscy70\t(0,160,\fscx106\fscy106)\t(160,260,\fscx100\fscy100)"
IN = r"\fad(140,160)"
def up(d=40): return ""  # орун үчүн (move колдонулат)
def mv(cx, cy, dy=50, dur=220): return r"\move(" + f"{cx:.0f},{cy+dy:.0f},{cx:.0f},{cy:.0f},0,{dur}" + ")"
def glass(s, e, cx, cy, w, h, r=30, ly=2, extra=IN, c=GL, a="30"):
    ev(s, e, r"{\an5\p1\bord0\shad0" + mv(cx, cy) + r"\1c" + c + r"\1a&H" + a + "&" + extra + "}" + rr(w, h, r), ly)

words = json.load(open(here(P.get("words", "words.json")), encoding="utf-8"))
for w in words:
    w["k"] = "*" in w["w"]; w["w"] = w["w"].replace("*", "").strip().upper()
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
    ev(T0, END, r"{\an7\p1\bord0\shad0\pos(60,1562)\1c" + WH + r"\1a&HB0&}" + rr(820, 8, 4), 3)
    ev(T0, END, r"{\an7\p1\bord0\shad0\pos(60,1562)\1c" + AC + r"\fscx0\t(0," + str(int((END - T0) * 1000)) + r",\fscx100)}" + rr(820, 8, 4), 4)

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
# ---------------- ТОЛУК ЭКРАН ЗАСТАВКАЛАР (cover): сары фон, блог темасындагы анимациялар ----------------
HEART = "m 50 92 b 12 62 0 44 0 27 b 0 11 12 0 27 0 b 38 0 46 7 50 15 b 54 7 62 0 73 0 b 88 0 100 11 100 27 b 100 44 88 62 50 92"
PLAY = "m 0 0 l 62 36 l 0 72"
PERSON = "m 0 100 b 0 62 22 50 50 50 b 78 50 100 62 100 100 l 0 100 m 50 0 b 64 0 74 10 74 24 b 74 38 64 48 50 48 b 36 48 26 38 26 24 b 26 10 36 0 50 0"
CAMERA = "m 0 14 b 0 6 6 0 14 0 l 96 0 b 104 0 110 6 110 14 l 110 76 b 110 84 104 90 96 90 l 14 90 b 6 90 0 84 0 76 l 0 14 m 118 30 l 150 10 l 150 80 l 118 60"
CUT = "m 0 0 l 150 0 l 150 22 l 0 22 m 0 40 l 95 40 l 95 62 l 0 62 m 0 80 l 125 80 l 125 102 l 0 102 m 108 -14 l 118 -14 l 118 116 l 108 116"
def cv_bg(s, z, holes=""):
    ev(s, z, r"{\an7\p1\bord0\shad0\1c" + AC + r"\move(0,1920,0,0,0,220)\fad(0,160)}m 0 0 l 1080 0 l 1080 1920 l 0 1920 " + holes, 30)
    for (x, y, r, d) in ((900, 380, 260, 0), (160, 1500, 330, .1), (980, 1700, 180, .2)):  # декор тегеректер
        ev(s + .15 + d, z, shape(x, y, circ(r), WH, r"\fscx60\fscy60\t(0,600,\fscx100\fscy100)\fad(200,160)", "C8"), 31)
    sfx(s, "whoosh", .3); sfx(max(s, z - .25), "whoosh", .18, True)
    busy_sub.append((s, z))
def cv_lines(s, z, lines, y0=300, maxw=900, maxfs=170, tag=None):
    y = y0
    if tag:
        tg = tag.upper(); w = tw(tg, FILE[FX], 38) + 64
        ev(s + .15, z, shape(540, y - 40, rr(w, 66, 33), DK, r"\fad(120,160)" + POP), 33)
        ev(s + .15, z, text(540, y - 40, tg, FX, 38, AC, r"\fad(120,160)" + POP), 34); y += 70
    for i, ln in enumerate(lines):
        ln = ln.upper(); fs = min(maxfs, int(maxw / max(tw(ln, FILE[FC], 100) / 100, .1)))
        a = s + .2 + i * .18
        ev(a, z, text(540, y + fs * .5, ln, FC, fs, DK, r"\fad(100,160)\fscx120\fscy120\t(0,180,\fscx100\fscy100)\pos(" + f"540,{y + fs*.5:.0f}" + ")"), 34)
        y += fs * .98
    return y
def hearts(s, z, x, y, n=6, rise=420):
    for i in range(n):
        a = s + .3 + i * .32
        if a + .9 > z: break
        dx = (-1) ** i * (20 + 15 * (i % 3)); sc = 45 + 15 * (i % 3)
        ev(a, min(z, a + 1.3), r"{\an5\p1\bord0\shad0\1c" + (WH if i % 2 else DK) + r"\move(" + f"{x},{y},{x+dx},{y-rise}" + r")\fscx" + str(sc) + r"\fscy" + str(sc) + r"\fad(80,400)}" + HEART, 38)
def el_cover(e):
    s, z = e["s"], e["e"]; k = e.get("kind", "blog"); lines = e.get("lines", [])
    if k == "blog":  # телефон — экранда сиз, REC, жүрөкчөлөр
        px, py, pw, ph = 330, 690, 420, 800
        sx, sy, sw, sh = px + 20, py + 20, pw - 40, ph - 40
        cv_bg(s, z, rr_rev(px, py, pw, ph, 64))
        SCN.append((s + .22, z - .1, sx, sy, sw, sh))
        ev(s + .22, z, r"{\an7\p1\bord0\shad0\pos(" + f"{px},{py}" + r")\1c" + DK + r"\fad(0,160)}" + rr(pw, ph, 64) + " " + rr_rev(20, 20, sw, sh, 46), 35)
        ev(s + .35, z, shape(540, py + 38, rr(120, 26, 13), DK), 36)
        ev(s + .4, z, shape(sx + 95, sy + 70, rr(140, 54, 27), DK, r"\fad(120,160)" + POP, "30"), 36)
        for j in range(int((z - s) / .5) + 1):
            a = s + .4 + j * .5
            if a < z: ev(a, min(z, a + .3), shape(sx + 50, sy + 70, circ(11), AC), 37)
        ev(s + .4, z, text(sx + 110, sy + 70, "REC", FX, 30, WH, r"\fad(120,160)"), 37)
        ev(s + .7, z, shape(540, sy + sh - 90, circ(44), WH, r"\fad(120,160)" + POP, "20"), 36)
        ev(s + .7, z, shape(546, sy + sh - 90, PLAY, DK, r"\fscx60\fscy60\fad(120,160)" + POP), 37)
        hearts(s, z, px + pw - 40, sy + sh - 120, 6, 380)
        cv_lines(s, z, lines, 150, 900, 160, e.get("tag"))
    elif k == "dm":  # директке билдирүүлөр агылат
        px, py, pw, ph = 250, 700, 580, 820
        cv_bg(s, z)
        cv_lines(s, z, lines, 170, 900, 170, e.get("tag"))
        ev(s + .2, z, shape(540, py + ph / 2, rr(pw, ph, 64), DK, r"\fad(100,160)" + mv(540, py + ph / 2, 80, 260)), 32)
        ev(s + .2, z, shape(540, py + ph / 2, rr(pw - 36, ph - 36, 48), WH, r"\fad(100,160)" + mv(540, py + ph / 2, 80, 260)), 33)
        ev(s + .3, z, text(px + 60, py + 80, e.get("head", "Директ"), FX, 40, DK, r"\fad(100,160)", 4), 34)
        msgs = e.get("msgs", [])
        for i, m in enumerate(msgs[:4]):
            a = s + .45 + i * .42; y = py + 200 + i * 150; w = min(pw - 90, tw(m, FILE[FM], 40) + 60)
            sfx(a, "pop", .2, True)
            ev(a, z, shape(px + 50 + w / 2, y, rr(w, 112, 32), "&HEDEDED&", r"\fad(80,160)" + POP), 34)
            ev(a, z, text(px + 80, y, m, FM, 40, DK, r"\fad(80,160)", 4), 35)
        bx, by = px + pw - 40, py + 20; n = e.get("count", 99)
        for j in range(12):
            a = s + .35 + j * .12; b = a + .12 if j < 11 else z
            v = round(n * (j + 1) / 12); lab = f"{v}+" if j == 11 else str(v)
            ev(a, b, shape(bx, by, circ(52), DK, POP if j == 0 else ""), 36)
            ev(a, b, text(bx, by, lab, FC, 52, AC), 37)
    elif k == "steps":  # 3 плитка: иконка + сөз
        cv_bg(s, z)
        y = cv_lines(s, z, lines, 230, 900, 190, e.get("tag")) + 60
        icons = {"camera": CAMERA, "cut": CUT, "people": PERSON, "heart": HEART, "play": PLAY}
        for i, it in enumerate(e.get("items", [])[:4]):
            a = s + .4 + i * .38; cy = y + 110 + i * 240; sfx(a, "pop", .22, True)
            ev(a, z, shape(540, cy, rr(860, 200, 44), WH, r"\fad(80,160)\move(" + f"1400,{cy:.0f},540,{cy:.0f}" + ",0,240)"), 33)
            ev(a + .15, z, shape(210, cy, circ(70), DK, r"\fad(80,160)" + POP), 34)
            ev(a + .15, z, shape(210, cy, icons.get(it.get("icon", "play"), PLAY), AC, r"\fscx45\fscy45\fad(150,160)"), 35)
            ev(a + .1, z, text(320, cy, it["text"].upper(), FC, 100, DK, r"\fad(80,160)", 4), 35)
            ev(a + .1, z, text(900, cy, f"0{i+1}", FC, 70, "&HC8C8C8&", r"\fad(80,160)", 6), 35)
    elif k == "followers":  # аватар-терезе + санак + адамчалар
        cv_bg(s, z, rr_rev(300, 560, 480, 480, 240))
        SCN.append((s + .22, z - .1, 300, 560, 480, 480))
        ev(s + .25, z, r"{\an7\p1\bord14\shad0\pos(0,0)\1a&HFF&\3c" + DK + r"\fad(0,160)}" + rr_rev(300, 560, 480, 480, 240), 35)
        cv_lines(s, z, lines, 150, 900, 150, e.get("tag"))
        pos = [(200, 640), (880, 620), (150, 900), (930, 920), (230, 1150), (850, 1170), (540, 480)]
        for i, (x, y) in enumerate(pos):
            a = s + .5 + i * .2
            ev(a, z, shape(x, y, circ(52), WH, r"\fad(80,160)" + POP), 34)
            ev(a, z, shape(x, y + 4, PERSON, DK, r"\fscx55\fscy55\fad(80,160)" + POP), 35)
        n = int(str(e.get("value", "100")).rstrip("+")); cy = 1270
        for j in range(13):
            a = s + .4 + j * .08; b = a + .08 if j < 12 else z
            ev(a, b, text(540, cy, str(round(n*j/12)) + ("+" if j == 12 and "+" in str(e.get("value", "")) else ""), FC, 190, DK, POP if j == 12 else ""), 34)
        sfx(s + 1.4, "ding", .2, True)
        if e.get("label"):
            lb = e["label"].upper(); w = tw(lb, FILE[FX], 46) + 70
            ev(s + .6, z, shape(540, cy + 140, rr(w, 80, 40), DK, r"\fad(100,160)" + POP), 34)
            ev(s + .6, z, text(540, cy + 140, lb, FX, 46, AC, r"\fad(100,160)" + POP), 35)
    elif k == "live":  # эфир: видео терезе + ЭФИР белги + плашкалар
        wx, wy, ww, wh = 220, 560, 640, 760
        cv_bg(s, z, rr_rev(wx, wy, ww, wh, 50))
        SCN.append((s + .22, z - .1, wx, wy, ww, wh))
        ev(s + .25, z, r"{\an7\p1\bord12\shad0\pos(0,0)\1a&HFF&\3c" + DK + r"\fad(0,160)}" + rr_rev(wx, wy, ww, wh, 50), 35)
        cv_lines(s, z, lines, 140, 900, 160, e.get("tag"))
        lb = e.get("badge", "ЭФИР").upper(); w = tw(lb, FILE[FX], 40) + 100
        ev(s + .35, z, shape(wx + 40 + w / 2, wy + 60, rr(w, 70, 35), DK, r"\fad(100,160)" + POP), 36)
        ev(s + .35, z, text(wx + 90, wy + 60, lb, FX, 40, WH, r"\fad(100,160)", 4), 37)
        for j in range(int((z - s) / .5) + 1):
            a = s + .35 + j * .5
            if a < z: ev(a, min(z, a + .3), shape(wx + 66, wy + 60, circ(12), AC), 37)
        hearts(s, z, wx + ww - 70, wy + wh - 80, 7, 500)
        chips = e.get("chips", [])
        xs = [540] if len(chips) == 1 else [540 - 220, 540 + 220] if len(chips) == 2 else [200, 540, 880]
        for i, c in enumerate(chips[:3]):
            a = s + .6 + i * .3; c = c.upper(); w = min(330, tw(c, FILE[FX], 40) + 70); sfx(a, "pop", .2, True)
            ev(a, z, shape(xs[i], wy + wh + 100, rr(w, 86, 43), WH, r"\fad(80,160)" + POP), 34)
            ev(a, z, text(xs[i], wy + wh + 100, c, FX, 40, DK, r"\fad(80,160)" + POP), 35)
EL = {"title": el_title, "counter": el_counter, "chips": el_chips, "checklist": el_checklist, "comment": el_comment,
      "stat": el_stat, "dots": el_dots, "calendar": el_calendar, "stamp": el_stamp, "card": el_card, "scene": el_scene, "cover": el_cover}
for e in P.get("items", []):
    EL[e["type"]](e)
    if e["type"] in ("comment", "stamp", "checklist", "calendar"): busy_sub.append((e["s"], e["e"]))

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
        chain.append(f"[{cur}]split[a{n}][b{n}];[b{n}]crop=iw/{k}:ih/{k},scale=1080:1920[z{n}];[a{n}][z{n}]overlay=0:0:enable='{en}'[v{n}]")
    elif f["type"] == "bw":
        chain.append(f"[{cur}]hue=s=0:enable='{en}'[v{n}]")
    elif f["type"] == "blur":
        chain.append(f"[{cur}]boxblur=24:2:enable='{en}'[v{n}]")
    cur = f"v{n}"
for (s, z, wx, wy, ww, wh) in SCN:
    n += 1; en = f"between(t\\,{s}\\,{z})"
    ch = min(int(1080 * wh / ww), 1920); cw = int(ch * ww / wh) // 2 * 2; cy_ = min(int(P.get('face_y', 200)), 1920 - ch)
    chain.append(f"[{cur}]split[a{n}][b{n}];[b{n}]crop={cw}:{ch}:{(1080-cw)//2}:{cy_},scale={ww}:{wh}[w{n}];[a{n}][w{n}]overlay={wx}:{wy}:enable='{en}'[v{n}]")
    cur = f"v{n}"
chain.append(f"[{cur}]subtitles={here('subs.ass')}:fontsdir={FD}[v]")
# үндөр: негизги үн ар бир 2 сек ичинде бирден ашпайт; топтук (басуу, ✓) — жеңил. Жалпы саны ≈ 8–10 / 40 сек
if P.get("sfx", True):
    keep, last = [], -9
    for (a, nm, vol, grp) in sorted(SFX):
        if grp or a - last >= 2.0:
            keep.append((a, nm, vol))
            if not grp: last = a
    au = ["[0:a]loudnorm=I=-14:TP=-1.5,aresample=48000[a0]"]  # aresample: loudnorm 192kHz берет, amix үндү эрте кесип салат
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
