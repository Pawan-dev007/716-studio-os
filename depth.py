"""City photo -> work/depth_raw.png (model) -> work/depth.png (cleaned; white = near).

work/scene.json, written after looking at the photo, may hold:
  "upright":  [{"poly": [[x, y], ...], "base": [x, y]}]   thin tall objects -> depth of the ground at their base
  "soft":     [[[x, y], ...], ...]                        trees / open ground  -> heavy blur, feathered
  "keep":     [[[x, y], ...], ...]                        buildings inside a soft area that must stay sharp
"""
import json
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import settings as S


def poly_mask(size, polys):
    im = Image.new("L", size, 0)
    d = ImageDraw.Draw(im)
    for p in polys:
        d.polygon([tuple(q) for q in p], fill=255)
    return np.asarray(im, np.float32) / 255


def run_model(photo, out):
    import torch
    from transformers import AutoImageProcessor, AutoModelForDepthEstimation
    name = "depth-anything/Depth-Anything-V2-Small-hf"
    proc = AutoImageProcessor.from_pretrained(name)
    model = AutoModelForDepthEstimation.from_pretrained(name).eval()
    # larger than the default 518 so building edges stay crisp
    x = proc(images=photo, return_tensors="pt", size={"height": 924, "width": 1386})
    with torch.no_grad():
        d = model(**x).predicted_depth[0].float().numpy()
    d = (d - d.min()) / (d.max() - d.min())
    Image.fromarray((d * 65535).astype(np.uint16)).save(out)


def main():
    src = S.CITY_IMAGE if S.CITY_IMAGE.exists() else S.WORK / "city.png"
    photo = Image.open(src).convert("RGB")
    raw = S.WORK / "depth_raw.png"
    if not raw.exists() or "--model" in sys.argv:
        run_model(photo, raw)
    d = np.asarray(Image.open(raw)).astype(np.float32)
    if d.ndim == 3:
        d = d[..., 0]
    d = np.asarray(Image.fromarray(d).resize(photo.size, Image.BICUBIC))
    d = (d - d.min()) / (d.max() - d.min())
    d = ndi.gaussian_filter(ndi.grey_dilation(d, size=(5, 5)), 1.2)

    sc = S.WORK / "scene.json"
    scene = json.loads(sc.read_text()) if sc.exists() else {}
    if scene.get("soft"):
        m = poly_mask(photo.size, scene["soft"])
        if scene.get("keep"):
            m *= 1 - poly_mask(photo.size, scene["keep"])
        m = ndi.gaussian_filter(m, 10)
        # blur only what is inside the mask, so building depth does not bleed out
        w = ndi.gaussian_filter(m, 28) + 1e-4
        d = d * (1 - m) + ndi.gaussian_filter(d * m, 28) / w * m
    for o in scene.get("upright", []):
        bx, by = o["base"]
        z = float(np.median(d[by - 3:by + 4, bx - 6:bx + 7]))
        m = ndi.gaussian_filter(poly_mask(photo.size, [o["poly"]]), 1.2)
        d = d * (1 - m) + z * m
    Image.fromarray((np.clip(d, 0, 1) * 255).round().astype(np.uint8)).save(S.WORK / "depth.png")
    print("depth.png", photo.size)


if __name__ == "__main__":
    main()
