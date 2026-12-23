"""Convert sRGB HEX, estimate unprofiled CMYK and calculate contrast ratios."""
import argparse
import itertools
import json
import re

from common import execute, slug


def color(value):
    if not re.fullmatch(r"#?[0-9a-fA-F]{6}", value):
        raise ValueError("Expected six-digit HEX, e.g. #24445F.")
    h = value.lstrip("#").upper()
    rgb = tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
    r, g, b = (v / 255 for v in rgb)
    k = 1 - max(r, g, b)
    cmyk = (0, 0, 0, 1) if k == 1 else ((1-r-k)/(1-k), (1-g-k)/(1-k), (1-b-k)/(1-k), k)
    return {"hex": "#" + h, "rgb": list(rgb), "cmyk_estimate_percent": [round(v*100, 2) for v in cmyk]}


def luminance(rgb):
    linear = [v/12.92 if v <= 0.04045 else ((v+0.055)/1.055)**2.4 for v in (x/255 for x in rgb)]
    return sum(v*w for v, w in zip(linear, (0.2126, 0.7152, 0.0722)))


def contrast(a, b):
    high, low = sorted([luminance(a), luminance(b)], reverse=True)
    return round((high+0.05)/(low+0.05), 3)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("colors", nargs="+", metavar="ROLE=HEX")
    args = p.parse_args()
    palette = {}
    for item in args.colors:
        if "=" not in item:
            raise ValueError("Use ROLE=HEX.")
        role, value = item.split("=", 1)
        slug(role)
        if role in palette:
            raise ValueError("Duplicate color role.")
        palette[role] = color(value)
    result = {"palette": palette, "contrast_pairs": [
        {"pair": [a, b], "ratio": contrast(palette[a]["rgb"], palette[b]["rgb"])}
        for a, b in itertools.combinations(palette, 2)],
        "limitations": "CMYK is a mathematical estimate without an ICC profile; not press-ready or Pantone. Contrast ratios are indicative; test actual geometry and backgrounds."}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    raise SystemExit(execute(main))
