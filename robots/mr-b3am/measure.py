from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    WHEELS = "A"
    LIGHT = 3
    BRIGHT = 40

    # Hold the red 11L beam against the rear tyres. Other beams need at least seven holes.
    # Black ones need a strip of white paper on the side that faces the EV3.
    robot.clear()
    robot.write("Beam at the back", 1)
    robot.write("Press centre", 2)
    robot.wait_button("center", "pressed")
    robot.reset_degrees(WHEELS)
    angle = 0
    count = 0
    # The motor turns five times as fast as the tyres. 106 degrees move the beam by one hole.
    # 22 steps carry the longest beam with 15 holes past the sensor and out at the front.
    for step in range(22):
        angle = angle + 106
        robot.motor_to(WHEELS, angle, 15)
        robot.wait(0.1)
        if robot.reflection(LIGHT) >= BRIGHT:
            count = count + 1
    robot.motor_stop(WHEELS)
    robot.clear()
    robot.write("Holes", 1)
    robot.write(count, 2)
    robot.wait(5)


if __name__ == "__main__":
    lesson.run()
