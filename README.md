# EV3 Models

[**GPL-3.0-or-later**](NOTICE) · [Full licence text](LICENSE)

Building guides, CAD files and example programs for LEGO MINDSTORMS EV3.
Open [Brick Studio](https://aacchhee.github.io/brickstudio/?view=guides)
to choose a guide, or see the [model inventory](MODEL-INVENTORY.md)
and the [building guide rules](BUILDING-GUIDE-RULES.md).

The guides are redesigned and redrawn by **Andrey Chesnokov** for Brick Studio.
Every robot keeps the credit of its original designer.

To create or revise instructions, follow the [LDraw and JSON step plan standard](STEP-PLANS.md).

## Run the examples

Use Python 3.10 or newer. From this repository, install the pinned EV3
library and the model package.

```sh
python -m pip install -r requirements.txt .
python -m examples
python -m examples puppy --steps
python -m examples ev3lessons
python -m examples all
```

The examples run offline. [Robot API](ROBOT_API.md) lists the model commands
and describes how to configure ports. Use
`python -m inspect_model --model NAME` to check types on a connected EV3.

## Check guides and programs

```sh
python -m unittest discover -s tests
python -O -m unittest discover -s tests
python -B ldraw/check.py cad
```

Find each robot in [robots](robots). The main branch contains the catalogue.
The [development branch](https://github.com/aacchhee/ev3-models/tree/development/robots)
also holds drafts. Reports link to the permanent main folder and identify
the variant and step when available. See [the workflow](AGENTS.md).

A new catalogue entry needs a Python API and complete instructions. Existing
API entries without steps of ours carry a white mark. People build them from the original guide. [More proprietary robots](https://aacchhee.github.io/brickstudio/editor/proprietary.html)
lists external designs and a separate group of our own works in progress.

Our original drawings use [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
[Drawing credits and exceptions](DRAWINGS.md) cover EV3Lessons and
EV3 Robots and More adaptations (CC BY-NC-SA 4.0), external manuals and
LDraw parts.
