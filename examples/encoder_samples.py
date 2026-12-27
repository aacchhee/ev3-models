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
    moves = (
        (conveyor, position), (feeder, 180), (feeder, -180),
        *((conveyor, -18),) * (position // 18 - 1),
        *((conveyor, -6),) * 3,
    )
    return tuple((delay_ms + step * POLL_MS, port, degrees)
                 for step, (port, degrees) in enumerate(moves, 1))
