# LabReplica

<p align="center">
  <strong>Open, articulated, simulation-ready 3D laboratory assets for scientific robotics and embodied AI.</strong>
</p>

<p align="center">
  <a href="https://scienceol.github.io/LabReplica/">
    <img src="https://img.shields.io/badge/🌐%20Project%20Page-Interactive%20Explorer-111827?style=flat-square" alt="Project Page" />
  </a>
  <a href="https://huggingface.co/datasets/ScienceOL/LabReplica">
    <img src="https://img.shields.io/badge/🤗%20Hugging%20Face-ScienceOL%2FLabReplica-FFD21E?style=flat-square" alt="Hugging Face Dataset" />
  </a>
  <a href="https://github.com/ScienceOL/LabReplica/releases/tag/v0.2">
    <img src="https://img.shields.io/badge/Release-v0.2.1%20(441%20Assets)-2563EB?style=flat-square" alt="Release v0.2" />
  </a>
  <img src="https://img.shields.io/badge/Isaac%20Sim%206.0-441%2F441%20PASS-16A34A?style=flat-square" alt="Isaac Sim 6.0 Verified" />
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/Assets-CC%20BY%204.0-6B7280?style=flat-square" alt="CC BY 4.0" />
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/Code-Apache%202.0-6B7280?style=flat-square" alt="Apache 2.0" />
  </a>
</p>

![LabReplica Gallery](docs/gallery.jpg)

**LabReplica** is an open collection of metric-scale, physics-verified 3D digital replicas of real-world scientific instruments, benchtop automation equipment, and graspable laboratory consumables. Every asset ships ready to load in **NVIDIA Isaac Sim (`UsdPhysics` USD)**, **URDF** simulators (MuJoCo / PyBullet / Genesis / SAPIEN), and standard 3D viewers (**GLB / USDZ**).

> **Repository split**: All 3D asset files (USD, URDF, GLB, USDZ, previews) are hosted on **[Hugging Face (`ScienceOL/LabReplica`)](https://huggingface.co/datasets/ScienceOL/LabReplica)**. This GitHub repository serves as the lightweight entrypoint, searchable catalog ([`ASSETS.md`](ASSETS.md) / [`catalog.json`](catalog.json)), download & simulator quickstart scripts, and community asset request tracker.

---

## Highlights

- **441 Physics-Verified Assets**: Every asset passes geometry, real-world metric scale, ground-contact, kinematic-tree, and **NVIDIA Isaac Sim 6.0 PhysX** rest-stability & active joint-tracking checks (`441/441 PASS`).
- **Rich Articulation**: **375 articulated assets** spanning **2571 degrees of freedom** (XYZ gantries, hinged lids, sliding draft shields & sashes, drawers, doors, plungers, rotors, valves, screw caps) — **301 fixed-base** instruments and **140 graspable** tools & labware across **16 laboratory categories**.
- **Multi-Format & Ready to Simulate**: Native Isaac Sim **USDA + USDC** (`ArticulationRoot`, `RigidBody`, per-object `ConvexHull` collisions, `PhysicsDrive`), **URDF**, **GLB**, **USDZ**, plus structured metadata (`asset.json`, `verify.json`) and studio previews.
- **Unified Conventions**: Right-handed, **Z-up**, metric units (`1 unit = 1 m`), resting on `z = 0`, front facing `-Y`.

![LabReplica Articulated Poses](docs/articulation_showcase.jpg)

| Source Type | Complex Instrument | Simple Instrument | Consumable | Total |
| :--- | :---: | :---: | :---: | :---: |
| Real-World Capture (`real_capture`) | 39 | 27 | 60 | **126** |
| Online Video (`online_video`) | 129 | 82 | 8 | **219** |
| Engineering Standard (`engineering_standard`) | 6 | 22 | 54 | **82** |
| Concept Design (`concept_design`) | 14 | 0 | 0 | **14** |
| **Total** | **188** | **131** | **122** | **441** |

Browse all 441 assets in **[`ASSETS.md`](ASSETS.md)**, inspect [`catalog.json`](catalog.json), or explore interactively in the **[Hugging Face Dataset Viewer](https://huggingface.co/datasets/ScienceOL/LabReplica)**.

---

## Quick Start

### 1. Download Assets from Hugging Face

```bash
pip install huggingface_hub
```

Use [`examples/download_assets.py`](examples/download_assets.py) to pull individual instruments, filter by category/complexity, or download only specific formats (`usd`, `urdf`, `mesh`, `preview`):

```bash
# List available categories and summary counts
python examples/download_assets.py --list

# Download a single asset (all formats)
python examples/download_assets.py --asset liquid_handling_station --out ./labreplica_assets

# Download all articulated liquid-handling instruments (USD + metadata only)
python examples/download_assets.py --category liquid_handling --articulated-only --format usd --out ./labreplica_assets

# Download the full v0.1 dataset (pinned for reproducibility)
python examples/download_assets.py --all --revision v0.1 --out ./labreplica_assets
```

Or directly in Python:

```python
from huggingface_hub import snapshot_download

local_dir = snapshot_download(
    repo_id="ScienceOL/LabReplica",
    repo_type="dataset",
    revision="v0.1",
    allow_patterns=["assets/liquid_handling_station/**"],
)
```

### 2. Load & Actuate in NVIDIA Isaac Sim 6.0

```bash
python examples/load_isaacsim.py --asset liquid_handling_station --root ./labreplica_assets
```

Minimal API snippet:

```python
from isaacsim.core.utils.stage import add_reference_to_stage

add_reference_to_stage(
    usd_path=f"{local_dir}/assets/liquid_handling_station/usd/liquid_handling_station.usda",
    prim_path="/World/LiquidHandlingStation",
)
```

### 3. Inspect URDF in PyBullet

```bash
pip install pybullet
python examples/load_pybullet.py --asset analytical_balance_draft_shield --root ./labreplica_assets
```

---

## Dataset File Layout (on Hugging Face)

LabReplica separates **standalone instruments & labware** (`assets/`), **modular automation workcells** (`workcells/`), and **full room-scale laboratory scenes** (`scenes/`) both in the directory tree and in the Hugging Face Dataset Viewer (`objects` / `workcells` / `scenes` / `all` configs):

```text
ScienceOL/LabReplica/
├── manifest.json                                  # Full metadata index (mirrored here as catalog.json)
├── data/{objects,workcells,scenes,all}/           # Split Hugging Face Dataset Viewer Parquet configs
├── assets/<asset_id>/                             # Standalone instruments, furniture, tools & labware
├── workcells/<workcell_id>/                       # Modular automation workstations & line units
└── scenes/<scene_id>/                             # Full room-scale laboratory environments
    ├── asset.json                                 # Metric dimensions, asset_type, mass, links, joints, provenance
    ├── verify.json                                # Geometry & NVIDIA Isaac Sim verification metrics
    ├── preview/                                   # Studio renders (hero.jpg, articulation.jpg, views.jpg)
    ├── usd/<id>.usda                              # Isaac Sim native UsdPhysics Articulation + .usdc meshes
    ├── urdf/<id>.urdf                             # URDF + visual & convex-hull collision .obj meshes
    └── mesh/<id>.{glb,usdz}                       # Standard 3D visual formats
```

---

## Releases & Roadmap

- **Latest (`main` / `v0.2.1`)**: 441 verified assets (375 articulated, 2571 DoF; 441/441 NVIDIA Isaac Sim 6.0 PASS).
- **`v0.1` (Initial Release)**: 234 verified assets (176 articulated, 723 DoF; 234/234 NVIDIA Isaac Sim 6.0 PASS).
- **Ongoing Drops (`v0.2+`)**: New verified laboratory instruments, workcells, and consumables are published continuously on Hugging Face `main` and tagged at milestones.

Missing a laboratory instrument or consumable for your benchmark? **[Open an Asset Request](https://github.com/ScienceOL/LabReplica/issues/new?template=asset_request.yml)**!

---

## License & Disclaimer

- **3D Assets & Metadata**: Released under **CC BY 4.0** (see [`ScienceOL/LabReplica`](https://huggingface.co/datasets/ScienceOL/LabReplica)).
- **Scripts & Examples in this Repository**: Released under **Apache-2.0** (see [`LICENSE`](LICENSE)).
- **Disclaimer**: All 3D models in LabReplica are independently reconstructed digital approximations created for academic research, robotic simulation, and embodied AI benchmarking. All assets are de-branded and do not imply endorsement by or affiliation with any equipment manufacturer.

## Citation

```bibtex
@misc{scienceol2026labreplica,
  title  = {LabReplica: Open, Simulation-Ready 3D Assets for Scientific Robotics},
  author = {ScienceOL},
  year   = {2026},
  url    = {https://github.com/ScienceOL/LabReplica},
  note   = {Dataset available at https://huggingface.co/datasets/ScienceOL/LabReplica}
}
```
