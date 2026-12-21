"""Turn an SVG design into a PNG.

Usage: python /workspace/render.py /workspace/designs/<name>.svg
Writes /workspace/out/<name>.png. The first run downloads and caches the
design's fonts, so it takes a few extra seconds.
"""

import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import resvg_py

FONTS = Path("/workspace/.fonts")
FONT_SOURCE = (
    "https://raw.githubusercontent.com/expo/google-fonts/"
    "2b452f47b1d4766654eb45ff90c0e89960f0f039/font-packages"
)
WEIGHT_NAMES = {400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold"}


def google_font_sources(family: str) -> dict[int, str]:
    for weights in (":wght@400;500;600;700", ":wght@400;700", ""):
        url = f"https://fonts.googleapis.com/css2?family={urllib.parse.quote_plus(family)}{weights}"
        try:
            # A plain user agent makes Google Fonts serve TTF files, which resvg can read.
            request = urllib.request.Request(url, headers={"User-Agent": "curl/8"})
            with urllib.request.urlopen(request, timeout=10) as response:
                css = response.read().decode()
            return {
                int(weight): src
                for weight, src in re.findall(r"font-weight:\s*(\d+);.*?src:\s*url\((.*?)\)", css, re.S)
            }
        except urllib.error.HTTPError:
            continue
    return {}


def fetch_fonts(sources: dict[int, str]) -> dict[int, bytes]:
    fonts = {}
    for weight, url in sources.items():
        with urllib.request.urlopen(url, timeout=10) as response:
            fonts[weight] = response.read()
    return fonts


def download_font(family: str) -> None:
    """Cache the font's TTF files once per sandbox."""
    cache_name = family.replace(" ", "")
    if list(FONTS.glob(cache_name + "-*.ttf")):
        return
    try:
        fonts = fetch_fonts(google_font_sources(family))
    except OSError:
        if family not in {"Fraunces", "Inter"}:
            raise
        # Some sandboxes cannot reach the Google Fonts API.
        fonts = fetch_fonts({
            weight: f"{FONT_SOURCE}/{family.lower()}/{weight}{name}/{family}_{weight}{name}.ttf"
            for weight, name in WEIGHT_NAMES.items()
        })
    if not fonts:
        print(f"Couldn't find {family!r} on Google Fonts, so it was left out.")
    for weight, data in fonts.items():
        (FONTS / f"{cache_name}-{weight}.ttf").write_bytes(data)


svg_path = Path(sys.argv[1])
svg = svg_path.read_text()
FONTS.mkdir(parents=True, exist_ok=True)
for family in set(re.findall(r"font-family=[\"']([^\"',]+)", svg)):
    download_font(family.strip())

png_path = Path("/workspace/out") / (svg_path.stem + ".png")
png_path.parent.mkdir(parents=True, exist_ok=True)
png_path.write_bytes(bytes(resvg_py.svg_to_bytes(svg_string=svg, font_dirs=[str(FONTS)])))
print(f"Saved {png_path}")
