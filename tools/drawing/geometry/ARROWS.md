# Step pictures with arrows

All guides draw a step the same way:

- Parts already in place are pale. New parts have their full colour.
- New white and light grey parts get a thin dark line. Nothing else is outlined.
- New parts are pulled back along their way in. A green arrow runs from the part to its seat.
- One step adds few parts, about as many as one page of a LEGO booklet, and lists them with their count.
- A unit that is built on the table has its own pictures without the robot. The next step shows the finished unit going in.

`renderer.cjs` draws the contour when the last argument is `true` or has `outline: true`. `arrows` in the same argument takes pairs of points in model units (LDU). An arrow is part of the scene, so it goes behind parts and shows again where it leaves a hole. `render(...)` returns the visible pixels of the new parts, and in `.arrows` those of the arrows.

`pull.py` shifts parts and finds the arrows:

```python
from pull import Library, pull
rows, arrows = pull(Library("ldraw-library.zip"), rows, [([4, 5, 6], (-120, 0, 0))])
```

`rows` are `[id, colour, position, matrix]`. The numbers count rows from 0. The vector is the shift away from the seat, so the parts travel the other way. The function stops when the shift crosses a pin or axle, when the parts still overlap, or when the gap is too short for an arrow. That also catches a wrong insertion direction. It doesn't check that the way is free of other parts.

- LEGO robots (`bonus.py`): `PULL = {'07': [(range(61, 75), (-120, 0, 0))]}` in `assemble.py`, with the picture's label and the part numbers of `model.ldr`. `ARROWS = {'07': [((x, y, z), (x, y, z))]}` adds arrows by hand, for connectors with moulded pins such as 48989.
- Own robots (`fieldguide.py`): `pull=[([1, 2], (0, -80, 0))]` and `arrows=[...]` in a step, with the parts of that step counted from 1.
- `python pull.py ldraw-library.zip models/bobb3e/model.ldr 7` lists the joints that step 7 closes, with their axes.
