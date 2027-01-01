"""Match the relay course to the EV3 carried with its inputs at the rear."""

from . import CoreVehicle


class RelayRover(CoreVehicle):
    roles = {**CoreVehicle.roles, "touch": "1", "color": "3", "ultrasonic": "4"}
    track_width = 0.168


def example(robot):
    # The receiver lifts a flag 60 mm in front of a second reflecting face.
    # Only the moving flag can acknowledge a stopped runner.
    if robot.pressed():
        robot.wait(0.4)
        start = robot.distance_mm()
        if start < 220 or start > 390 or robot.pressed():
            robot.show("Check start")
        else:
            last = start
            mark = start
            slow = 0
            lost = 0
            arrived = 0
            hops = 0
            while hops < 30:
                hops = hops + 1
                mm = robot.distance_mm()
                light = robot.reflection()
                # Four moves must bring the flag at least 5 mm closer.
                if mm <= mark - 5:
                    mark = mm
                    slow = 0
                if slow >= 4 or mm < 120 or mm > last + 18 or mm < last - 35:
                    break
                if light < 22 or light > 68:
                    lost = lost + 1
                else:
                    lost = 0
                if lost >= 4:
                    break
                if mm <= 180:
                    robot.wait(0.18)
                    rest = robot.distance_mm()
                    edge = robot.reflection()
                    if edge >= 22 and edge <= 68 and abs(rest - mm) <= 8 and start - rest >= 35:
                        arrived = rest
                    break
                last = mm
                slow = slow + 1
                robot.drive(0.20, speed=14, turn=max(-55, min(55, 2 * (45 - light))))
            if arrived == 0:
                robot.show("No runner")
            else:
                robot.show("Lift flag")
                votes = 0
                tries = 0
                while tries < 30:
                    tries = tries + 1
                    robot.wait(0.1)
                    gap = robot.distance_mm() - arrived
                    if gap < -12 or gap > 75:
                        break
                    if gap >= 45:
                        votes = votes + 1
                    else:
                        votes = 0
                    if votes >= 3:
                        break
                if votes == 3:
                    robot.show("Pass baton")
                else:
                    robot.show("No reply")
    else:
        robot.show("Waiting")


MODEL = RelayRover.model("Relay Rover", "relay-rover")
DESCRIPTION = "Follow a stripe to a waiting runner and require the flag signal"
MAX_ITERATIONS = 32
INPUTS = {
    1: (16, (100, 0)),
    3: (29, (45, 44, 41, 46, 49, 45, 45)),
    4: (30, (225, 223, 214, 205, 196, 187, 178, 177, 177, 237, 236, 237)),
}
