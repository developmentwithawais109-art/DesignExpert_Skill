"""Package only verified exports of the currently approved version; verify ZIP checksums."""
from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from pathlib import Path

from common import execute, file_path, read_json, safe_child, sha256, slug
from export_logo import expected_specs, verify_file
from project_state import approval, scope_for


def validate_export(folder, project, a):
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError("Export input must be a regular directory.")
    m = read_json(safe_child(folder, "export-manifest.json"))
    variant = slug(m["variant"])
    if (m["schema_version"] != 1 or m["kind"] != "final" or
            m["project_id"] != project["id"] or m["version"] != project["version"] or
            m["source_sha256"] != a["sources"].get(variant) or variant not in a["sources"]
            ):
        raise ValueError("Export manifest is not bound to current approval.")
    scope = scope_for(a, variant)
    if m["jpg_background"] != scope["jpg_background"]:
        raise ValueError("Export background does not match approved variant scope.")
    expected = {(fmt,w) for fmt,w in expected_specs(scope["formats"], scope["widths"])}
    seen = set()
    output = {}
    for item in m["files"]:
        fmt, w = item["format"], item["requested_width"]
        fname = f"{variant}{'-'+str(w)+'px' if w else ''}.{fmt}"
        if (fmt,w) not in expected or (fmt,w) in seen or item["filename"] != fname:
            raise ValueError("Unexpected, duplicate or misnamed export.")
        seen.add((fmt,w))
        f = safe_child(folder, fname)
        verified = verify_file(f, w)
        if verified["sha256"] != item["sha256"] or verified["format"] != fmt:
            raise ValueError(f"Modified or mislabeled export: {fname}")
        if fmt == "svg" and verified["sha256"] != a["sources"][variant]:
            raise ValueError("SVG differs from the approved master bytes.")
        output[f"logos/{fname}"] = f
    if seen != expected:
        raise ValueError("Incomplete approved export scope.")
    return variant, output


def validate_archive(path: Path):
    with zipfile.ZipFile(file_path(path)) as z:
        names = z.namelist()
        if len(names) != len(set(names)) or any(
                n.startswith("/") or "\\" in n or any(p in {"", ".", ".."} for p in n.split("/"))
                for n in names):
            raise ValueError("Unsafe or duplicate ZIP member names.")
        if z.testzip() is not None:
            raise ValueError("ZIP CRC failed.")
        m = json.loads(z.read("manifest.json"))
        if m["schema_version"] != 1 or set(names) != {"manifest.json", *m["files"]}:
            raise ValueError("ZIP contents differ from manifest.")
        for name, item in m["files"].items():
            with z.open(name) as f:
                digest = hashlib.file_digest(f, "sha256").hexdigest()
            if digest != item["sha256"] or z.getinfo(name).file_size != item["bytes"]:
                raise ValueError(f"Manifest checksum/size mismatch: {name}")
    return {"verified": True, "project_id": m["project_id"], "version": m["version"],
            "file_count": len(m["files"]), "archive_sha256": sha256(path),
            "limitations": "Integrity check only, not a cryptographic client signature or rights/print certification."}


def package(project_path, output, exports, guidelines, qa_report, extra=()):
    project, a = approval(project_path)
    if output.suffix.lower() != ".zip":
        raise ValueError("Delivery output must be .zip.")
    # No state file, credentials or unrequested local folders are copied.
    files, seen = {}, set()
    for folder in exports:
        variant, group = validate_export(folder, project, a)
        if variant in seen:
            raise ValueError("Duplicate variant export folder.")
        seen.add(variant)
        files.update(group)
    if seen != set(a["sources"]):
        raise ValueError("Missing approved variants.")
    for label, path in (("logo-guidelines", guidelines), ("qa-report", qa_report),
                        *((f"support-{i+1}", f) for i,f in enumerate(extra))):
        path = file_path(path)
        if path.suffix.lower() not in {".md", ".txt", ".pdf"} or path.stat().st_size == 0:
            raise ValueError("Supply actual non-empty approved documentation (.md, .txt, .pdf).")
        if path.suffix.lower() == ".pdf":
            try:
                import fitz
                with fitz.open(path) as doc:
                    if not doc.is_pdf or not len(doc) or doc.is_encrypted:
                        raise ValueError("Unreadable documentation PDF.")
            except ImportError as exc:
                raise RuntimeError("PyMuPDF required to inspect document PDFs.") from exc
        files[f"documentation/{label}{path.suffix.lower()}"] = path
    m = {"schema_version": 1, "project_id": project["id"], "version": project["version"],
         "approval_decision": a["decision"], "source_hashes": a["sources"],
         "files": {n: {"sha256": sha256(f), "bytes": f.stat().st_size} for n,f in sorted(files.items())},
         "notice": "Only supplied, approved assets; human checks and documented limits remain necessary."}
    created = False
    try:
        with zipfile.ZipFile(output, "x", compression=zipfile.ZIP_DEFLATED) as z:
            created = True
            for name, path in sorted(files.items()):
                z.write(path, name)
            z.writestr("manifest.json", json.dumps(m, indent=2)+"\n")
        return validate_archive(output)
    except Exception:
        if created:
            output.unlink(missing_ok=True)
        raise


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    pack = sub.add_parser("pack")
    pack.add_argument("project", type=Path)
    pack.add_argument("output", type=Path)
    pack.add_argument("--exports", type=Path, nargs="+", required=True)
    pack.add_argument("--guidelines", type=Path, required=True)
    pack.add_argument("--qa-report", type=Path, required=True)
    pack.add_argument("--support", type=Path, nargs="*", default=[])
    verify = sub.add_parser("verify")
    verify.add_argument("archive", type=Path)
    a = p.parse_args()
    result = (package(a.project, a.output, a.exports, a.guidelines, a.qa_report, a.support)
              if a.command == "pack" else validate_archive(a.archive))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    raise SystemExit(execute(main))
