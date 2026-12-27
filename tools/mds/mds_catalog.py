#!/usr/bin/env python3
"""E2A MDS v1 — component catalog: validate motion-system/catalog/*.json and generate CATALOG.md + catalog/index.json.

Checks per entry: JSON Schema subset (motion-system/catalog/schema.json), unique id, id prefix matches module, `file` exists,
`export` is exported by that file, profiles exist, preview still exists (warning), status rules:
`experimental | candidate` for workers; `approved` ONLY with `approved_by_owner: {date, message}` (owner decision).

Usage:
  python3 tools/mds/mds_catalog.py            # validate + write CATALOG.md and catalog/index.json
  python3 tools/mds/mds_catalog.py --check    # validate only; exit 1 on any error (CI / before commit)
  python3 tools/mds/mds_catalog.py --catalog-dir DIR --root DIR --out-md X --out-index Y   (tests / fixtures)
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
PREFIX = {"tr": "transitions", "ty": "type", "sp": "sports", "ph": "photo", "3d": "three", "sb": "subs", "au": "audio",
          "tc": "tactical", "demo": "demos", "lab": "lab"}
TYPES = {"string": str, "integer": int, "number": (int, float), "object": dict, "array": list, "boolean": bool, "null": type(None)}


# ----------------------------------------------------------------------------- minimal JSON Schema subset
def schema_errors(value, schema: dict, path: str = "") -> list[str]:
    E = []
    t = schema.get("type")
    if t:
        ts = t if isinstance(t, list) else [t]
        ok = any(isinstance(value, TYPES[x]) and not (x in ("integer", "number") and isinstance(value, bool)) for x in ts)
        if not ok:
            return [f"{path or '<entry>'}: expected {t}, got {type(value).__name__}"]
    if "enum" in schema and value not in schema["enum"]:
        E.append(f"{path}: '{value}' not in {schema['enum']}")
    if isinstance(value, str):
        if "pattern" in schema and not re.search(schema["pattern"], value):
            E.append(f"{path}: '{value}' does not match {schema['pattern']}")
        if len(value) < schema.get("minLength", 0):
            E.append(f"{path}: shorter than {schema['minLength']}")
    if isinstance(value, dict):
        for r in schema.get("required", []):
            if r not in value:
                E.append(f"{path + '.' if path else ''}{r}: required")
        for k, sub in schema.get("properties", {}).items():
            if k in value:
                E += schema_errors(value[k], sub, f"{path + '.' if path else ''}{k}")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            E.append(f"{path}: needs >= {schema['minItems']} item(s)")
        if "items" in schema:
            for i, v in enumerate(value):
                E += schema_errors(v, schema["items"], f"{path}[{i}]")
    return E


def exported(src: str, name: str, suffix: str) -> bool:
    n = re.escape(name)
    if suffix in (".py", ".sh"):
        return bool(re.search(rf"^(def|class)\s+{n}\b|^{n}\s*=", src, re.M))
    pats = [rf"export\s+(?:default\s+)?(?:async\s+)?(?:const|let|var|function\*?|class|type|interface|enum)\s+{n}\b",
            rf"export\s*\{{[^}}]*\b{n}\b[^}}]*\}}", rf"export\s+default\s+{n}\b"]
    return any(re.search(p, src) for p in pats)


# ----------------------------------------------------------------------------- load / validate
def load_entries(cat_dir: pathlib.Path) -> tuple[list[tuple[str, dict]], list[str]]:
    out, E = [], []
    for f in sorted(cat_dir.glob("*.json")):
        if f.name in ("schema.json", "index.json"):
            continue
        try:
            data = json.loads(f.read_text())
        except Exception as e:
            E.append(f"{f.name}: invalid JSON ({e})")
            continue
        items = data.get("components", None) if isinstance(data, dict) else data
        if not isinstance(items, list):
            E.append(f"{f.name}: must be an array of entries or {{'components': [...]}}")
            continue
        for e in items:
            out.append((f.name, e))
    return out, E


def validate(entries, schema, root: pathlib.Path, profiles: set[str]) -> tuple[list[str], list[str]]:
    E, W = [], []
    seen = {}
    src_cache: dict[str, str] = {}
    for fname, e in entries:
        if not isinstance(e, dict):
            E.append(f"{fname}: entry is not an object")
            continue
        eid = e.get("id", "?")
        tag = f"{fname}:{eid}"
        E += [f"{tag}: {m}" for m in schema_errors(e, schema)]
        if eid in seen:
            E.append(f"{tag}: duplicate id (also in {seen[eid]})")
        seen[eid] = fname
        pre = eid.split(".")[0] if "." in eid else None
        if pre in PREFIX and e.get("module") and PREFIX[pre] != e["module"]:
            E.append(f"{tag}: id prefix '{pre}.' belongs to module '{PREFIX[pre]}', not '{e['module']}'")
        mod_file = fname[:-5]
        if e.get("module") and mod_file in PREFIX.values() and mod_file != e["module"]:
            W.append(f"{tag}: entry of module '{e['module']}' lives in {fname}")
        st = e.get("status")
        if st == "approved":
            ab = e.get("approved_by_owner")
            if not (isinstance(ab, dict) and ab.get("date") and ab.get("message")):
                E.append(f"{tag}: status 'approved' requires approved_by_owner {{date, message}} (owner only)")
        elif "approved_by_owner" in e and st != "approved":
            W.append(f"{tag}: approved_by_owner present but status is '{st}'")
        fp = e.get("file")
        if isinstance(fp, str):
            p = root / fp
            if not p.exists():
                E.append(f"{tag}: file '{fp}' does not exist")
            elif isinstance(e.get("export"), str):
                if fp not in src_cache:
                    src_cache[fp] = p.read_text(errors="replace")
                if not exported(src_cache[fp], e["export"], p.suffix):
                    E.append(f"{tag}: '{e['export']}' is not exported by {fp}")
        for pr in e.get("profiles", []) or []:
            if profiles and pr not in profiles:
                E.append(f"{tag}: unknown profile '{pr}'")
        still = (e.get("preview") or {}).get("still")
        if still and not (root / still).exists():
            W.append(f"{tag}: preview still '{still}' missing")
        if st == "candidate" and not still:
            W.append(f"{tag}: candidate without a preview still")
        rc = e.get("render_cost") or {}
        if st == "candidate" and rc.get("ms_per_frame") is None:
            W.append(f"{tag}: candidate without render_cost.ms_per_frame")
    return E, W


# ----------------------------------------------------------------------------- outputs
MOD_ORDER = ["transitions", "type", "sports", "photo", "three", "subs", "tactical", "audio", "demos", "lab"]


def _cell(s) -> str:
    return str(s).replace("|", "/").replace("\n", " ")


def render_md(entries) -> str:
    es = [e for _, e in entries if isinstance(e, dict)]
    counts = {}
    for e in es:
        counts[e.get("status", "?")] = counts.get(e.get("status", "?"), 0) + 1
    L = ["# E2A Motion Design System — component catalog", "",
         "Generated by `python3 tools/mds/mds_catalog.py` from `motion-system/catalog/*.json`. Do not edit by hand.", "",
         f"**{len(es)} components** · " + " · ".join(f"{k}: {v}" for k, v in sorted(counts.items())), "",
         "Status: `experimental` renders · `candidate` rendered + automatic QC PASS + visually reviewed · `approved` = owner only.", ""]
    mods = sorted({e.get("module", "?") for e in es}, key=lambda m: MOD_ORDER.index(m) if m in MOD_ORDER else 99)
    for m in mods:
        L += [f"## {m}", "", "| id | name | status | purpose | profiles | cost | preview |", "|---|---|---|---|---|---|---|"]
        for e in sorted([x for x in es if x.get("module") == m], key=lambda x: x.get("id", "")):
            pv = e.get("preview") or {}
            prev = f"{pv.get('composition', '')}@{pv.get('frame', '')}" + (f" ([still]({pathlib.Path(pv['still']).relative_to('motion-system') if pv['still'].startswith('motion-system/') else pv['still']}))" if pv.get("still") else "")
            rc = e.get("render_cost") or {}
            cost = rc.get("class", "?") + (f" {rc['ms_per_frame']:.0f} ms/f" if isinstance(rc.get("ms_per_frame"), (int, float)) else "")
            L.append(f"| `{e.get('id')}` | {_cell(e.get('name', ''))} | {e.get('status')} | {_cell(e.get('purpose', ''))} | "
                     f"{', '.join(e.get('profiles', []))} | {cost} | {_cell(prev)} |")
        L.append("")
    return "\n".join(L) + "\n"


def render_index(entries) -> dict:
    comps = []
    for fname, e in entries:
        if not isinstance(e, dict):
            continue
        comps.append({k: e.get(k) for k in ("id", "module", "name", "status", "purpose", "file", "export", "profiles", "use_for",
                                            "avoid_for", "duration", "render_cost", "preview")} | {"source": f"motion-system/catalog/{fname}"})
    comps.sort(key=lambda c: c["id"] or "")
    return {"schema": "mds-catalog-index/1", "generated_by": "tools/mds/mds_catalog.py", "count": len(comps), "components": comps}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--catalog-dir")
    ap.add_argument("--schema")
    ap.add_argument("--out-md")
    ap.add_argument("--out-index")
    a = ap.parse_args(argv)
    root = pathlib.Path(a.root)
    cat = pathlib.Path(a.catalog_dir) if a.catalog_dir else root / "motion-system" / "catalog"
    schema = json.loads(pathlib.Path(a.schema or (ROOT / "motion-system" / "catalog" / "schema.json")).read_text())
    prof_dir = root / "motion-system" / "profiles"
    profiles = {p.stem for p in prof_dir.glob("*.json")} if prof_dir.exists() else set()
    entries, E = load_entries(cat)
    E2, W = validate(entries, schema, root, profiles)
    E += E2
    for w in W:
        print("warn ", w)
    for e in E:
        print("ERROR", e)
    print(f"{len(entries)} entries, {len(E)} error(s), {len(W)} warning(s)")
    if not a.check:
        md = pathlib.Path(a.out_md) if a.out_md else root / "motion-system" / "CATALOG.md"
        ix = pathlib.Path(a.out_index) if a.out_index else cat / "index.json"
        md.write_text(render_md(entries))
        ix.write_text(json.dumps(render_index(entries), indent=1, ensure_ascii=False) + "\n")
        print(f"wrote {md} and {ix}")
    return 1 if E else 0


if __name__ == "__main__":
    sys.exit(main())
