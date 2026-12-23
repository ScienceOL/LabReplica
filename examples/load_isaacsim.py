#!/usr/bin/env python3
"""Minimal NVIDIA Isaac Sim 6.0 loader & articulation demo for LabReplica USD assets.

Usage (inside your Isaac Sim Python environment):
    python examples/load_isaacsim.py --asset liquid_handling_station --root ./labreplica_assets
    python examples/load_isaacsim.py --asset robot_arm_six_axis_gripper --headless --steps 180
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Load and actuate a LabReplica USD asset in NVIDIA Isaac Sim.")
    parser.add_argument("--asset", default="liquid_handling_station", help="LabReplica asset_id")
    parser.add_argument("--root", type=Path, default=Path("./labreplica_assets"), help="Local LabReplica assets dir")
    parser.add_argument("--headless", action="store_true", help="Run without GUI window")
    parser.add_argument("--steps", type=int, default=240, help="Number of simulation steps to run")
    return parser.parse_args()


def ensure_usda(root: Path, asset_id: str) -> Path:
    for subdir in ("assets", "workcells", "scenes"):
        cand = root / subdir / asset_id / "usd" / f"{asset_id}.usda"
        if cand.is_file():
            return cand
    from huggingface_hub import snapshot_download

    root.mkdir(parents=True, exist_ok=True)
    snapshot_download(
        repo_id="ScienceOL/LabReplica",
        repo_type="dataset",
        local_dir=str(root),
        allow_patterns=[
            f"assets/{asset_id}/usd/**",
            f"assets/{asset_id}/asset.json",
            f"workcells/{asset_id}/usd/**",
            f"workcells/{asset_id}/asset.json",
            f"scenes/{asset_id}/usd/**",
            f"scenes/{asset_id}/asset.json",
        ],
    )
    for subdir in ("assets", "workcells", "scenes"):
        cand = root / subdir / asset_id / "usd" / f"{asset_id}.usda"
        if cand.is_file():
            return cand
    raise FileNotFoundError(f"Could not locate USD for '{asset_id}' under {root}/{{assets,workcells,scenes}}")


def main() -> int:
    args = parse_args()
    usda_path = ensure_usda(args.root.expanduser().resolve(), args.asset)

    from isaacsim import SimulationApp

    app = SimulationApp({"headless": args.headless})
    import numpy as np
    from pxr import UsdLux, UsdPhysics

    from isaacsim.core.api import World
    from isaacsim.core.prims import SingleArticulation
    from isaacsim.core.utils.stage import add_reference_to_stage
    from isaacsim.core.utils.types import ArticulationAction

    world = World(stage_units_in_meters=1.0, physics_dt=1.0 / 60.0, rendering_dt=1.0 / 30.0)
    world.scene.add_default_ground_plane()

    dome = UsdLux.DomeLight.Define(world.stage, "/World/DomeLight")
    dome.CreateIntensityAttr(900.0)

    prim_path = f"/World/{args.asset}"
    add_reference_to_stage(usd_path=str(usda_path), prim_path=prim_path)

    prim = world.stage.GetPrimAtPath(prim_path)
    art = None
    if prim.HasAPI(UsdPhysics.ArticulationRootAPI):
        art = SingleArticulation(prim_path=prim_path, name=args.asset)
        world.scene.add(art)

    world.reset()

    if art is not None and art.num_dof:
        props = art.dof_properties
        lower = [float(x) for x in props["lower"]]
        upper = [float(x) for x in props["upper"]]
        print(f"Loaded articulated asset '{args.asset}' with {art.num_dof} DoF: {list(art.dof_names)}")
    else:
        lower, upper = [], []
        print(f"Loaded rigid-body asset '{args.asset}' (0 DoF)")

    for step in range(args.steps):
        if art is not None and art.num_dof:
            phase = 0.5 * (1.0 - math.cos(2.0 * math.pi * step / max(1, args.steps)))
            q_tgt = np.zeros(art.num_dof, dtype=np.float32)
            for i in range(art.num_dof):
                lo, hi = lower[i], upper[i]
                if abs(lo) < np.finfo(np.float32).max and abs(hi) < np.finfo(np.float32).max:
                    bound = hi if abs(hi) >= abs(lo) else lo
                    q_tgt[i] = 0.65 * bound * phase
                else:
                    q_tgt[i] = math.radians(180.0) * phase
            art.apply_action(ArticulationAction(joint_positions=q_tgt))
        world.step(render=not args.headless)

    if art is not None and art.num_dof:
        print("Final joint positions:", np.round(art.get_joint_positions(), 4).tolist())

    app.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
