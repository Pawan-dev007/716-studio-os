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
# the smaller towers stand upright too: one depth each, taken at the foot (left, top, right, bottom)
for x0, y0, x1, y1 in ((210, 230, 258, 303), (424, 188, 530, 254), (578, 248, 645, 358), (606, 300, 706, 392), (672, 318, 744, 440), (712, 278, 770, 334),
                       (766, 282, 875, 328), (1100, 286, 1168, 334), (1253, 288, 1292, 350), (1206, 346, 1322, 388), (1350, 296, 1440, 340),
                       (1432, 334, 1552, 374), (1552, 342, 1642, 378), (1654, 284, 1768, 380), (286, 340, 394, 446), (92, 376, 243, 470), (1205, 294, 1235, 318)):
    z = float(np.median(d[y1 - 5:y1 + 1, x0 + 8:x1 - 8])); keep = o[y0:y1, x0:x1] > z + .05      # nearer things in front stay in front
    o[y0:y1, x0:x1] = np.where(keep, o[y0:y1, x0:x1], z)
o = ndi.gaussian_filter(o, .6)
o = np.clip((o - np.percentile(o, 1)) / (np.percentile(o, 99.7) - np.percentile(o, 1)), 0, 1)
Image.fromarray((o * 65535).astype(np.uint16)).save("depth_clean.png"); print("depth_clean.png", W, H)

# What is hidden behind every edge, for a camera that circles the city: one plate for each side it can look round.
# Behind an object goes the street right beside it, mirrored at the object's edge, at the depth of that street.
import cv2
src = np.asarray(im)[..., ::-1]; ys, xs = np.mgrid[0:H, 0:W]
for name, s in (("left", -1), ("right", 1)):
    e = np.zeros((H, W), np.int32)                             # distance to the first clearly farther pixel on that side
    for n in range(1, 190):
        x = xs + s * n; ok = (x >= 0) & (x < W)
        far = np.where(ok, o[ys, np.clip(x, 0, W - 1)], 9) < o - .04
        e[(e == 0) & far] = n
    edge = np.clip(xs + s * e, 0, W - 1); m = np.clip(edge + s * (e + 2), 0, W - 1); m = np.where(e > 0, m, xs)
    z = np.where(e > 0, np.minimum(o[ys, np.clip(edge + s * 4, 0, W - 1)], o), o)
    z = np.minimum(ndi.gaussian_filter(ndi.median_filter(z, size=(9, 5)), (3, 1.5)), o)
    z[438:494, 918:980] = np.median(o[470:480, 1000:1050])                                       # behind the monument is City Hall's wall
    fill = src[ys, m]; fill[438:494, 926:972] = src[438:494, 926 + 46 * s:972 + 46 * s]
    cv2.imwrite(f"behind_{name}.jpg", fill, [cv2.IMWRITE_JPEG_QUALITY, 95])
    Image.fromarray((np.clip(z, 0, 1) * 65535).astype(np.uint16)).save(f"behind_{name}_depth.png")
Image.fromarray(((ndi.grey_dilation(o, size=3) - ndi.grey_erosion(o, size=3)).clip(0, .1) * 2550).astype(np.uint8)).save("cliff.png")
