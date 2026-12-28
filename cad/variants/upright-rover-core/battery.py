"""Draw the reversible drive removal and AA lid operation for the Core Set Rover."""
from argparse import ArgumentParser
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1])]
from pictures import below, CREDIT, PARTS, PLAN, draw, vehicle

# The left grey L beam travels with the two motors and wheels. The right
# one stays on the brick. Keep the fixed pins on their original hosts.
DRIVE = sorted({*range(20, 32), *range(36, 40), *range(41, 54)})
LEFT = np.array([30., 0, 0])
REAR = np.array([0., 0, 240])
BODY = PARTS[PLAN["brick"]][2]

# Move the motor arches with the wheel unit. The plugs stay seated and
# lead 4 stays with the chassis. Each list runs from motor to EV3.
OPEN = {
    "B": [[110, -167, 412], [100, -203, 363], [60, -214, 244],
          [20, -213, 129], [-14, -201, 40], [-29, -176, 0]],
    "C": [[-50, -162, 416], [-40, -184, 352], [-25, -181, 262],
          [0, -179, 168], [18, -175, 62], [10, -167, 10]],
}


def routes(left, rear):
    result = {}
    for key, points in OPEN.items():
        spec = PLAN["routes"][key]
        guide = np.array(spec["points"], float)
        guide[:2] += left * LEFT
        # Follow the installed winding in either direction. In particular
        # C crosses -π near the start of the rear slide with both plugs fixed.
        result[key] = {**spec, "points": (1-rear)*guide + rear*np.array(points),
                       "twist_near": np.pi/2 if key == "B" else -np.pi,
                       "shift": left*LEFT + rear*REAR}
    return result


def motor_leads(left, rear):
    return vehicle.cables({**PLAN, "routes": routes(left, rear)}, {"routes": ["B", "C"]}, PARTS)


def brick():
    fixed = [PARTS[i] for i in PARTS if i not in DRIVE and i != PLAN["brick"]]
    return [("95646", 15, BODY), *fixed, *vehicle.cables(PLAN, {"routes": ["4b"]}, PARTS)]


def slide(file, number):
    left, rear = int(number > 1), int(number in (3, 6))
    eye = (1, -.52, .45) if rear else (.39, -.31, 1)
    offset = LEFT*left + REAR*rear
    moving = [(*PARTS[i], offset) for i in DRIVE]
    moving.extend((*item, np.zeros(3)) for item in motor_leads(left, rear))
    if number == 7:
        arrows = [((115, -147, 224), (-65, -147, 224))]
    elif number == 6:
        arrows = [((118, -95, 330), (118, -95, 120))]
    elif rear:
        arrows = [((118, -95, 120), (118, -95, 330))]
    elif left:
        arrows = [((-65, -147, 224), (115, -147, 224))]
    else:
        arrows = []
    image = draw.step(file, None, brick(), moving, eye, arrows=arrows, boxparts=[],
                      W=1410, H=1090)
    return vehicle.trim(image)


def release(file):
    lid = BODY @ vehicle.assembly.shift(0, 90, 0)
    # Isolate the EV3 end of the rover. The connected drive and its leads
    # are in front of this camera. See the full assembly in view 3.
    fixed = [("99141c01", 15, BODY), *brick()[1:]]
    arrows = [((133, y, 63), (87, y, 63)) for y in (-50, 50)]
    page = draw.step(file, None, fixed, [("99143", 71, lid, np.zeros(3))], (.4, -.16, 1),
                     arrows=arrows, boxparts=[], W=965, H=850, focus="new")
    hinge = vehicle.assembly.rotation(-20, "y", [-82.5, 0, 54.5])
    detail = draw.step(file, None, fixed, [("99143", 71, hinge @ lid, np.zeros(3))],
                       (1, -.23, .47), arrows=[((80, 0, 70), (80, 0, 115))], boxparts=[],
                       focus="new", W=675, H=740)
    draw.mark_latches(detail, BODY)
    return vehicle.beside(vehicle.trim(page), vehicle.trim(detail))


def fit(file):
    """Clip in the pack, or use six AA cells and the flat lid."""
    fixed = brick()[1:]
    bare = ("99141c01", 15, BODY)
    hinge = vehicle.assembly.rotation(-20, "y", [-82.5, 0, 54.5])
    pose = hinge @ BODY @ vehicle.assembly.shift(0, 90, 0)
    arrows = [((84, y, 122), (84, y, 72)) for y in (-50, 50)]

    def clip(back, width, height, tray):
        image = draw.step(file, None, [bare, *fixed], [(back, 71, pose, np.zeros(3))],
                          (1, -.23, .47), arrows=arrows, boxparts=tray,
                          focus="new", W=width, H=height)
        draw.mark_latches(image, BODY)
        return vehicle.trim(image)

    pack = clip("95656", 950, 1250, [("95656", 71)])
    shell = draw.step(file, None, fixed, [(*bare, np.zeros(3))], (.45, -.12, 1),
                      boxparts=[], W=660, H=540, focus="new")
    draw.mark_latches(shell, BODY)
    panel = vehicle.trim(shell)
    tray = Image.new("RGB", (panel.width, panel.height + 110), "white")
    tray.paste(panel, (0, 110))
    pen = ImageDraw.Draw(tray)
    x = panel.width // 2
    pen.rounded_rectangle((x-170, 3, x+170, 100), radius=12, fill="#def2e8")
    pen.text((x-150, 50), "6× AA", font=draw.F(39), anchor="lm", fill=draw.DARK)
    pen.rounded_rectangle((x+14, 27, x+141, 75), radius=5, width=4, outline=draw.DARK, fill="white")
    pen.rectangle((x+140, 39, x+148, 63), fill=draw.DARK)
    pen.text((x+42, 48), "−", font=draw.F(34), anchor="mm", fill=draw.DARK)
    pen.text((x+117, 48), "+", font=draw.F(34), anchor="mm", fill=draw.DARK)
    return vehicle.beside(pack, below(tray, clip("99143", 610, 600, [])))


def align(file, side, rejoin):
    # Both pairs must line up at once. Look at each grey beam from the
    # outside so the wheel and the other motor cannot hide a receiving hole.
    items = [PARTS[k] for k in PARTS]
    shifts = [LEFT if k in DRIVE else np.zeros(3) for k in PARTS]
    rows = vehicle.unpack(items)
    joints = list(vehicle.pull.joints(vehicle.assembly.lib, rows))
    rings = [r for r in vehicle.socket_marks.marks(vehicle.assembly.lib, rows, shifts, joints)
             if r[2].centre[0] * side > 0]
    if len(rings) != 4 or any(r[2].part != "32526" for r in rings):
        raise ValueError("Check both pairs of grey bracket holes")
    eye = (.86, -.72, .34) if side > 0 else (-.64, -.3, 1)
    centres = np.array([draw.camera(eye) @ xyz for xyz, _, _ in rings])[:, :2]
    centre = centres.mean(0)
    focus = [centre - [75, 73], centre + [75, 73]]
    moving = [(*PARTS[i], LEFT) for i in DRIVE]
    moving.extend((*item, np.zeros(3)) for item in motor_leads(1, 0))
    # Follow the two pin axes. Pull each arrow towards the camera along
    # the line of sight so the moving motor cannot obscure either shaft.
    forward = 100 * draw.camera(eye)[2]
    arrows = []
    for xyz, normal, _ in rings:
        if normal[0] * side > 0:
            tip = xyz + forward + [15, 0, 0]
            tail = tip + [36, 0, 0]
            arrows.append((tail, tip) if rejoin else (tip, tail))
    image = draw.step(file, None, brick(), moving, eye, rings=rings if rejoin else [],
                      arrows=arrows, boxparts=[],
                      W=710, H=700, focus=focus)
    if draw.step.hidden:
        raise ValueError(f"Hidden holes on side {side}")
    # An arrow can pass behind the motor even with both holes visible.
    if len(arrows) != 2:
        raise ValueError("Expected one arrow for each pin")
    for tail, tip in arrows:
        sites = np.linspace(draw.step.project(tail), draw.step.project(tip), 21)[1:-1]
        colours = np.array([image.getpixel(tuple(p)) for p in sites.round().astype(int)])
        if np.max(np.abs(colours - draw.GREEN)) > 30:
            raise ValueError(f"Hidden pin arrow on side {side}")
    return vehicle.trim(image)


def page(file, number):
    if number in (1, 3, 6):
        return slide(file, number)
    if number == 5:
        return fit(file)
    if number == 4:
        return release(file)
    if number in (2, 7):
        # Both joints release or engage in the same sideways movement.
        details = [align(file, side, number == 7) for side in (1, -1)]
        return below(slide(file, number), vehicle.beside(*details))
    cables = vehicle.cables(PLAN, PLAN["cover"], PARTS)
    connected = [(*c, np.zeros(3)) for c in cables]
    views = []
    for step in (PLAN["steps"][-1], PLAN["steps"][-4]):
        image = draw.step(file, None, list(PARTS.values()), connected,
                          step["eye"], tags=step["tags"], W=1140, H=920, boxparts=[])
        views.append(vehicle.trim(image))
    return below(views[0], views[1])


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--only", nargs="+", type=int, choices=(1, 2, 3, 4, 5, 6, 7, 8), default=(1, 2, 3, 4, 5, 6, 7, 8))
    args = parser.parse_args()
    args.directory.mkdir(exist_ok=True, parents=True)
    exif = Image.Exif()
    exif[0x8298] = CREDIT
    with TemporaryDirectory(dir=args.directory) as scratch:
        for n in args.only:
            image = page(Path(scratch) / "build.png", n)
            image.save(args.directory / f"{n}.webp", quality=90, method=4, exif=exif)
            print(n, image.size)
