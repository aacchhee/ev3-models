# SPDX-License-Identifier: GPL-3.0-or-later
from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    LEFT = "C"
    RIGHT = "B"
    EYES = 2
    # Both wheel cranks point forward. Negative hand angles roll the wheels forward.
    rate = 45
    robot.motor_stop(LEFT)
    robot.motor_stop(RIGHT)
    ports_ok = LEFT != RIGHT
    safe = ports_ok and rate >= 35 and rate <= 50
    stopped = False
    echo_fault = False
    at_wall = False
    if safe:
        robot.write("Ready? RIGHT")
        # Require release, a fresh selection and release again.
        arming = 0
        while safe and arming < 3:
            if robot.button_is("center", "pressed"):
                safe = False
                stopped = True
            if robot.button_is("right", "pressed"):
                if arming == 1:
                    arming = 2
            else:
                if arming == 0:
                    arming = 1
                elif arming == 2:
                    arming = 3
            if arming < 3:
                robot.wait(0.02)
        robot.clear()
        robot.write("STOP centre")
        for tick in range(50):
            if robot.button_is("center", "pressed"):
                stopped = True
                safe = False
            if safe:
                robot.wait(0.02)
    robot.reset_degrees(LEFT)
    robot.reset_degrees(RIGHT)
    robot.reset_timer()
    stamp = 0
    old_left = 0
    old_right = 0
    finish_left = 8
    finish_right = 8
    left = 0
    right = 0
    gap = 0
    reference = 0
    checkpoint = 0
    start_gap = 0
    end_left = 1080
    end_right = 1080
    while safe and (left < end_left - 1 or right < end_right - 1):
        robot.motor_stop(LEFT)
        robot.motor_stop(RIGHT)
        now = robot.timer()
        left = 0 - robot.degrees(LEFT)
        right = 0 - robot.degrees(RIGHT)
        if robot.button_is("center", "pressed"):
            stopped = True
            safe = False
        if now > 34:
            safe = False
        if left < -4 or right < -4 or left > end_left + 6 or right > end_right + 6:
            safe = False
        if now - stamp >= 0.35:
            if left < end_left - 1 and left - old_left < 2:
                safe = False
            if right < end_right - 1 and right - old_right < 2:
                safe = False
            stamp = now
            old_left = left
            old_right = right
        demand = now * rate
        gap = robot.distance(EYES, "mm")
        if gap <= 0 or gap > 2400:
            echo_fault = True
            safe = False
        if gap > 0 and gap <= 180:
            at_wall = True
            safe = False
        # Even the slowest indexed 55-degree interval advances over 18 mm.
        # A frozen, receding or implausible echo cannot certify a clear path.
        if safe and reference == 0:
            reference = gap
            # Set the eyes 500 mm from the wall with a ruler.
            start_gap = min(500, gap)
            if gap < 470 or gap > 530:
                echo_fault = True
                safe = False
        # 0.50 mm/degree exceeds average travel. Retain 100 mm for
        # linkage ripple, stopping distance and space in front of the eyes.
        if safe and (left * 0.5 + 100 >= start_gap or right * 0.5 + 100 >= start_gap):
            echo_fault = True
            safe = False
        if safe and left >= checkpoint + 55:
            if reference - gap < 7 or reference - gap > 65:
                echo_fault = True
                safe = False
            reference = gap
            checkpoint = left
        if demand > end_right:
            demand = end_right
        if demand - right > 30 or right - demand > 10:
            safe = False
        left_goal = demand
        if left_goal > end_left:
            left_goal = end_left
        if left_goal - left > 30 or left - left_goal > 10:
            safe = False
        if demand <= end_left:
            if left - right > 9 or right - left > 9:
                safe = False
        power_left = robot.round((left_goal - left) * 3)
        power_right = robot.round((demand - right) * 3)
        # Add power step by step if the last degrees need more to overcome friction.
        if left_goal == end_left and left < end_left - 1:
            if finish_left < 26:
                finish_left = finish_left + 2
            if power_left < finish_left:
                power_left = finish_left
        else:
            finish_left = 8
        if (demand == end_right or demand == 360) and right < demand - 1:
            if finish_right < 26:
                finish_right = finish_right + 2
            if power_right < finish_right:
                power_right = finish_right
        else:
            finish_right = 8
        if power_left > 40:
            power_left = 40
        if power_right > 40:
            power_right = 40
        if safe and left < end_left - 1 and power_left > 0:
            robot.motor_power(LEFT, 0 - power_left)
        else:
            robot.motor_stop(LEFT)
        if safe and right < end_right - 1 and power_right > 0:
            robot.motor_power(RIGHT, 0 - power_right)
        else:
            robot.motor_stop(RIGHT)
        robot.wait(0.02)
    robot.motor_stop(LEFT)
    robot.motor_stop(RIGHT)
    if safe:
        for tick in range(10):
            robot.wait(0.02)
            if robot.button_is("center", "pressed"):
                stopped = True
                safe = False
            left = 0 - robot.degrees(LEFT)
            right = 0 - robot.degrees(RIGHT)
            if left < end_left - 2 or left > end_left + 6 or right < end_right - 2 or right > end_right + 6:
                safe = False
    robot.clear()
    if not ports_ok:
        robot.write("Two motor ports")
    elif stopped:
        robot.write("Operator stop")
    elif echo_fault:
        robot.write("Check echo/range")
    elif at_wall:
        robot.write("Wall mm")
        robot.write(gap, 2)
    elif not safe:
        robot.write("Drive fault")
    else:
        robot.write("Turn limit")
        robot.write(gap, 2)
    robot.wait(5)


if __name__ == "__main__":
    lesson.run()
