# Cable Car drawings

The editable inputs are model.ldr and plan.json. Run from the repository root with Python 3.12, NumPy, Pillow, Open3D 0.20 and the supplied LDraw archive. Drawings are written to robots/cable-car/guide.

    python cad/step_plan.py cad/licensed/geometry/models/cable-car
    python cad/licensed/geometry/models/cable-car/render.py cable-car $(seq 0 115)
    python cad/licensed/geometry/models/cable-car/details.py
    python cad/licensed/geometry/models/cable-car/sections.py
    python tools/routine-check/battery.py cad/licensed/geometry/models/cable-car/model.ldr

Render numbered plates before sections.py and details.py. The four 3713 bushes turn on 3749 pins. Spin all four clear of the tyres before threading the line. For one plate replace the sequence with its number (0 for cover). The eight handling diagrams show threading, clearance, loading, operation and battery service. The load estimates are in [LOADS.md](../../../../../robots/cable-car/LOADS.md).
