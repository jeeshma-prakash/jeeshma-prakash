"""
Run this ONCE on your computer (Python 3, needs internet):

    python embed_images.py

GitHub shows README images inside a sandbox that blocks SVGs from loading
outside pictures. This script downloads your photos from
jeeshma.prception.in and embeds them directly inside the SVGs in ./assets,
so they appear on your GitHub profile. Commit the updated SVGs afterwards.

If Pillow is installed (pip install pillow), photos are also shrunk so the
SVGs stay small and load fast.
"""
import base64
import io
import pathlib
import re
import urllib.request

ASSETS = pathlib.Path(__file__).parent / "assets"
PATTERN = re.compile(r'href="(https://jeeshma\.prception\.in/assets/images/[^"]+)"')
MAX_SIDE = 520  # px; enough for sharp circles on retina screens

try:
    from PIL import Image
except ImportError:
    Image = None

cache = {}


def fetch(url):
    if url in cache:
        return cache[url]
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = urllib.request.urlopen(req, timeout=30).read()
    mime = "image/webp" if url.lower().endswith(".webp") else "image/png"
    if Image is not None:
        img = Image.open(io.BytesIO(data))
        img.thumbnail((MAX_SIDE, MAX_SIDE))
        buf = io.BytesIO()
        img.save(buf, "WEBP", quality=82)
        data, mime = buf.getvalue(), "image/webp"
    uri = f"data:{mime};base64,{base64.b64encode(data).decode()}"
    cache[url] = uri
    print(f"  fetched {url.rsplit('/', 1)[-1]} ({len(data)//1024} KB)")
    return uri


for svg in sorted(ASSETS.glob("*.svg")):
    text = svg.read_text(encoding="utf-8")
    if not PATTERN.search(text):
        continue
    print(f"embedding into {svg.name}")
    text = PATTERN.sub(lambda m: f'href="{fetch(m.group(1))}"', text)
    svg.write_text(text, encoding="utf-8")

print("\nDone! Now commit the assets folder and push.")
