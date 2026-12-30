"""Check the required motor families when a model lesson starts."""

import ev3_dc as ev
from ev3libs.transport import read_ports
from outcomes import Result
from robot import BRAKE_LIMIT_MS, RECHECK_MS, RECHECK_POLLS, _BrakeAll, _Lesson, _budget, _outputs
from runner import _check_timeout, run_lesson


MOTOR_TYPES = {"large": ev.EV3_LARGE_MOTOR, "medium": ev.EV3_MEDIUM_MOTOR}


class _CoupledLesson(_Lesson):
    """Do not drive one axis after its supporting axis has disappeared."""

    def drive(self, step, action):
        for port, family in self.coupled:
            kind, mode = self.p.local(), self.p.local()
            fault = self.fault(Result.NO_MOTOR, port.bit_length())
            self.p.emit(ev.opInput_Device, ev.GET_TYPEMODE, 0, ev.port_motor_input(port), kind, mode)
            self.p.jump(ev.opJr_Neq8, fault, kind, MOTOR_TYPES[family])
        super().drive(step, action)


class CheckedMotors:
    """Compile the pinned recorder's lesson with a model-specific preflight."""

    def _checked_motor_ports(self):
        return tuple((self._encoder_port(port), family) for port, family in self._motor_families)

    def check_spare_outputs(self, connected):
        """Require an explicit EV3 empty reading, even with remapped motors."""
        used = {port for port, _ in self._checked_motor_ports()}
        for index, letter in enumerate("ABCD"):
            if (1 << index) not in used and connected.get(letter) != 126:
                raise ValueError(f"Leave output {letter} empty and check again")

    def compile(self):
        return self.compile_with_ports()[0]

    def compile_with_ports(self):
        actions = tuple(self._actions)
        if not actions:
            raise ValueError("add at least one action")
        _budget(actions)
        if getattr(self, "_coupled_motion", False):
            lesson = _CoupledLesson(actions)
            lesson.coupled = self._checked_motor_ports()
        else:
            lesson = _Lesson(actions)
        p = lesson.p
        kind, mode = p.local(), p.local()
        p.emit(ev.opMove8_8, 1, ev.GVX(1))
        checks = self._checked_motor_ports()
        for port, family in checks:
            missing = lesson.fault(Result.NO_MOTOR, port.bit_length())
            p.emit(ev.opInput_Device, ev.GET_TYPEMODE, 0, ev.port_motor_input(port), kind, mode)
            p.jump(ev.opJr_Neq8, missing, kind, MOTOR_TYPES[family])
        for step, action in enumerate(actions, 1):
            lesson.emit_step(step, action)
        for port, family in checks:
            letter = "ABCD"[port.bit_length() - 1]
            lesson.required.devices[letter] = (MOTOR_TYPES[family],)
        return lesson.finish(), lesson.required

    def run_live(self, brick, *, allow_motion=False):
        actions = tuple(self._actions)
        ports = _outputs(actions)
        if allow_motion is not True and (ports or any(isinstance(a, _BrakeAll) for a in actions)):
            raise PermissionError("the whole lesson can run offline. Clear the path and "
                                  "set allow_motion=True to drive")
        image, required = self.compile_with_ports()
        _check_timeout(brick)
        connected = read_ports(brick)
        for port, family in self._checked_motor_ports():
            letter = "ABCD"[port.bit_length() - 1]
            if connected[letter] != MOTOR_TYPES[family]:
                raise ValueError(f"{letter} expects {family}")
        conflict = required.mismatch(connected)
        if conflict:
            raise ValueError(f"Check the device on port {conflict['port']}")
        self.check_spare_outputs(connected)
        budget_ms = _budget(actions)
        if ports:
            budget_ms += max(BRAKE_LIMIT_MS, RECHECK_MS * RECHECK_POLLS)
        run_lesson(brick, image, ports, len(actions), budget_ms, loop_limits=self._loop_limits())
