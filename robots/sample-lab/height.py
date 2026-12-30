# SPDX-License-Identifier: GPL-3.0-or-later
from studio import ClassroomRobot, classroom


@classroom
def lesson(robot: ClassroomRobot):
    EYES = 4
    ok = True
    why = "Stopped"
    low = 0
    span = 24
    first = 0
    second = 0
    a = 0
    b = 0
    for trial in range(7):
        if ok:
            robot.clear()
            if trial == 0 or trial == 6:
                robot.write("12 mm block")
            elif trial == 1:
                robot.write("36 mm block")
            elif trial == 2 or trial == 4:
                robot.write("Sample A")
            else:
                robot.write("Sample B")
            robot.write("Load 100 g", 2)
            robot.write("Ready? RIGHT", 3)
            robot.write("STOP centre", 4)
            robot.reset_timer()
            key = 0
            while ok and key < 3:
                if robot.button_is("center", "pressed") or robot.timer() >= 60:
                    ok = False
                elif robot.button_is("right", "pressed"):
                    if key == 1:
                        key = 2
                else:
                    if key == 0:
                        key = 1
                    elif key == 2:
                        key = 3
                robot.wait(0.04)
            if ok:
                robot.write("Hands clear", 5)
                robot.reset_timer()
                while ok and robot.timer() < 5:
                    if robot.button_is("center", "pressed"):
                        ok = False
                    robot.wait(0.04)
            total = 0
            near = 2550
            far = 0
            for tick in range(15):
                if ok:
                    mm = robot.distance(EYES, "mm")
                    if robot.button_is("center", "pressed") or robot.timer() > 7:
                        ok = False
                    elif mm < 95 or mm > 178:
                        why = "Check echo"
                        ok = False
                    else:
                        near = min(near, mm)
                        far = max(far, mm)
                        total = total + mm
                        robot.wait(0.06)
            if ok:
                gap = robot.round(total / 15)
                if far - near > 3:
                    why = "Unsteady"
                    ok = False
                elif trial == 0:
                    low = gap
                    if low < 141 or low > 163:
                        why = "Check 12 mm"
                        ok = False
                elif trial == 1:
                    span = low - gap
                    if span < 21 or span > 27:
                        why = "Check 36 mm"
                        ok = False
                elif trial == 6:
                    if abs(gap - low) > 2:
                        why = "Moved"
                        ok = False
                else:
                    height = 12 + robot.round(24 * (low - gap) / span)
                    robot.write("Loaded mm", 6)
                    robot.write(height, 7)
                    if height < 10 or height > 43:
                        why = "Check height"
                        ok = False
                    elif trial == 2:
                        first = height
                    elif trial == 3:
                        second = height
                    elif trial == 4:
                        if abs(first - height) > 3:
                            why = "Repeat A"
                            ok = False
                        a = (first + height) / 2
                    else:
                        if abs(second - height) > 3:
                            why = "Repeat B"
                            ok = False
                        b = (second + height) / 2
                    if ok:
                        robot.reset_timer()
                        while ok and robot.timer() < 3:
                            if robot.button_is("center", "pressed"):
                                ok = False
                            robot.wait(0.02)
    robot.clear()
    if not ok:
        robot.write(why)
    elif abs(a - b) < 16:
        robot.write("Too close")
    else:
        robot.write("100 g / mm")
        robot.write("A", 2)
        robot.write(a, 3)
        robot.write("B", 4)
        robot.write(b, 5)
        if a > b:
            robot.write("A thicker", 6)
        else:
            robot.write("B thicker", 6)
    robot.wait(20)


if __name__ == "__main__":
    lesson.run()
