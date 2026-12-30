# Trunk Lifter

[Illustrated steps in English, Norwegian Bokmål, Russian and German](../../../../../robots/trunk-lifter/BUILD.md) · [Programs](../../../../../robots/trunk-lifter/PYTHON.md) · [Parts](parts.md) · [Measurements and ideas](SOURCES.md) · [Credits](CREDITS.md)

![Trunk Lifter](../../../../../robots/trunk-lifter/guide/cover.webp)

## Regeneration

The authoritative rigid transforms are in [model.ldr](model.ldr). The [plan](plan.json) references stable instance IDs. It describes the 104 build steps, cable routes and one battery service view. Edit the plan and the model together. The generator writes the family placement index, inspection reader, service data and Brick Studio reader. The flexible cables have keyed ends and their own inventory in the plan.

From the repository root, use the [drawing environment](../../../../../tools/README.md) and the verified [LDraw library](../../../../../ldraw/README.md).

```sh
folder=cad/animals/geometry/models/fll-674
python ldraw/check.py cad
python cad/step_plan.py "$folder"
python "$folder/generate.py" --data
python "$folder/generate.py"
python "$folder/generate.py" --check
python "$folder/../check_animal_fit.py" ldraw/used-parts.zip --ids 674
python tools/routine-check/routine.py "$folder/model.ldr" "$folder/reader.json" --library ldraw/used-parts.zip --sets 45544
python tools/routine-check/count_guide.py robots/trunk-lifter/guide/model.json --sets 45544
```
