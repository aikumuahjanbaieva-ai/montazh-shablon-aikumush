# -*- coding: utf-8 -*-
# grafika_lime.py — «лайм» стили (колдонуучунун үлгү видеосу боюнча, 1080x1920):
#   башында чоң аталыш (ак + лайм), видеонун үстүндө кара тунук карточкалар + иконкалар,
#   субтитр караоке (айтылган сөз лайм, калганы ак), аягында караңгы финал экран.
# Колдонуу:  python3 grafika_lime.py plan.json  → subs.ass + vf.txt (grafika.py сыяктуу эле рендерленет)
# plan.json: {"words":"words.json","accent":"D8F844","items":[...],"fx":[{"type":"zoom","s":..,"e":..}]}
# items:
#   {"type":"headline","s","e","top","big"}                       — башкы аталыш (субтитрдин ордунда)
#   {"type":"note","s","e","rows":[{"at","icon","text","hl"}]}       — карточка, саптар бирден чыгат
#        icon: eye | play | check | phone | laptop | send | person | chat
#   {"type":"list","s","e","num","suffix","title","items":[..]}     — сан санайт + тизме
#   {"type":"dm","s","e","top","text","hl"}                          — «жаңы билдирүү» карточкасы
#   {"type":"profile","s","e","name","sub","btn","done","at"}        — профиль + «Катталуу» басылат
#   {"type":"word","s","e","text"}                                   — бир сөз, лайм, асты сызылган
#   {"type":"comment","s","e","label","hl","word"}                   — «комментарийге … деп жазыңыз»
#   {"type":"endcard","s","e","small","big","under"}                 — караңгы финал экран
import json, os, sys, subprocess

P = json.load(open(sys.argv[1], encoding="utf-8"))
OUT = os.path.dirname(os.path.abspath(sys.argv[1]))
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
from PIL import ImageFont
_FC = {}
def tw(text, fn, size):
    k = (fn, size)
    if k not in _FC:
        f = ImageFont.truetype(os.path.join(FD, fn), size); a, d = f.getmetrics(); _FC[k] = (f, size / (a + d))
    f, r = _FC[k]; return f.getlength(text) * r

# ---- үн эффекттери (grafika.py менен бирдей рецепттер) ----
SFXD = os.path.expanduser("~/.cache/montazh-sfx"); os.makedirs(SFXD, exist_ok=True)
SFX_RECIPE = {
    "whoosh": ("anoisesrc=d=0.6:c=pink:a=0.9", "highpass=f=300,lowpass=f=5000,afade=t=in:d=0.35:curve=exp,afade=t=out:st=0.35:d=0.25,volume=1.2"),
    "pop":    ("aevalsrc='0.9*sin(2*PI*t*(500+900*exp(-40*t)))*exp(-28*t)':d=0.18:s=48000", "anull"),
    "click":  ("aevalsrc='0.8*(random(0)*2-1)*exp(-260*t)+0.5*sin(2*PI*2400*t)*exp(-180*t)':d=0.05:s=48000", "highpass=f=1500"),
    "ding":   ("aevalsrc='0.5*sin(2*PI*1320*t)*exp(-12*t)+0.35*sin(2*PI*1980*t)*exp(-14*t)':d=0.5:s=48000", "anull"),
    "tick":   ("aevalsrc='0.5*sin(2*PI*t*1800)*exp(-120*t)':d=0.04:s=48000", "anull"),
}
for nm, (src, af) in SFX_RECIPE.items():
    f = os.path.join(SFXD, nm + ".wav")
    if not os.path.exists(f):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", src, "-af", af, "-ar", "48000", "-ac", "2", f])
SFX = []
def sfx(at, nm, vol=0.22, grp=False): SFX.append((max(0, at), nm, vol, grp))

FB, FC, FX = "Montserrat Black", "Fira Sans Extra Condensed Black", "Fira Sans ExtraBold"
FILE = {FB: "Montserrat-Black.ttf", FC: "FiraSansExtraCondensed-Black.ttf", FX: "FiraSans-ExtraBold.ttf"}
def col(h): h = h.lstrip("#"); return f"&H{h[4:6]}{h[2:4]}{h[0:2]}&".upper()
LM = col(P.get("accent", "D8F844")); WH = "&HFFFFFF&"; DK = "&H141414&"; GR = "&HB4B4B4&"; CARD = "&H222020&"
SUBY = P.get("sub_y", 1485); CARDY = P.get("card_y", 1250)

L = []
def t(x): x = max(0, x); return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
def ev(s, e, tx, ly=1):
    if e > s: L.append(f"Dialogue: {ly},{t(s)},{t(e)},D,,0,0,0,,{tx}")
def rr(w, h, r):
    r = min(r, w / 2, h / 2); k = r * .45
    return (f"m {r} 0 l {w-r} 0 b {w-k} 0 {w} {k} {w} {r} l {w} {h-r} b {w} {h-k} {w-k} {h} {w-r} {h} "
            f"l {r} {h} b {k} {h} 0 {h-k} 0 {h-r} l 0 {r} b 0 {k} {k} 0 {r} 0")
def circ(r):
    k = r * .552
    return f"m {r} 0 b {r+k} 0 {2*r} {r-k} {2*r} {r} b {2*r} {r+k} {r+k} {2*r} {r} {2*r} b {r-k} {2*r} 0 {r+k} 0 {r} b 0 {r-k} {r-k} 0 {r} 0"
DY = 36
def A(x, y, d=DY):  # кирүү анимациясы: ылдыйдан жылып, акырындап көрүнөт
    return r"\move(" + f"{x:.0f},{y+d:.0f},{x:.0f},{y:.0f},0,260)" + r"\fad(200,180)"
def shp(s, e, x, y, path, c, a="00", ly=3, extra="", outline=None):
    o = (r"\bord3\3c" + outline + r"\1a&HFF&") if outline else (r"\bord0\1a&H" + a + "&")
    ev(s, e, r"{\an7\p1\shad0\blur0.6\1c" + c + o + extra + A(x, y) + "}" + path, ly)
def txt(s, e, x, y, s_, font, size, c=WH, an=4, ly=5, extra=""):
    ev(s, e, r"{\an" + str(an) + r"\fn" + font + r"\fs" + str(size) + r"\bord0\shad0\1c" + c + extra + A(x, y) + "}" + s_, ly)
def card(s, e, x, y, w, h, r=26):
    shp(s, e, x, y, rr(w, h, r), CARD, "26", 2, r"\bord2\3c&H4A4646&\3a&H50&")

# ---- иконкалар (56x56 чарчы ичинде) ----
def icon(s, e, kind, x, y, c=LM):
    if kind == "eye":
        shp(s, e, x, y + 12, "m 0 16 b 14 -4 42 -4 56 16 b 42 36 14 36 0 16", WH, outline=WH)
        shp(s, e, x + 20, y + 20, circ(8), WH)
    elif kind == "play":
        shp(s, e, x + 6, y + 4, rr(48, 48, 12), c, outline=c); shp(s, e, x + 23, y + 17, "m 0 0 l 18 11 l 0 22", c)
    elif kind == "check":
        shp(s, e, x + 2, y + 2, circ(26), c); shp(s, e, x + 15, y + 17, "m 0 12 l 7 5 l 13 11 l 25 0 l 32 7 l 13 25", DK)
    elif kind == "phone":
        shp(s, e, x + 14, y, rr(30, 54, 8), c, outline=c); shp(s, e, x + 25, y + 44, rr(8, 4, 2), c)
    elif kind == "laptop":
        shp(s, e, x + 6, y + 8, rr(46, 30, 4), c, outline=c); shp(s, e, x - 2, y + 44, rr(62, 7, 3), c)
    elif kind == "send":
        shp(s, e, x + 4, y + 6, "m 0 18 l 48 0 l 32 46 l 22 26 l 0 18", WH, outline=WH)
    elif kind == "person":
        shp(s, e, x, y, circ(28), WH, outline=WH)
        shp(s, e, x + 21, y + 12, circ(7), WH, outline=WH)
        shp(s, e, x + 14, y + 33, "m 0 12 b 4 0 24 0 28 12", WH, outline=WH)
    elif kind == "chat":
        shp(s, e, x + 8, y + 10, "m 0 0 l 40 0 l 40 28 l 14 28 l 4 36 l 4 28 l 0 28 l 0 0", WH, outline=WH)
def cursor(s, e, x0, y0, x1, y1, t0=0, t1=400):
    p = "m 0 0 l 0 42 l 10 32 l 18 48 l 25 45 l 17 30 l 31 30 l 0 0"
    ev(s, e, r"{\an7\p1\bord2\3c" + DK + r"\shad0\1c" + WH + r"\fad(120,150)\move(" + f"{x0},{y0},{x1},{y1},{t0},{t1})" + "}" + p, 9)

words = json.load(open(here(P.get("words", "words.json")), encoding="utf-8"))
for w in words:
    w["k"] = w["w"].startswith("*"); w["w"] = w["w"].lstrip("*")
END = words[-1]["e"] + 0.5 if words else P.get("duration", 10)
nosub = []  # субтитр көрсөтүлбөгөн убакыттар

def el_headline(e):
    s, z = e["s"], e["e"]; nosub.append((s, z)); sfx(s, "whoosh", .25)
    top, big = e.get("top", "").upper(), e["big"].upper()
    fs1 = min(62, int(940 / max(tw(top, FILE[FB], 100) / 100, .1))) if top else 0
    fs2 = min(130, int(960 / max(tw(big, FILE[FC], 100) / 100, .1)))
    y2 = e.get("y", SUBY - 40); y1 = y2 - fs2 * .5 - fs1 * .75
    if top: txt(s, z, 540, y1, top, FB, fs1, WH, 5, 6, r"\shad4\4c&H000000&\4a&H70&")
    ev(s + .35, z, r"{\an5\fn" + FC + r"\fs" + str(fs2) + r"\bord0\shad4\4c&H000000&\4a&H70&\1c" + LM +
       r"\fscx120\fscy120\t(0,180,\fscx100\fscy100)\fad(120,180)\pos(540," + f"{y2:.0f})" + "}" + big, 6)

def el_note(e):
    s, z = e["s"], e["e"]; rows = e["rows"]; fs = e.get("fs", 58); rh = fs + 30
    wmax = max(tw(r_.get("text", "").upper() + " " + r_.get("hl", "").upper(), FILE[FC], fs) for r_ in rows)
    w = min(960, wmax + 150); h = len(rows) * rh + 44; x = e.get("x", 60); y = e.get("y", CARDY) - h / 2
    card(s, z, x, y, w, h); sfx(s, "pop", .22)
    for i, r_ in enumerate(rows):
        at = max(s, r_.get("at", s)); cy = y + 22 + rh * i + rh / 2
        if r_.get("icon"): icon(at, z, r_["icon"], x + 30, cy - 28)
        tx = r_.get("text", "").upper(); hl = r_.get("hl", "").upper()
        line = (r"{\1c" + WH + "}" + tx + (" " if tx and hl else "") + r"{\1c" + LM + "}" + hl)
        txt(at + .05, z, x + 112, cy, line, FC, fs, WH, 4, 5)
        if i: sfx(at, "pop", .18, True)

def el_list(e):
    s, z = e["s"], e["e"]; items = [x.upper() for x in e.get("items", [])]; x = e.get("x", 60)
    nw = tw(f"{int(e['num'])}{e.get('suffix', '')}", FILE[FB], 92) * .8
    w = e.get("w", min(960, max([nw + 80 + tw(e.get("title", "").upper(), FILE[FC], 56)] + [tw(i, FILE[FX], 32) + 80 for i in items]) + 60))
    h = 150 + len(items) * 52; y = e.get("y", CARDY) - h / 2; card(s, z, x, y, w, h); sfx(s, "pop", .22)
    n = int(e["num"]); suf = e.get("suffix", ""); ct = e.get("count_at", s + .2); steps = 14
    for k in range(steps + 1):
        a = s if k == 0 else ct + (k - 1) * .06; b = ct + k * .06 if k < steps else z
        if k == 0: b = ct
        v = round(n * k / steps)
        ev(a, b, r"{\an4\fn" + FB + r"\fs92\bord0\shad0\1c" + LM + (A(x + 36, y + 78) if k == 0 else r"\fad(0,180)\pos(" + f"{x+36},{y+78:.0f})") + "}" + f"{v}{suf}", 6)
        if 0 < k < steps and k % 3 == 0: sfx(a, "tick", .14, True)
    txt(s + .1, z, x + 60 + nw, y + 82, e.get("title", "").upper(), FC, 56, WH, 4, 5)
    for i, it in enumerate(items):
        at = ct + .9 + i * .35; cy = y + 158 + i * 52
        shp(at, z, x + 44, cy - 7, circ(7), LM); txt(at, z, x + 72, cy, it, FX, 32, WH, 4, 5)

def el_dm(e):
    s, z = e["s"], e["e"]; x = e.get("x", 60); w = e.get("w", 900); h = 150; y = e.get("y", CARDY) - h / 2
    card(s, z, x, y, w, h); sfx(s + .05, "ding", .2)
    icon(s, z, "person", x + 30, y + h / 2 - 28)
    txt(s, z, x + 112, y + 48, e.get("top", "").upper(), FX, 28, GR, 4, 5)
    txt(s + .1, z, x + 112, y + 102, r"{\1c" + WH + "}" + e.get("text", "").upper() + r" {\1c" + LM + "}" + e.get("hl", "").upper(), FC, 58, WH, 4, 5)
    icon(s, z, "chat", x + w - 90, y + h / 2 - 28)

def el_profile(e):
    s, z = e["s"], e["e"]; x = e.get("x", 60); w = e.get("w", 900); h = 250; y = e.get("y", CARDY) - h / 2
    at = e.get("at", s + 1.2); card(s, z, x, y, w, h); sfx(s, "pop", .22)
    icon(s, z, "person", x + 30, y + 36)
    txt(s, z, x + 112, y + 52, e.get("name", "").upper(), FC, 50, WH, 4, 5)
    txt(s, z, x + 112, y + 96, e.get("sub", "").upper(), FX, 26, GR, 4, 5)
    bx, by, bw, bh = x + 28, y + 140, w - 56, 84
    shp(s, at, bx, by, rr(bw, bh, 18), "&H3C3A3A&", "00", 4)
    txt(s, at, bx + bw / 2, by + bh / 2, e.get("btn", "Катталуу").upper(), FX, 32, WH, 5, 6)
    ev(at, z, r"{\an7\p1\bord0\shad0\1c" + LM + r"\fscx96\fscy90\t(0,140,\fscx100\fscy100)\pos(" + f"{bx},{by:.0f})" + "}" + rr(bw, bh, 18), 4)
    dn = e.get("done", "Катталдыңыз").upper(); dw = tw(dn, FILE[FX], 32)
    ev(at, z, r"{\an7\p1\bord0\shad0\1c" + DK + r"\pos(" + f"{bx + bw/2 - dw/2 - 46:.0f},{by + bh/2 - 14:.0f})" + "}" + "m 0 14 l 6 8 l 11 13 l 22 2 l 28 8 l 11 25", 6)
    ev(at, z, r"{\an5\fn" + FX + r"\fs32\bord0\shad0\1c" + DK + r"\pos(" + f"{bx + bw/2 + 14:.0f},{by + bh/2:.0f})" + "}" + dn, 6)
    cursor(at - .7, z, bx + bw - 40, by + bh + 120, bx + bw / 2 + dw / 2 + 60, by + bh / 2 + 4, 0, 550)
    sfx(at, "click", .35)

def el_word(e):
    s, z = e["s"], e["e"]; tx = e["text"].upper(); fs = e.get("fs", 120); cy = e.get("y", CARDY)
    w = tw(tx, FILE[FC], fs) + 90; h = fs * 1.45; x = 540 - w / 2
    card(s, z, x, cy - h / 2, w, h, 24); sfx(s, "pop", .25)
    ev(s, z, r"{\an5\fn" + FC + r"\fs" + str(fs) + r"\bord0\shad0\1c" + LM + r"\fscx125\fscy125\t(0,160,\fscx100\fscy100)" + A(540, cy - 8) + "}" + tx, 6)
    uw = w - 110
    ev(s + .2, z, r"{\an7\p1\bord0\shad0\1c" + LM + r"\fscx0\t(0,220,\fscx100)\pos(" + f"{540 - uw/2:.0f},{cy + fs*.45:.0f})" + "}" + rr(uw, 9, 4), 6)

def el_comment(e):
    s, z = e["s"], e["e"]; x = e.get("x", 60); w = e.get("w", 900); h = 170; y = e.get("y", CARDY) - h / 2
    card(s, z, x, y, w, h); wd = e.get("word", "").upper()
    txt(s, z, x + 30, y + 42, r"{\1c" + WH + "}" + e.get("label", "Комментарийге").upper() + r" {\1c" + LM + "}" + e.get("hl", wd).upper() + r"{\1c" + WH + "} " + e.get("label2", "деп жазыңыз").upper(), FX, 28, WH, 4, 5)
    shp(s, z, x + 24, y + 78, rr(w - 48, 70, 35), "&H2E2C2C&", "00", 3)
    for i in range(len(wd) + 1):
        a = s + .35 + i * .12; b = s + .35 + (i + 1) * .12 if i < len(wd) else z
        ev(a, b, r"{\an4\fn" + FC + r"\fs46\bord0\shad0\1c" + WH + r"\pos(" + f"{x+60},{y+113:.0f})" + "}" + wd[:i] + "|", 6)
        if 0 < i <= len(wd): sfx(a, "click", .18, True)
    shp(s, z, x + w - 92, y + 85, circ(28), LM, "00", 5)
    ev(s, z, r"{\an7\p1\bord0\shad0\1c" + DK + A(x + w - 78, y + 101) + "}m 0 10 l 26 0 l 17 26 l 12 15 l 0 10", 6)

def el_endcard(e):
    s, z = e["s"], e["e"]; sfx(s, "whoosh", .25)
    ev(s, z, r"{\an7\p1\bord0\shad0\1c&H111111&\1a&H08&\fad(300,0)\pos(0,0)}" + rr(1080, 1920, 0), 12)
    txt(s + .2, z, 540, 600, e.get("small", "").upper(), FX, 38, WH, 5, 14)
    big = e["big"].upper(); fs = min(230, int(900 / max(tw(big, FILE[FC], 100) / 100, .1)))
    ev(s + .4, z, r"{\an5\fn" + FC + r"\fs" + str(fs) + r"\bord10\3c" + LM + r"\3a&HA0&\blur18\1c" + LM + r"\1a&H80&\shad0\fad(250,0)\pos(540,780)}" + big, 13)
    ev(s + .4, z, r"{\an5\fn" + FC + r"\fs" + str(fs) + r"\bord0\shad0\1c" + LM + r"\fscx115\fscy115\t(0,200,\fscx100\fscy100)\fad(250,0)\pos(540,780)}" + big, 14)
    txt(s + .7, z, 540, 780 + fs * .62, e.get("under", "").upper(), FX, 32, GR, 5, 14)

EL = {"headline": el_headline, "note": el_note, "list": el_list, "dm": el_dm, "profile": el_profile,
      "word": el_word, "comment": el_comment, "endcard": el_endcard}
for e in P.get("items", []):
    if e["type"] == "endcard": e["e"] = max(e.get("e", END), END)
    EL[e["type"]](e)

# ---- субтитр: караоке — айтылган сөздөр лайм, калганы ак ----
ws = [w for w in words if not any(a <= w["s"] < b for a, b in nosub)]
blocks, cur = [], []
for i, w in enumerate(ws):
    if cur and len(" ".join(x["w"] for x in cur + [w])) > 22: blocks.append(cur); cur = []
    cur.append(w)
    gap = ws[i + 1]["s"] - w["e"] if i + 1 < len(ws) else 9
    if len(cur) == 4 or gap > .45 or w["w"][-1:] in ".,!?:;": blocks.append(cur); cur = []
if cur: blocks.append(cur)
SF = P.get("sub_fs", 80); ENDC = [(e["s"]) for e in P.get("items", []) if e["type"] == "endcard"]
for bi, b in enumerate(blocks):
    full = " ".join(x["w"].upper() for x in b); fs = min(SF, int(SF * 900 / max(tw(full, FILE[FC], SF), 1)))
    nb = blocks[bi + 1][0]["s"] if bi + 1 < len(blocks) else 1e9
    for j, w in enumerate(b):
        s = w["s"]; e = b[j + 1]["s"] if j + 1 < len(b) else min(w["e"] + .35, nb)
        parts = []
        for k, x_ in enumerate(b):
            parts.append(r"{\1c" + (LM if k <= j else WH) + "}" + x_["w"].upper())
        ev(s, e, r"{\an5\fn" + FC + r"\fs" + str(fs) + r"\bord0\shad4\4c&H000000&\4a&H60&\pos(540," + f"{SUBY})" + "}" + " ".join(parts), 15)

# ---- видео эффекттер + үн ----
chain = ["[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1[v0]"]; cur = "v0"; n = 0
for f in P.get("fx", []):
    s, z = f["s"], f["e"]; en = f"between(t\\,{s}\\,{z})"; n += 1
    if f["type"] == "zoom":
        k = f.get("k", 1.1)
        chain.append(f"[{cur}]split[a{n}][b{n}];[b{n}]crop=iw/{k}:ih/{k},scale=1080:1920[z{n}];[a{n}][z{n}]overlay=0:0:enable='{en}'[v{n}]")
    cur = f"v{n}"
chain.append(f"[{cur}]subtitles={here('subs.ass')}:fontsdir={FD}[v]")
if P.get("sfx", True):
    keep, last = [], -9
    for (a, nm, vol, grp) in sorted(SFX):
        if grp or a - last >= 1.5:
            keep.append((a, nm, vol))
            if not grp: last = a
    au = ["[0:a]loudnorm=I=-14:TP=-1.5,aresample=48000[a0]"]
    for i, (a, nm, vol) in enumerate(keep):
        ms = int(a * 1000); au.append(f"amovie={SFXD}/{nm}.wav,adelay={ms}|{ms},volume={vol}[s{i}]")
    au.append("[a0]" + "".join(f"[s{i}]" for i in range(len(keep))) + f"amix=inputs={len(keep)+1}:normalize=0:duration=first,alimiter=limit=0.95[a]")
    chain += au
else:
    chain.append("[0:a]loudnorm=I=-14:TP=-1.5,aresample=48000[a]")
open(here("vf.txt"), "w").write(";\n".join(chain) + "\n")
H = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
     "[V4+ Styles]", "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
     f"Style: D,{FX},60,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1", "",
     "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
open(here("subs.ass"), "w", encoding="utf-8").write("\n".join(H + L) + "\n")
print("ok:", here("subs.ass"), "+", here("vf.txt"), "|", len(L), "элемент,", len(SFX), "үн")
