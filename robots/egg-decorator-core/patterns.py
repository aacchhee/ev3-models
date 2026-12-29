from studio import classroom, ClassroomRobot


EGG = "A"
PEN = "B"
ARM = "C"

@classroom
def lesson(robot: ClassroomRobot):
    # Start with the arm in the middle and the pen tip just touching the egg.
    # This place is 0 for motors B and C. Numbers below are motor degrees.
    stopped = False

    def lift():
        # 12 degrees raise the tip about 5 mm above the shell.
        robot.motor_to(PEN, 12, 10)

    def lower():
        # A little below 0, so the tip stays on the shell. The rubber bands give way.
        robot.motor_to(PEN, -4, 5)

    def place_arm(place):
        # 36 degrees move the tip about 8 mm to the side. Never go further.
        if abs(place) <= 36:
            robot.motor_to(ARM, place, 8)

    def follow(place):
        # Steer the moving arm towards its place on the curve.
        if abs(place) <= 36:
            robot.motor_start_at(ARM, place - robot.degrees(ARM))
        else:
            robot.motor_stop(ARM)

    def check_stop():
        nonlocal stopped
        if robot.button_is("down", "pressed"):
            stopped = True

    def draw_line(shape, speed):
        # Turn the egg once. A few extra degrees close the line.
        robot.reset_degrees(EGG)
        lower()
        robot.motor_start_at(EGG, speed)
        while robot.degrees(EGG) < 364 and not stopped:
            # Look 3 degrees ahead, because the arm follows a little late.
            turned = robot.degrees(EGG) + 3
            if shape == "wave":
                follow(36 * robot.math("sin", 4 * turned))
            if shape == "zigzag":
                follow(abs((turned + 30) % 60 - 30) * 2.4 - 36)
            check_stop()
            robot.wait(0.02)
        robot.motor_stop(EGG)
        robot.motor_stop(ARM)
        lift()

    def stripes():
        for stripe in range(5):
            if not stopped:
                place_arm(18 * stripe - 36)
                draw_line("straight", 5)

    def dots():
        # Three rows of 12 dots. The middle row sits between the others.
        for row in range(3):
            if not stopped:
                place_arm(24 * row - 24)
                robot.reset_degrees(EGG)
            for dot in range(12):
                if not stopped:
                    robot.motor_to(EGG, 30 * dot + 15 * (row % 2), 5)
                    lower()
                    robot.wait(0.2)
                    lift()
                    check_stop()
            if not stopped:
                robot.motor_to(EGG, 360, 5)

    def show_choice(choice):
        robot.clear()
        robot.write("<   Pattern   >", 1)
        if choice == 0:
            robot.write("Stripes", 3)
        if choice == 1:
            robot.write("Waves", 3)
        if choice == 2:
            robot.write("Zigzag", 3)
        if choice == 3:
            robot.write("Dots", 3)
        robot.write("Centre: draw", 5)
        robot.write("Back: finish", 7)

    def show_drawing():
        robot.write("Drawing", 1)
        robot.write("Hold Down to stop", 5)
        robot.write("", 7)

    with robot.start():
        robot.clear()
        robot.write("Arm in the middle?", 1)
        robot.write("Tip on the egg?", 3)
        robot.write("Then press centre", 5)
        robot.wait_button("center", "pressed")
        robot.reset_degrees(PEN)
        robot.reset_degrees(ARM)
        lift()
        selected = 0
        show_choice(selected)
        robot.wait_button("center", "released")
        while True:
            if robot.button_is("left", "pressed"):
                selected = (selected + 3) % 4
                show_choice(selected)
                robot.wait_button("left", "released")
            if robot.button_is("right", "pressed"):
                selected = (selected + 1) % 4
                show_choice(selected)
                robot.wait_button("right", "released")
            if robot.button_is("center", "pressed"):
                robot.wait_button("center", "released")
                stopped = False
                show_drawing()
                if selected == 0:
                    stripes()
                if selected == 1:
                    draw_line("wave", 3)
                if selected == 2:
                    place_arm(-36)
                    draw_line("zigzag", 3)
                if selected == 3:
                    dots()
                place_arm(0)
                robot.wait_button("down", "released")
                show_choice(selected)
            robot.wait(0.04)


if __name__ == "__main__":
    lesson.run()
