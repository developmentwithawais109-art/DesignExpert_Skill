"""Static SVG safety/vector audit. Structural checks are not visual or legal approval."""
from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path
import xml.etree.ElementTree as ET

from common import execute, file_path, sha256

SVG = "http://www.w3.org/2000/svg"
VECTOR = {"path", "rect", "circle", "ellipse", "polygon", "polyline", "line"}
ALLOWED = VECTOR | {"svg", "g", "defs", "title", "desc", "metadata", "symbol", "use",
                    "linearGradient", "radialGradient", "stop", "clipPath", "mask", "pattern",
                    "marker", "text", "tspan", "textPath"}
COLORS = re.compile(r"#[0-9a-fA-F]{6}(?![0-9a-fA-F])|#[0-9a-fA-F]{3}(?![0-9a-fA-F])")
URL_PATTERN = re.compile(r"url\s*\(\s*(['\"]?)(.*?)\1\s*\)", re.I)


def local(tag):
    return tag.rsplit("}", 1)[-1]


def parse(path):
    path = file_path(path)
    if path.stat().st_size > 10_000_000:
        raise ValueError("SVG exceeds 10 MB audit limit.")
    # Decode explicitly to reject alternate encodings and disallow all DTDs/entities.
    raw = path.read_bytes().decode("utf-8-sig")
    if re.search(r"<!\s*(?:DOCTYPE|ENTITY)", raw, re.I):
        raise ValueError("DTD/entities are not accepted.")
    if re.search(r"<\?(?!xml\s)", raw, re.I):
        raise ValueError("External/other XML processing instructions are not accepted.")
    if "\u0000" in raw:
        raise ValueError("NUL bytes are not accepted.")
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        raise ValueError(f"Invalid SVG XML: {exc}") from exc
    if root.tag != f"{{{SVG}}}svg":
        raise ValueError("Expected a namespaced SVG root.")
    return root


def audit(path: Path, portable=False):
    path = file_path(path)
    errors, warnings = [], []
    result = {"sha256": sha256(path), "errors": errors, "warnings": warnings,
              "portable_requested": portable, "vector_elements": 0, "text_elements": 0,
              "viewbox": None, "literal_hex_colors": [],
              "limitations": "Static checks only; visual balance, hidden/clipped geometry, path quality, licensing, spelling, original identity, small-size recognition and print fidelity require human review and real rendering."}
    try:
        root = parse(path)
    except (ValueError, UnicodeError) as exc:
        errors.append(str(exc))
        return result
    try:
        vb = [float(v) for v in re.split(r"[\s,]+", root.attrib["viewBox"].strip())]
        if len(vb) != 4 or not all(math.isfinite(v) for v in vb) or min(vb[2:]) <= 0:
            raise ValueError()
        result["viewbox"] = vb
    except (KeyError, ValueError):
        errors.append("A finite, positive-width/height viewBox is required.")
    for dim in ("width", "height"):
        if dim in root.attrib:
            match = re.fullmatch(r"([+]?(?:\d+(?:\.\d*)?|\.\d+))(px|pt|pc|mm|cm|in)?", root.attrib[dim])
            if not match or not math.isfinite(float(match[1])) or float(match[1]) <= 0:
                errors.append(f"Invalid or non-absolute root {dim}.")
    ids, refs, colors = set(), set(), set()
    elements = list(root.iter())
    if len(elements) > 100_000:
        errors.append("Too many SVG elements.")
    for el in elements:
        name = local(el.tag)
        if el.tag != f"{{{SVG}}}{name}" or name not in ALLOWED:
            errors.append(f"Unsupported/unsafe element: {name}. Use self-contained vector geometry.")
        if name in VECTOR:
            result["vector_elements"] += 1
            if name == "path" and not el.get("d", "").strip():
                errors.append("Empty path.")
        if name in {"text", "tspan", "textPath"}:
            result["text_elements"] += 1
        id_ = el.get("id")
        if id_:
            if id_ in ids:
                errors.append(f"Duplicate id: {id_}")
            ids.add(id_)
        for k, v in el.attrib.items():
            key = local(k).lower()
            if key.startswith("on") or key in {"base", "src"} or "javascript:" in v.lower() or "@import" in v.lower():
                errors.append(f"Unsafe attribute: {key}")
            if key == "href":
                if not v.startswith("#") or len(v) < 2:
                    errors.append("External/data href rejected.")
                else:
                    refs.add(v[1:])
            if key == "style" and ("\\" in v or "/*" in v or "@" in v):
                errors.append("Complex/escaped inline CSS rejected.")
            if re.search(r"url\s*\(", v, re.I):
                urls = list(URL_PATTERN.finditer(v))
                if not urls:
                    errors.append("Malformed URL reference.")
                for match in urls:
                    target = match[2].strip()
                    if not target.startswith("#") or len(target) < 2:
                        errors.append("External/data URL rejected.")
                    else:
                        refs.add(target[1:])
            if key in {"fill", "stroke", "stop-color", "style", "color"}:
                for match in COLORS.findall(v):
                    h = match.upper()
                    colors.add(h if len(h) == 7 else "#" + "".join(c*2 for c in h[1:]))
            if key in {"display", "visibility", "opacity"} and v.strip() in {"none", "hidden", "0"}:
                warnings.append("Some content is hidden; inspect intentional visibility.")
    if refs - ids:
        errors.append("Missing local resource IDs: " + ", ".join(sorted(refs-ids)))
    if result["vector_elements"] == 0:
        errors.append("No vector drawing elements found.")
    if result["text_elements"]:
        (errors if portable else warnings).append("Live text requires fonts; use authorized outlined portable master when appropriate.")
    result["literal_hex_colors"] = sorted(colors)
    result["errors"] = sorted(set(errors))
    result["warnings"] = sorted(set(warnings))
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("svg", type=Path)
    p.add_argument("--portable", action="store_true", help="Reject live text and require portable vector geometry.")
    a = p.parse_args()
    result = audit(a.svg, a.portable)
    print(json.dumps(result, indent=2))
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(execute(main))
