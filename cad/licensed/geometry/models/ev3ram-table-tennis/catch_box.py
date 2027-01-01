"""Print a separate LDraw overlay of the removable fork and closed catcher.
Use mm in the head frame. Set the A crank at the rear limit before fitting.
"""
from itertools import product


def point(x, y, z):
    a, b, c = -515 - x / .4, 60 + y / .4, z / .4
    return "%.3f %.3f %.3f" % (178.279 + .997401*a - .072045*b,
                               -518.767 + .072045*a + .997401*b + .000135*c,
                               10.001 - .000132*b + c)


def panel(name, colour, x, y, z):
    corners = [point(*p) for p in product(x, y, z)]
    print("0", name)
    for face in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4),
                 (2, 6, 7, 3), (1, 3, 7, 5), (0, 4, 6, 2)):
        print(4, colour, *(corners[i] for i in face))


def stand(name, colour, a, b, top, side, floor):
    # World Y is vertical. Each post has a level foot on the same board.
    print("0", name)
    corners = []
    for x, bottom, z in product((a,b), (False,True), side):
        u, v, w = point(x,top,z).split()
        corners.append(" ".join([u, str(floor) if bottom else v, w]))
    for face in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4),
                 (2, 6, 7, 3), (1, 3, 7, 5), (0, 4, 6, 2)):
        print(4, colour, *(corners[i] for i in face))


if __name__ == "__main__":
    print("0 Table Tennis Robot 1.0 - bench insert, A retracted")
    print("0 Author: Andrey Chesnokov")
    print("0 // Based on EV3 Robots and More, 2014-2020. CC BY-NC-SA 4.0")
    panel("Pad", 25, (-1, 0), (-8, 8), (-11, 11))
    for side in ((-9, -8), (8, 9)):
        panel("Side", 14, (-94.7, -1), (-8, 8), side)
    for cap in ((-9, -8), (8, 9)):
        panel("Web", 14, (-77, -1), cap, (-9, 9))
    panel("Shelf", 15, (-2, 40), (20, 21), (-25, 25))
    for wall in ((-25, -24), (24, 25)):
        panel("Rim", 15, (-2, 40), (0, 20), wall)
    for side in ((-45, -44), (44, 45)):
        panel("Box side", 47, (-5, 151), (-45, 110), side)
    for side in ((-44, -16), (16, 44)):
        panel("Rear", 47, (-5, -4), (-45, 110), side)
    for side in ((-45, -14), (14, 110)):
        panel("Slot", 47, (-5, -4), side, (-16, 16))
    panel("Lift-off lid", 47, (-5, 151), (-46, -45), (-45, 45))
    panel("Base", 47, (-5, 151), (110, 112), (-45, 45))
    panel("Riser", 70, (-2, 40), (21, 110), (-25, 25))
    panel("Padding", 28, (40, 140), (100, 110), (-44, 44))
    for side in ((-44, -34), (34, 44)):
        panel("Side pad", 28, (40, 140), (-45, 100), side)
    panel("End pad", 28, (140, 150), (-45, 110), (-44, 44))
    panel("End", 47, (150, 151), (-45, 110), (-44, 44))
    # Widen the base of each bench post outside the fork. Set their
    # sloping saddle faces just under the fixed lower rails at 200–201.
    floor = 24.234
    for side, outer in (((-48,-21.5),(-54,-33)), ((21.5,48),(33,54))):
        panel("Saddle", 19, (-61,-53), (12.15,17.15), side)
        stand("Post", 19, -61, -53, 17.15, outer, floor)
    for a, b in ((-5, 10), (136,151)):
        stand("Receiver support", 19, a, b, 112, (-42,42), floor)
