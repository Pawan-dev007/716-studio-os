"""City photo -> clean depth for a push that does not ripple (white = near). Needs torch + transformers once."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
im = Image.open("city_day.jpg").convert("RGB"); W, H = im.size
import torch
from transformers import AutoImageProcessor, AutoModelForDepthEstimation
name = "depth-anything/Depth-Anything-V2-Small-hf"
proc, net = AutoImageProcessor.from_pretrained(name), AutoModelForDepthEstimation.from_pretrained(name).eval()
with torch.no_grad():
    d = net(**proc(images=im, return_tensors="pt", size={"height": 770, "width": 1526})).predicted_depth[0].numpy()
d = np.asarray(Image.fromarray((d - d.min()) / (d.max() - d.min())).resize((W, H), Image.BICUBIC)).copy()
Image.fromarray((np.clip(ndi.gaussian_filter(d, 1.2), 0, 1) * 255).astype(np.uint8)).save("haze.png")   # true outlines, only for the distance haze
disk = lambda r: np.hypot(*np.ogrid[-r:r + 1, -r:r + 1]) <= r
o = ndi.median_filter(ndi.grey_opening(d, footprint=disk(7)), size=7)          # bare branches ride on the ground
o = ndi.grey_dilation(o, footprint=disk(5))                                    # buildings keep a small clean margin
m = Image.new("L", (W, H), 0); q = ImageDraw.Draw(m)                           # open ground and park: fully smooth
q.polygon([(700, 500), (1180, 502), (1240, 560), (1240, 648), (1490, 690), (1776, 780), (1776, 896), (1640, 896), (1470, 745),
           (1290, 712), (1000, 722), (915, 830), (900, 896), (150, 896), (330, 770), (560, 800), (625, 740), (615, 600), (600, 560)], fill=255)
m = ndi.gaussian_filter(np.asarray(m, np.float32) / 255, 6)
o = o * (1 - m) + ndi.gaussian_filter(o * m, 24) / (ndi.gaussian_filter(m, 24) + 1e-3) * m


def block(rects, base):
    z = float(np.median(o[base[1] - 4:base[1] + 5, base[0] - 30:base[0] + 31]))
    for x0, y0, x1, y1 in rects:
        o[y0:y1, x0:x1] = z


def upright(poly, base):
    z = float(np.median(o[base[1] - 3:base[1] + 4, base[0] - 8:base[0] + 9]))
    k = Image.new("L", (W, H), 0); ImageDraw.Draw(k).polygon(poly, fill=255)
    k = ndi.gaussian_filter(np.asarray(k, np.float32) / 255, .8); o[:] = o * (1 - k) + z * k


# City Hall is one solid object, every setback square
block([(992, 160, 1062, 222), (984, 214, 1068, 256), (978, 248, 1072, 284), (968, 276, 1078, 334), (908, 324, 1134, 358), (872, 346, 1174, 494)], (1026, 470))
upright([(934, 556), (962, 556), (959, 462), (949, 446), (939, 462)], (948, 566))
upright([(1470, 412), (1540, 412), (1540, 340), (1524, 262), (1498, 262), (1470, 340)], (1506, 440))
z = float(np.median(d[640:680, 560:590]))
k = Image.new("L", (W, H), 0); ImageDraw.Draw(k).polygon([(545, 690), (603, 690), (601, 618), (586, 612), (573, 530), (560, 612), (546, 618)], fill=255)
k = ndi.gaussian_filter(np.asarray(k, np.float32) / 255, .8); o = o * (1 - k) + z * k
o = ndi.gaussian_filter(o, .6)
o = np.clip((o - np.percentile(o, 1)) / (np.percentile(o, 99.7) - np.percentile(o, 1)), 0, 1)
Image.fromarray((o * 65535).astype(np.uint16)).save("depth_clean.png"); print("depth_clean.png", W, H)

# What is hidden behind every edge: the far depth carried under the near objects, and the photo painted in there,
# so the push uncovers clean ground instead of stretched pixels.
import cv2
b = ndi.gaussian_filter(ndi.grey_erosion(o, footprint=disk(20)), 2)
b = np.minimum(b, o)
hide = ndi.binary_dilation(o - b > .055, disk(3)).astype(np.uint8)
bg = cv2.inpaint(np.asarray(im)[..., ::-1].copy(), hide, 4, cv2.INPAINT_TELEA)
# thin spires: behind them goes the real street right beside them (same rows, so the same distance)
src = np.asarray(im)[..., ::-1]; soft = np.zeros((H, W), np.float32)
for x0, x1, y0, y1, dx in ((1460, 1546, 240, 414, -88), (534, 614, 512, 700, 84)):
    s = np.zeros((H, W), np.float32); s[y0:y1, x0:x1] = 1; s = ndi.gaussian_filter(s, 3)
    bg = (bg * (1 - s[..., None]) + np.roll(src, -dx, 1) * s[..., None]).astype(np.uint8)
    b = b * (1 - s) + np.minimum(np.roll(ndi.gaussian_filter(b, 6), -dx, 1), o) * s
cv2.imwrite("city_behind.png", bg)
Image.fromarray((np.clip(b, 0, 1) * 65535).astype(np.uint16)).save("depth_behind.png")
Image.fromarray(((ndi.grey_dilation(o, size=3) - ndi.grey_erosion(o, size=3)).clip(0, .1) * 2550).astype(np.uint8)).save("cliff.png")
