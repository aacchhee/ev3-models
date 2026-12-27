"""Compare the parts of a model with one 45544 and one 45560 and write kit.md. --check only compares."""
import argparse
from collections import Counter
from pathlib import Path
import re

from render import stages

HERE = Path(__file__).resolve().parent
# LDraw ID, colour, count in 45544, count in 45560. One line for each LEGO element, so nothing counts twice.
STOCK = """
2780 0 60 170
2815 0 4 0
3648 72 4 3
3649 71 2 2
3673 71 10 0
3705 0 4 5
3706 0 4 1
3707 0 2 1
3708 0 2 1
3713 71 10 45
3737 0 2 1
3749 19 8 6
4185 72 4 0
4519 71 14 12
6536 71 8 4
6558 1 30 33
6589 19 2 3
6629 0 4 2
6632 71 0 10
10928 72 4 2
11954 0 0 4
14149 4 0 28
32009 15 4 2
32009 71 0 4
32013 0 4 6
32014 0 2 2
32034 0 4 5
32054 4 22 0
32062 4 10 22
32072 0 4 0
32073 71 6 8
32123 14 10 16
32140 4 6 4
32140 71 0 8
32184 0 8 4
32269 0 2 1
32270 0 2 2
32271 71 4 0
32278 15 6 13
32316 0 0 4
32316 71 4 5
32348 15 6 0
32498 0 2 0
32523 0 2 0
32523 1 4 0
32523 2 4 0
32523 4 4 2
32523 14 4 0
32523 71 0 10
32524 71 4 16
32525 71 4 6
32526 15 4 0
32526 71 2 6
32556 19 6 14
40490 71 6 7
41239 71 6 0
41678 0 4 0
41897 0 2 2
42003 72 8 4
42610 71 0 7
43093 1 20 57
44294 71 5 2
45590 0 4 0
48989 71 6 10
55013 72 2 6
55615 71 4 4
56908 71 2 2
57518 0 54 5
57519 0 4 2
59443 4 6 4
60483 0 4 6
60484 0 4 2
60485 71 2 5
63869 71 6 2
64178 71 1 6
64179 71 3 9
64392 0 1 0
64679 0 0 1
64680 0 0 1
64681 0 1 0
64682 0 1 0
87080 0 1 1
87082 71 4 2
87083 72 2 8
87086 0 1 1
92911 72 1 1
94925 71 4 0
95646 15 1 0
95648 15 2 0
95650 15 1 0
95652 15 1 0
95656 72 1 0
95658 15 2 0
99380 15 1 0
99455 15 1 0
99948 494 1 0
"""
# Moulds of the same part. A trailing mould letter, as in 32123a, is dropped anyway.
SAME = {"4265": "32123", "6538": "59443", "6562": "3749", "6590": "3713", "95646c01": "95646"}
HEAD = """\
# Inventory comparison

One EV3 Education Core 45544 plus one Resource Set 45560. Counts group the actual placements by LDraw design and colour. Cables and batteries are separate.

| Design | Colour | Used | Stock | Extra |
|---|---:|---:|---:|---:|
"""


def shape(part):
    part = re.sub(r"(?<=\d)[abc]$", "", part)
    return SAME.get(part, part)


def table(folder):
    stock = {(p, int(c)): int(core) + int(extra) for p, c, core, extra in map(str.split, STOCK.strip().splitlines())}
    used = Counter((shape(p), c) for _, rows in stages(folder / "model.ldr", empty=True) for p, c, *_ in rows)
    lines = [f"| {p} | {c} | {n} | {stock.get((p, c), 0)} | {max(0, n - stock.get((p, c), 0))} |\n"
             for (p, c), n in sorted(used.items())]
    return HEAD + "".join(lines), used, stock


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("models", nargs="+")
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    for key in args.models:
        file = HERE / key / "kit.md"
        text, used, stock = table(HERE / key)
        if args.check and file.read_text("utf8") != text:
            raise SystemExit(f"{key}/kit.md is stale")
        if not args.check:
            file.write_text(text, encoding="utf8", newline="\n")
        short = [f"{n} x {p} in colour {c}" for (p, c), n in (used - Counter(stock)).items()]
        print(key, used.total(), "parts, beyond both sets:", ", ".join(short) or "none")
