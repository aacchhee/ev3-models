"""Compile and transfer a model lesson after checking its default wiring."""

import argparse
import socket
import struct

import ev3_dc as ev
from ev3_dc.exceptions import DirCmdError, NoEV3, SysCmdError
from usb.core import NoBackendError

from ev3libs.transport import read_ports
from examples.catalog import DEMOS
from examples.core import arm_transfer
from examples.checked_motors import CheckedMotors
from models import PROFILES
from runner import wait_idle
from upload import brick_id


FILENAMES = {"robot-arm": "RobotArm.rbf", "cor3": "COR3.rbf"}
PROJECT = "../prjs/PyRBF"


def available_models():
    return tuple(name for name in FILENAMES if name in PROFILES
                 and PROFILES[name].lesson in DEMOS
                 and issubclass(PROFILES[name].robot, CheckedMotors))


def transfer_checked(brick, name, *, foam=False):
    if name not in available_models():
        raise ValueError("choose a model with a guarded lesson")
    if type(foam) is not bool or (foam and name != "robot-arm"):
        raise ValueError("the foam exercise is for Robot Arm H25 only")
    profile = PROFILES[name]
    lesson = arm_transfer() if foam else DEMOS[profile.lesson].lesson()
    if type(lesson) is not profile.robot:
        raise ValueError("use the guarded example with its default wiring")
    image = lesson.compile()
    wait_idle(brick, (ev.PORT_A, ev.PORT_B, ev.PORT_C, ev.PORT_D))
    connected = read_ports(brick)
    issues = profile.mismatches(connected)
    if issues:
        raise ValueError("\n".join(issues))
    lesson.check_spare_outputs(connected)
    folders, _ = brick.list_dir("../prjs")
    if "PyRBF" not in folders:
        brick.create_dir(PROJECT)
    _, files = brick.list_dir(PROJECT)
    filename = "FoamMove.rbf" if foam else FILENAMES[name]
    path = f"{PROJECT}/{filename}"
    if any(item[0] == filename for item in files):
        if brick.read_file(path) != image:
            raise FileExistsError(f"{path} differs. Move or rename the copy on the EV3 first.")
        return path
    # The pinned default check can match another file with identical content.
    brick.write_file(path, image, check=False)
    if brick.read_file(path) != image:
        raise OSError(f"Read-back mismatch at {path}. Do not start that copy.")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=available_models())
    parser.add_argument("brick", type=brick_id, help="12 hex digits from EV3 Brick Info > ID")
    parser.add_argument("--usb", action="store_true", help="use USB instead of paired Bluetooth")
    parser.add_argument("--foam", action="store_true",
                        help="adult H25 transfer after the separate empty check in START.md")
    args = parser.parse_args()
    try:
        socket.setdefaulttimeout(5)
        with ev.FileSystem(protocol=ev.USB if args.usb else ev.BLUETOOTH, host=args.brick) as brick:
            remote = transfer_checked(brick, args.model, foam=args.foam)
    except (DirCmdError, NoEV3, SysCmdError, NoBackendError, OSError, RuntimeError,
            ValueError, struct.error) as error:
        parser.exit(1, f"Transfer blocked. {error}\n")
    print(f"Verified {remote} on {args.brick}. Start it from the EV3 File Navigation tab.")


if __name__ == "__main__":
    main()
