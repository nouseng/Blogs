# Christmas Tree Tests

Verifies the `ChristmasTree` Modelica package, tapered rocking-shear dynamics,
simulation overturning vs. survival results, and figure generation.

## Run

```powershell
& "c:\Users\senol\Documents\GitHub\.venv\Scripts\python.exe" -m pytest `
  -v -s -p no:cacheprovider --basetemp="build/pytest-tmp" `
  "blogs/christmas_tree/tests/test_christmas_tree_model.py" `
  "blogs/christmas_tree/tests/test_make_figures.py"
```

## Coverage

- `test_christmas_tree_model.py` (4): Conical mass and tapered stiffness
  convergence (`T1 = 0.825 s` fixed base), coupled rocking-shear period
  (`1.007 s`) and modal mass (`3,599 kg`), `ChristmasTree/package.mo` `uses()`
  and `package.order` integrity (MLS §13.4), and OpenModelica simulation
  overturning (`83°`) vs. ornament-MTMD survival (`0.20°`, `357 kN·m`).
- `test_make_figures.py` (1): Result loading and `response.png` generation.
