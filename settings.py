"""The only file to edit for a text, logo or colour change. Paths are relative to this folder."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WORK = ROOT / "work"

LINE_1 = "SAME CITY. SAME SNOW."
LINE_2 = "HAPPY 2027, BUFFALO."
END_CARD_LINE = "Happy New Year, Buffalo"
BRAND = "716 LAWN CARE"
PHONE = "716-466-9969"
WEBSITE = "716lawncare.com"
BRAND_COLOR = "#1A5C29"
LOGO_FILE = ROOT / "logo.png"      # if missing, BRAND is set as bold text
CITY_IMAGE = ROOT / "city.png"     # if missing, work/city.png is used
MUSIC_FILE = ROOT / "music.mp3"    # if missing, work/music.mp3 is used
FIREWORKS = True
OUTPUT = ROOT / "final" / "reel.mp4"

W, H, FPS, SECONDS = 1080, 1920, 30, 19
