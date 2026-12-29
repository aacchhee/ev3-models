# Rebuilding Seesaw

The reader uses [plan.json](plan.json). The part numbers in the plan count the
type 1 lines of [model.ldr](model.ldr) from 1. The 12 reference groups in
[BUILD.md](BUILD.md) come from [steps.json](steps.json).

`steps` in the plan follows the shared [buildsteps.py](../buildsteps.py). The
other keys belong to [generate.py](generate.py):

* `routes` holds both cables in the finished seesaw, with the EV3 lifted and
  with the EV3 turned on its side. Cable B is 25 cm long, cable C is 50 cm.
* `poses` places the EV3 while it is lifted or turned.
* `drawing` adds the cables, port letters and close-ups to steps 41 to 46.
  In a close-up, `plugs` names the plugs that go in and `seated` the plugs that
  are in place. `secondFocus` names points that the second view must show too.
* `cover` is the view of the finished seesaw.

Run from the repository root with the drawing dependencies.

```sh
S=cad/lessons/geometry/models/seesaw
P=studio/guides/lessons
python tools/prepare_drawings.py
python "$S/generate.py" --draw build/lib --output build/seesaw
cp build/seesaw/steps/seesaw-step-*.png "$P/cad-tracked/"
cp build/seesaw/seesaw.png "$P/cad-covers/"
cp build/seesaw/seesaw-reference.png "$S/"
python "$S/generate.py"
python "$S/generate.py" --check
python "$S/check_fit.py" build/lib
python tools/routine-check/battery.py "$S/model.ldr"
```

`--only 7,41-46,cover` draws some of the pictures. Without `--draw` the script
writes the texts of this folder and the Seesaw part of `ev3lessons.yml`.

## What the cable check covers

* Both cables are measured from tip to tip. The path of C past the loudspeaker
  needs about 36 cm with soft bends, so a 35 cm cable is too short.
* The legs of both riders stand in seven positions between their stops. The
  seesaw tilts 16 degrees each way. The deeper rechargeable battery and the
  charging plug are in place.
* Each plug sits in the socket of its part. Its way in and the room for a
  finger on the latch are free.
* With the EV3 6 cm up, or turned on its side in front of the riders, both
  cables stay plugged in with slack. The lid has room to come off.
* These are nominal shapes. Real cables must still show how stiff they are and
  how they move while the seesaw rocks.
