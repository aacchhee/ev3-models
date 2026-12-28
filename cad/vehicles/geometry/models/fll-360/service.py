"""Draw the cart service chapter. See BUILD.md for the setup and commands."""
from argparse import ArgumentParser
from collections import namedtuple
import json
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[4] / "robots/raised-load-cart/battery.json"
SERVICE = json.loads(SOURCE.read_text(encoding="utf8"))
STEPS = {s["id"]: s for s in SERVICE["steps"]}
UPPER = STEPS["lift-ev3"]["pull"][0][0]


def workplane(parts):
    """Plane tangent to the two revolving tyres and the steel ball (+Y down)."""
    from assembly import lib, placed

    def support(i):
        name, _, pose = parts[i]
        centre = pose[:3, 3]
        relative = placed(lib.triangles(name + ".dat"), pose).reshape(-1, 3) - centre
        radius = np.linalg.norm(relative if i == 68 else relative[:, 1:], axis=1).max()
        return centre, radius

    hub, tyre = support(74)
    caster, ball = support(68)
    other, radius = support(76)

    def down(a):
        return np.array([0, np.cos(a), np.sin(a)])

    pitch = brentq(lambda a: (caster - hub) @ down(a) + ball - tyre, -.1, .1)
    n = down(pitch)
    floor = hub @ n + tyre
    if abs(other @ n + radius - floor) > .05:
        raise ValueError("Uneven tyres")
    return n, floor


def parked_lead(route, parts, plane):
    """Mirror the planned run, resting the free plug on its flat underside."""
    import vehicle_leads as wires

    motor = wires.plug(parts[route["device"]])
    start = wires.wire_end(motor)
    side = np.sign(start[0])
    points = np.array(SERVICE["park"]["points"]) * [side, 1, 1]
    x, z = SERVICE["park"]["exitXZ"]
    down, floor = plane
    # Local +Y points to the offset latch. The bottom of the shell is at
    # its minimum local Y and the cable exits along local +Z, towards the cart.
    forward = np.array([0, -down[2], down[1]])
    bottom = wires.lib.triangles("933c01.dat")[..., 1].min()
    y = (floor + bottom - z * down[2]) / down[1]
    end = np.array([side * x, y, z])
    plug = np.eye(4)
    plug[:3, :3] = np.column_stack([np.cross(-down, forward), -down, forward])
    plug[:3, 3] = end - 14 * forward
    return np.array([start, *points, end]), (motor, plug)


def main():
    sys.path.insert(0, str(HERE.parents[2]))
    import generate as guide
    from battery_views import power_panel
    from connectors import append_wiring

    parser = ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--only", nargs="+", choices=list(STEPS))
    group.add_argument("--covers", action="store_true")
    args = parser.parse_args()
    selected = set(("open-bay", "fit-battery") if args.covers else args.only or STEPS)
    plan, rows, _ = guide.step_plan.load(HERE)
    build = {step["id"]: step for step in plan["steps"]}
    parts = {i: guide.placement(line) for i, line in rows.items()}
    parts[1] = ("95646c01", 15, parts[1][2])
    out = guide.ROOT / "build/vehicles/raised-load-cart/battery"
    out.mkdir(exist_ok=True, parents=True)

    def save(key, page):
        target = out / Path(STEPS[key]["image"]).name
        guide.save(page, target.with_suffix(".png"), target, plan)
        print(key, target.name, page.size)
        selected.remove(key)

    if "open-bay" in selected:
        tabs = guide.trim(guide.draw.straight(
            [(*parts[i], True) for i in UPPER], STEPS["open-bay"]["eye"], 1000, 760, up=(0, 1, 0),
            marks=[((-86, 84, z), "ring") for z in (-50, 50)]))
        save("open-bay", guide.beside(tabs, power_panel(out / "lift.png", parts[1][2], opening=True)))
    if "fit-battery" in selected:
        save("fit-battery", guide.beside(power_panel(out / "pack.png", parts[1][2]),
                                         power_panel(out / "aa.png", parts[1][2], aa=True)))
    if "charge-pack" in selected:
        whole = list(parts.values()) + guide.cables(plan, plan["cover"], parts)
        socket = namedtuple("Socket", "arm radius")(None, 9.5)
        step = STEPS["charge-pack"]
        page = guide.draw.step(out / "charge.png", None, [], [(*item, np.zeros(3)) for item in whole],
                               step["eye"], W=1320, H=1000, arrows=step["arrows"], boxparts=[],
                               rings=[((0, 80, 111), (0, 0, 1), socket)])
        save("charge-pack", guide.trim(page))
    if not selected:
        return

    plane = workplane(parts)
    parked = []
    for key, route in plan["routes"].items():
        cable = parked_lead(route, parts, plane)
        name = guide.vehicle_leads.register("parked-" + key, cable)
        parked.append((name, route["colour"], np.eye(4)))

    # Disconnect only the EV3 ends. The cables stay on the motor unit.
    reverse = {s["reverse"]: s["id"] for s in STEPS.values() if "reverse" in s}
    wiring = "unplug-ev3"
    if {wiring, reverse[wiring]} & selected:
        step = build[STEPS[wiring]["source"]]
        frame = guide.step_plan.Frame(step, list(parts), [], list(parts))
        view = (list(parts.values()), [], [], [], [step["eye"]], [])
        rear = guide.draw_step(out / "rear.png", plan, parts, frame, {}, view, False)
        ends = {k: dict(r, ends=STEPS[wiring]["ends"]) for k, r in plan["routes"].items()}
        for key in (wiring, reverse[wiring]):
            if key not in selected:
                continue
            order = STEPS[wiring]["routes"]
            page = append_wiring(rear, dict(plan, routes=ends), parts,
                                 order if key == wiring else order[::-1], tray_keys=[], unplug=key == wiring)
            if key == wiring:
                items = [(*p, False) for p in parts.values()] + [(*p, True) for p in parked]
                laid_out = guide.trim(guide.draw.straight(items, SERVICE["park"]["eye"], 750, 1190))
                page = guide.beside(page, laid_out)
            save(key, page)

    fixed = set(parts)
    for action in ("remove-braces", "remove-tees", "lift-ev3"):
        spec = STEPS[action]
        step = build[spec["source"]] if "source" in spec else dict(spec, join=UPPER)
        fixed.difference_update(step["join"])
        if not {action, reverse[action]} & selected:
            continue
        frame = guide.step_plan.Frame(step, sorted(fixed), step["pull"], sorted(fixed | set(step["join"])))
        settings = plan["drawing"].get(step["id"], {}).copy()
        old, new, marks, arrows, eyes, missing = guide.view(frame, parts, settings)
        if missing or (action == "lift-ev3" and len(marks) != 4):
            raise ValueError("Check receiving holes and pins", action, missing)
        # Crop distant tails on the mirrored side details. The complete runs
        # remain visible in the unplugging and upper assembly views.
        if settings.get("sideViews"):
            rigid = [(*item, False) for item in old] + [
                (p, c, guide.assembly.shift(*offset) @ m, True) for p, c, m, offset in new]
            for i, eye in enumerate(eyes):
                settings["focus2" if i else "focus"] = guide.draw.frame(rigid, eye)
        for key in (action, reverse[action]):
            if key not in selected:
                continue
            lines = arrows
            if key == action:
                # End the outward arrow before the near face of the white brace
                # can mask the arrowhead behind its upper hole.
                lines = [(b, .65 * np.array(a) + .35 * np.array(b)
                          if key == "remove-braces" and a[1] == 60 else a) for a, b in arrows]
            view = (old + parked, new, marks, lines, eyes, missing)
            save(key, guide.draw_step(out / f"{key}.png", plan, parts, frame, settings, view, False))
    if selected:
        raise ValueError("Undrawn actions", selected)


if __name__ == "__main__":
    main()
