from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    FEET = "A"

    # Start square with the inner pile pads sliding easily towards the sensor.
    robot.write("Square soles", 1)
    robot.write("Check pads", 2)
    robot.write("Press centre", 3)
    robot.wait_button("center", "pressed")
    robot.wait_button("center", "released")
    robot.reset_degrees(FEET)
    # 3:1 reduction. Reverse the load at +/-15 degrees of sole rotation.
    for cycle in range(5):
        robot.motor_to(FEET, 45, 10)
        robot.motor_to(FEET, -45, 10)
        robot.motor_to(FEET, 0, 10)
    robot.motor_stop(FEET)


if __name__ == "__main__":
    lesson.run()
