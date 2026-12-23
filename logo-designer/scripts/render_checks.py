"""Render actual mark sizes on requested backgrounds for human QA (not automatic design scoring)."""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

from common import execute, file_path, write_json
from export_logo import render_svg, pillow
from palette import color
from svg_qa import audit


def render_checks(source, output, widths, backgrounds):
    source = file_path(source)
    info = audit(source, portable=True)
    if info["errors"]:
        raise ValueError("SVG failed audit: " + "; ".join(info["errors"]))
    widths = sorted(set(widths))
    colors = list(dict.fromkeys(color(c)["hex"] for c in backgrounds))
    if not widths or not colors or len(widths) > 12 or len(colors) > 8 or any(w<1 or w>8192 for w in widths):
        raise ValueError("Choose 1–12 widths (1–8192 px) and 1–8 backgrounds.")
    output.mkdir(exist_ok=False)
    try:
        Image = pillow()
        artifacts = []
        for width in widths:
            raw = output/f"original-{width}px.png"
            report = render_svg(source, raw, width)
            artifacts.append({"filename": raw.name, "kind": "original", **report})
            with Image.open(raw) as im:
                rgba = im.convert("RGBA")
                for bg in colors:
                    dest = output/f"on-{bg[1:].lower()}-{width}px.png"
                    comp = Image.new("RGBA", rgba.size, bg)
                    comp.alpha_composite(rgba)
                    comp.convert("RGB").save(dest)
                    from export_logo import verify_file
                    artifacts.append({"filename": dest.name, "kind": "background simulation",
                                      "background": bg, **verify_file(dest, width)})
        summary = {"source_sha256": info["sha256"], "artifacts": artifacts,
                   "visual_review": "not tested — inspect each actual rendering and record results",
                   "limitations": "Digital background composites only. Use approved separate black/white/mono variants; this tool never recolors source or claims physical proof."}
        write_json(output/"render-checks.json", summary)
        return summary
    except Exception:
        shutil.rmtree(output)
        raise


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--widths", type=int, nargs="+", required=True)
    p.add_argument("--backgrounds", nargs="+", default=["#FFFFFF", "#121827"])
    a = p.parse_args()
    print(json.dumps(render_checks(a.source, a.output, a.widths, a.backgrounds), indent=2))


if __name__ == "__main__":
    raise SystemExit(execute(main))
