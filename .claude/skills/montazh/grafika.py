# Графика (ASS): хук + субтитр (учурдагы сөз акцентте) + айнек плашкалар. 1080x1920.
# python3 grafika.py --words words.json --hook "1-сап|2-сап" --chips chips.json --accent D4FF3F --out subs.ass
# words.json: [{"w":"сөз","s":0.0,"e":0.4}, ...] — КЕСИЛГЕН видеонун убактысы менен.
# chips.json: [{"t":"3 КАТА","s":5.0,"e":8.0}, ...] — кыска (1-4 сөз).
import json, argparse
a = argparse.ArgumentParser()
a.add_argument("--words"); a.add_argument("--hook", default="")
a.add_argument("--chips", default=""); a.add_argument("--accent", default="D4FF3F")
a.add_argument("--font", default="Rubik"); a.add_argument("--out", default="subs.ass")
o = a.parse_args()
def col(h, al="00"):
    h = h.lstrip("#"); return f"&H{al}{h[4:6]}{h[2:4]}{h[0:2]}".upper()
AC = col(o.accent); W = "&H00FFFFFF"; K = "&H00000000"; F = o.font
def t(x):
    x = max(0, x); return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
L = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 2", "",
"[V4+ Styles]", "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
f"Style: Hook,{F},100,{W},{W},{K},&H64000000,900,0,0,0,100,100,0,0,1,0,6,5,60,60,0,1",
f"Style: Sub,{F},84,{W},{W},{K},&H00000000,800,0,0,0,100,100,0,0,1,5,0,2,80,200,390,1",
f"Style: Chip,{F},56,{W},{W},&H50101010,&H50101010,800,0,0,0,100,100,1,0,3,22,0,2,80,200,560,1",
"", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
def ev(s, e, st, tx, ly=0): L.append(f"Dialogue: {ly},{t(s)},{t(e)},{st},,0,0,0,,{tx}")
words = json.load(open(o.words, encoding="utf-8"))
for w in words: w["w"] = w["w"].strip().upper()
end = words[-1]["e"] + 0.3 if words else 3
hook_end = 0
if o.hook:
    h = [x.strip().upper() for x in o.hook.split("|")]
    fs = lambda x: min(100, int(1500 / max(len(x), 1)))
    hook_end = min(3.2, end)
    ev(0, hook_end, "Hook", r"{\pos(540,1150)\fs" + str(fs(h[0])) + r"\fad(0,150)\fscx90\fscy90\t(0,180,\fscx100\fscy100)}" + h[0], 2)
    if len(h) > 1:
        ev(0.5, hook_end, "Hook", r"{\pos(540,1275)\fs" + str(fs(h[1])) + r"\1c" + AC + r"&\fad(120,150)}" + h[1], 2)
# субтитр: 1-3 сөз блок, пауза > 0.4 же тыныш белгиде бөлүнөт
words = [w for w in words if w["s"] >= hook_end - 0.05]
blocks, cur = [], []
for i, w in enumerate(words):
    cur.append(w)
    gap = words[i+1]["s"] - w["e"] if i + 1 < len(words) else 9
    if len(cur) == 3 or len(" ".join(x["w"] for x in cur)) > 16 or gap > 0.4 or w["w"][-1:] in ".,!?:;—":
        blocks.append(cur); cur = []
if cur: blocks.append(cur)
for b in blocks:
    for j, w in enumerate(b):
        s = w["s"]; e = b[j+1]["s"] if j + 1 < len(b) else w["e"] + 0.15
        tx = " ".join((r"{\1c" + AC + "&}" + x["w"] + r"{\1c" + W + "&}") if k == j else x["w"] for k, x in enumerate(b))
        pop = r"{\fscx106\fscy106\t(0,90,\fscx100\fscy100)}" if j == 0 else ""
        ev(s, e, "Sub", pop + tx)
if o.chips:
    for c in json.load(open(o.chips, encoding="utf-8")):
        if c["s"] < hook_end: continue
        ev(c["s"], c["e"], "Chip", r"{\fad(120,120)\fscx92\fscy92\t(0,140,\fscx100\fscy100)}" + c["t"].upper() + r" {\1c" + AC + r"&}●", 1)
open(o.out, "w", encoding="utf-8").write("\n".join(L) + "\n")
print("ok", o.out, len(blocks), "блок")
