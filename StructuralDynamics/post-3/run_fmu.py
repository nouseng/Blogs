"""Run ChristmasTreeSeismic.fmu (El Centro 1940) with fmpy and print headline seismic metrics."""

from pathlib import Path
import numpy as np
from fmpy import simulate_fmu

FMU_PATH = Path(__file__).resolve().parent / "fmu" / "ChristmasTreeSeismic.fmu"


def main() -> None:
    res = simulate_fmu(
        str(FMU_PATH),
        stop_time=20.0,
        output_interval=0.02,
        relative_tolerance=1e-3,
        output=[
            "baseRotationWithoutTMD",
            "baseRotationWithTMD",
            "overturningMomentWithTMD",
            "maxOrnamentStroke",
        ],
    )
    phi_no = np.degrees(res["baseRotationWithoutTMD"])
    phi_tmd = np.degrees(res["baseRotationWithTMD"])
    m_tmd_knm = np.max(np.abs(res["overturningMomentWithTMD"])) / 1000.0
    stroke_mm = np.max(np.abs(res["maxOrnamentStroke"])) * 1000.0

    print(f"Bare tree peak tilt:  {np.max(np.abs(phi_no)):.1f} deg (final {phi_no[-1]:.1f} deg)")
    print(f"MTMD tree peak tilt:  {np.max(np.abs(phi_tmd)):.2f} deg")
    print(f"MTMD peak moment:     {m_tmd_knm:.1f} kN.m (uplift limit 185 kN.m)")
    print(f"Peak ornament stroke: {stroke_mm:.0f} mm")


if __name__ == "__main__":
    main()
