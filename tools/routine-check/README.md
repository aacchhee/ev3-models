# routine-check

Every check a script can do on an EV3 building guide, in one command. Run it and repair what it
finds before a reviewer starts; the reviewer then looks at what a script cannot see.

    python3 -B routine.py MODEL.ldr [READER.json] [--sets 45544,45560] [--library ZIP] [--quick] [--json OUT]

- `MODEL.ldr`: one part per type-1 line, steps split by `0 STEP`, no submodels. `#n` in the output is
  the nth type-1 line, from 1.
- `READER.json`: `{"kit": 31313, "steps": [{"text": [en, nb, ru, de], "parts": {"2780-0": 2}, "pictures": ["steps/01.png"]}]}`.
  A `reader.json` beside the model is used without being named. Without one, checks 3, 5 and 6 are skipped.
- `--sets`: `45544,45560`, `45544x2` and so on. Default: `kit` in the reader file.
- `--library`: LDraw library ZIP. Default: `../ldraw-library.zip` beside this folder.
- `--quick`: leaves out insertion and shared volume (a little over half the time).
- `--json OUT`: every finding (the screen shows six per check).

**Needs** Python with numpy, scipy and open3d for checks 1 to 3 (not python-fcl). Checks 4 to 7 need
only the standard library; Pillow adds the blank and margin tests for pictures.

**Result.** One line per check: OK, LOOK (judge it), FAULT (repair it) or SKIP. Exit code 1 with a
FAULT, else 2 if a check could not run, else 0. One process, one core: about a minute for 300 to 400
parts. Part shapes are cached in the system temp folder (`EV3_CHECK_CACHE` moves it).

## The checks

| Check | FAULT | LOOK |
|---|---|---|
| 1 joints | pin or axle in no hole, round end in a cross hole, pin through plastic, crooked or overlapping holes, floating parts, an axle through the wall of a straight joiner (59443, 6538), a pin collar inside a hole, shared volume from 700 LDU³ | a beam or panel held on one pin line, shared volume from 150 LDU³, the EV3 only clashing with one battery, flexible parts |
| 2 insertion | a new part has no straight way to its place | only while earlier steps are loose, only if built apart, only with the rechargeable battery, tilted or flexible parts (often false) |
| 3 hole names | | "holes 3 and 5" in the English text fits no beam joined in that step |
| 4 counts | a part twice in one place, parts box differs from the model, sets do not hold the parts | only colour or mould differs, at most two pins short, set list incomplete (45560) |
| 5 texts | a language missing | more than 3 sentences or 45 words in a step, a sentence over 25 words, numbers, sentence counts or left/right differ between languages, "optional", "original"/source words, work notes, robot numbers, a part named that the model does not yet have |
| 6 pictures | step without picture, file missing, empty, unreadable or blank | under 700 or over 6000 px, over 25 % empty margin, same picture twice, unused files |
| 7 step size | | more than 8 new parts, a repeated pin counted once and track links not at all |

Documented joint exceptions are read from `joint-exceptions.json`, either two folders above the model
folder or beside the model when its folder lies in one called `models`, as in the CAD tree and in the check
packages that `generate.py --bundle` writes. They name parts by number, so adding a part line above them shifts them.

### Separate objects and the rechargeable battery

For the H25 exercise, the two loads stand beside the arm. In the plan,
`"loose": [[1, 2, 3], [4, 5, 6]]` names their stable LDraw IDs. Each list
must form exactly one separate connected assembly. If a load falls apart or
joins the robot, the check fails. Keep plan.json beside the LDraw export
when checking another placement order. The EV3 battery clips are recognised
only at the local offset and rotation in LDraw 95646c01.

## Batteries

    python3 -B battery.py MODEL.ldr [...]

Tests a finished robot with the AA lid and with the rechargeable battery, whichever the model holds.
It lists the parts that share space with each battery, the parts in the way when the battery comes
straight out, and the parts in front of the charging socket. Cables that are only sketched in the
pictures are not in the model, so follow them by eye. Each line with `fits` should say `free`.

## What it cannot see

- **Pictures:** whether they show the step, the right side, the new parts or the arrows.
- **Texts:** whether they are true, clear and well translated. Sentences stand in for "actions".
  Left/right is compared between languages, not with the model. Parts names are checked in English
  only, and only for lengths, colours and tooth counts.
- **Insertion:** straight lines, one step at a time, with at most one change of direction. No turning
  a part in, bending or wiggling. When a finished unit is put on the model, that move is not checked.
- **Units built apart:** a step is excused if its parts go in on a unit that starts at a text such as
  "on the table" or "Build the ..." (up to 15 steps back). It does not know when the unit was joined to
  the robot. The summary lists these steps: check them.
- **Joints:** friction, strength, stiffness, gear mesh, moving parts colliding, cables, balance, and
  whether the robot works. An axle in a cross hole at the wrong angle is not found.
- **Counts:** colours against the sets; cables. The set lists are partly read by eye.
- A wrong part that fits just as well, and anything that differs from the original manual.

## Files

`routine.py` command and report. `geometry.py` checks 1 to 3, `guidefiles.py` checks 4 to 7. The rest
is reused: `connections.py` (the CAD tree's joint checker), `pull.py`, `holetext.py` (from
`step-drawings`), `joints.py`, `insert.py`, `insert2.py`, `audit_geometry.py`, `lib.py`, `vox.py`,
`count_guide.py` and `sets.json` (from `guide-sets/tool`, with the beacon 72156 and the tube alias
75535 = 62462 added).

## Set references for guide cards

The model checks and the reader use the same counts in [sets.json](sets.json). Cross-check against the LEGO inventories for [Core 45544](https://brickset.com/inventories/45544-1), [Home 31313](https://brickset.com/inventories/31313-1) and [Expansion 45560](https://brickset.com/inventories/45560-1). The 45560 list here is still partial. The card checks added the tall tyre, six-pair rim, both halves of the drive joint and the studded axle to that list.

Element 6031821 is the studded 3L axle [6587, also 13670](https://www.bricklink.com/v2/catalog/catalogitem.page?P=6587). The [Core element survey](https://assets.education.lego.com/v3/assets/blt293eea581807678a/bltd9e811d9ff83b385/5f8801d5887a311d8fa19812/45544_element_survey.pdf) lists two. Home has four and Expansion has sixteen. The joint [32494](https://www.bricklink.com/v2/catalog/catalogitem.page?P=32494) also appears as 53673. The [yellow rim 55981](https://www.bricklink.com/v2/catalog/catalogitem.page?P=55981) also appears as 20896. Its round hole distinguishes it from 55982, which has a cross hole.
