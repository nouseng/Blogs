# Seismic Christmas Tree (StructuralDynamics Post 3)

Companion FMU and Python scripts for the `nouseng.co` post
**"Can Hanging Ornaments Stop a Giant Christmas Tree from Falling?"**.

## Quick Start (No OpenModelica Required)

```powershell
pip install -r requirements.txt
python run_fmu.py
```

## Contents

- `fmu/ChristmasTreeSeismic.fmu` — Compiled FMI Model Exchange FMU (Windows 64-bit) exported from OpenModelica 1.27.0 using `StructuralDynamics`.
- `run_fmu.py` — Runs the FMU with `fmpy` and prints peak tilt, overturning moment, and ornament stroke.
- `figures/` — Hero animation (`christmas_tree_mtmd.gif`), response plot (`response.png`), and real plaza tree photo (`brasov_tree.jpg`, Wikimedia Commons, CC BY 3.0).
- `requirements.txt` — Python dependencies (`fmpy`, `numpy`, `matplotlib`).
