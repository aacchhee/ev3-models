from studio import classroom, ClassroomRobot


EGG = "A"
PEN = "B"
ARM = "C"

@classroom
def lesson(robot: ClassroomRobot):
    # Simulation only. Start with pen raised and arm centred.
    def set_origin():
        robot.reset_degrees(PEN)
        robot.reset_degrees(ARM)

    def egg(target):
        if target == 0:
            robot.reset_degrees(EGG)
        if target > 0 and target <= 360:
            robot.motor_to(EGG, target, 7)

    def pen(height):
        if height >= 0 and height <= 4:
            robot.motor_to(PEN, height, 5)

    def arm(position):
        if position >= -12 and position <= 12:
            robot.motor_to(ARM, position, 6)

    def check_stop():
        if robot.button_is("down", "pressed"):
            pen(0)
            robot.clear()
            robot.write("Stopped", 3)
            robot.stop("exit program")

    def stripes():
        offset = -12
        for stripe in range(3):
            arm(offset)
            egg(0)
            check_stop()
            pen(4)
            angle = 0
            for section in range(24):
                check_stop()
                angle += 15
                egg(angle)
            pen(0)
            offset += 12

    def band(shape):
        angle = 0
        pen(4)
        for segment in range(72):
            check_stop()
            angle += 5
            egg(angle)
            if shape == 1:
                arm(round(12 * robot.math("sin", 3 * angle)))
            else:
                arm(round(12 - abs((angle + 30) % 120 - 60) * 0.4))
        pen(0)

    def dots():
        angle = 0
        for point in range(16):
            check_stop()
            pen(4)
            robot.wait(0.12)
            pen(0)
            angle += 22.5
            egg(round(angle))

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
        robot.write("Centre to draw", 5)
        robot.write("Hold DOWN to stop", 7)

    with robot.start():
        set_origin()
        selected = 0
        show_choice(selected)
        robot.wait_button("center", "released")
        while True:
            check_stop()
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
                pen(0)
                arm(0)
                egg(0)
                if selected == 0:
                    stripes()
                if selected == 1 or selected == 2:
                    band(selected)
                if selected == 3:
                    dots()
                pen(0)
                arm(0)
                show_choice(selected)
            robot.wait(0.04)


if __name__ == "__main__":
    lesson.run()
