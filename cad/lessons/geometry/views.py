"""Pick a camera for every step that has none in its plan, so that new parts and arrows show and the robot turns little.

views.cjs rates about twenty directions per step. The best row of views through a chain of steps is then found by
adding the price of turning. Steps on the robot form one chain, every separate group on the table its own.
"""
import json
import math
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TURN = .4  # Price of turning the robot by 45 degrees between two steps. A step can score 6.3 at most.
HERE = Path(__file__).resolve().parent


def key(step):
    """Name a step by what goes on, so that its view stays when other steps change."""
    return " ".join(map(str, step["refs"])) + " + " + " ".join(map(str, step.get("join", []))) + " + " + " ".join(step.get("plugs", []))


def turn(a, b):
    cosine = sum(x*y for x, y in zip(a, b, strict=True))/math.hypot(*a)/math.hypot(*b)
    return TURN*math.degrees(math.acos(max(-1, min(1, cosine))))/45


def rate(jobs, source, workers=4):
    """Rate the directions of all jobs, on several cores."""
    parts = [jobs[i::workers] for i in range(workers)]
    def work(part):
        return [json.loads(line) for line in subprocess.run(["node", str(HERE/"views.cjs")], input=json.dumps(part), text=True, check=True,
                capture_output=True, env={**os.environ, "EV3_CAD_SOURCE": str(source)}).stdout.splitlines()] if part else []
    with ThreadPoolExecutor(workers) as pool:
        found = list(pool.map(work, parts))
    return [found[i % workers][i//workers] for i in range(len(jobs))]


def choose(chains, given, rated):
    """chains: lists of step numbers. given: eyes a person wrote. rated: the directions of the other steps. Returns {step: rated direction}."""
    result = {}
    for chain in chains:
        columns = [[[given[n], 0, 1, 1]] if n in given else rated[n] for n in chain if n in given or n in rated]
        numbers = [n for n in chain if n in given or n in rated]
        best = []  # Per step and direction: (score so far, direction of the step before).
        for k, column in enumerate(columns):
            best.append([max((best[-1][j][0]-turn(old[0], view[0]), j) for j, old in enumerate(columns[k-1])) if k else (0, None) for view in column])
            best[-1] = [(score+view[1], j) for (score, j), view in zip(best[-1], column, strict=True)]
        if not columns:
            continue
        i = max(range(len(best[-1])), key=lambda i: best[-1][i][0])
        for k in reversed(range(len(columns))):
            result[numbers[k]] = columns[k][i]
            i = best[k][i][1]
    return {n: view for n, view in result.items() if n not in given}
