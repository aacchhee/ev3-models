# SPDX-License-Identifier: GPL-3.0-or-later
from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    ARM = "A"
    SWITCH = 1
    robot.motor_stop(ARM)
    robot.write("Clear? RIGHT")
    robot.write("STOP: centre", 2)
    ready = 0
    safe = True
    message = "Stopped"
    robot.reset_timer()
    while safe and ready < 3:
        if robot.timer() >= 30:
            safe = False
            message = "Not started"
        elif robot.button_is("center", "pressed"):
            safe = False
        elif robot.pressed(SWITCH):
            safe = False
            message = "Free switch"
        elif robot.button_is("right", "pressed"):
            if ready == 1:
                ready = 2
        else:
            if ready == 0:
                ready = 1
            elif ready == 2:
                ready = 3
        robot.wait(0.02)
    robot.reset_degrees(ARM)
    robot.reset_timer()
    stage = 0
    peak = 0
    last = 0
    stuck = 0
    # Qualify a delayed start only at the unloaded reference.
    slow_start = False
    moved = False
    touched = False
    released = False
    # Approach in braked taps. Never push on for a missing contact.
    while safe and stage < 2:
        pos = -robot.degrees(ARM)
        down = robot.pressed(SWITCH)
        if robot.button_is("center", "pressed") or robot.timer() > 10:
            safe = False
            message = "Stopped"
        elif pos < -2 or pos > 13:
            safe = False
            message = "Check angle"
        elif stage == 0:
            if down:
                if pos < 5:
                    safe = False
                    message = "Too early"
                else:
                    peak = max(peak, pos)
                    # Include late closures at the last sample of a brake.
                    # The arm remains braked. Do not advance to chase a lost contact.
                    for hold in range(20):
                        robot.wait(0.005)
                        travel = -robot.degrees(ARM)
                        peak = max(peak, travel)
                        if not robot.pressed(SWITCH) or travel < 5 or travel > 13:
                            safe = False
                            message = "Check switch"
                        if robot.button_is("center", "pressed") or robot.timer() > 10:
                            safe = False
                            message = "Stopped"
                    if safe:
                        stage = 1
                        stuck = 0
            elif touched:
                safe = False
                message = "Check switch"
            elif pos >= 12:
                safe = False
                message = "No contact"
        else:
            if not down:
                released = True
            elif released:
                safe = False
                message = "Check switch"
            if pos <= 0:
                stage = 2
        if safe and stage < 2:
            if stuck >= 3:
                safe = False
                message = "No motion"
            else:
                # Compute each tap anew, including the first one after release.
                last = pos
                tap = 0.006 + stuck * 0.001
                if stage == 0 and pos >= 10:
                    tap = 0.006
                if stage == 1 and pos <= 2:
                    tap = 0.006
                if stage == 0 and pos == 0 and stuck == 2 and peak == 0:
                    slow_start = True
                monitor = slow_start or moved and stuck == 2
                # A healthy motor can need 0.1 s to start. The brake still goes on
                # with the first degree.
                timeout = 0.14
                if monitor:
                    tap = 0.003
                touched = False
                began = robot.timer()
                if stage == 0:
                    robot.motor_power(ARM, -22)
                else:
                    robot.motor_power(ARM, 11)
                robot.wait(tap)
                # Stay powered across startup latency only while the shaft is still.
                # Brake on the first change of angle, contact or stop request.
                waiting = monitor
                if waiting:
                    for probe in range(72):
                        if waiting:
                            # Preserve this sample even if the brake changes the switch.
                            contact = robot.pressed(SWITCH)
                            if stage == 0 and contact:
                                touched = True
                            if stage == 1 and not contact:
                                released = True
                            if stage == 1 and released and contact:
                                # A second closure is a fault even if it ends while braking.
                                robot.motor_stop(ARM)
                                waiting = False
                                safe = False
                                message = "Check switch"
                            elif robot.button_is("center", "pressed"):
                                robot.motor_stop(ARM)
                                waiting = False
                                safe = False
                                message = "Stopped"
                            elif robot.timer() - began >= timeout:
                                robot.motor_stop(ARM)
                                waiting = False
                                safe = False
                                message = "No motion"
                            elif contact != down or -robot.degrees(ARM) != last:
                                robot.motor_stop(ARM)
                                waiting = False
                            else:
                                robot.wait(0.002)
                robot.motor_stop(ARM)
                # Check contact as soon as the brake goes on and throughout settling.
                for tick in range(17):
                    if tick > 0:
                        robot.wait(0.005)
                    travel = -robot.degrees(ARM)
                    contact = robot.pressed(SWITCH)
                    if travel > peak:
                        peak = travel
                    if travel < -2 or travel > 13 or robot.button_is("center", "pressed"):
                        safe = False
                        message = "Stopped"
                    if stage == 0:
                        if contact:
                            touched = True
                            if travel < 5:
                                safe = False
                                message = "Too early"
                        elif touched:
                            safe = False
                            message = "Check switch"
                    elif not contact:
                        released = True
                    elif released:
                        safe = False
                        message = "Check switch"
                # Keep the latch across the boundary to the next control iteration.
                if safe and stage == 0 and touched:
                    if not robot.pressed(SWITCH):
                        safe = False
                        message = "Check switch"
                pos = -robot.degrees(ARM)
                if pos == last and not (stage == 1 and down and released and stuck == 2):
                    stuck = stuck + 1
                else:
                    moved = True
                    stuck = 0
                if stage == 0 and pos < last or stage == 1 and pos > last:
                    safe = False
                    message = "Check drive"
    robot.motor_stop(ARM)
    if safe:
        for i in range(40):
            robot.wait(0.005)
            if robot.pressed(SWITCH) or not released:
                safe = False
                message = "Free switch"
            if robot.button_is("center", "pressed"):
                safe = False
                message = "Stopped"
            elif safe and abs(robot.degrees(ARM)) > 1:
                safe = False
                message = "Check home"
    robot.clear()
    if safe:
        robot.write("Press + reset")
        robot.write(peak, 2)
        robot.write("Check 28 mm", 3)
    else:
        robot.write(message)
    robot.wait(4)


if __name__ == "__main__":
    lesson.run()
