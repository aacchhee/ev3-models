"""Quasi-static packet envelope, in mm. Run this file to compare with the mesh.

The bed rises towards the exit. Gravity holds the top packets at the backing
while the bottom moves uphill. Friction tests and a hand cycle are prerequisites.
Flexible wrappers, drive backlash, bouncing and cable sag need a real build.
"""
from math import cos, degrees, hypot, radians, sin, sqrt, tan

PITCH = radians(20.20)
EDGE = 51.66
GATE = 19.56
HOME = 3


def nose(angle):
    """Crank angle from fitting, not from the software zero."""
    phase = radians(angle - 4.967)
    return 3.6 + 40*sin(phase) + sqrt(32**2 - (40*cos(phase) - 24.042)**2) - 24.360


def feed(turns, count, *, length=31, height=13.25, bias=0, friction=.25,
         backing=7.7, index=HOME, grade=.18, chute_friction=.16):
    """Apply measured, signed shaft moves. Return the order out and the stack left.

    At most the bottom layer can pass the gate. Until the nose is back
    behind the backing the next packet is supported by the moving slide.
    Positive bias is a centre of mass displaced away from the exit.
    """
    if not (height < GATE < 2*height and height + 7.6 > 20):
        raise ValueError("Gate cannot retain the next packet")
    if count > 1 and hypot(length, (count-1)*height) >= 49.8 - backing:
        raise ValueError("Upper stack could wedge during transfer")
    if friction >= tan(PITCH) or chute_friction >= grade:
        raise ValueError("Stock may drag or stick")
    if nose(index) >= backing:
        raise ValueError("Nose blocks loading")
    stack, tray = list(range(1, count+1)), []
    angle, ready = index, True
    for shift in turns:
        angle += shift
        if angle <= -1.7 or angle >= 60:
            raise ValueError("Stop or guide clash")
        rear = nose(angle)
        if rear < backing:
            ready = True
            continue
        gravity = rear + length/2 - bias - height/2*tan(PITCH)
        if ready and stack and gravity > EDGE:
            if len(stack) > 1 and rear < backing + length:
                raise ValueError("Second packet still over the first at full travel")
            # The rear top corner sweeps under the gate on the way out.
            if hypot(EDGE-rear, height) >= GATE:
                raise ValueError("Tail catches the gate")
            tray.append(stack.pop(0))
            ready = False
    if not ready:
        raise ValueError("Slider has not returned")
    return tray, stack


def check():
    import numpy as np
    from generate import assembly, crank_pose, lead, parts, plan

    def require(condition, message):
        if not condition:
            raise ValueError(message)

    pivot = parts[123][2][:3, 3]
    along = pivot - parts[129][2][:3, 3]
    along /= np.linalg.norm(along)
    up = parts[26][2][:3, 1]
    frame = np.column_stack((along, up, np.cross(up, along)))
    require(abs(degrees(PITCH) - degrees(np.arctan2(-along[1], along[0]))) < .01, "Bed pitch")
    require(plan["homeAdvance"] == HOME, "Wrong index")

    def vertices(name, matrix):
        cloud = assembly.lib.triangles(name + ".dat").reshape(-1, 3)
        return (cloud @ matrix[:3, :3].T + matrix[:3, 3] - pivot) * .4

    def mesh(number, pose=parts):
        name, _, matrix = pose[number]
        return vertices(name, matrix) @ frame

    deck = max(mesh(i)[:, 1].max() for i in (80, 91))
    lip = max(mesh(i)[:, 0].max() for i in (81, 92))
    gate = np.concatenate([mesh(i) for i in (244, 247, 248)])
    opening = gate[:, 1].min() - deck
    require(19.56 < opening < 19.6 and EDGE-.02 < lip < EDGE, "Bed or exit")
    require(gate[:, 0].min() > 50.33, "Gate too close")
    for rod, collar, sleeve, last in [(183, 316, 232, 234), (206, 317, 241, 243)]:
        end = mesh(rod)[:, 0].max()
        face = mesh(collar)[:, 0].max()
        require(abs(end-face-17) < .01 and end > mesh(last)[:, 0].max(), "Stop setting")
        require(0 <= mesh(sleeve)[:, 0].min()-face < .27, "Released gate lost its stop")
    for angle in np.arange(1, 55.01, .25):
        pose = crank_pose(angle)
        tip = mesh(124, pose)[:, 0].max()
        require(abs(tip - nose(angle)) < .01, f"Nose at {angle}")
        for stop, bush in ((110, 132), (120, 124)):
            gap = mesh(bush, pose)[:, 0].min() - mesh(stop)[:, 0].max()
            require(gap > 1.8 and (angle != HOME or 3 <= gap <= 3.5), "Stops")
    print(f"Deck ends at {lip:.3f}, opening {opening:.3f}, stroke {nose(53)-nose(3):.3f} mm")

    # The top of the catch strip starts 15 mm inboard and passes 40 mm
    # below the lip. Check the underside against parts and all three cables.
    strip = np.array([lip, -4.5, 0]) @ frame.T
    start = strip + [-15, 40-15*.18, 0]
    def clear(name, points):
        x, y, z = (points-start).T
        near = (x >= -2) & (x <= 300) & (abs(z) <= 49)
        if np.any(near):
            room = (y - x*.18)[near]
            require((abs(room-1) > 4).all(), f"Catch strip too near {name}")
    for i, (name, _, matrix) in parts.items():
        clear(i, vertices(name, matrix))
    for name, route in plan["routes"].items():
        _, rings, plugs = lead.lead(route, parts)
        clear("cable " + name, (rings.reshape(-1, 3)-pivot)*.4)
        for plug in plugs:
            clear("plug " + name, vertices("933c01", plug))
    print("No mesh vertex within 3 mm of the specified catch strip.")
    for index in (2.75, 3.5):
        for height in (13, 13.5):
            for length in (30.5, 31.5):
                for offset in (-.5, .5):
                    for error in (-1, 1):
                        exits, left = feed([50+error, -50, 50, -50, 50, -50], 3,
                                           index=index, length=length, height=height,
                                           bias=offset, backing=7.95)
                        require(exits == [1, 2, 3] and not left, "Feed")
    print("Three successive exits in the supported packet envelope.")


if __name__ == "__main__":
    check()
