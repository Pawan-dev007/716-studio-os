import shutil
from pathlib import Path
from PIL import ImageFont


def _ffmpeg():
    p = shutil.which("ffmpeg")
    if p:
        return p
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


FFMPEG = _ffmpeg()
DIRS = [Path("C:/Windows/Fonts"), Path("/System/Library/Fonts"), Path("/Library/Fonts"),
        Path("/usr/share/fonts"), Path.home() / ".fonts"]
FONTS = {
    "light": ["Inter-Light.otf", "HelveticaNeue.ttc", "segoeuil.ttf", "Arial.ttf", "arial.ttf", "LiberationSans-Regular.ttf"],
    "regular": ["Inter-Regular.otf", "HelveticaNeue.ttc", "segoeui.ttf", "Arial.ttf", "arial.ttf", "LiberationSans-Regular.ttf"],
    "bold": ["Inter-Bold.otf", "segoeuib.ttf", "Arial Bold.ttf", "arialbd.ttf", "LiberationSans-Bold.ttf"],
}
_cache = {}


def font(weight, size):
    if weight not in _cache:
        for name in FONTS[weight]:
            hit = next((p for d in DIRS if d.exists() for p in d.rglob(name)), None)
            if hit:
                _cache[weight] = str(hit)
                break
        else:
            raise SystemExit("No sans font found")
    return ImageFont.truetype(_cache[weight], size)
