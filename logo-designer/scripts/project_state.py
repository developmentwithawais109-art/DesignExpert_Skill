"""Record explicit client decisions; bind final approval to exact source bytes."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from common import execute, file_path, read_json, sha256, slug, write_json

STAGES = (
    "brief", "research-positioning", "category-style", "moodboard", "concept-exploration",
    "concept-selection", "refinement", "quality-assurance", "final-presentation", "delivery",
)
FORMATS = ("svg", "png", "jpg", "pdf", "eps")


def date():
    return datetime.now(timezone.utc).isoformat()


def load_project(path: Path):
    data = read_json(file_path(path))
    if data.get("schema_version") != 1 or not isinstance(data.get("version"), int):
        raise ValueError("Unsupported project record.")
    return data


def approval(path: Path):
    data = load_project(path)
    a = data.get("final_approval")
    if not a or a["version"] != data["version"] or a["decision"] not in {"approved", "delegated"}:
        raise ValueError("Current version has no recorded final approval/delegation.")
    return data, a


def verify_source(a, variant: str, source: Path):
    slug(variant)
    if a["sources"].get(variant) != sha256(file_path(source)):
        raise ValueError(f"{variant}: source bytes differ from the approved source.")


def normalize_scope(formats, widths, jpg_background=None):
    if not isinstance(formats, list) or not formats or not set(formats) <= set(FORMATS):
        raise ValueError("Select supported output formats.")
    if not isinstance(widths, list) or any(type(w) is not int or w < 1 or w > 8192 for w in widths):
        raise ValueError("Raster widths must be integers between 1 and 8192 px.")
    formats, widths = sorted(set(formats)), sorted(set(widths))
    if bool(set(formats) & {"png", "jpg"}) != bool(widths):
        raise ValueError("Specify widths exactly when PNG/JPG are selected.")
    if ("jpg" in formats) != bool(jpg_background):
        raise ValueError("Specify an approved opaque JPG background exactly when JPG is selected.")
    if jpg_background:
        from palette import color
        jpg_background = color(jpg_background)["hex"]
    return {"formats": formats, "widths": widths, "jpg_background": jpg_background}


def scope_for(a, variant):
    return a["output_scope"][variant]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init")
    init.add_argument("project", type=Path)
    init.add_argument("--brand", required=True)
    init.add_argument("--id", required=True, type=slug)
    init.add_argument("--mode", choices=["new", "redesign", "targeted", "single-stage"], default="new")
    init.add_argument("--brief", required=True)
    gate = sub.add_parser("gate")
    gate.add_argument("project", type=Path)
    gate.add_argument("stage", choices=STAGES)
    gate.add_argument("decision", choices=["pending", "proposed", "approved", "delegated", "rejected"])
    gate.add_argument("--note", required=True)
    gate.add_argument("--by")
    gate.add_argument("--confirmed", action="store_true")
    rev = sub.add_parser("revision")
    rev.add_argument("project", type=Path)
    rev.add_argument("--feedback", required=True)
    rev.add_argument("--locked", required=True)
    final = sub.add_parser("approve-final")
    final.add_argument("project", type=Path)
    final.add_argument("--source", action="append", required=True, metavar="VARIANT=SVG")
    final.add_argument("--formats", nargs="+", choices=FORMATS)
    final.add_argument("--scope-file", type=Path, help="JSON per-variant approved formats, widths and optional JPG backgrounds.")
    final.add_argument("--widths", nargs="*", type=int, default=[])
    final.add_argument("--jpg-background", help="Explicitly approved opaque HEX background for JPG.")
    final.add_argument("--by", required=True)
    final.add_argument("--note", required=True)
    final.add_argument("--qa-note", required=True)
    final.add_argument("--confirmed", action="store_true")
    final.add_argument("--delegated", action="store_true")
    show = sub.add_parser("show")
    show.add_argument("project", type=Path)
    a = p.parse_args()
    if a.command == "init":
        write_json(a.project, {"schema_version": 1, "id": a.id, "brand": a.brand,
                              "mode": a.mode, "brief": a.brief, "version": 1,
                              "events": [], "final_approval": None})
        return
    data = load_project(a.project)
    if a.command == "show":
        import json
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return
    event = {"date": date(), "version": data["version"], "action": a.command}
    if a.command == "gate":
        if a.stage == "delivery" and a.decision in {"approved", "delegated"}:
            approval(a.project)
        if a.decision in {"approved", "delegated"} and (not a.confirmed or not a.by):
            raise ValueError("Record actual explicit confirmation and approver with --confirmed --by.")
        if not a.note.strip():
            raise ValueError("Decision note is required.")
        if data.get("final_approval") and a.stage != "delivery":
            raise ValueError("Record a new revision before changing a pre-delivery decision.")
        event.update(stage=a.stage, decision=a.decision, note=a.note, by=a.by)
    elif a.command == "revision":
        event.update(feedback=a.feedback, locked_elements=a.locked, previous_approval=data["final_approval"])
        data["final_approval"] = None
        data["version"] += 1
    elif a.command == "approve-final":
        if not a.confirmed or not all(v.strip() for v in (a.by, a.note, a.qa_note)):
            raise ValueError("Final approval requires actual client confirmation/delegation and QA note.")
        if data.get("final_approval"):
            raise ValueError("Final version already approved; record revision to change it.")
        sources = {}
        for entry in a.source:
            if "=" not in entry:
                raise ValueError("Use --source variant=path.svg.")
            variant, name = entry.split("=", 1)
            slug(variant)
            source = file_path(name)
            if variant in sources or source.suffix.lower() != ".svg":
                raise ValueError("Require unique variants and actual SVG source filenames.")
            from svg_qa import audit
            if audit(source, portable=True)["errors"]:
                raise ValueError(f"Source did not pass portable SVG checks: {source}")
            sources[variant] = sha256(source)
        if a.scope_file:
            if a.formats or a.widths or a.jpg_background:
                raise ValueError("Use either --scope-file or shared --formats/--widths/--jpg-background.")
            raw = read_json(file_path(a.scope_file))
            if not isinstance(raw, dict) or set(raw) != set(sources):
                raise ValueError("Scope file must name exactly the approved source variants.")
            output_scope = {}
            for variant, spec in raw.items():
                if not isinstance(spec, dict) or not set(spec) <= {"formats", "widths", "jpg_background"}:
                    raise ValueError("Invalid or unexpected variant scope fields.")
                output_scope[variant] = normalize_scope(spec.get("formats"), spec.get("widths", []),
                                                        spec.get("jpg_background"))
        else:
            shared = normalize_scope(a.formats, a.widths, a.jpg_background)
            output_scope = {variant: shared for variant in sources}
        current_checks = {e.get("stage"): e.get("decision") for e in data["events"]
                          if e.get("action") == "gate" and e["version"] == data["version"]}
        if current_checks.get("quality-assurance") not in {"approved", "delegated"}:
            raise ValueError("Record current-version quality-assurance gate.")
        if data["mode"] in {"new", "redesign"}:
            # Require explicit approval/delegation of the material gates from the history.
            latest = {}
            for e in data["events"]:
                if e.get("action") == "gate":
                    latest[e["stage"]] = e["decision"]
            needed = [s for s in ("brief", "research-positioning", "category-style", "moodboard",
                                   "concept-selection", "refinement", "quality-assurance")
                      if latest.get(s) not in {"approved", "delegated"}]
            if needed:
                raise ValueError("Unconfirmed material gates: " + ", ".join(needed))
        # A record is evidence supplied by the operator, not independent authentication.
        data["final_approval"] = dict(version=data["version"], decision="delegated" if a.delegated else "approved",
                                      by=a.by, date=date(), note=a.note, qa_note=a.qa_note, sources=sources,
                                      output_scope=output_scope)
        event["approval"] = data["final_approval"]
    data["events"].append(event)
    write_json(a.project, data, replace=True)


if __name__ == "__main__":
    raise SystemExit(execute(main))
