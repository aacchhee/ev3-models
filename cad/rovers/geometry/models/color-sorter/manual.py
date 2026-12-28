"""Poses for the checks and contact drawing. Measurements in LDU."""
from math import asin, atan2, cos, pi, sin


def approach_phase(flat, dx):
    """During the last part of the hand check, hinge 234 is on the drive wheel."""
    cx, cy, _ = flat[74][2]
    x, y, _ = flat[233][2]
    radius = 15/sin(pi/10)
    phase = asin((x + dx - cx)/radius)
    if abs(phase) > pi/10:
        raise ValueError("Approach outside the tooth interval of hinge 234")
    return phase, cy - radius*cos(phase) - y


def shifted(flat, numbers, dx, dy):
    for n in numbers:
        pid, colour, (x, y, z), matrix = flat[n-1]
        yield pid, colour, (x+dx, y+dy, z), matrix


def ruler_travel(axle, foot):
    """The visible 10 mm horizontal spacing is 25 LDU at 0.4 mm per LDU."""
    return axle-foot-25


def limit_pose(flat):
    """Side view at the ruler limit. Keep the two tray links level."""
    dx = ruler_travel(flat[72][2][0],flat[255][2][0])
    phase, dy = approach_phase(flat, dx)
    pitch_angle = pi/5
    # The top hinge at rest is 345, two pitches ahead of 234 at +9 degrees.
    wheel, colour, centre, m = flat[74]
    a = atan2(m[3], m[0]) + 2*pitch_angle + phase - pi/20
    pose = [(wheel, colour, centre, (cos(a), -sin(a), 0, sin(a), cos(a), 0, 0, 0, 1))]
    pose.extend(shifted(flat, [208, 213, *range(234, 240)], dx, dy))
    x, y, z = pose[3][2]  # drive-side hinge of the first mounted link
    for n in (233, 345, 387, 386, 385):
        # Each link is the 30 LDU chord from this hinge to the next tooth.
        a = phase + pitch_angle/2
        x, y = x + 30*cos(a), y + 30*sin(a)
        pid, colour = flat[n-1][:2]
        pose.append((pid, colour, (x, y, z), (0, -sin(a), cos(a), 0, cos(a), sin(a), -1, 0, 0)))
        phase += pitch_angle
    return pose


def home_pose(flat):
    """Show the unloaded switch just as the stop reaches the button."""
    sensor, stop = flat[120], flat[243]
    # The sensor's nose is 80 LDU in front of its origin. The red
    # elbow presents its near cheek 10 LDU beyond its centre.
    dx = (sensor[2][0] - 80) - (stop[2][0] + 10)
    if not 30 < dx < 45:
        raise ValueError("Switch must meet the stop during the manual approach")
    _, dy = approach_phase(flat, dx)
    return [flat[119], sensor, *shifted(flat, (216, 217, 243, 244), dx, dy)]
