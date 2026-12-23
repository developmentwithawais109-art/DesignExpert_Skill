"""Compare exact SVG source and named element subtrees, not automatic visual identity."""
import argparse
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from common import execute, sha256
from svg_qa import parse


def snapshot(root):
    result = {}
    for item in root.iter():
        if item.get("id"):
            ident = item.get("id")
            if ident in result:
                raise ValueError(f"Duplicate ID: {ident}")
            result[ident] = ET.canonicalize(ET.tostring(item, encoding="unicode"), strip_text=True)
    return result


def compare(before, after, locked=()):
    old, new = snapshot(parse(before)), snapshot(parse(after))
    added, removed = sorted(new.keys()-old.keys()), sorted(old.keys()-new.keys())
    changed = sorted(k for k in old.keys() & new.keys() if old[k] != new[k])
    violations = sorted(k for k in locked if k not in old or k not in new or old[k] != new[k])
    return {"identical_bytes": sha256(before) == sha256(after), "added_ids": added,
            "removed_ids": removed, "changed_ids": changed, "locked_subtree_violations": violations,
            "limitations": "ID-based subtree comparison only; inherited style, parent transform, order, unlabelled shapes and references can affect unchanged IDs. Render both versions and inspect optical differences; preserve the baseline."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("before", type=Path)
    p.add_argument("after", type=Path)
    p.add_argument("--locked", nargs="*", default=[])
    a = p.parse_args()
    report = compare(a.before, a.after, a.locked)
    print(json.dumps(report, indent=2))
    return 1 if report["locked_subtree_violations"] else 0


if __name__ == "__main__":
    raise SystemExit(execute(main))
