"""Model sheet. python sheet.py STILLS_DIR CLAY_DIR OUT.png"""
import sys
from PIL import Image, ImageDraw, ImageFont
D, C, OUT = sys.argv[1:4]; W, H = 2160, 2700; bg = (24, 28, 32); o = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(o)
import glob
fp = (glob.glob('/usr/share/fonts/truetype/**/*ans-Bold.ttf', recursive=True) + glob.glob('/usr/share/fonts/**/*.ttf', recursive=True))[0]; f1, f2 = ImageFont.truetype(fp, 52), ImageFont.truetype(fp, 28)
def put(p, box, label):
    x, y, w, h = box; im = Image.open(p).convert('RGB'); s = max(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)), 1); l, t = (im.width - w) // 2, (im.height - h) // 2; o.paste(im.crop((l, t, l + w, t + h)), (x, y)); tw = d.textlength(label, font=f2); d.rectangle((x, y + h - 48, x + tw + 32, y + h), fill=bg); d.text((x + 16, y + h - 42), label, font=f2, fill=(235, 238, 240))
m, g = 40, 20; d.text((m, 34), 'Biscuit: model sheet', font=f1, fill=(255, 255, 255)); d.text((m, 100), 'Fox squirrel, sitting pose. Not rigged yet.', font=f2, fill=(170, 178, 186))
y = 160; w = (W - 2 * m - g) // 2; h = 1160; put(D + '/q3.png', (m, y, w, h), 'Finished model'); put(D + '/face.png', (m + w + g, y, w, h), 'Face close-up'); y += h + g; w3 = (W - 2 * m - 2 * g) // 3; h3 = 720
for i, (n, t) in enumerate((('front', 'Front'), ('side', 'Side'), ('back', 'Back'))): put(f'{D}/{n}.png', (m + i * (w3 + g), y, w3, h3), t)
y += h3 + g; w4 = (W - 2 * m - 3 * g) // 4; h4 = H - y - m
for i, (n, t) in enumerate((('clay.png.q3', 'Sculpt'), ('clay.png.face', 'Sculpt, face'), ('wire.png.q3', 'Clean quads'), ('wire.png.face', 'Clean quads, face'))): put(f'{C}/{n}.png', (m + i * (w4 + g), y, w4, h4), t)
o.save(OUT)
