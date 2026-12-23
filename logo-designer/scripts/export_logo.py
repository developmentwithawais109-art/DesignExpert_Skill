"""Render vetted SVGs and export genuine files; final mode requires recorded approval."""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from common import execute, file_path, sha256, slug, write_json
from palette import color
from project_state import FORMATS, approval, scope_for, verify_source
from svg_qa import audit, parse


def run(args):
    try:
        return subprocess.run(args, check=True, timeout=90, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, text=True)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
        raise RuntimeError(f"Renderer failed: {args[0]}: {str(exc)}") from exc


def binary(name):
    path = shutil.which(name)
    if not path:
        raise RuntimeError(f"{name} is required for this operation.")
    return path


def pillow():
    try:
        from PIL import Image
        return Image
    except ImportError as exc:
        raise RuntimeError("Pillow is needed to open/verify raster exports.") from exc


def viewport(source):
    root = parse(source)
    vb = [float(v) for v in root.get("viewBox").replace(",", " ").split()]
    import re
    factors = {"": 1, "px": 1, "pt": 96/72, "pc": 16, "mm": 96/25.4,
               "cm": 96/2.54, "in": 96}
    def size(key, fallback):
        value = root.get(key)
        if not value:
            return fallback
        match = re.fullmatch(r"([+]?(?:\d+(?:\.\d*)?|\.\d+))(px|pt|pc|mm|cm|in)?", value)
        if not match:
            raise ValueError("Unsupported viewport dimension.")
        return float(match[1])*factors[match[2] or ""]
    w,h = size("width",vb[2]),size("height",vb[3])
    if not (0 < w <= 16384 and 0 < h <= 16384):
        raise ValueError("SVG viewport outside 1–16384 px-equivalent resource limit.")
    return w,h


def render_svg(source, dest, width):
    w,h = viewport(source)
    output_height = max(1, round(width*h/w))
    if output_height > 16384 or width * output_height > 64_000_000:
        raise ValueError("Requested render exceeds 64 megapixels or 16384 px height.")
    run([binary("inkscape"), str(source.resolve()), "--export-type=png",
         f"--export-width={width}", f"--export-filename={dest.resolve()}"])
    return verify_file(dest, expected_width=width)


def verify_file(path: Path, expected_width=None):
    path = file_path(path)
    fmt = path.suffix.lower()[1:]
    report = {"format": fmt, "bytes": path.stat().st_size, "sha256": sha256(path)}
    if fmt in {"png", "jpg"}:
        Image = pillow()
        with Image.open(path) as im:
            if im.format != {"png": "PNG", "jpg": "JPEG"}[fmt]:
                raise ValueError("File extension and decoded image format do not match.")
            im.verify()
        with Image.open(path) as im:
            im.load()
            if expected_width and im.width != expected_width:
                raise ValueError("Actual raster width differs from requested width.")
            rgba = im.convert("RGBA")
            a, b = rgba.getchannel("A").getextrema()
            if b == 0:
                raise ValueError("Rendered image is entirely transparent.")
            report.update(width=im.width, height=im.height,
                          has_transparency=a < 255, mode=im.mode)
            if fmt == "jpg" and a != 255:
                raise ValueError("JPG must be opaque.")
    elif fmt == "svg":
        checked = audit(path, portable=True)
        if checked["errors"]:
            raise ValueError("SVG failed audit: " + "; ".join(checked["errors"]))
        with tempfile.TemporaryDirectory() as tmp:
            report["render"] = render_svg(path, Path(tmp) / "proof.png", 256)
    elif fmt == "pdf":
        try:
            import fitz
        except ImportError as exc:
            raise RuntimeError("PyMuPDF is required to verify PDF exports.") from exc
        with fitz.open(path) as doc:
            if not doc.is_pdf or len(doc) != 1 or doc.is_encrypted:
                raise ValueError("Expected one readable PDF page.")
            page = doc[0]
            if max(page.rect.width, page.rect.height) > 16384 or page.rect.width * page.rect.height > 64_000_000:
                raise ValueError("PDF page exceeds renderer resource limit.")
            if page.get_images(full=True) or not page.get_drawings():
                raise ValueError("PDF must contain vector drawing content, no raster image objects.")
            pix = page.get_pixmap(matrix=fitz.Matrix(0.5, 0.5), alpha=True)
            if not pix.width or not pix.height:
                raise ValueError("PDF render is empty.")
            report.update(pages=1, vector_drawings=len(page.get_drawings()), raster_images=0,
                          width_pt=page.rect.width, height_pt=page.rect.height)
    elif fmt == "eps":
        with path.open("rb") as f:
            if not f.read(32).startswith(b"%!PS-Adobe"):
                raise ValueError("Not a valid PostScript/EPS header.")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/"eps.png"
            run([binary("gs"), "-dSAFER", "-dBATCH", "-dNOPAUSE", "-dEPSCrop", "-sDEVICE=pngalpha",
                 "-r72", f"-sOutputFile={out}", str(path.resolve())])
            report["render"] = verify_file(out)
        report["limitation"] = "EPS renders successfully; independent vector-only/press-readiness certification not performed."
    else:
        raise ValueError(f"Unsupported format: {fmt}")
    return report


def expected_specs(formats, widths):
    return [(fmt, w) for fmt in sorted(set(formats))
            for w in (widths if fmt in {"png", "jpg"} else [None])]


def export_logo(source: Path, out: Path, variant: str, formats, widths,
                jpg_background=None, project=None):
    source = file_path(source)
    slug(variant)
    if source.suffix.lower() != ".svg":
        raise ValueError("Expected an actual SVG source.")
    checked = audit(source, portable=True)
    if checked["errors"]:
        raise ValueError("SVG failed audit: " + "; ".join(checked["errors"]))
    formats = sorted(set(formats))
    widths = sorted(set(widths))
    if not formats or not set(formats) <= set(FORMATS):
        raise ValueError("Unsupported/empty export formats.")
    if bool(set(formats) & {"png", "jpg"}) != bool(widths) or any(w < 1 or w > 8192 for w in widths):
        raise ValueError("Raster exports require widths 1–8192 px; vectors don't use widths.")
    if ("jpg" in formats) != bool(jpg_background):
        raise ValueError("Specify opaque JPG background exactly when exporting JPG.")
    if jpg_background:
        jpg_background = color(jpg_background)["hex"]
    version = project_id = None
    if project:
        data, a = approval(project)
        verify_source(a, variant, source)
        scope = scope_for(a, variant)
        if formats != scope["formats"] or widths != scope["widths"] or jpg_background != scope["jpg_background"]:
            raise ValueError("Export formats, widths or JPG background differ from approved scope.")
        version, project_id = data["version"], data["id"]
    # Render actual source before creating any final files. Keep output isolated.
    out.mkdir(parents=False, exist_ok=False)
    try:
        entries = []
        with tempfile.TemporaryDirectory() as tmp:
            temp = Path(tmp)
            render_svg(source, temp/"proof.png", 256)
            for fmt, w in expected_specs(formats, widths):
                filename = f"{variant}{'-'+str(w)+'px' if w else ''}.{fmt}"
                dest = out/filename
                if fmt == "svg":
                    shutil.copyfile(source, dest)
                elif fmt == "png":
                    render_svg(source, dest, w)
                elif fmt == "jpg":
                    Image = pillow()
                    render_svg(source, temp/"input.png", w)
                    with Image.open(temp/"input.png") as im:
                        rgba = im.convert("RGBA")
                        bg = Image.new("RGBA", rgba.size, jpg_background)
                        bg.alpha_composite(rgba)
                        bg.convert("RGB").save(dest, quality=95, subsampling=0)
                else:
                    run([binary("inkscape"), str(source.resolve()), f"--export-type={fmt}",
                         f"--export-filename={dest.resolve()}"])
                report = verify_file(dest, w)
                entries.append({"filename": filename, "requested_width": w, **report})
        manifest = {"schema_version": 1, "kind": "final" if project else "preview",
                    "project_id": project_id, "version": version, "variant": variant,
                    "source_sha256": sha256(source), "jpg_background": jpg_background, "files": entries,
                    "limitations": "Digital technical checks only. No visual/physical proof, native AI/CDR, press profile or rights certification."}
        write_json(out/"export-manifest.json", manifest)
        return manifest
    except Exception:
        shutil.rmtree(out)
        raise


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path, help="New output folder; parent must exist.")
    p.add_argument("--variant", required=True, type=slug)
    p.add_argument("--formats", nargs="+", choices=FORMATS, required=True)
    p.add_argument("--widths", nargs="*", type=int, default=[])
    p.add_argument("--jpg-background")
    p.add_argument("--final-project", type=Path, help="Approved project JSON. Omit for preview only.")
    a = p.parse_args()
    result = export_logo(a.source, a.output, a.variant, a.formats, a.widths, a.jpg_background, a.final_project)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    raise SystemExit(execute(main))
