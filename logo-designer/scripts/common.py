"""Small, offline helpers shared by the logo designer CLI tools."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path


def sha256(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data, *, replace=False):
    """Write JSON without silently replacing records or output files."""
    payload = json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    if replace:
        import os
        import tempfile
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent,
                                         prefix=".logo-", delete=False) as f:
            temp = Path(f.name)
            f.write(payload)
        try:
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)
    else:
        with path.open("x", encoding="utf-8") as f:
            f.write(payload)


def slug(value: str) -> str:
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value) or len(value) > 80:
        raise ValueError("Use a short lowercase kebab-case identifier.")
    return value


def file_path(value: str | Path) -> Path:
    path = Path(value)
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Expected a regular, non-symlink file: {path}")
    return path


def safe_child(folder: Path, name: str) -> Path:
    if not name or Path(name).name != name or name in {".", ".."} or "\\" in name:
        raise ValueError(f"Unsafe filename: {name!r}")
    return file_path(folder / name)


def execute(main):
    try:
        return main() or 0
    except (ValueError, OSError, RuntimeError, KeyError, TypeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
