# SPDX-License-Identifier: GPL-3.0-or-later
from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    LEFT = "C"
    RIGHT = "B"
    EYES = 2
    GYRO = 3
    # Both wheel cranks point forward. Negative hand angles roll the wheels forward.
    rate = 45
    robot.motor_stop(LEFT)
    robot.motor_stop(RIGHT)
    ports_ok = LEFT != RIGHT and GYRO != EYES
    safe = ports_ok and rate >= 35 and rate <= 50
    stopped = False
    drift = False
    echo_fault = False
    at_wall = False
    trial = False
    if safe:
        robot.write("Test LEFT")
        robot.write("Run RIGHT", 2)
        # Require release, a fresh selection and release again.
        arming = 0
        while safe and arming < 3:
            if robot.button_is("center", "pressed"):
                safe = False
                stopped = True
            if robot.button_is("right", "pressed") and robot.button_is("left", "pressed"):
                safe = False
            elif robot.button_is("left", "pressed"):
                if arming == 1:
                    trial = True
                    arming = 2
            elif robot.button_is("right", "pressed"):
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
        robot.write("Keep still", 2)
        robot.reset_angle(GYRO)
        for tick in range(250):
            if safe and (not trial or tick < 50):
                if robot.button_is("center", "pressed"):
                    stopped = True
                    safe = False
                elif abs(robot.angle(GYRO)) > 1:
                    drift = True
                    safe = False
                else:
                    robot.wait(0.02)
        if safe:
            robot.clear()
            robot.write("STOP centre")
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
    # One straight revolution. Then hold the inside hand for one outside revolution.
    end_left = 360
    end_right = 720
    if trial:
        end_left = 55
        end_right = 55
    turning = False
    seated = 0
    pivot_time = 0
    phase = 0
    heading = 0
    yaw = 0
    reference = 0
    while safe and ((not turning and left < end_left - 1) or right < end_right - 1):
        # Read the chair with both drives braked.
        robot.motor_stop(LEFT)
        robot.motor_stop(RIGHT)
        heading = robot.angle(GYRO)
        now = robot.timer()
        left = 0 - robot.degrees(LEFT)
        right = 0 - robot.degrees(RIGHT)
        if robot.button_is("center", "pressed"):
            stopped = True
            safe = False
        if now > 34 or trial and now > 3:
            safe = False
        if left < -4 or right < -4 or left > end_left + 6 or right > end_right + 6:
            safe = False
        # The turn starts slowly. Give a sticking hand time to come free.
        pause = 0.5
        if turning:
            pause = 1
        if now - stamp >= pause:
            if not turning and left < end_left - 1 and left - old_left < 2:
                safe = False
            if (turning or right < 359) and right < end_right - 1 and right - old_right < 2:
                safe = False
            stamp = now
            old_left = left
            old_right = right
        # Start a fresh ramp after both hands stay at the forward index.
        if not turning:
            if abs(heading) > 7:
                safe = False
            demand = min(now * rate, 360)
            if left >= 359 and right >= 359:
                seated = seated + 1
            else:
                seated = 0
            if seated >= 10:
                turning = True
                pivot_time = now
                reference = heading
                old_right = right
                stamp = now
        else:
            # Positive EV3 readings turn right. B turns us left.
            yaw = reference - heading
            error = phase * 28 / 88 - yaw
            if error > 13 or error < -9 or yaw < -3 or yaw > 123:
                safe = False
            pace = 36
            if error > 4 or phase >= 335:
                pace = 24
            phase = phase + (now - pivot_time) * pace
            pivot_time = now
            if phase > 360:
                phase = 360
            # Use the same 15 degree wheel table as the speed experiment.
            if phase >= 0:
                demand = 360 + 0.0 + (phase - 0) * 14.9 / 15
            if phase >= 15:
                demand = 360 + 14.9 + (phase - 15) * 9.4 / 15
            if phase >= 30:
                demand = 360 + 24.3 + (phase - 30) * 5.7 / 15
            if phase >= 45:
                demand = 360 + 30.0 + (phase - 45) * 4.8 / 15
            if phase >= 60:
                demand = 360 + 34.8 + (phase - 60) * 7.2 / 15
            if phase >= 75:
                demand = 360 + 42.0 + (phase - 75) * 12.6 / 15
            if phase >= 90:
                demand = 360 + 54.6 + (phase - 90) * 18.7 / 15
            if phase >= 105:
                demand = 360 + 73.3 + (phase - 105) * 20.1 / 15
            if phase >= 120:
                demand = 360 + 93.4 + (phase - 120) * 17.2 / 15
            if phase >= 135:
                demand = 360 + 110.6 + (phase - 135) * 13.9 / 15
            if phase >= 150:
                demand = 360 + 124.5 + (phase - 150) * 12.8 / 15
            if phase >= 165:
                demand = 360 + 137.3 + (phase - 165) * 14.9 / 15
            if phase >= 180:
                demand = 360 + 152.2 + (phase - 180) * 19.7 / 15
            if phase >= 195:
                demand = 360 + 171.9 + (phase - 195) * 22.5 / 15
            if phase >= 210:
                demand = 360 + 194.4 + (phase - 210) * 21.2 / 15
            if phase >= 225:
                demand = 360 + 215.6 + (phase - 225) * 17.7 / 15
            if phase >= 240:
                demand = 360 + 233.3 + (phase - 240) * 14.6 / 15
            if phase >= 255:
                demand = 360 + 247.9 + (phase - 255) * 12.3 / 15
            if phase >= 270:
                demand = 360 + 260.2 + (phase - 270) * 10.8 / 15
            if phase >= 285:
                demand = 360 + 271.0 + (phase - 285) * 11.2 / 15
            if phase >= 300:
                demand = 360 + 282.2 + (phase - 300) * 14.7 / 15
            if phase >= 315:
                demand = 360 + 296.9 + (phase - 315) * 20.0 / 15
            if phase >= 330:
                demand = 360 + 316.9 + (phase - 330) * 22.8 / 15
            if phase >= 345:
                demand = 360 + 339.7 + (phase - 345) * 20.3 / 15
            if left < 358:
                safe = False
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
        if safe and not turning and left < end_left - 1 and power_left > 0:
            robot.motor_power(LEFT, 0 - power_left)
        else:
            robot.motor_stop(LEFT)
        if safe and (turning or right < 359) and right < end_right - 1 and power_right > 0:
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
    if safe and not trial:
        yaw = reference - robot.angle(GYRO)
        if yaw < 104 or yaw > 123:
            safe = False
    robot.clear()
    if LEFT == RIGHT:
        robot.write("Two motor ports")
    elif GYRO == EYES:
        robot.write("Two input ports")
    elif stopped:
        robot.write("Operator stop")
    elif drift:
        robot.write("Check gyro")
    elif echo_fault:
        robot.write("Check echo/range")
    elif at_wall:
        robot.write("Wall mm")
        robot.write(gap, 2)
    elif not safe:
        robot.write("Drive fault")
        if yaw < -3:
            robot.write("Check B/C sides", 2)
    elif trial:
        robot.write("Forward?")
        robot.write("Reset 123-130", 2)
    else:
        robot.write("L / R degrees")
        robot.write(left, 2)
        robot.write(right, 3)
        robot.write("Left turn", 4)
        robot.write(yaw, 5)
    robot.wait(5)


if __name__ == "__main__":
    lesson.run()
