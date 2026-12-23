# -*- coding: utf-8 -*-
# oblozhka.py — обложка (1080x1920): видеодон кадр + кочкул көк градиент + сары/ак жазуулар (колдонуучунун стили)
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
# Колдонуу: python3 oblozhka.py кадр.png чыгуу.jpg '{"tag":"...","big":"...","marker":"...","question":"...","chips":["..",".."]}'
import json
base, out = sys.argv[1], sys.argv[2]; C = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
F = os.path.expanduser("~/.fonts/")
BK = lambda s: ImageFont.truetype(F + "Montserrat-Black.ttf", s)
EB = lambda s: ImageFont.truetype(F + "Montserrat-ExtraBold.ttf", s)
NAVY, YEL, WH = (19, 41, 75), (255, 210, 63), (255, 255, 255)
_h = lambda x: tuple(int(x.lstrip("#")[i:i+2], 16) for i in (0, 2, 4))
if C.get("dark"): NAVY = _h(C["dark"])      # мисалы клиника түсү: "dark":"0E3A44", "accent":"5FD3C4"
if C.get("accent"): YEL = _h(C["accent"])
im = Image.open(base).convert("RGB")
im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.08)).enhance(1.05)
W, H = im.size
# ылдыйда кочкул көк градиент
g = Image.new("L", (1, H))
for y in range(H): g.putpixel((0, y), int(max(0, min(1, (y - 900) / 520)) ** 1.3 * 245))
g = g.resize((W, H)); nav = Image.new("RGB", (W, H), NAVY); im = Image.composite(nav, im, g)
d = ImageDraw.Draw(im)
x0 = 80
def text_w(t, f): return d.textlength(t, font=f)
# тег
tag = C.get("tag", "").upper(); f = EB(34); tw = text_w(tag, f)
d.rounded_rectangle([x0, 1040, x0 + tw + 56, 1040 + 66], 33, fill=YEL); d.text((x0 + 28, 1073), tag, font=f, fill=NAVY, anchor="lm")
# ГОРМОНДОР — чоң ак
t1 = C.get("big", "").upper(); s = 180
while text_w(t1, BK(s)) > W - 2 * x0: s -= 4
d.text((x0 - 6, 1135), t1, font=BK(s), fill=WH, anchor="lt")
y = 1135 + s * 1.02
# жашка жараша — сары маркер
t2 = C.get("marker", "").upper(); f2 = BK(int(s * .56)); w2 = text_w(t2, f2); h2 = int(s * .56 * 1.25)
mk = Image.new("RGBA", (int(w2 + 50), h2), (0, 0, 0, 0)); ImageDraw.Draw(mk).rounded_rectangle([0, 0, w2 + 49, h2 - 1], 12, fill=YEL + (255,))
mk = mk.rotate(1.5, expand=True, resample=Image.BICUBIC); im.paste(mk, (x0 - 14, int(y) - 6), mk); d = ImageDraw.Draw(im)
d.text((x0 + 10, y + h2 / 2), t2, font=f2, fill=NAVY, anchor="lm")
y += h2 + 30
# суроо
t3 = C.get("question", ""); f3 = EB(int(s * .5)); d.text((x0, y), t3, font=f3, fill=WH, anchor="lt")
y += s * .5 * 1.45
# жаш курак плашкалары
fx = EB(36); x = x0
for k in C.get("chips", []):
    w = text_w(k, fx) + 50
    d.rounded_rectangle([x, y, x + w, y + 62], 31, outline=YEL, width=4); d.text((x + w / 2, y + 31), k, font=fx, fill=YEL, anchor="mm"); x += w + 18
# сол жактагы сары тилке
d.rounded_rectangle([40, 1135, 52, int(y + 62)], 6, fill=YEL)
im.save(out, quality=95)
print(int(y + 62))
