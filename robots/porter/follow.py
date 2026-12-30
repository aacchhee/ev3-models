# Studio simulation. For the EV3 use the motor-checked Porter.rbf in FOLLOW.md.
from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    STEERING = "A"
    LEGS = "D"
    HEAD = 4
    # Channel 1 is the default on this beacon.
    CONTACT = 87

    # With the cart loaded, check both contact positions by hand first.
    # Start with the little rollers directly above the steering shaft.
    robot.write("Rollers up", 1)
    robot.write("Beacon CH1", 2)
    robot.write("Press centre", 3)
    robot.wait_button("center", "pressed")
    robot.wait_button("center", "released")
    robot.reset_degrees(STEERING)
    robot.reset_degrees(LEGS)
    crank = 0
    running = 1
    phase = 0
    for step in range(24):
        if running == 1:
            heading = robot.beacon_heading(HEAD)
            distance = robot.beacon_distance(HEAD)
            if distance < 15 or distance > 85 or abs(heading) > 25:
                running = 0
            else:
                target = 0
                # Looking ahead from the porter, positive A lowers the left pad.
                if heading < -4 and phase == 4:
                    target = CONTACT
                if heading > 4 and phase == 1:
                    target = -CONTACT
                # The chosen roller stays down throughout the crank pulse.
                robot.motor_to(STEERING, target, 20)
                # Steering takes time. Check again before putting weight on a foot.
                heading = robot.beacon_heading(HEAD)
                distance = robot.beacon_distance(HEAD)
                if distance < 15 or distance > 85 or abs(heading) > 25:
                    running = 0
                else:
                    crank = crank - 60
                    robot.motor_to(LEGS, crank, 20)
                    phase = phase + 1
                    if phase == 6:
                        phase = 0
    robot.motor_stop(LEGS)
    if running == 1:
        robot.motor_to(STEERING, 0, 20)
    robot.motor_stop(STEERING)
    robot.write("Off: reset pose", 4)


if __name__ == "__main__":
    lesson.run()
