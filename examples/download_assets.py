#!/usr/bin/env python3
"""Download LabReplica 3D assets from Hugging Face (`ScienceOL/LabReplica`).

Examples:
    python examples/download_assets.py --list
    python examples/download_assets.py --asset liquid_handling_station --out ./labreplica_assets
    python examples/download_assets.py --category liquid_handling --articulated-only --format usd --out ./labreplica_assets
    python examples/download_assets.py --all --revision v0.1 --out ./labreplica_assets
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

REPO_ID = "ScienceOL/LabReplica"
DEFAULT_CATALOG = Path(__file__).resolve().parent.parent / "catalog.json"

FORMAT_PATTERNS = {
    "all": ["**"],
    "usd": ["asset.json", "verify.json", "usd/**"],
    "urdf": ["asset.json", "verify.json", "urdf/**"],
    "mesh": ["asset.json", "mesh/**"],
    "preview": ["asset.json", "preview/**"],
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Download LabReplica assets from Hugging Face.")
    parser.add_argument("--asset", action="append", default=[], help="Specific asset_id to download (repeatable)")
    parser.add_argument("--category", action="append", default=[], help="Filter by category (repeatable)")
    parser.add_argument(
        "--type",
        dest="asset_type",
        choices=("object", "workcell", "scene"),
        default=None,
        help="Filter by top-level scope: object (assets/), workcell (workcells/), or scene (scenes/)",
    )
    parser.add_argument(
        "--source-type",
        choices=("real_capture", "online_video", "engineering_standard", "concept_design"),
        default=None,
        help="Filter by provenance source_type",
    )
    parser.add_argument(
        "--complexity",
        choices=("complex_instrument", "simple_instrument", "consumable"),
        default=None,
        help="Filter by complexity tier",
    )
    parser.add_argument("--articulated-only", action="store_true", help="Only download articulated assets (DoF > 0)")
    parser.add_argument("--graspable-only", action="store_true", help="Only download non-fixed-base graspable assets")
    parser.add_argument("--all", action="store_true", help="Download all matching assets in the catalog")
    parser.add_argument(
        "--format",
        choices=tuple(FORMAT_PATTERNS.keys()),
        default="all",
        help="Subset of asset files to fetch (default: all)",
    )
    parser.add_argument("--revision", default="main", help="Hugging Face git revision / tag (e.g., v0.1, main)")
    parser.add_argument("--out", type=Path, default=Path("./labreplica_assets"), help="Local destination directory")
    parser.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG, help="Path to catalog.json")
    parser.add_argument("--list", action="store_true", help="Print catalog summary and exit")
    return parser.parse_args()


def load_catalog(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    args = parse_args()
    catalog = load_catalog(args.catalog)
    assets = catalog["assets"]

    if args.list:
        by_type = catalog.get("by_asset_type", {})
        print(
            f"LabReplica {catalog['version']} — {catalog['total_assets']} entries "
            f"({by_type.get('object', catalog['total_assets'])} objects, "
            f"{by_type.get('workcell', 0)} workcells, {by_type.get('scene', 0)} scenes; "
            f"{catalog['articulated_assets']} articulated, {catalog['total_dof']} DoF)\n"
        )
        if by_type:
            print("Asset types (--type):")
            for t, cnt in sorted(by_type.items()):
                print(f"  {t:24s} {cnt:3d}")
            print()
        print("Categories:")
        for cat, cnt in sorted(catalog["by_category"].items(), key=lambda kv: (-kv[1], kv[0])):
            print(f"  {cat:24s} {cnt:3d}")
        print("\nComplexity tiers:")
        for comp, cnt in sorted(catalog["by_complexity"].items()):
            print(f"  {comp:24s} {cnt:3d}")
        return 0

    selected = []
    if args.asset:
        wanted = set(args.asset)
        known = {a["asset_id"] for a in assets}
        unknown = sorted(wanted - known)
        if unknown:
            raise SystemExit(f"[ERROR] Unknown asset_id(s): {', '.join(unknown)}")
        selected = [a for a in assets if a["asset_id"] in wanted]
    elif (
        args.all
        or args.asset_type
        or args.source_type
        or args.category
        or args.complexity
        or args.articulated_only
        or args.graspable_only
    ):
        cats = set(args.category)
        for a in assets:
            if args.asset_type and a.get("asset_type", "object") != args.asset_type:
                continue
            if args.source_type and a.get("source_type") != args.source_type:
                continue
            if cats and a["category"] not in cats:
                continue
            if args.complexity and a["complexity"] != args.complexity:
                continue
            if args.articulated_only and not a["articulated"]:
                continue
            if args.graspable_only and a["fixed_base"]:
                continue
            selected.append(a)
    else:
        raise SystemExit("Specify --asset <id>, --type <object|workcell|scene>, --category <cat>, --all, or --list.")

    if not selected:
        raise SystemExit("No assets matched the requested filters.")

    try:
        from huggingface_hub import snapshot_download
    except ImportError as exc:
        raise SystemExit("Please install huggingface_hub first: pip install huggingface_hub") from exc

    sub_patterns = FORMAT_PATTERNS[args.format]
    allow_patterns = ["manifest.json"]
    for a in selected:
        aid = a["asset_id"]
        repo_dir = a.get("repo_dir", "assets")
        for sp in sub_patterns:
            allow_patterns.append(f"{repo_dir}/{aid}/{sp}")

    out_dir = args.out.expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"Downloading {len(selected)} entry/entries (format={args.format}, revision={args.revision}) -> {out_dir}")
    snapshot_download(
        repo_id=REPO_ID,
        repo_type="dataset",
        revision=args.revision,
        local_dir=str(out_dir),
        allow_patterns=allow_patterns,
    )
    print(f"Done. Files saved under: {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
