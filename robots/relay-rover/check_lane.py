"""Run offline with Brick Studio and its pinned ev3-libs on PYTHONPATH."""
from pathlib import Path
from studio.api import lesson, compiled

unit = lesson(dict(source=Path(__file__).with_name("relay.py").read_text()))
_, image, ports = compiled(unit)
print("Compiled bytes", len(image))
lane = [[0, 250], [.60, 240], [.72, 225], [.84, 210], [.96, 195], [1.08, 178]]
tap = [[0, 1], [.20, 0]]


def trial(echo, success=False, floor=None, touch=None):
    inputs = {"touch1": tap if touch is None else touch,
              "reflection3": floor or [[0, 25], [.60, 65], [.72, 45]],
              "distance4": echo}
    result = unit.simulate(inputs, 15)
    assert result["complete"]
    events = result["events"]
    assert any(e[1:3] == ["write", "Pass baton"] for e in events) == success
    moves = [e for e in events if e[1] == "move"]
    if success:
        assert len(moves) == 5 and moves[0][3] == [8.4, 14] and moves[1][3] == [14, 8.4]
        assert max(e[0] for e in events if e[1] == "stop") < next(
            e[0] for e in events if e[1:3] == ["write", "Lift flag"])
    return moves


for rise in (45, 55, 60, 65, 75):
    for t in (1.4, 1.6, 2.8, 3.5):
        trial(lane + [[t, 178 + rise]], True)
for start in (0, 18, 210, 391, 2550):
    assert not trial([[0, start]])
for t in (.6, .72, .84, .96, 1.08, 1.20, 1.32, 1.45, 1.7):
    trial([p for p in lane if p[0] < t] + [[t, 2550]])
for echo in (lane, [[0, 250]], lane + [[1.6, 222]], lane + [[1.6, 254]],
             lane + [[1.60, 238], [1.80, 178]], lane + [[1.6, 130]]):
    trial(echo)
assert not trial(lane, touch=[[0, 0]])
assert not trial(lane, touch=[[0, 1]])
assert len(trial(lane + [[1.6, 238]], floor=[[0, 7]])) == 3
print("20 acknowledgments and 23 rejected cases")
