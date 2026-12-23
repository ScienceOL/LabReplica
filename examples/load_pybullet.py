#!/usr/bin/env python3
"""Minimal PyBullet URDF loader & interactive joint slider demo for LabReplica.

Usage:
    pip install pybullet huggingface_hub
    python examples/load_pybullet.py --asset analytical_balance_draft_shield --root ./labreplica_assets
    python examples/load_pybullet.py --asset analytical_balance_draft_shield --headless
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Inspect and actuate a LabReplica URDF asset in PyBullet.")
    parser.add_argument("--asset", default="analytical_balance_draft_shield", help="LabReplica asset_id")
    parser.add_argument("--root", type=Path, default=Path("./labreplica_assets"), help="Local LabReplica assets dir")
    parser.add_argument("--headless", action="store_true", help="Run a short DIRECT-mode physics smoke check")
    return parser.parse_args()


def ensure_urdf(root: Path, asset_id: str) -> tuple[Path, bool]:
    for subdir in ("assets", "workcells", "scenes"):
        urdf = root / subdir / asset_id / "urdf" / f"{asset_id}.urdf"
        meta_path = root / subdir / asset_id / "asset.json"
        if urdf.is_file() and meta_path.is_file():
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            return urdf, bool(meta.get("fixed_base", True))
    from huggingface_hub import snapshot_download

    root.mkdir(parents=True, exist_ok=True)
    snapshot_download(
        repo_id="ScienceOL/LabReplica",
        repo_type="dataset",
        local_dir=str(root),
        allow_patterns=[
            f"assets/{asset_id}/urdf/**",
            f"assets/{asset_id}/asset.json",
            f"workcells/{asset_id}/urdf/**",
            f"workcells/{asset_id}/asset.json",
            f"scenes/{asset_id}/urdf/**",
            f"scenes/{asset_id}/asset.json",
        ],
    )
    for subdir in ("assets", "workcells", "scenes"):
        urdf = root / subdir / asset_id / "urdf" / f"{asset_id}.urdf"
        meta_path = root / subdir / asset_id / "asset.json"
        if urdf.is_file() and meta_path.is_file():
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            return urdf, bool(meta.get("fixed_base", True))
    raise FileNotFoundError(f"Could not locate URDF for '{asset_id}' under {root}/{{assets,workcells,scenes}}")


def main() -> int:
    args = parse_args()
    urdf_path, fixed_base = ensure_urdf(args.root.expanduser().resolve(), args.asset)

    import pybullet as p
    import pybullet_data

    p.connect(p.DIRECT if args.headless else p.GUI)
    p.setAdditionalSearchPath(pybullet_data.getDataPath())
    p.setGravity(0, 0, -9.81)
    p.loadURDF("plane.urdf")

    body_id = p.loadURDF(str(urdf_path), basePosition=[0, 0, 0], useFixedBase=fixed_base)
    movable: list[tuple[int, str, float, float]] = []
    for j in range(p.getNumJoints(body_id)):
        info = p.getJointInfo(body_id, j)
        jtype = info[2]
        if jtype in (p.JOINT_REVOLUTE, p.JOINT_PRISMATIC):
            jname = info[1].decode("utf-8")
            lo, hi = float(info[8]), float(info[9])
            if lo >= hi:
                lo, hi = -3.1416, 3.1416
            movable.append((j, jname, lo, hi))

    print(f"Loaded '{args.asset}' (fixed_base={fixed_base}) with {len(movable)} movable joint(s):")
    for j, jname, lo, hi in movable:
        print(f"  [{j}] {jname}: [{lo:.4f}, {hi:.4f}]")

    if args.headless:
        for _ in range(120):
            p.stepSimulation()
        p.disconnect()
        return 0

    sliders = [p.addUserDebugParameter(jname, lo, hi, 0.0) for _, jname, lo, hi in movable]
    try:
        while p.isConnected():
            for (j, _, _, _), sid in zip(movable, sliders):
                target = p.readUserDebugParameter(sid)
                p.setJointMotorControl2(body_id, j, p.POSITION_CONTROL, targetPosition=target, force=50.0)
            p.stepSimulation()
            time.sleep(1.0 / 60.0)
    finally:
        if p.isConnected():
            p.disconnect()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
