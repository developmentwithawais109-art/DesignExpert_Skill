"""Offline lookup of exact original references; never downloads or copies artwork."""
import argparse
import json
from pathlib import Path

from common import execute, read_json


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("query", help="Keyword(s), e.g. moodboard, vectorization, typography")
    p.add_argument("--manifest", type=Path, default=Path(__file__).resolve().parent.parent / "assets/source-manifest.json")
    p.add_argument("--kind", choices=["all", "links", "screenshots", "transcripts"], default="all")
    p.add_argument("--limit", type=int, default=30)
    a = p.parse_args()
    if a.limit < 1:
        raise ValueError("Limit must be positive.")
    data = read_json(a.manifest)
    terms = a.query.lower().split()
    rows = []
    for kind in ("links", "screenshots", "transcripts"):
        if a.kind not in ("all", kind):
            continue
        for row in data[kind]:
            if all(t in json.dumps(row, ensure_ascii=False).lower() for t in terms):
                rows.append({"kind": kind, **row})
    print(json.dumps({"matches": len(rows), "results": rows[:a.limit],
                      "notice": "Catalogue lookup only; current source availability, visual content and rights have not been checked."}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    raise SystemExit(execute(main))
