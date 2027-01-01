# Twin Ball Collector

[Illustrated steps in English, Norwegian Bokmål, Russian and German](../../../../../robots/twin-ball-collector/BUILD.md) · [Programs](../../../../../robots/twin-ball-collector/PYTHON.md) · [Parts](parts.md) · [Measurements and ideas](SOURCES.md) · [Credits](CREDITS.md)

![Twin Ball Collector](../../../../../robots/twin-ball-collector/guide/cover.webp)

## Regeneration

The authoritative rigid transforms are in [model.ldr](model.ldr). The [plan](plan.json) references stable instance IDs. It describes the 70 build steps, three cable routes and three battery views. Edit the plan and the model together. The generator writes the family placement index, inspection reader, service data and Brick Studio reader. The flexible cables have keyed ends and their own inventory in the plan.

From the repository root, use the [drawing environment](../../../../../tools/README.md) and the verified [LDraw library](../../../../../ldraw/README.md).

```sh
folder=cad/machines/geometry/models/fll-159
python ldraw/check.py cad
python cad/step_plan.py "$folder"
python "$folder/generate.py" --data
python "$folder/generate.py"
python "$folder/generate.py" --check
python tools/routine-check/routine.py "$folder/model.ldr" "$folder/reader.json" --library ldraw/used-parts.zip --sets 45544
python tools/routine-check/count_guide.py robots/twin-ball-collector/guide/model.json --sets 45544
```
