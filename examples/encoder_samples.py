"""Signed endpoint samples for offline traces of measured moves."""

from robot import POLL_MS


def encoder_counts(travel, ports=None):
    """Read cumulative signed travel from (elapsed ms, port, shaft degrees) samples.

    Sampled shafts hold their count between endpoints. Other shafts use the
    pinned instruction tracer's default feedback so existing moves can run.
    """
    by_port = {}
    for elapsed_ms, port, degrees in travel:
        actual = ports.get(port, port) if ports else port
        by_port.setdefault("ABCD".index(actual), []).append((elapsed_ms, degrees))

    def counts(index, elapsed_ms):
        if index not in by_port:
            return elapsed_ms
        return sum(degrees for time, degrees in by_port[index] if time <= elapsed_ms)

    return counts


def sorter_travel(position, *, feeder="A", conveyor="D", delay_ms=8000):
    """Sample an ideal carriage and feeder at the tracer's one poll per STEP."""
    if not position:
        return ()
    moves = ((conveyor, position), (feeder, 180), (feeder, -180))
    moves += ((conveyor, -18),) * (position // 18 - 1) + ((conveyor, -6),) * 3
    return tuple((delay_ms + step * POLL_MS, port, degrees)
                 for step, (port, degrees) in enumerate(moves, 1))


def lift_travel(*angles, port="A", delay_ms=0):
    """Sample each raised and lowered endpoint around the 300 ms lift pause."""
    cycle_ms = 2 * POLL_MS + 300
    samples = []
    for angle in angles:
        samples.append((delay_ms + POLL_MS, port, angle))
        delay_ms += cycle_ms
        samples.append((delay_ms, port, -angle))
    return tuple(samples)


def scorpion_travel(port, delay_ms=0):
    """Supply the signed endpoints for the dry stroke, including the 200 ms pause."""
    count, stride = {"A": (6, 17), "D": (5, 16)}[port]
    return tuple((delay_ms + n * POLL_MS + (200 if n > count else 0),
                  port, stride if n <= count else -stride) for n in range(1, 2 * count + 1))


def rac3r_travel(key, ticks=23):
    """One neutral sample, one press and held rear-wheel intervals, then release."""
    if key not in (1, 3):
        return ()
    first = 100 + POLL_MS
    release = first + 100 + ticks * 160 + POLL_MS
    if key == 1:
        return ((first, "A", -25), (release, "A", 25))
    return ((first, "A", 25), (release, "A", -37), (release + 100 + POLL_MS, "A", 12))


def porter_travel(headings=(-12, 0, 12, 0), delay_ms=1200):
    """Ideal signed crank and steering endpoints for each six-pulse turn."""
    samples = []
    for heading in headings:
        contact = 4 if heading < -4 else 1 if heading > 4 else -1
        for phase in range(6):
            if phase == contact or (contact >= 0 and phase == contact + 1):
                delay_ms += POLL_MS
                angle = 87 if heading < 0 else -87
                samples.append((delay_ms, "A", angle if phase == contact else -angle))
                delay_ms += 100
            delay_ms += POLL_MS
            samples.append((delay_ms, "D", -60))
    return tuple(samples)
